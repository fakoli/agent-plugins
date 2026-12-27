"""One private controller per live Pi conversation. No resident pool process."""

import asyncio
import fcntl
import json
import os
import re
import socket
import time
from uuid import uuid4

from coordinate import digest, read_json, rpc_data, snapshot
from worker_runtime import launch, worker_workspace


def encode(record):
    return (json.dumps(record) + "\n").encode()


def write_status(directory, state):
    temporary = directory / "status.tmp"
    temporary.unlink(missing_ok=True)
    with temporary.open("xb") as stream:
        stream.write(encode(state))
    temporary.replace(directory / "status.json")


def respond(writer, result):
    if writer is not None:
        writer.write(encode(result))
        writer.close()


def validate_state(data, profile, session_id=None):
    state = rpc_data("get_state", data)
    model = state["model"]
    if (f"{model['provider']}/{model['id']}" != profile["model"] or state["thinkingLevel"] != profile["thinking"]
            or data["model"].get("contextWindow") != profile["context_window"]):
        raise RuntimeError("Unexpected Pi model, thinking level or context window")
    if state["isStreaming"] or state["isCompacting"] or state["pendingMessageCount"]:
        raise RuntimeError("Pi did not reach idle with an empty queue")
    if data.get("sessionName") != profile["name"]:
        raise RuntimeError("Unexpected Pi worker name")
    if session_id is None and data.get("messageCount") != 0:
        raise RuntimeError("New Pi session already contains messages")
    if session_id is not None and state["sessionId"] != session_id:
        raise RuntimeError("Pi changed sessions during this assignment")
    return state["sessionId"]


def workspace_hashes(directory, profile):
    workspace = worker_workspace(directory, profile)
    files = snapshot(workspace)
    if set(files) - set(profile["context"]) - set(profile["writable_paths"]):
        raise ValueError("Undeclared file in worker workspace")
    if any((workspace / name).stat().st_nlink != 1 for name in files):
        raise ValueError("Linked worker files are not supported")
    hashes = {name: digest(data) for name, data in files.items()}
    for name in set(profile["context"]) - set(profile["writable_paths"]):
        if hashes.get(name) != profile["source_hashes"][name]:
            raise ValueError("Staged read-only context changed")
    return hashes


