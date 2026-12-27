"""Run one exact local Anvil model in an isolated, ephemeral Pi RPC process."""

import asyncio
import os
import re
import shutil
from pathlib import Path
from urllib.parse import urlsplit

from coordinate import (
    KINDS,
    PLUGIN,
    THINKING_LEVELS,
    bounded_integer,
    read_json,
    refuse_path_links,
    write_private_control,
)

TOOLS = {"ask_codex", "read", "edit", "write"}
MODEL_FIELDS = {
    "id", "name", "api", "reasoning", "thinkingLevelMap", "input", "inputLimits",
    "cost", "contextWindow", "maxTokens", "compat",
}


def checked_tools(tools, kind):
    if (not isinstance(tools, list) or not all(isinstance(tool, str) and tool in TOOLS for tool in tools)
            or len(set(tools)) != len(tools)):
        raise ValueError("Select distinct read,edit,write,ask_codex tools or none")
    if not isinstance(kind, str) or kind not in KINDS:
        raise ValueError("Unknown worker kind")
    if kind in {"review", "research"} and set(tools) & {"write", "edit"}:
        raise ValueError("Review and research workers are read-only")
    return sorted(tools)


def check_scope(profile):
    tools = profile["tools"]
    if checked_tools(tools, profile["kind"]) != tools:
        raise ValueError("Expected sorted worker tools")
    if profile["context"] and "read" not in tools:
        raise ValueError("Reading staged context requires read")
    if bool(profile["writable_paths"]) != bool(set(tools) & {"edit", "write"}):
        raise ValueError("Editing requires write tools and exact writable paths")


def local_provider(models_file):
    """Accept an operator's Anvil provider, never evaluate its credential command."""
    try:
        provider = read_json(models_file)["providers"]["anvil"]
    except (KeyError, TypeError):
        raise ValueError("Expected an existing Pi anvil provider") from None
    if (not isinstance(provider, dict) or not isinstance(provider.get("models"), list)
            or not all(isinstance(model, dict) for model in provider["models"])
            or not isinstance(provider.get("baseUrl"), str) or not isinstance(provider.get("apiKey"), str)):
        raise ValueError("Expected an Anvil endpoint, key reference and model list")
    if provider.get("api") != "openai-completions" or set(provider) - {
        "api", "models", "compat", "authHeader", "apiKey", "baseUrl",
    }:
        raise ValueError("Unsupported local provider settings")
    url = urlsplit(provider.get("baseUrl", ""))
    loopback = url.hostname in {"127.0.0.1", "localhost", "::1"}
    if (not url.hostname or url.username is not None or url.query or url.fragment
            or not (url.scheme == "https" or loopback and url.scheme == "http")):
        raise ValueError("Use a trusted HTTPS or loopback Anvil endpoint without credentials")
    reference = re.fullmatch(r"!/bin/cat (/[A-Za-z0-9_./-]+)", provider.get("apiKey", ""))
    if not reference:
        raise ValueError("Expected a private Anvil key file reference via !/bin/cat")
    key = Path(reference[1])
    refuse_path_links(key)
    if not key.is_file() or key.stat().st_uid != os.getuid() or key.stat().st_mode & 0o077:
        raise ValueError("The Anvil key must be an owner-only regular file")
    return provider, key


def select_model(provider, qualified):
    if not re.fullmatch(r"anvil/[A-Za-z0-9][A-Za-z0-9_.-]{0,127}", qualified):
        raise ValueError("Expected an exact anvil/model alias")
    matches = [m for m in provider["models"] if m.get("id") == qualified.split("/")[1]]
    if len(matches) != 1:
        raise ValueError("Expected exactly one configured entry for this model")
    model = matches[0]
    if set(model) - MODEL_FIELDS or model.get("api", provider["api"]) != "openai-completions":
        raise ValueError("Unsupported model metadata or API override")
    if type(model.get("reasoning")) is not bool or not isinstance(model.get("thinkingLevelMap", {}), dict):
        raise ValueError("Invalid model reasoning metadata")
    for field in ("contextWindow", "maxTokens"):
        if type(model.get(field)) is not int or model[field] <= 0:
            raise ValueError(f"Expected a positive {field}")
    return model


def supported_levels(model):
    if not model["reasoning"]:
        return ["off"]
    mapping = model.get("thinkingLevelMap")
    return sorted(level for level in THINKING_LEVELS if mapping is None or mapping.get(level) == level)


