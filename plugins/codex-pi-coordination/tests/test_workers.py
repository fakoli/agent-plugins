"""Offline synthetic checks for the named-worker CLI and Pi RPC boundary."""

import asyncio
import contextlib
import fcntl
import json
import socket
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import worker_rpc
import worker_runtime
import workers

MODEL = {
    "id": "llm.primary",
    "reasoning": True,
    "contextWindow": 131072,
    "maxTokens": 65536,
    "thinkingLevelMap": {"medium": "medium", "low": "low", "off": None, "high": "medium"},
}
PROVIDER = {"api": "openai-completions", "models": [MODEL, dict(MODEL, id="llm.other", contextWindow=262144)]}
PROFILE = {
    "name": "reader",
    "scope": "work-one",
    "model": "anvil/llm.primary",
    "thinking": "low",
    "context_window": 65536,
    "tools": ["read"],
    "context": [],
    "writable_paths": [],
    "source_hashes": {},
    "idle_seconds": 300,
}


class Catalog(unittest.TestCase):
    def test_only_explicit_supported_model_settings(self):
        profile = deepcopy(PROVIDER)
        projection = worker_runtime.project_model(
            worker_runtime.select_model(profile, "anvil/llm.other"), "medium", 98304
        )
        self.assertEqual(
            (projection["id"], projection["contextWindow"], projection["maxTokens"]), ("llm.other", 98304, 49152)
        )
        self.assertEqual(profile, PROVIDER)
        for alias in ("another/llm.other", "anvil/other", "anvil/llm.*"):
            with self.assertRaises(ValueError):
                worker_runtime.select_model(profile, alias)
        for setting in ("high", "off", "unknown"):
            with self.assertRaises(ValueError):
                worker_runtime.project_model(MODEL, setting, 65536)
        for window in (-1, True, 32767, 131073):
            with self.assertRaises(ValueError):
                worker_runtime.project_model(MODEL, "low", window)
        for replacement in (
            [MODEL, MODEL],
            [dict(MODEL, baseUrl="https://example.invalid/")],
            [dict(MODEL, api="unused")],
        ):
            with self.assertRaises(ValueError):
                worker_runtime.select_model(dict(PROVIDER, models=replacement), PROFILE["model"])