class Worker:
    def __init__(self, directory, profile):
        self.directory = directory
        self.profile = profile
        self.state = {key: profile[key] for key in ("name", "scope", "model", "thinking", "context_window")}
        self.state.update(controller_pid=os.getpid(), turns=0, started_at=time.time(),
                          workspace=str(directory / profile["scope"]), active_tools=profile["tools"])
        self.inbox = asyncio.Queue()
        self.client = None
        self.pending = {}
        self.deadline = None
        self.process = None

    def record(self, status, **changes):
        self.state.update(changes, status=status, updated_at=time.time())
        write_status(self.directory, self.state)

    def finish_exchange(self):
        respond(self.client, self.state)
        self.client = None

    async def receive(self, reader, writer):
        try:
            line = await asyncio.wait_for(reader.readline(), 5)
            command = json.loads(line)
            if not isinstance(command, dict):
                raise TypeError("Expected an object")
            self.inbox.put_nowait((command, writer))
        except (TypeError, ValueError, TimeoutError, ConnectionError):
            respond(writer, {"error": "Invalid worker request"})

    async def relay(self):
        try:
            async for line in self.process.stdout:
                self.inbox.put_nowait((json.loads(line), None))
        finally:
            self.inbox.put_nowait(({"type": "eof"}, None))

    def rpc(self, command, client=None, **data):
        command_id = uuid4().hex
        self.pending[command_id] = (command, client)
        self.process.stdin.write(encode(dict(type=command, id=command_id, **data)))

    async def start(self):
        self.before = workspace_hashes(self.directory, self.profile)
        self.process = await launch(self.directory, self.profile)
        self.state["sandbox_pid"] = self.process.pid
        self.rpc("get_available_thinking_levels")
        self.rpc("get_state")
        expected = "Active tools " + ",".join(self.profile["tools"])
        tools_ready = False
        async with asyncio.timeout(20):
            while line := await self.process.stdout.readline():
                event = json.loads(line)
                if event.get("type") == "extension_ui_request" and event.get("message") == expected:
                    tools_ready = True
                if event.get("type") == "response":
                    command = event["command"]
                    if not event["success"] or self.pending.pop(event.get("id"), None) != (command, None):
                        raise RuntimeError("Pi startup command failed verification")
                    if command == "get_available_thinking_levels":
                        if self.profile["thinking"] not in rpc_data(command, event["data"])["levels"]:
                            raise RuntimeError("Pi does not support the selected thinking level")
                    else:
                        session_id = validate_state(event["data"], self.profile)
                    if not self.pending:
                        if not tools_ready:
                            raise RuntimeError("Pi tools failed verification")
                        self.record("ready", session_id=session_id)
                        return
        raise RuntimeError("Pi exited during startup")

    def control(self, command, writer):
        action = command.get("action")
        status = self.state["status"]
        message = command.get("message", "")
        if action not in ("close", "cancel") and (
            not isinstance(message, str) or not message.strip() or len(message) > 65536
        ):
            respond(writer, {"error": "Expected a nonempty message up to 65536 characters"})
        elif action == "run" and status in ("ready", "idle"):
            self.client = writer
            self.deadline = None
            self.record(
                "busy",
                idle_until=None,
                result=None,
                stop_reason=None,
                previous_results=[],
                question=None,
                requests=[],
                tool_calls=[],
                changed_files=[],
                context_tokens=None,
                model_turns=0,
                http_errors=[],
                turns=self.state["turns"] + 1,
                keep_for_followup=command.get("more") is True,
            )
            self.rpc("prompt", message=message)
        elif action == "reply" and status == "waiting" and command.get("id") == self.state["question"]["id"]:
            self.client = writer
            self.record("busy", question=None)
            self.process.stdin.write(encode({"type": "extension_ui_response", "id": command["id"], "value": message}))
        elif action in ("steer", "follow_up") and status in ("busy", "waiting"):
            self.rpc(action, client=writer, message=message)
        elif action == "close" and status == "idle":
            self.client = writer
            return "explicit_close"
        elif action == "cancel" and status in ("busy", "waiting") and command.get("id") == self.state["session_id"]:
            respond(self.client, {"error": "Assignment cancelled by coordinator"})
            self.client = writer
            self.state.update(question=None, result=None)
            self.rpc("abort")
            return "cancelled"
        else:
            respond(writer, {"error": f"Cannot {action} while {status}. Check the worker state and supplied ID."})

    def event(self, event):
        kind = event["type"]
        if kind == "response":
            command, writer = self.pending.pop(event["id"])
            if command != event["command"]:
                raise RuntimeError("Mismatched Pi command response")
            if not event["success"]:
                if writer is not None:
                    respond(writer, {"error": f"Pi refused {command}"})
                    return
                raise RuntimeError(f"Pi refused {command}")
            data = event.get("data", {})
            if command == "get_state":
                validate_state(data, self.profile, self.state["session_id"])
                self.rpc("get_session_stats")
            elif command == "get_session_stats":
                usage = data.get("contextUsage", {})
                if data.get("sessionId") != self.state["session_id"] or usage.get("contextWindow") != self.profile["context_window"]:
                    raise RuntimeError("Pi session usage differs from configured context")
                self.state["context_tokens"] = usage.get("tokens")
                after = workspace_hashes(self.directory, self.profile)
                self.state["changed_files"] = sorted(name for name in self.profile["writable_paths"]
                                                     if self.before.get(name) != after.get(name))
                self.before = after
                if self.state["stop_reason"] == "length":
                    raise RuntimeError("Pi reached its output limit before a complete handoff")
                if self.pending or not self.state["result"] or not self.state["requests"]:
                    raise RuntimeError("Incomplete Pi handoff")
                if not self.state["keep_for_followup"]:
                    return "complete"
                seconds = self.profile["idle_seconds"]
                self.deadline = time.monotonic() + seconds
                self.record("idle", idle_until=time.time() + seconds)
                self.finish_exchange()
            elif command == "prompt" and data.get("disposition") != "started":
                raise RuntimeError("Pi did not start the requested prompt")
            elif writer is not None:
                respond(writer, {"name": self.profile["name"], "session_id": self.state["session_id"], **data})
        elif kind == "extension_ui_request":
            if event["method"] == "input":
                if "ask_codex" not in self.profile["tools"] or self.state["status"] != "busy":
                    raise RuntimeError("Unexpected Pi question")
                self.record("waiting", question={"id": event["id"], "text": event["title"]})
                self.finish_exchange()
            elif event["method"] == "notify" and event["message"].startswith("HTTP "):
                match = re.fullmatch(r"HTTP ([0-9]{3}) (req_[0-9a-f]{32}|no-request-id)", event["message"])
                if not match:
                    raise RuntimeError("Invalid router notification")
                if match[1] != "200":
                    # Pi owns retries. Only a settled successful handoff may keep a worker warm.
                    self.state["http_errors"].append(int(match[1]))
                elif match[2] == "no-request-id":
                    raise RuntimeError("Missing successful local router response ID")
                else:
                    self.state["requests"].append(match[2])
                self.record(self.state["status"])
        elif kind == "turn_start":
            self.state["model_turns"] += 1
            if self.state["model_turns"] > 32:
                raise RuntimeError("Pi exceeded 32 model turns")
        elif kind == "tool_execution_start":
            if event["toolName"] not in self.profile["tools"] or len(self.state["tool_calls"]) >= 64:
                raise RuntimeError("Pi tool selection or budget exceeded")
        elif kind == "tool_execution_end":
            self.state["tool_calls"].append({"name": event["toolName"], "failed": event.get("isError", False)})
        elif kind == "message_end" and event["message"].get("role") == "assistant":
            message = event["message"]
            if f"{message.get('provider')}/{message.get('model')}" != self.profile["model"]:
                raise RuntimeError("Assistant response used an unexpected route")
            if self.state["result"]:
                self.state["previous_results"].append(self.state["result"])
            self.state["result"] = None
            self.state["stop_reason"] = message.get("stopReason")
            if self.state["stop_reason"] == "stop":
                self.state["result"] = "\n".join(
                    item["text"] for item in message["content"] if item["type"] == "text"
                ).strip()
        elif kind == "agent_settled":
            self.record("settling")
            self.rpc("get_state")
        elif kind in ("eof", "extension_error"):
            raise RuntimeError(f"Unexpected Pi event {kind}")

    async def serve(self):
        relay = None
        try:
            self.record("starting")
            self.deadline = time.monotonic() + 15
            while True:
                timeout = None if self.deadline is None else self.deadline - time.monotonic()
                try:
                    item, writer = await asyncio.wait_for(self.inbox.get(), timeout)
                except TimeoutError:
                    reason = "idle_timeout" if self.state["status"] == "idle" else "unclaimed"
                    break
                if relay is None:
                    # Attach the initiating caller before any synchronous startup check can fail.
                    self.client = writer
                    await self.start()
                    self.client = None
                    relay = asyncio.create_task(self.relay())
                reason = self.control(item, writer) if writer else self.event(item)
                if reason:
                    break
        finally:
            self.record("closing", idle_until=None, keep_for_followup=False)
            if self.process:
                self.process.stdin.close()
                try:
                    await asyncio.wait_for(self.process.wait(), 8)
                except TimeoutError:
                    self.process.kill()
                    await self.process.wait()
                if relay:
                    await relay
        if self.process and self.process.returncode:
            raise RuntimeError(f"Pi exited with status {self.process.returncode} during {reason}")
        return reason


