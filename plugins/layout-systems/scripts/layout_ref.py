#!/usr/bin/env python3
"""Token-efficient query, comparison, doc-reader, index-builder, and validator CLI for layout-systems.

Stdlib-only. Keeps LLM context lean via 3-tier progressive disclosure:
  Tier 0: data/index.json (compact catalog of entries + offline docs across all 5 systems)
  Tier 1: skills/<skill>/data/tokens.json & references.json (exact structured cards)
  Tier 2: skills/<skill>/references/*.md (atomic offline Markdown guides, read on demand)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

PLUGIN_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = PLUGIN_ROOT / "skills"
DATA_DIR = PLUGIN_ROOT / "data"
INDEX_PATH = DATA_DIR / "index.json"
COMPARISONS_PATH = DATA_DIR / "comparisons.json"
ROUTER_SKILL = "layout-systems"
EVAL_SKILL = "layout-eval"
EVAL_CLI_PATH = PLUGIN_ROOT / "scripts" / "layout_eval.py"

SYSTEM_TO_SKILL = {
    "apple-hig": "apple-hig-layout",
    "material-3": "material-3-layout",
    "fluent-2": "fluent-2-layout",
    "carbon": "carbon-layout",
    "ant-design": "ant-design-layout",
}

ALL_DOC_SYSTEMS = {**SYSTEM_TO_SKILL, "cross-system": ROUTER_SKILL}
DOC_SCAN_TARGETS = [*SYSTEM_TO_SKILL.items(), ("cross-system", ROUTER_SKILL), ("cross-system", EVAL_SKILL)]
ALL_SKILLS = (*SYSTEM_TO_SKILL.values(), ROUTER_SKILL, EVAL_SKILL)

MANIFEST_PATHS = (
    PLUGIN_ROOT / ".antigravity-plugin" / "plugin.json",
    PLUGIN_ROOT / ".claude-plugin" / "plugin.json",
    PLUGIN_ROOT / ".codex-plugin" / "plugin.json",
)

VALID_CATEGORIES = {
    "hierarchy",
    "spacing",
    "grid",
    "breakpoints",
    "adaptability",
    "pattern",
    "alignment",
    "platform",
    "scaffold",
    "scales",
}

VALID_SAMPLE_LANGUAGES = {"swift", "kotlin", "tsx", "css", "scss", "json", "html"}
VALID_DOC_STATUSES = {"active", "provisional", "superseded"}
REQUIRED_DOC_FM_KEYS = {"system", "topic", "spec_version", "source_url", "retrieved_at", "status"}
MAX_DOC_TOKENS = 1400
MAX_COMPACT_ENTRY_TOKENS = 420

REQUIRED_ENTRY_KEYS = {
    "id",
    "system",
    "component",
    "category",
    "title",
    "summary",
    "when_to_use",
    "rules",
    "tokens_used",
    "do",
    "dont",
    "sample",
    "tags",
    "detail_doc",
    "source_url",
}

ID_PATTERN = re.compile(r"^[a-z0-9-]+:[a-z0-9-]+$")
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")
TOPIC_PATTERN = re.compile(r"^[a-z0-9-]+$")


def est_tokens(text: str) -> int:
    return max(1, (len(text) + 3) // 4)


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def parse_frontmatter(raw_text: str) -> tuple[dict[str, Any], str]:
    """Minimal stdlib-only YAML frontmatter parser for our controlled key/scalar/list subset."""
    if not raw_text.startswith("---\n"):
        return {}, raw_text
    end_idx = raw_text.find("\n---\n", 4)
    if end_idx == -1:
        return {}, raw_text
    fm_block = raw_text[4:end_idx]
    body = raw_text[end_idx + 5 :]
    meta: dict[str, Any] = {}
    current_list_key: str | None = None
    for line in fm_block.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- ") and current_list_key is not None:
            val = stripped[2:].strip().strip('"').strip("'")
            meta[current_list_key].append(val)
            continue
        if ":" not in line:
            continue
        current_list_key = None
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if not val:
            meta[key] = []
            current_list_key = key
        elif val.startswith("[") and val.endswith("]"):
            items = [x.strip().strip('"').strip("'") for x in val[1:-1].split(",") if x.strip()]
            meta[key] = items
        else:
            meta[key] = val.strip('"').strip("'")
    return meta, body


def load_all_references() -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    entries_by_id: dict[str, dict[str, Any]] = {}
    tokens_by_system: dict[str, dict[str, Any]] = {}
    for system, skill in SYSTEM_TO_SKILL.items():
        skill_dir = SKILLS_DIR / skill
        refs_doc = load_json(skill_dir / "data" / "references.json")
        tokens_by_system[system] = load_json(skill_dir / "data" / "tokens.json")
        for entry in refs_doc.get("entries", []):
            entry_copy = dict(entry)
            entry_copy["_skill"] = skill
            entry_copy["_skill_dir"] = str(skill_dir)
            entries_by_id[entry["id"]] = entry_copy
    return entries_by_id, tokens_by_system


def collect_docs() -> list[dict[str, Any]]:
    docs: list[dict[str, Any]] = []
    for system, skill in DOC_SCAN_TARGETS:
        refs_dir = SKILLS_DIR / skill / "references"
        if not refs_dir.is_dir():
            continue
        for md_path in sorted(refs_dir.glob("*.md")):
            raw = md_path.read_text(encoding="utf-8")
            fm, body = parse_frontmatter(raw)
            entry_ids: list[str] = []
            if isinstance(fm.get("ids"), list):
                entry_ids = [str(x) for x in fm["ids"]]
            elif fm.get("id"):
                entry_ids = [str(fm["id"])]
            rel_path = md_path.relative_to(PLUGIN_ROOT).as_posix()
            docs.append(
                {
                    "path": rel_path,
                    "system": fm.get("system", system),
                    "skill": skill,
                    "topic": fm.get("topic", md_path.stem),
                    "est_tokens": est_tokens(body.strip()),
                    "spec_version": fm.get("spec_version", ""),
                    "retrieved_at": fm.get("retrieved_at", ""),
                    "entry_ids": entry_ids,
                    "_status": fm.get("status", ""),
                    "_source_url": fm.get("source_url", ""),
                    "_abs_path": str(md_path),
                    "_fm_keys": sorted(fm.keys()),
                }
            )
    docs.sort(key=lambda d: (d["system"], d["topic"], d["path"]))
    return docs


def load_comparisons() -> dict[str, list[dict[str, str]]]:
    doc = load_json(COMPARISONS_PATH)
    return doc.get("topics", {})


def format_entry_compact(entry: dict[str, Any]) -> str:
    lines = [
        f"## {entry['id']} — {entry['title']}",
        f"Component: {entry['component']} | Category: {entry['category']} | Detail: skills/{entry['_skill']}/{entry['detail_doc']}",
        f"Summary: {entry['summary']}",
        "Rules:",
    ]
    for rule in entry["rules"]:
        lines.append(f"- {rule}")
    if entry["tokens_used"]:
        lines.append(f"Tokens: {', '.join(entry['tokens_used'])}")
    lines.append("Do:")
    for item in entry["do"]:
        lines.append(f"- {item}")
    lines.append("Don't:")
    for item in entry["dont"]:
        lines.append(f"- {item}")
    return "\n".join(lines)


def format_entry_code(entry: dict[str, Any]) -> str:
    sample = entry["sample"]
    return f"# {entry['id']} — {sample['title']}\n```{sample['language']}\n{sample['code']}\n```"


def format_entry_full(entry: dict[str, Any]) -> str:
    return "\n".join(
        [
            format_entry_compact(entry),
            "When to use:",
            *[f"- {w}" for w in entry["when_to_use"]],
            f"Sample ({entry['sample']['title']}):",
            f"```{entry['sample']['language']}\n{entry['sample']['code']}\n```",
            f"Source: {entry['source_url']}",
        ]
    )


def build_index_payload() -> dict[str, Any]:
    entries_by_id, tokens_by_system = load_all_references()
    docs = collect_docs()

    systems_summary: dict[str, Any] = {}
    for system, skill in SYSTEM_TO_SKILL.items():
        tok = tokens_by_system[system]
        systems_summary[system] = {
            "skill": skill,
            "entry_count": sum(1 for e in entries_by_id.values() if e["system"] == system),
            "doc_count": sum(1 for d in docs if d["system"] == system),
            "token_sections": [k for k in tok.keys() if k not in {"schema_version", "system", "spec_version", "retrieved_at"}],
        }

    index_entries = []
    for entry_id in sorted(entries_by_id.keys()):
        e = entries_by_id[entry_id]
        index_entries.append(
            {
                "id": e["id"],
                "system": e["system"],
                "skill": e["_skill"],
                "component": e["component"],
                "category": e["category"],
                "title": e["title"],
                "tags": e["tags"],
                "est_tokens": est_tokens(format_entry_compact(e)),
                "detail_doc": e["detail_doc"],
            }
        )

    index_docs = [
        {k: v for k, v in d.items() if not k.startswith("_")}
        for d in docs
    ]

    return {
        "schema_version": "layout-index/v1",
        "systems": systems_summary,
        "total_entries": len(index_entries),
        "total_docs": len(index_docs),
        "entries": index_entries,
        "docs": index_docs,
    }


def extract_markdown_section(body: str, heading_query: str) -> str | None:
    target = heading_query.strip().lower()
    lines = body.splitlines()
    start: int | None = None
    start_level = 0
    for idx, line in enumerate(lines):
        m = re.match(r"^(#{2,6})\s+(.+?)\s*$", line)
        if not m:
            continue
        level = len(m.group(1))
        title = m.group(2).strip().lower()
        if start is None:
            if target in title:
                start = idx
                start_level = level
        elif level <= start_level:
            return "\n".join(lines[start:idx]).strip()
    if start is not None:
        return "\n".join(lines[start:]).strip()
    return None


def resolve_doc_path(target: str) -> Path | None:
    # 1. Exact Tier-1 entry ID (e.g., material-3:density)
    entries_by_id, _ = load_all_references()
    if target in entries_by_id:
        e = entries_by_id[target]
        candidate = SKILLS_DIR / e["_skill"] / e["detail_doc"]
        return candidate if candidate.is_file() else None

    # 2. <system>/<topic> shorthand (e.g., apple-hig/right-to-left)
    if "/" in target and not target.startswith("skills/"):
        sys_part, topic_part = target.split("/", 1)
        topic_slug = topic_part.removesuffix(".md")
        for d in collect_docs():
            if d["system"] == sys_part and (d["topic"] == topic_slug or Path(d["path"]).stem == topic_slug):
                return Path(d["_abs_path"])

    # 3. Direct relative path under plugin root
    rel_candidate = (PLUGIN_ROOT / target).resolve()
    try:
        rel_candidate.relative_to(PLUGIN_ROOT.resolve())
    except ValueError:
        return None
    if rel_candidate.is_file() and rel_candidate.suffix == ".md":
        return rel_candidate
    return None


def cmd_build_index(_args: argparse.Namespace) -> int:
    payload = build_index_payload()
    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    INDEX_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        f"Wrote {INDEX_PATH} ({payload['total_entries']} entries, {payload['total_docs']} offline docs "
        f"across {len(payload['systems'])} systems + cross-system)"
    )
    return 0


def cmd_index(args: argparse.Namespace) -> int:
    data = load_json(INDEX_PATH) if INDEX_PATH.exists() else build_index_payload()
    entries = data["entries"]
    if args.system:
        entries = [e for e in entries if e["system"] == args.system]
    if args.category:
        entries = [e for e in entries if e["category"] == args.category]

    if args.json:
        print(json.dumps(entries, indent=2))
        return 0
    if not entries:
        print("No matching entries.")
        return 0

    print("| ID | Category | Est. Tokens | Title |")
    print("|---|---|---:|---|")
    for e in entries:
        print(f"| `{e['id']}` | {e['category']} | ~{e['est_tokens']} | {e['title']} |")
    return 0


def cmd_docs(args: argparse.Namespace) -> int:
    data = load_json(INDEX_PATH) if INDEX_PATH.exists() else build_index_payload()
    docs = data.get("docs", [])
    if args.system:
        docs = [d for d in docs if d["system"] == args.system]

    if args.json:
        print(json.dumps(docs, indent=2))
        return 0
    if not docs:
        print("No matching offline docs.")
        return 0

    print("| Target (`system/topic`) | Est. Tokens | Retrieved | Path |")
    print("|---|---:|---|---|")
    for d in docs:
        print(f"| `{d['system']}/{d['topic']}` | ~{d['est_tokens']} | {d['retrieved_at']} | `{d['path']}` |")
    return 0


def cmd_doc(args: argparse.Namespace) -> int:
    path = resolve_doc_path(args.target)
    if path is None:
        sys.stderr.write(f"Unknown doc target: {args.target}\n")
        sys.stderr.write("Use an entry ID, <system>/<topic>, or relative path (`layout_ref.py docs`).\n")
        return 1

    raw = path.read_text(encoding="utf-8")
    _, body = parse_frontmatter(raw)
    if args.section:
        extracted = extract_markdown_section(body, args.section)
        if extracted is None:
            sys.stderr.write(f"Section '{args.section}' not found in {path.relative_to(PLUGIN_ROOT).as_posix()}\n")
            return 1
        print(extracted)
        return 0

    print(raw.rstrip() if args.raw else body.strip())
    return 0


def cmd_get(args: argparse.Namespace) -> int:
    entries_by_id, _ = load_all_references()
    entry = entries_by_id.get(args.entry_id)
    if not entry:
        sys.stderr.write(f"Unknown entry ID: {args.entry_id}\n")
        sys.stderr.write("Run `layout_ref.py index` to list valid IDs.\n")
        return 1

    if args.format == "json":
        print(json.dumps({k: v for k, v in entry.items() if not k.startswith("_")}, indent=2))
    elif args.format == "code":
        print(format_entry_code(entry))
    elif args.format == "full":
        print(format_entry_full(entry))
    else:
        print(format_entry_compact(entry))
    return 0


def cmd_tokens(args: argparse.Namespace) -> int:
    _, tokens_by_system = load_all_references()
    tok = tokens_by_system[args.system]
    if args.section:
        if args.section not in tok:
            available = [k for k in tok.keys() if k not in {"schema_version", "system"}]
            sys.stderr.write(f"Unknown section '{args.section}' for {args.system}. Available: {', '.join(available)}\n")
            return 1
        out = {args.section: tok[args.section]}
    else:
        out = tok
    print(json.dumps(out, indent=2))
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    entries_by_id, _ = load_all_references()
    terms = [t.lower() for t in re.split(r"\s+", args.query.strip()) if t]
    scored: list[tuple[int, dict[str, Any]]] = []
    for e in entries_by_id.values():
        if args.system and e["system"] != args.system:
            continue
        score = 0
        for t in terms:
            if t in e["id"].lower():
                score += 6
            if t in " ".join(e["tags"]).lower():
                score += 5
            if t in e["component"].lower() or t in e["title"].lower():
                score += 4
            if t in e["summary"].lower():
                score += 2
            if t in " ".join(e["rules"]).lower():
                score += 1
        if score > 0:
            scored.append((score, e))

    scored.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    top = [e for _, e in scored[: args.limit]]

    if args.json:
        print(
            json.dumps(
                [{"id": e["id"], "category": e["category"], "title": e["title"], "summary": e["summary"]} for e in top],
                indent=2,
            )
        )
        return 0
    if not top:
        print(f"No matches for '{args.query}'.")
        return 0
    for e in top:
        print(f"- `{e['id']}` ({e['category']}): {e['title']} — {e['summary']}")
    return 0


def cmd_compare(args: argparse.Namespace) -> int:
    comparisons = load_comparisons()
    if args.topic not in comparisons:
        sys.stderr.write(f"Unknown topic '{args.topic}'. Choose from: {', '.join(comparisons)}\n")
        return 1
    print(f"### Cross-System Comparison: {args.topic}\n")
    print("| System | Guidance |")
    print("|---|---|")
    for row in comparisons[args.topic]:
        print(f"| `{row['system']}` | {row['guidance']} |")
    return 0


def _validate_manifests(errors: list[str]) -> None:
    if (PLUGIN_ROOT / "plugin.json").exists():
        errors.append("Root plugin.json must not exist alongside tri-dot manifests.")
    names: set[str] = set()
    versions: set[str] = set()
    for mpath in MANIFEST_PATHS:
        if not mpath.is_file():
            errors.append(f"Missing manifest: {mpath}")
            continue
        data = load_json(mpath)
        names.add(str(data.get("name", "")))
        versions.add(str(data.get("version", "")))
        if mpath.parent.name == ".antigravity-plugin":
            allowed = {"name", "displayName", "version", "description", "logo", "suggestedPrompts", "author", "homepage", "repository", "disabled"}
            extra = set(data.keys()) - allowed
            if extra:
                errors.append(f"{mpath}: unexpected Antigravity top-level fields {sorted(extra)}")
            logo = data.get("logo")
            if logo and not (PLUGIN_ROOT / logo).is_file():
                errors.append(f"{mpath}: missing logo asset '{logo}'")
        if mpath.parent.name == ".codex-plugin" and data.get("skills") != "./skills/":
            errors.append(f"{mpath}: expected skills './skills/'")
    if len(names) != 1 or "" in names:
        errors.append(f"Manifest name mismatch across tri-dot manifests: {sorted(names)}")
    if len(versions) != 1 or "" in versions:
        errors.append(f"Manifest version mismatch across tri-dot manifests: {sorted(versions)}")


def cmd_validate(_args: argparse.Namespace) -> int:
    errors: list[str] = []
    seen_ids: set[str] = set()
    referenced_docs: set[str] = set()

    _validate_manifests(errors)

    if not EVAL_CLI_PATH.is_file():
        errors.append(f"Missing evaluator CLI: {EVAL_CLI_PATH}")
    for skill_name in ALL_SKILLS:
        ui_yaml = SKILLS_DIR / skill_name / "agents" / "openai.yaml"
        if not ui_yaml.is_file():
            errors.append(f"Missing Codex UI metadata: {ui_yaml}")
        elif f"${skill_name}" not in ui_yaml.read_text(encoding="utf-8"):
            errors.append(f"{ui_yaml}: default_prompt must reference '${skill_name}'")

    for system, skill in SYSTEM_TO_SKILL.items():
        skill_dir = SKILLS_DIR / skill
        for required_rel in ("SKILL.md", "data/tokens.json", "data/references.json"):
            if not (skill_dir / required_rel).is_file():
                errors.append(f"Missing {skill_dir / required_rel}")

        refs_path = skill_dir / "data" / "references.json"
        tokens_path = skill_dir / "data" / "tokens.json"
        if not refs_path.is_file() or not tokens_path.is_file():
            continue

        refs = load_json(refs_path)
        tokens = load_json(tokens_path)

        allowed_ref_file_keys = {"schema_version", "system", "skill", "spec_version", "retrieved_at", "source_urls", "entries"}
        if set(refs.keys()) != allowed_ref_file_keys:
            errors.append(f"{refs_path}: keys mismatch (got {sorted(refs.keys())})")
        if refs.get("schema_version") != "layout-reference/v1":
            errors.append(f"{refs_path}: invalid schema_version")
        if refs.get("system") != system or refs.get("skill") != skill:
            errors.append(f"{refs_path}: system/skill mismatch")
        if not DATE_PATTERN.match(str(refs.get("retrieved_at", ""))):
            errors.append(f"{refs_path}: invalid retrieved_at")
        if tokens.get("schema_version") != "layout-tokens/v1" or tokens.get("system") != system:
            errors.append(f"{tokens_path}: invalid token header")
        if not DATE_PATTERN.match(str(tokens.get("retrieved_at", ""))):
            errors.append(f"{tokens_path}: invalid retrieved_at")

        entries = refs.get("entries", [])
        if len(entries) < 4:
            errors.append(f"{refs_path}: expected >=4 entries, got {len(entries)}")

        for entry in entries:
            ekeys = set(entry.keys())
            if ekeys != REQUIRED_ENTRY_KEYS:
                errors.append(f"{refs_path}: entry {entry.get('id')} key mismatch (missing={sorted(REQUIRED_ENTRY_KEYS - ekeys)}, extra={sorted(ekeys - REQUIRED_ENTRY_KEYS)})")
                continue
            eid = entry["id"]
            if not ID_PATTERN.match(eid) or not eid.startswith(f"{system}:"):
                errors.append(f"{refs_path}: invalid entry id '{eid}'")
            if eid in seen_ids:
                errors.append(f"Duplicate entry id '{eid}'")
            seen_ids.add(eid)
            if entry["category"] not in VALID_CATEGORIES:
                errors.append(f"{eid}: invalid category '{entry['category']}'")
            if not (3 <= len(entry["title"]) <= 90):
                errors.append(f"{eid}: title length out of bounds ({len(entry['title'])})")
            if not (15 <= len(entry["summary"]) <= 240):
                errors.append(f"{eid}: summary length out of bounds ({len(entry['summary'])})")
            if not (1 <= len(entry["when_to_use"]) <= 5):
                errors.append(f"{eid}: when_to_use count out of bounds")
            if not (2 <= len(entry["rules"]) <= 8):
                errors.append(f"{eid}: rules count out of bounds")
            if not (1 <= len(entry["do"]) <= 4) or not (1 <= len(entry["dont"]) <= 4):
                errors.append(f"{eid}: do/dont count out of bounds")
            if not (2 <= len(entry["tags"]) <= 10):
                errors.append(f"{eid}: tags count out of bounds")
            sample = entry["sample"]
            if set(sample.keys()) != {"language", "title", "code"}:
                errors.append(f"{eid}: sample keys mismatch")
            elif sample["language"] not in VALID_SAMPLE_LANGUAGES or len(sample["code"].strip()) < 20:
                errors.append(f"{eid}: invalid sample language or too-short code")
            detail_path = skill_dir / entry["detail_doc"]
            if not detail_path.is_file():
                errors.append(f"{eid}: missing detail_doc {detail_path}")
            else:
                referenced_docs.add(detail_path.relative_to(PLUGIN_ROOT).as_posix())
            compact_tok = est_tokens(format_entry_compact({**entry, "_skill": skill}))
            if compact_tok > MAX_COMPACT_ENTRY_TOKENS:
                errors.append(f"{eid}: compact output ~{compact_tok} tokens exceeds {MAX_COMPACT_ENTRY_TOKENS}")

        # Domain math invariant 1: Ant Design 1440px compositions sum to 1440
        if system == "ant-design":
            for comp in tokens.get("common_scales", {}).get("verified_1440_compositions", []):
                total = sum(comp["segments_px"])
                if total != 1440:
                    errors.append(f"ant-design composition '{comp['name']}' sums to {total}, expected 1440")

        # Domain math invariant 2: Carbon breakpoints satisfy px == 2*margin_px + columns*col_px
        if system == "carbon":
            for bp in tokens.get("breakpoints", []):
                calc = 2 * bp["margin_px"] + bp["columns"] * bp["col_px"]
                if calc != bp["px"]:
                    errors.append(f"carbon breakpoint '{bp['name']}': 2*{bp['margin_px']} + {bp['columns']}*{bp['col_px']} = {calc}, expected {bp['px']}")

    # Validate all Tier-2 offline Markdown docs (frontmatter, token cap, zero orphans)
    docs = collect_docs()
    for d in docs:
        missing_fm = REQUIRED_DOC_FM_KEYS - set(d["_fm_keys"])
        if missing_fm:
            errors.append(f"{d['path']}: missing YAML frontmatter keys {sorted(missing_fm)}")
        if d["system"] not in ALL_DOC_SYSTEMS:
            errors.append(f"{d['path']}: invalid frontmatter system '{d['system']}'")
        if not TOPIC_PATTERN.match(str(d["topic"])):
            errors.append(f"{d['path']}: invalid topic slug '{d['topic']}'")
        if not DATE_PATTERN.match(str(d["retrieved_at"])):
            errors.append(f"{d['path']}: invalid retrieved_at '{d['retrieved_at']}'")
        if d["_status"] not in VALID_DOC_STATUSES:
            errors.append(f"{d['path']}: invalid status '{d['_status']}'")
        if d["est_tokens"] > MAX_DOC_TOKENS:
            errors.append(f"{d['path']}: ~{d['est_tokens']} tokens exceeds ceiling {MAX_DOC_TOKENS}")
        if d["system"] != "cross-system":
            if d["path"] not in referenced_docs:
                errors.append(f"{d['path']}: orphaned doc not referenced by any references.json entry")
            if not d["entry_ids"]:
                errors.append(f"{d['path']}: missing frontmatter id/ids")
            for eid in d["entry_ids"]:
                if eid not in seen_ids:
                    errors.append(f"{d['path']}: frontmatter references unknown entry '{eid}'")

    # Validate data/comparisons.json covers all 5 systems per topic
    if not COMPARISONS_PATH.is_file():
        errors.append(f"Missing {COMPARISONS_PATH}")
    else:
        comps = load_comparisons()
        if not comps:
            errors.append(f"{COMPARISONS_PATH}: no topics defined")
        expected_systems = set(SYSTEM_TO_SKILL.keys())
        for topic, rows in comps.items():
            row_systems = {r.get("system") for r in rows}
            if row_systems != expected_systems:
                errors.append(f"{COMPARISONS_PATH}: topic '{topic}' systems mismatch {sorted(row_systems)}")

    # Verify index.json matches computed index
    expected_index = build_index_payload()
    if not INDEX_PATH.is_file():
        errors.append(f"Missing {INDEX_PATH} (run build-index)")
    else:
        actual_index = load_json(INDEX_PATH)
        if actual_index != expected_index:
            errors.append(f"{INDEX_PATH} is stale; run `python3 scripts/layout_ref.py build-index`")

    if errors:
        for err in errors:
            sys.stderr.write(f"ERROR: {err}\n")
        return 1

    print(
        f"OK: validated {len(SYSTEM_TO_SKILL)} systems, {len(seen_ids)} reference entries, "
        f"{len(docs)} offline docs, tri-dot manifests, math invariants, and synced {INDEX_PATH.name}."
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Token-efficient offline reference CLI for layout-systems.")
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("build-index", help="Generate data/index.json from per-skill references and docs.").set_defaults(func=cmd_build_index)

    p_idx = sub.add_parser("index", help="List compact Tier-1 entry index (Tier 0).")
    p_idx.add_argument("--system", choices=sorted(SYSTEM_TO_SKILL.keys()))
    p_idx.add_argument("--category", choices=sorted(VALID_CATEGORIES))
    p_idx.add_argument("--json", action="store_true")
    p_idx.set_defaults(func=cmd_index)

    p_docs = sub.add_parser("docs", help="List all atomic offline Markdown reference docs (Tier 2).")
    p_docs.add_argument("--system", choices=sorted(ALL_DOC_SYSTEMS.keys()))
    p_docs.add_argument("--json", action="store_true")
    p_docs.set_defaults(func=cmd_docs)

    p_doc = sub.add_parser("doc", help="Read one offline Markdown reference doc (or single heading section).")
    p_doc.add_argument("target", help="Entry ID, <system>/<topic>, or relative .md path")
    p_doc.add_argument("--section", help="Optional heading substring to extract")
    p_doc.add_argument("--raw", action="store_true", help="Include YAML frontmatter")
    p_doc.set_defaults(func=cmd_doc)

    p_get = sub.add_parser("get", help="Fetch a single structured reference entry (Tier 1).")
    p_get.add_argument("entry_id", help="Entry ID, e.g. material-3:canonical-list-detail")
    p_get.add_argument("--format", choices=["compact", "code", "full", "json"], default="compact")
    p_get.set_defaults(func=cmd_get)

    p_tok = sub.add_parser("tokens", help="Fetch exact structured tokens for one system.")
    p_tok.add_argument("system", choices=sorted(SYSTEM_TO_SKILL.keys()))
    p_tok.add_argument("--section", help="Optional top-level key inside tokens.json")
    p_tok.set_defaults(func=cmd_tokens)

    p_search = sub.add_parser("search", help="Keyword/tag search across all systems.")
    p_search.add_argument("query", help="Search keywords")
    p_search.add_argument("--system", choices=sorted(SYSTEM_TO_SKILL.keys()))
    p_search.add_argument("--limit", type=int, default=5)
    p_search.add_argument("--json", action="store_true")
    p_search.set_defaults(func=cmd_search)

    p_cmp = sub.add_parser("compare", help="Compare all 5 systems on one layout dimension.")
    p_cmp.add_argument("topic", help="Comparison topic (e.g. spacing, breakpoints, grid, touch-targets, adaptation, rtl)")
    p_cmp.set_defaults(func=cmd_compare)

    sub.add_parser("validate", help="Validate manifests, schemas, frontmatter, orphans, math invariants, and index sync.").set_defaults(func=cmd_validate)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