class Projects(unittest.TestCase):
    def setUp(self):
        store = tempfile.TemporaryDirectory()
        self.addCleanup(store.cleanup)
        self.root = Path(store.name) / "registry"
        self.root.mkdir(mode=0o700)
        self.projects = [Path(store.name) / p / "identical" for p in ("one", "two")]
        reference = self.root / "router-ref"
        reference.touch(mode=0o600)
        self.provider = dict(PROVIDER, baseUrl="https://example.invalid/v1", apiKey="!/bin/cat " + str(reference))
        self.models = self.root / "models.json"
        self.models.write_text(json.dumps({"providers": {"anvil": self.provider}}))
        settings = {
            "pi": "/not-present",
            "key_file": str(reference),
            "models_file": str(self.models),
            "router_url": self.provider["baseUrl"],
            "allowed_models": ["anvil/llm.primary", "anvil/llm.other"],
        }
        (self.root / "runtime.json").write_text(json.dumps(settings))
        for index, project in enumerate(self.projects):
            project.mkdir(parents=True)
            (project / "code.py").write_text(str(index))
            (project / "link.py").symlink_to("code.py")
            for command in (["init", "--quiet"], ["add", "code.py", "link.py"], ["commit", "-qm", "Fixture"]):
                subprocess.run(
                    ["git", "-c", "user.name=Sample", "-c", "user.email=sample@example.invalid", *command],
                    cwd=project,
                    check=True,
                )
            (project / "code.py").write_text("dirty")

    def cli(self, *args, project=0, refuse=False):
        proc = subprocess.run(
            [sys.executable, str(SCRIPTS / "workers.py"), "--root", self.root, *args],
            check=False,
            capture_output=True,
            text=True,
            cwd=self.projects[project],
            timeout=10,
        )
        if refuse:
            self.assertNotEqual(proc.returncode, 0)
            self.assertNotIn("Traceback", proc.stderr)
            return json.loads(proc.stdout) if proc.stdout else None
        self.assertEqual(proc.returncode, 0, proc.stderr)
        return json.loads(proc.stdout)

    def test_shared_role_independent_files(self):
        self.cli(
            "define",
            "reader",
            "Read code",
            "--kind",
            "review",
            "--tools",
            "read",
            "--prompt",
            "Summarize.",
            "--model",
            "anvil/llm.other",
        )
        for project in (0, 1):
            binding = self.cli(
                "bind", "reader", "--context", "code.py", "--context-window", "98304", project=project
            )
            self.assertEqual(binding["idle_seconds"], 300)
            self.assertEqual(binding["model"], "anvil/llm.other")
            self.assertEqual(binding["prompt"], "Summarize.")
            self.assertEqual(binding["tools"], ["read"])
            self.assertEqual((Path(binding["workspace"]) / "code.py").read_text(), str(project))
            self.assertEqual(self.cli("show", "reader", project=project)["workspace"], binding["workspace"])
            self.assertEqual(len(self.cli("--json", "list", project=project)), 1)
        roster = self.cli("--json", "list", "--all")
        self.assertEqual(len(roster), 2)
        self.assertTrue(all("prompt" not in row and "result" not in row for row in roster))
        self.cli("bind", "reader", "--tools", "none", refuse=True)
        old = self.cli("show", "reader")
        folder = Path(old["workspace"]).parent
        with (folder / "owner").open("a") as owner:
            fcntl.flock(owner, fcntl.LOCK_EX)
            self.cli("bind", "reader", "--fresh", refuse=True)
        new = self.cli("bind", "reader", "--fresh", "--tools", "none")
        self.assertNotEqual(old["workspace"], new["workspace"])
        self.assertTrue((Path(old["workspace"]) / "code.py").exists())
        self.assertFalse((Path(new["workspace"]) / "code.py").exists())
        self.assertEqual(new["tools"], [])

    def test_existing_outputs_need_explicit_committed_input(self):
        self.cli("bind", "implementer", "--write", "code.py", refuse=True)
        (self.projects[0] / "code.py").unlink()
        self.cli("bind", "implementer", "--write", "code.py", refuse=True)
        args = ("bind", "implementer", "--context", "code.py", "--write", "code.py", "--write", "new.py")
        work = Path(self.cli(*args)["workspace"])
        self.assertEqual((work / "code.py").read_text(), "0")
        (work / "code.py").write_text("worker change")
        self.assertEqual(self.cli(*args)["workspace"], str(work))
        fresh = Path(self.cli(*args, "--fresh")["workspace"])
        self.assertEqual((fresh / "code.py").read_text(), "0")
        self.assertEqual((work / "code.py").read_text(), "worker change")
        self.assertFalse((self.projects[0] / "code.py").exists())

    def test_saved_tools_are_checked_before_binding_and_launch(self):
        role = self.cli("define", "inspector", "Check syntax", "--kind", "review", "--tools", "read")
        saved = self.root / "roles/inspector.json"
        for tools in (["bash"], ["read", "read"], [{}], ["write"], {"read": True}):
            with self.subTest(tools=tools):
                saved.write_text(json.dumps(dict(role, tools=tools)))
                self.cli("bind", "inspector", "--fresh", refuse=True)
        saved.write_text(json.dumps(dict(role, tools=["read", "ask_codex"])))
        row = self.cli("bind", "inspector")
        self.assertEqual(row["tools"], ["ask_codex", "read"])
        binding = Path(row["workspace"]).parent / "profile.json"
        binding.write_text(json.dumps(dict(json.loads(binding.read_text()), tools=["bash"])))
        with mock.patch.object(worker_runtime.asyncio, "create_subprocess_exec") as spawn:
            with self.assertRaisesRegex(ValueError, "tools"):
                asyncio.run(worker_runtime.launch(binding.parent, json.loads(binding.read_text())))
            spawn.assert_not_called()

    def test_undeclared_workspace_file_fails_before_launch(self):
        binding = self.cli("bind", "reviewer", "--context", "code.py")
        workspace = Path(binding["workspace"])
        (workspace / "undeclared.txt").write_text("not staged")
        result = self.cli("run", "reviewer", "Review it", refuse=True)
        self.assertEqual(result["error"], "Undeclared file in worker workspace")
        state = self.cli("show", "reviewer", refuse=True)
        self.assertEqual(state["status"], "failed")
        self.assertEqual(state["error"], result["error"])
        self.assertNotIn("sandbox_pid", state)
        self.assertFalse(state["running"])
        self.assertFalse((workspace.parent / "control.sock").exists())

    def test_invalid_runtime_reports_a_configuration_error(self):
        runtime = self.root / "runtime.json"
        original = json.loads(runtime.read_text())
        for invalid in ({}, dict(original, models_file=[]), dict(original, allowed_models=[])):
            runtime.write_text(json.dumps(invalid))
            self.cli("capabilities", refuse=True)

    def test_invalid_secondary_alias_blocks_existing_binding(self):
        row = self.cli("bind", "reviewer")
        folder = Path(row["workspace"]).parent
        runtime = self.root / "runtime.json"
        settings = json.loads(runtime.read_text())
        settings["allowed_models"].append("malformed")
        runtime.write_text(json.dumps(settings))
        self.cli("capabilities", refuse=True)
        with mock.patch.object(worker_runtime.asyncio, "create_subprocess_exec") as spawn:
            with self.assertRaisesRegex(ValueError, "alias"):
                asyncio.run(worker_runtime.launch(folder, json.loads((folder / "profile.json").read_text())))
            spawn.assert_not_called()

    def test_symlinked_command_with_python_safe_path(self):
        command = self.root / "pi-workers"
        command.symlink_to(SCRIPTS / "workers.py")
        raw = subprocess.check_output(
            [sys.executable, "-I", command, "--root", self.root, "roles"], cwd=self.projects[0]
        )
        self.assertIn("reviewer", json.loads(raw))

    def test_scope_and_runtime_errors(self):
        for flags in (
            ["--context", "link.py"],
            ["--context", "../file"],
            ["--context", ".env"],
            ["--write", "file"],
            ["--tools", "bash"],
            ["--tools", "read,read"],
            ["--context-window", "0"],
            ["--idle-seconds", "0"],
            ["--model", "anvil/absent"],
            ["--context", "code.py", "--tools", "none"],
        ):
            self.cli("bind", "reviewer", *flags, refuse=True)
        self.cli("run", "reviewer", "test", refuse=True)
        self.cli("bind", "implementer", "--write", "../file", refuse=True)
        self.cli("bind", "implementer", "--tools", "write", refuse=True)
        for field, value in [("baseUrl", "https://other.invalid/v1"), ("apiKey", "!unsupported")]:
            self.models.write_text(json.dumps({"providers": {"anvil": dict(self.provider, **{field: value})}}))
            self.cli("capabilities", refuse=True)


