"""Shared roles and project-specific snapshots for named Pi workers."""

import fcntl
import os
import re
import subprocess
import tempfile
from pathlib import Path

from coordinate import (
    MAX_SOURCE_BYTES,
    bounded_integer,
    digest,
    read_json,
    refuse_path_links,
    relative_file,
    write_private_control,
)
from worker_runtime import capabilities

# The first approved model is the default. Always honor an explicit choice.
PRESETS = {
    "implementer": ("implementation", "Implement the requested change and identify checks for Codex.", "medium", 131072),
    "reviewer": ("review", "Review for concrete defects and cite the affected files and lines.", "medium", 131072),
    "tester": ("validation", "Write focused checks for the requested behavior and report coverage gaps.", "low", 65536),
    "researcher": ("research", "Compare the supplied evidence and separate findings from open questions.", "medium", 262144),
}
TOOLS = {"ask_codex", "read", "edit", "write"}


def worker_name(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,47}", name):
        raise ValueError("Use a short name with letters, digits, underscores or hyphens")
    return name


def directory_for(name):
    folder = Path.cwd() / worker_name(name)
    refuse_path_links(folder)
    return folder


def claim(lock):
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except BlockingIOError:
        return False


def roles(root):
    profiles = {name: {"name": name, "kind": kind, "role": role, "thinking": thinking, "context_window": window,
                       "prompt": "", "idle_seconds": 300, "tools": None, "model": None}
                for name, (kind, role, thinking, window) in PRESETS.items()}
    refuse_path_links(root / "roles")
    for path in sorted((root / "roles").glob("*.json")):
        profiles[path.stem] = read_json(path)
    return profiles


def selections(args, profile, catalog):
    for key in ("thinking", "context_window", "prompt", "idle_seconds", "model", "tools"):
        value = getattr(args, key)
        if value is not None:
            profile[key] = value
    if len(profile["prompt"]) > 16000:
        raise ValueError("Worker prompt exceeds 16000 characters")
    bounded_integer(profile["idle_seconds"], "idle timeout", 86400)
    limits = catalog.get(profile["model"])
    if not limits or profile["thinking"] not in limits["thinking"]:
        raise ValueError("Select an approved model and supported thinking level from capabilities")
    if not 32768 <= profile["context_window"] <= limits["context_window"]:
        raise ValueError("Context window must be between 32768 and the selected model limit")
    tools = profile["tools"]
    if isinstance(tools, str):
        tools = [] if tools == "none" else tools.split(",")
        if len(set(tools)) != len(tools) or set(tools) - TOOLS:
            raise ValueError("Select distinct read,edit,write,ask_codex tools or none")
        profile["tools"] = sorted(tools)
    if profile["kind"] in {"review", "research"} and set(tools or []) & {"write", "edit"}:
        raise ValueError("Review and research workers are read-only")
    return profile


def define(root, args):
    profiles = roles(root)
    if worker_name(args.name) in profiles:
        raise ValueError("Role name is already defined")
    if not args.role.strip() or len(args.role) > 2048:
        raise ValueError("Provide a nonempty role up to 2048 characters")
    catalog = capabilities(root)
    template = next(profiles[key] for key in PRESETS if profiles[key]["kind"] == args.kind)
    profile = selections(args, {**template, "name": args.name, "role": args.role, "model": next(iter(catalog))}, catalog)
    (root / "roles").mkdir(exist_ok=True)
    write_private_control(root / "roles" / (args.name + ".json"), profile)
    return profile


def git(project, *arguments):
    return subprocess.run(
        ["git", "--no-replace-objects", "--literal-pathspecs", *arguments], cwd=project,
        check=False, capture_output=True, env={"PATH": "/usr/bin:/bin", "GIT_CONFIG_NOSYSTEM": "1"}, timeout=30,
    )


def project_root(path):
    project = path.expanduser().resolve(strict=True)
    if not project.is_dir():
        raise ValueError("Expected a project directory")
    result = git(project, "rev-parse", "--show-toplevel")
    if result.returncode:
        return project
    return Path(os.fsdecode(result.stdout.removesuffix(b"\n"))).resolve(strict=True)