def project_model(model, thinking, context_window):
    if thinking not in supported_levels(model):
        raise ValueError("Unsupported or remapped thinking level for this model")
    bounded_integer(context_window, "context window", model["contextWindow"])
    if context_window < 32768:
        raise ValueError("Use at least 32768 tokens to leave room for Pi compaction")
    return {**model, "contextWindow": context_window, "maxTokens": min(model["maxTokens"], context_window // 2)}


def configure(root, args):
    candidate = args.pi or shutil.which("pi")
    if not candidate:
        raise ValueError("Install standalone Pi or provide --pi PATH")
    binary = Path(candidate).expanduser().resolve(strict=True)
    if binary.name != "pi" or not binary.is_file() or not os.access(binary, os.X_OK):
        raise ValueError("Expected a standalone Pi executable")
    if not os.access("/usr/bin/bwrap", os.X_OK):
        raise ValueError("Native workers require Linux Bubblewrap")
    models_file = args.models_file.expanduser().absolute()
    provider, key = local_provider(models_file)
    allowed = args.allow_model or ["anvil/llm.primary"]
    for alias in allowed:
        select_model(provider, alias)
    settings = {"pi": str(binary), "models_file": str(models_file), "router_url": provider["baseUrl"],
                "key_file": str(key), "allowed_models": allowed}
    path = root / "runtime.json"
    if path.exists():
        if read_json(path) != settings:
            raise ValueError("Runtime already pinned. Use a separate private registry for a different runtime.")
    else:
        write_private_control(path, settings)
    return capabilities(root)


def runtime(root):
    if not (root / "runtime.json").is_file():
        raise ValueError("No local runtime pinned. Run configure once after approving the Anvil provider.")
    settings = read_json(root / "runtime.json")
    if (not isinstance(settings, dict)
            or not all(isinstance(settings.get(key), str) and settings[key] for key in
                       ("pi", "router_url", "key_file", "models_file"))
            or not isinstance(settings.get("allowed_models"), list) or not settings["allowed_models"]
            or not all(isinstance(alias, str) for alias in settings["allowed_models"])):
        raise ValueError("Invalid pinned Pi runtime settings")
    provider, key = local_provider(settings["models_file"])
    if provider["baseUrl"] != settings["router_url"] or str(key) != settings["key_file"]:
        raise ValueError("Anvil router URL or key reference changed since configuration")
    return settings, provider


def capabilities(root):
    settings, provider = runtime(root)
    result = {}
    for alias in settings["allowed_models"]:
        model = select_model(provider, alias)
        result[alias] = {"context_window": model["contextWindow"], "thinking": supported_levels(model)}
    return result


def worker_workspace(directory, profile):
    workspace = directory / profile["scope"]
    refuse_path_links(workspace)
    if workspace.parent != directory or not workspace.name.startswith("work-") or not workspace.is_dir():
        raise ValueError("Expected a private worker workspace")
    return workspace


async def launch(directory, profile):
    check_scope(profile)
    settings, provider = runtime(directory.parents[2])
    if profile["model"] not in settings["allowed_models"]:
        raise ValueError("Worker model is outside the pinned runtime")
    model = project_model(select_model(provider, profile["model"]), profile["thinking"], profile["context_window"])
    catalog = directory / "local-model.json"
    catalog.unlink(missing_ok=True)
    write_private_control(catalog, {"providers": {"anvil": {
        **provider, "models": [model], "apiKey": "!/bin/cat /router-key",
    }}})
    workspace = worker_workspace(directory, profile)
    readonly = {
        settings["pi"]: "/pi/pi",
        settings["key_file"]: "/router-key",
        catalog: "/agent/models.json",
        directory / "profile.json": "/profile.json",
        PLUGIN / "extensions/coordination.js": "/ext/coordination.js",
        PLUGIN / "extensions/worker.mjs": "/ext/worker.mjs",
    }
    command = [
        "/usr/bin/bwrap", "--new-session", "--die-with-parent", "--unshare-pid", "--unshare-ipc", "--unshare-uts",
        "--ro-bind", "/usr", "/usr", "--symlink", "usr/lib", "/lib", "--symlink", "usr/lib64", "/lib64",
        "--symlink", "usr/bin", "/bin", "--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp",
        "--dir", "/home", "--dir", "/agent", "--dir", "/ext", "--dir", "/pi",
        "--ro-bind", "/etc/resolv.conf", "/etc/resolv.conf", "--ro-bind", "/etc/hosts", "/etc/hosts",
        "--ro-bind", "/etc/ssl/certs", "/etc/ssl/certs",
        *(arg for src, dest in readonly.items() for arg in ("--ro-bind", str(src), dest)),
        "--bind" if profile["writable_paths"] else "--ro-bind", str(workspace), "/work", "--chdir", "/work",
        "/pi/pi", "--agent-dir", "/agent", "--offline", "--mode", "rpc", "--no-session", "--name", profile["name"],
        "--provider", "anvil", "--model", model["id"], "--models", profile["model"], "--thinking", profile["thinking"],
        "--no-extensions", "--no-skills", "--no-mcp", "--no-themes", "--no-context-files", "--no-prompt-templates",
        "--no-approve", "--extension", "/ext/worker.mjs",
        *(["--tools", ",".join(profile["tools"])] if profile["tools"] else ["--no-tools"]),
    ]
    with (directory / "runtime.log").open("wb") as log:
        return await asyncio.create_subprocess_exec(
            *command, stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=log,
            env={"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "HOME": "/home"}, limit=16 * 1024 * 1024,
        )
