#!/usr/bin/env python3
"""Named local Pi workers. A normal assignment ends its conversation."""

import argparse
import asyncio
import fcntl
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
PROGRAM = Path(__file__).resolve()
sys.path.insert(0, str(PROGRAM.parent))

from coordinate import KINDS, THINKING_LEVELS, digest, read_json, refuse_path_links
from worker_profiles import bind, claim, define, directory_for, project_root, roles
from worker_rpc import encode, supervise, write_status
from worker_runtime import capabilities, configure


def snapshot(folder):
    refuse_path_links(folder)
    state_file = folder / "status.json"
    with (folder / "admission").open("a") as admission, (folder / "owner").open("a") as owner:
        fcntl.flock(admission, fcntl.LOCK_SH)
        profile = read_json(folder / "profile.json")
        running = not claim(owner)
        state = json.loads(state_file.read_text()) if state_file.exists() else {}
    if state.get("scope") != profile["scope"]:
        state = {"status": "new"}
    if not running and state["status"] not in ("new", "closed", "failed"):
        state.update(status="interrupted", error="Controller exited without closing the session")
    elif running and state["status"] in ("new", "closed", "failed"):
        state = {"status": "starting"}
    return {**profile, **state, "running": running, "workspace": str(folder / profile["scope"])}


def connect(name, start, scope):
    folder = directory_for(name)
    if not (folder / "profile.json").is_file():
        raise ValueError(f"Unknown worker {name}")
    address = f"{name}/control.sock"
    # Only one client can start this name. The controller inherits the open lock.
    with (folder / "admission").open("a") as admission, (folder / "owner").open("a") as owner:
        fcntl.flock(admission, fcntl.LOCK_EX)
        if scope and read_json(folder / "profile.json")["scope"] != scope:
            raise ValueError("Worker scope changed before dispatch")
        free = claim(owner)
        state = folder / "status.json"
        # A retiring process publishes its final state before releasing ownership.
        if not free and start and state.exists() and json.loads(state.read_text())["status"] in {
            "closing", "closed", "failed",
        }:
            fcntl.flock(owner, fcntl.LOCK_EX)
            free = True
        if free:
            if not start:
                raise ValueError(f"{name} has no live session")
            # Clear the last terminal state before another client can see the new owner's lock.
            write_status(folder, {"status": "starting", "scope": scope})
            Path(address).unlink(missing_ok=True)
            with socket.socket(socket.AF_UNIX) as listener, (folder / "controller.log").open("wb") as log:
                listener.bind(address)
                listener.listen()
                subprocess.Popen(
                    [sys.executable, "-B", PROGRAM, "_serve", name, str(listener.fileno()), str(owner.fileno())],
                    pass_fds=(listener.fileno(), owner.fileno()),
                    start_new_session=True,
                    stdin=subprocess.DEVNULL,
                    stdout=log,
                    stderr=log,
                    env={"HOME": str(Path.home()), "LANG": "C.UTF-8", "PATH": "/usr/bin:/bin"},
                )
        client = socket.socket(socket.AF_UNIX)
        try:
            client.connect(address)
        except OSError:
            client.close()
            raise
        return client


def request(name, command):
    try:
        start = command["action"] == "run"
        for attempt in range(2):
            try:
                client = connect(name, start, command.get("scope"))
            except (FileNotFoundError, ConnectionRefusedError):
                if attempt or not start:
                    raise
                continue
            with client, client.makefile("rb") as response:
                client.sendall(encode(command))
                line = response.readline()
                if not line:
                    raise ValueError("No acknowledgment. Inspect status before resubmitting")
                result = json.loads(line)
            # A retiring controller can explicitly return an unconsumed command.
            if not start or attempt or not result.get("not_dispatched"):
                return {"name": name, **result}
    except (OSError, ValueError) as error:
        return {"name": name, "error": str(error)}


async def dispatch(args):
    if args.action == "run":
        targets = args.assignments[::2]
        if len(args.assignments) % 2 or len(set(targets)) != len(targets):
            raise ValueError("Supply distinct NAME MESSAGE pairs")
        assignments = []
        for name, text in zip(targets, args.assignments[1::2]):
            profile = directory_for(name) / "profile.json"
            if not profile.is_file():
                raise ValueError(f"Unknown worker {name}")
            if not text.strip() or len(text) > 65536:
                raise ValueError("Expected a nonempty assignment up to 65536 characters")
            assignments.append((name, {"action": "run", "message": text, "more": args.more,
                                       "scope": read_json(profile)["scope"]}))
        return await asyncio.gather(*(asyncio.to_thread(request, name, data) for name, data in assignments))
    command = {"action": args.action, "message": getattr(args, "message", ""), "id": getattr(args, "id", None)}
    return [await asyncio.to_thread(request, args.name, command)]