class RetirementRace(unittest.TestCase):
    def test_new_owner_waits_only_for_a_retiring_controller(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.chdir(directory):
            folder = Path("reader")
            folder.mkdir()
            (folder / "profile.json").write_text(json.dumps(PROFILE))
            for status in ("closing", "closed", "failed", "starting", "busy"):
                worker_rpc.write_status(folder, {"status": status, "scope": "work-one"})
                with (
                    mock.patch.object(workers, "claim", return_value=False),
                    mock.patch.object(fcntl, "flock") as lock,
                    mock.patch.object(workers.socket, "socket"),
                    mock.patch.object(subprocess, "Popen") as spawn,
                ):
                    workers.connect("reader", True, "work-one")
                    retiring = status in ("closed", "closing", "failed")
                    self.assertEqual(spawn.call_count, int(retiring))
                    locked_files = [Path(call.args[0].name).name for call in lock.call_args_list]
                    self.assertEqual(locked_files, ["admission", "owner"] if retiring else ["admission"])
                    if retiring:
                        self.assertEqual(json.loads((folder / "status.json").read_text())["status"], "starting")


IDLE_STATE = {
    "sessionId": "new",
    "sessionName": "reader",
    "messageCount": 0,
    "isStreaming": False,
    "pendingMessageCount": 0,
    "isCompacting": False,
    "thinkingLevel": "low",
    "model": {"provider": "anvil", "id": "llm.primary", "contextWindow": 65536},
}


class Handshake(unittest.IsolatedAsyncioTestCase):
    async def test_runtime_drift_never_sends_prompt(self):
        good = IDLE_STATE
        for change in (
            {"model": dict(good["model"], contextWindow=131072)},
            {"model": dict(good["model"], id="other")},
            {"sessionName": "different"},
            {"messageCount": 1},
            {"thinkingLevel": "medium"},
            {"isStreaming": True},
        ):
            with self.assertRaises((ValueError, RuntimeError)):
                worker_rpc.validate_state(dict(good, **change), PROFILE)
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / PROFILE["scope"]).mkdir()
            worker = worker_rpc.Worker(folder, PROFILE.copy())
            process = SimpleNamespace(pid=123, stdin=mock.Mock(), stdout=asyncio.StreamReader())
            sent = []

            def answer(line):
                command = json.loads(line)
                sent.append(command["type"])
                data = good if command["type"] == "get_state" else {"levels": ["low"]}
                process.stdout.feed_data(
                    worker_rpc.encode(
                        {
                            "id": command["id"],
                            "type": "response",
                            "command": command["type"],
                            "success": True,
                            "data": data,
                        }
                    )
                )

            process.stdin.write.side_effect = answer
            process.stdout.feed_data(
                worker_rpc.encode(
                    {"type": "extension_ui_request", "method": "notify", "message": "Active tools bash,read"}
                )
            )
            with mock.patch.object(worker_rpc, "launch", return_value=process), self.assertRaises(RuntimeError):
                await worker.start()
            self.assertNotIn("prompt", sent)

    async def test_shutdown_preserves_original_error(self):
        with tempfile.TemporaryDirectory() as directory:
            for startup_error in (RuntimeError("Pi tool mismatch"), None):
                worker = worker_rpc.Worker(Path(directory), PROFILE)
                worker.process = SimpleNamespace(stdin=mock.Mock(), wait=mock.AsyncMock(), returncode=1)
                worker.start = mock.AsyncMock(side_effect=startup_error)
                worker.relay = mock.AsyncMock()
                worker.inbox.put_nowait(({"type": "done"}, None))
                worker.event = mock.Mock(return_value="complete")
                expected = "Pi tool mismatch" if startup_error else "Pi exited with status 1 during complete"
                with self.assertRaisesRegex(RuntimeError, expected):
                    await worker.serve()
                worker.process.wait.assert_awaited_once()

    async def test_failed_history_keeps_the_reason_without_messages(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.chdir(directory):
            folder = Path(directory)
            (folder / "profile.json").write_text(json.dumps(PROFILE))
            worker = worker_rpc.Worker(folder, PROFILE)
            worker.state.update(session_id="sample", result="private reply")
            worker.serve = mock.AsyncMock(side_effect=RuntimeError("Pi exceeded 32 model turns"))
            with (
                socket.socket(socket.AF_UNIX) as listener,
                (folder / "owner").open("a") as owner,
                mock.patch.object(worker_rpc, "Worker", return_value=worker),
            ):
                listener.bind("control.sock")
                listener.listen()
                await worker_rpc.supervise(folder, listener.detach(), owner.fileno())
            history = json.loads((folder / "history.jsonl").read_text())
            self.assertEqual(history["status"], "failed")
            self.assertEqual(history["reason"], "Pi exceeded 32 model turns")
            self.assertNotIn("result", history)

    async def test_controller_publishes_terminal_state_before_unlock(self):
        with tempfile.TemporaryDirectory() as directory, contextlib.chdir(directory):
            folder = Path(directory)
            (folder / "profile.json").write_text(json.dumps(PROFILE))
            with socket.socket(socket.AF_UNIX) as listener, (folder / "owner").open("a") as owner:
                listener.bind("control.sock")
                listener.listen()
                fcntl.flock(owner, fcntl.LOCK_EX)
                unlock = fcntl.flock

                def observe_release(fd, operation):
                    self.assertEqual(json.loads((folder / "status.json").read_text())["status"], "closed")
                    self.assertFalse((folder / "control.sock").exists())
                    unlock(fd, operation)

                with (
                    mock.patch.object(worker_rpc.Worker, "serve", return_value="complete"),
                    mock.patch.object(fcntl, "flock", side_effect=observe_release) as release,
                ):
                    await worker_rpc.supervise(folder, listener.detach(), owner.fileno())
                    release.assert_called_once_with(owner.fileno(), fcntl.LOCK_UN)

    async def test_queued_work_questions_and_immediate_close(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            (folder / PROFILE["scope"]).mkdir()

            def new_worker():
                worker = worker_rpc.Worker(folder, dict(PROFILE, tools=["ask_codex"]))
                worker.process = SimpleNamespace(stdin=mock.Mock())
                worker.record("ready", session_id="live")
                return worker

            def settle(keep, final_reason="stop"):
                writer = mock.Mock()
                worker.control({"action": "run", "message": "Question", "more": keep}, writer)
                self.assertIsNone(worker.deadline)

                def acknowledge(name, data):
                    command = json.loads(worker.process.stdin.write.call_args.args[0])
                    self.assertEqual(command["type"], name)
                    return worker.event(
                        {"type": "response", "id": command["id"], "command": name, "data": data, "success": True}
                    )

                acknowledge("prompt", {"disposition": "started"})
                worker.event(
                    {"type": "extension_ui_request", "method": "notify", "message": "HTTP 200 req_" + "ab" * 16}
                )
                worker.event(
                    {"type": "extension_ui_request", "method": "input", "id": "current", "title": "Which?"}
                )
                self.assertIsNone(worker.deadline)
                self.assertEqual(json.loads(writer.write.call_args.args[0])["status"], "waiting")
                worker.control({"action": "reply", "message": "one", "id": "expired"}, mock.Mock())
                self.assertEqual(worker.state["status"], "waiting")
                worker.control({"action": "reply", "message": "two", "id": "current"}, mock.Mock())
                self.assertEqual(json.loads(worker.process.stdin.write.call_args.args[0])["value"], "two")
                for result in ("first", "last"):
                    message = {
                        "role": "assistant",
                        "provider": "anvil",
                        "model": "llm.primary",
                        "stopReason": "stop" if result == "first" else final_reason,
                        "content": [{"type": "text", "text": result}],
                    }
                    worker.event({"type": "message_end", "message": message})
                worker.event({"type": "agent_settled"})
                acknowledge("get_state", dict(IDLE_STATE, sessionId="live", messageCount=3))
                return acknowledge(
                    "get_session_stats",
                    {"sessionId": "live", "contextUsage": {"contextWindow": 65536, "tokens": 321}},
                )

            worker = new_worker()
            self.assertIsNone(settle(True))
            self.assertEqual(worker.state["status"], "idle")
            self.assertIsNotNone(worker.deadline)
            self.assertEqual(settle(False), "complete")
            self.assertIsNone(worker.deadline)
            self.assertEqual(worker.state["turns"], 2)
            self.assertEqual(worker.state["previous_results"], ["first"])
            self.assertEqual(worker.state["result"], "last")
            worker = new_worker()
            with self.assertRaisesRegex(RuntimeError, "output limit"):
                settle(True, "length")
            self.assertIsNone(worker.deadline)


if __name__ == "__main__":
    unittest.main()
