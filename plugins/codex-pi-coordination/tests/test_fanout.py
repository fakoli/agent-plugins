from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PLUGIN_ROOT = Path(__file__).resolve().parents[1]
FANOUT_SCRIPT = PLUGIN_ROOT / "scripts" / "fanout.py"


def _write_json(path: Path, data: object) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return path


def _make_fake_pi(directory: Path, body: str) -> Path:
    script = directory / "fake_pi.py"
    script.write_text(body, encoding="utf-8")
    if os.name != "nt":
        script.chmod(script.stat().st_mode | stat.S_IXUSR)
    return script


class FanoutTests(unittest.TestCase):
    def _run_fanout(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(FANOUT_SCRIPT), *args],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )

    def test_discover_returns_json_report(self) -> None:
        r = self._run_fanout("discover")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertIn("platform", data)
        self.assertIn("supported_backends", data)

    def test_dry_run_validates_without_writing_output(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            fake_pi = _make_fake_pi(root, "import sys\nsys.exit(0)\n")
            task = _write_json(
                root / "task.json",
                {
                    "task_id": "demo:t1",
                    "kind": "validation",
                    "instructions": "Inspect workspace",
                    "writable_paths": [],
                    "checks": [],
                },
            )
            out = root / "out"
            r = self._run_fanout(
                "run",
                "--task",
                str(task),
                "--replicas",
                "3",
                "--concurrency",
                "2",
                "--backend",
                "local",
                "--pi-cmd",
                f"{sys.executable} {fake_pi}",
                "--output",
                str(out),
                "--dry-run",
            )
            self.assertEqual(r.returncode, 0, r.stderr)
            plan = json.loads(r.stdout)
            self.assertTrue(plan["dry_run"])
            self.assertEqual(plan["total_workers"], 3)
            self.assertEqual(plan["effective_concurrency"], 2)
            self.assertFalse(out.exists())

    def test_local_parallel_replicas_isolated_workspaces_and_checks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            # Fake Pi writes out.txt inside its cwd and writes handoff.json to task's output_directory
            fake_pi = _make_fake_pi(
                root,
                """
import json, sys, time
from pathlib import Path
args = sys.argv[1:]
task_idx = args.index("--coordination-task") + 1
task = json.loads(Path(args[task_idx]).read_text(encoding="utf-8"))
time.sleep(0.1)
Path("out.txt").write_text("worker=" + task["task_id"] + "\\n", encoding="utf-8")
out_dir = Path(task["output_directory"])
(out_dir / "model-report.json").write_text(json.dumps({"summary": "done " + task["task_id"]}), encoding="utf-8")
print(json.dumps({"type": "message_end", "message": {"role": "assistant", "content": "ok"}}))
""",
            )
            task = _write_json(
                root / "task.json",
                {
                    "task_id": "replica-test",
                    "kind": "implementation",
                    "instructions": "Write out.txt",
                    "writable_paths": ["out.txt"],
                    "checks": [
                        {
                            "name": "verify-file",
                            "argv": [sys.executable, "-c", "from pathlib import Path; assert Path('out.txt').read_text().startswith('worker=replica-test-')"],
                            "timeout_seconds": 15,
                        }
                    ],
                },
            )
            out = root / "out"
            r = self._run_fanout(
                "run",
                "--task",
                str(task),
                "--replicas",
                "3",
                "--concurrency",
                "3",
                "--backend",
                "local",
                "--pi-cmd",
                f"{sys.executable} {fake_pi}",
                "--output",
                str(out),
            )
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            summary = json.loads(r.stdout)
            self.assertTrue(summary["all_passed"])
            self.assertEqual(summary["passed_workers"], 3)
            self.assertEqual(len(summary["workers"]), 3)
            for w in summary["workers"]:
                self.assertEqual(w["status"], "ok")
                self.assertEqual(w["changed_files"], ["out.txt"])
                self.assertEqual(w["checks_passed"], 1)
                self.assertIn("done replica-test-", w["handoff_summary"])

            # Refuses reusing non-empty output directory
            r_dup = self._run_fanout(
                "run",
                "--task",
                str(task),
                "--replicas",
                "1",
                "--backend",
                "local",
                "--pi-cmd",
                f"{sys.executable} {fake_pi}",
                "--output",
                str(out),
            )
            self.assertEqual(r_dup.returncode, 2)

    def test_local_scope_violation_and_timeout_isolated_per_worker(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            fake_pi = _make_fake_pi(
                root,
                """
import json, sys, time
from pathlib import Path
args = sys.argv[1:]
task = json.loads(Path(args[args.index("--coordination-task") + 1]).read_text(encoding="utf-8"))
out_dir = Path(task["output_directory"])
if task["task_id"] == "slow":
    time.sleep(10)
elif task["task_id"] == "rogue":
    Path("forbidden.txt").write_text("bad", encoding="utf-8")
    (out_dir / "model-report.json").write_text(json.dumps({"summary": "rogue"}), encoding="utf-8")
else:
    Path("ok.txt").write_text("good", encoding="utf-8")
    (out_dir / "model-report.json").write_text(json.dumps({"summary": "good"}), encoding="utf-8")
""",
            )
            batch = _write_json(
                root / "batch.json",
                {
                    "version": 1,
                    "batch_id": "mixed-outcomes",
                    "backend": "local",
                    "concurrency": 3,
                    "tasks": [
                        {"worker_id": "w-ok", "task_id": "good", "kind": "implementation", "instructions": "ok", "writable_paths": ["ok.txt"], "wall_seconds": 10},
                        {"worker_id": "w-rogue", "task_id": "rogue", "kind": "implementation", "instructions": "rogue", "writable_paths": ["ok.txt"], "wall_seconds": 10},
                        {"worker_id": "w-slow", "task_id": "slow", "kind": "validation", "instructions": "slow", "writable_paths": [], "wall_seconds": 1},
                    ],
                },
            )
            out = root / "out"
            r = self._run_fanout(
                "run",
                str(batch),
                "--pi-cmd",
                f"{sys.executable} {fake_pi}",
                "--output",
                str(out),
            )
            self.assertEqual(r.returncode, 1)
            summary = json.loads(r.stdout)
            by_id = {w["worker_id"]: w for w in summary["workers"]}
            self.assertEqual(by_id["w-ok"]["status"], "ok")
            self.assertEqual(by_id["w-rogue"]["status"], "scope_violation")
            self.assertEqual(by_id["w-slow"]["status"], "timeout")
            self.assertEqual(summary["passed_workers"], 1)
            self.assertEqual(summary["failed_workers"], 2)
            self.assertEqual(summary["timed_out_workers"], 1)

    def test_openshell_pool_refuses_duplicates_and_protected_sandboxes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p1 = _write_json(root / "p1.json", {"sandbox_name": "sb-a", "sandbox_id": "id-a", "protected_sandboxes": ["durable"]})
            p2_dup = _write_json(root / "p2.json", {"sandbox_name": "sb-a", "sandbox_id": "id-b"})
            p_prot = _write_json(root / "p3.json", {"sandbox_name": "durable", "sandbox_id": "id-c"})
            task = _write_json(root / "t.json", {"task_id": "t1", "kind": "validation", "instructions": "check"})

            r1 = self._run_fanout("run", "--task", str(task), "--replicas", "2", "--backend", "openshell", "--profiles", str(p1), str(p2_dup), "--output", str(root / "o1"), "--dry-run")
            self.assertEqual(r1.returncode, 2)
            self.assertIn("Duplicate sandbox_name", r1.stderr)

            r2 = self._run_fanout("run", "--task", str(task), "--replicas", "2", "--backend", "openshell", "--profiles", str(p1), str(p_prot), "--output", str(root / "o2"), "--dry-run")
            self.assertEqual(r2.returncode, 2)
            self.assertIn("protected_sandboxes", r2.stderr)

    def test_openshell_pool_parallel_dispatch_leases_distinct_sandboxes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            p1 = _write_json(root / "p1.json", {"sandbox_name": "sb-1", "sandbox_id": "id-1"})
            p2 = _write_json(root / "p2.json", {"sandbox_name": "sb-2", "sandbox_id": "id-2"})
            fake_coord = _make_fake_pi(
                root,
                """
import json, sys, time
from pathlib import Path
args = sys.argv[1:]
prof = json.loads(Path(args[args.index("--profile") + 1]).read_text(encoding="utf-8"))
out_dir = Path(args[args.index("--output") + 1])
out_dir.mkdir(parents=True, exist_ok=True)
time.sleep(0.05)
(out_dir / "receipt.json").write_text(json.dumps({
    "delivery_valid": True,
    "changed_files": [],
    "checks": [],
    "handoff": {"summary": "ran on " + prof["sandbox_name"]},
}), encoding="utf-8")
""",
            )
            task = _write_json(root / "t.json", {"task_id": "os-test", "kind": "validation", "instructions": "check"})
            out = root / "out"
            r = self._run_fanout(
                "run",
                "--task",
                str(task),
                "--replicas",
                "3",
                "--concurrency",
                "2",
                "--backend",
                "openshell",
                "--profiles",
                str(p1),
                str(p2),
                "--coordinate-script",
                str(fake_coord),
                "--output",
                str(out),
            )
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            summary = json.loads(r.stdout)
            self.assertTrue(summary["all_passed"])
            self.assertEqual(summary["effective_concurrency"], 2)
            self.assertEqual(summary["passed_workers"], 3)
            used_sandboxes = {w["sandbox_name"] for w in summary["workers"]}
            self.assertEqual(used_sandboxes, {"sb-1", "sb-2"})


if __name__ == "__main__":
    unittest.main()