async def supervise(directory, listener_fd, owner_fd):
    worker = Worker(directory, read_json(directory / "profile.json"))
    listener = socket.socket(fileno=listener_fd)
    server = await asyncio.start_unix_server(worker.receive, sock=listener, limit=1024 * 1024)
    async with server:
        try:
            reason = await worker.serve()
            worker.record("closed", reason=reason)
        except (OSError, RuntimeError, TypeError, ValueError, LookupError) as error:
            message = str(error) or type(error).__name__
            # Keep controller diagnostics in history without copying arbitrary exception payloads.
            reason = message if type(error) in (RuntimeError, ValueError) else type(error).__name__
            worker.record("failed", error=message, reason=reason)
        finally:
            server.close()
            (directory / "control.sock").unlink(missing_ok=True)
            (directory / "local-model.json").unlink(missing_ok=True)
            if "session_id" in worker.state:
                fields = ("session_id", "workspace", "started_at", "updated_at", "turns", "status", "reason",
                          "model", "thinking", "context_window", "active_tools")
                with (directory / "history.jsonl").open("ab") as history:
                    history.write(encode({key: worker.state.get(key) for key in fields}))
            fcntl.flock(owner_fd, fcntl.LOCK_UN)
            worker.finish_exchange()
            for _, writer in worker.pending.values():
                respond(writer, {"error": "Worker closed before acknowledgment"})
            while not worker.inbox.empty():
                _, writer = worker.inbox.get_nowait()
                respond(
                    writer,
                    {
                        "error": worker.state.get("error", "Worker closed before dispatch"),
                        "not_dispatched": worker.state["status"] == "closed",
                    },
                )