def options(parser):
    parser.add_argument("--model", help="exact approved anvil/model")
    parser.add_argument("--thinking", choices=sorted(THINKING_LEVELS))
    parser.add_argument("--context-window", type=int, help="Pi context window in tokens")
    parser.add_argument("--prompt", help="extra system instructions for this role or project")
    parser.add_argument("--tools", help="comma-separated read,edit,write,ask_codex subset or none")
    parser.add_argument("--idle-seconds", type=int, help="idle limit after --more (default 300)")


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    default = Path.home() / ".local/state/codex-pi-coordination/workers"
    parser.add_argument("--root", type=Path, default=default, help="private worker registry")
    parser.add_argument("--project", type=Path, default=Path.cwd(), help="project directory (defaults to current Git root)")
    parser.add_argument("--json", action="store_true", help="print the roster as JSON")
    commands = parser.add_subparsers(dest="action", required=True)
    setup = commands.add_parser("configure", help="pin this user's local Pi runtime once")
    setup.add_argument("--pi", help="standalone Pi binary (default pi on PATH)")
    setup.add_argument("--models-file", type=Path, default=Path.home() / ".pi/agent/models.json")
    setup.add_argument("--allow-model", action="append", help="approved anvil/model (repeatable, default anvil/llm.primary)")
    commands.add_parser("capabilities", help="show approved catalog models and limits, without inference")
    commands.add_parser("roles", help="show reusable presets and user-defined names")
    register = commands.add_parser("define", help="save a user-wide role without project files")
    register.add_argument("name")
    register.add_argument("role")
    register.add_argument("--kind", choices=sorted(KINDS), default="implementation")
    options(register)
    scope = commands.add_parser("bind", help="give a role a private workspace and scope in this project")
    scope.add_argument("name")
    scope.add_argument("--write", action="append", default=[], metavar="FILE",
                       help="allow this output path (also use --context for an existing file)")
    scope.add_argument("--context", action="append", default=[], metavar="FILE", help="stage this committed input")
    scope.add_argument("--revision", help="Git revision for staged inputs (default HEAD)")
    scope.add_argument("--fresh", action="store_true", help="start a new binding, keeping the previous files on disk")
    options(scope)
    roster = commands.add_parser("list", help="list names, live sessions, idle time and roles")
    roster.add_argument("--all", action="store_true", help="include workers from other projects")
    run = commands.add_parser("run", help="give one or more distinct workers a task each")
    run.add_argument("assignments", nargs="+", metavar="NAME/MESSAGE")
    run.add_argument("--more", action="store_true", help="keep these sessions for a follow-up until idle timeout")
    for action, help_text in [
        ("show", "show one worker's latest result and session"),
        ("history", "list past session IDs and closure reasons for a worker"),
        ("reply", "answer an outstanding question by ID"),
        ("cancel", "abort an active assignment by exact session ID"),
        ("steer", "send a correction to an active task"),
        ("follow", "queue another step during an active task"),
        ("close", "close a retained idle session"),
    ]:
        command = commands.add_parser(action, help=help_text)
        command.add_argument("name")
        if action in ("reply", "cancel"):
            command.add_argument("id")
        if action in ("reply", "steer", "follow"):
            command.add_argument("message")
    return parser.parse_args()


def main():
    os.umask(0o077)
    if sys.argv[1:2] == ["_serve"]:
        asyncio.run(supervise(directory_for(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])))
        return 0
    args = arguments()
    root = args.root.expanduser().absolute()
    refuse_path_links(root)
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    if root.stat().st_uid != os.getuid() or root.stat().st_mode & 0o077:
        raise ValueError("Use a private registry owned by this user (mode 0700)")
    if args.action == "configure":
        print(json.dumps(configure(root, args), indent=2))
        return 0
    if args.action in ("roles", "define", "capabilities"):
        if args.action == "define":
            result = define(root, args)
        elif args.action == "roles":
            result = roles(root)
        else:
            result = capabilities(root)
        print(json.dumps(result, indent=2))
        return 0

    project = project_root(args.project)
    state = root / "projects" / digest(os.fsencode(project))
    refuse_path_links(state)
    state.mkdir(parents=True, exist_ok=True)
    # Relative socket names also work for deeply nested registry paths.
    os.chdir(state)
    if args.action in ("bind", "show"):
        if args.action == "bind":
            bind(root, project, args)
        results = [snapshot(directory_for(args.name))]
    elif args.action == "history":
        folder = directory_for(args.name)
        if not (folder / "profile.json").is_file():
            raise ValueError(f"Unknown worker {args.name}")
        log = folder / "history.jsonl"
        results = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
    elif args.action == "list":
        paths = state.parent.glob("*/*/profile.json") if args.all else state.glob("*/profile.json")
        fields = ("name", "kind", "project", "workspace", "status", "running", "session_id",
                  "model", "thinking", "context_window", "tools", "idle_until", "updated_at")
        results = [{key: row[key] for key in fields if key in row}
                   for row in (snapshot(path.parent) for path in sorted(paths))]
        if not args.json:
            print(f"{'NAME':<18} {'STATUS':<13} {'SESSION':<13} {'IDLE LEFT':<11} PROJECT")
            for row in results:
                remaining = max(0, round(row["idle_until"] - time.time())) if row.get("idle_until") else None
                left = f"{remaining}s" if remaining is not None else "-"
                print(f"{row['name']:<18} {row['status']:<13} {row.get('session_id', '-')[-12:]:<13} "
                      f"{left:<11} {row['project']}")
            return 0
    else:
        if args.action == "follow":
            args.action = "follow_up"
        results = asyncio.run(dispatch(args))
    print(json.dumps(results if args.action in ("list", "history") or len(results) != 1 else results[0], indent=2))
    return int(any("error" in result for result in results))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        sys.exit(str(error))