def scope_files(paths):
    if len(paths) > 128 or len(paths) != len(set(paths)):
        raise ValueError("Specify up to 128 distinct paths per list")
    for path in paths:
        if any(part in (".pi", ".env") or part.startswith(".env.") for part in Path(relative_file(path)).parts):
            raise ValueError("Environment and Pi configuration paths cannot be staged")
        if not path.isprintable():
            raise ValueError("File names must be printable")
    return sorted(paths)


def context_files(project, paths, writes, revision):
    """Read exactly the requested committed blobs, without filtering or a checkout."""
    unseeded = set(writes) - set(paths)
    for name in unseeded:
        if os.path.lexists(project / name):
            raise ValueError(f"Add --context {name} to edit an existing file from Git")
    if not paths and not unseeded:
        return None, {}
    resolved = git(project, "rev-parse", "--verify", "--end-of-options", (revision or "HEAD") + "^{commit}")
    if resolved.returncode and not paths and not revision:
        # New output in an empty or non-Git project.
        return None, {}
    commit = resolved.stdout.strip().decode("ascii")
    if resolved.returncode or not re.fullmatch("[a-f0-9]{40,64}", commit):
        raise ValueError("Expected a committed Git revision for context")
    listing = git(project, "ls-tree", "-z", "-l", commit, "--", *paths, *sorted(unseeded))
    if listing.returncode:
        raise ValueError("Could not inspect the selected revision")
    files, total = {}, 0
    for entry in listing.stdout.split(b"\0"):
        if not entry:
            continue
        fields, name = entry.split(b"\t", 1)
        name = os.fsdecode(name)
        if name in unseeded:
            raise ValueError(f"Add --context {name} to edit an existing file from Git")
        mode, kind, oid, size = fields.split()
        if mode not in (b"100644", b"100755") or kind != b"blob":
            raise ValueError("Context requires regular files, without links or submodules")
        total += int(size)
        if total > MAX_SOURCE_BYTES:
            raise ValueError("Context exceeds the workspace size limit")
        blob = git(project, "cat-file", "blob", oid)
        if blob.returncode or len(blob.stdout) != int(size):
            raise ValueError("Failed to read a committed file")
        files[name] = blob.stdout
    if set(files) != set(paths):
        raise ValueError("Each context file must exist at the selected revision")
    return commit if paths else None, files


def bind(root, project, args):
    folder = directory_for(args.name)
    profile = roles(root).get(args.name)
    if not profile:
        raise ValueError("Unknown worker role. See roles or define a name first.")
    catalog = capabilities(root)
    profile["model"] = profile["model"] or next(iter(catalog))
    selections(args, profile, catalog)
    context, writes = scope_files(args.context), scope_files(args.write)
    if profile["tools"] is None:
        profile["tools"] = sorted(TOOLS if writes else {"read", "ask_codex"})
    tools = set(profile["tools"])
    if context and "read" not in tools:
        raise ValueError("Reading staged context requires read")
    if bool(writes) != bool(tools & {"edit", "write"}) or writes and profile["kind"] in {"review", "research"}:
        raise ValueError("Editing requires an implementation or validation role, write tools and exact writable paths")
    if args.revision and not context:
        raise ValueError("A revision requires context files")
    commit, files = context_files(project, context, writes, args.revision)
    profile.update(project=str(project), context=context, writable_paths=writes, commit=commit,
                   source_hashes={name: digest(data) for name, data in files.items()})
    folder.mkdir(exist_ok=True)
    with (folder / "admission").open("a") as admission, (folder / "owner").open("a") as owner:
        fcntl.flock(admission, fcntl.LOCK_EX)
        path = folder / "profile.json"
        if path.exists() and not args.fresh:
            existing = read_json(path)
            if existing == {**profile, "scope": existing["scope"]}:
                return
            raise ValueError("Binding differs. Close the worker and use bind --fresh with the complete new scope.")
        if not claim(owner):
            raise ValueError("Cannot rebind a live worker")
        work = Path(tempfile.mkdtemp(prefix="work-", dir=folder))
        for name, data in files.items():
            target = work / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        temporary = folder / (work.name + ".json")
        write_private_control(temporary, {**profile, "scope": work.name})
        temporary.replace(path)
