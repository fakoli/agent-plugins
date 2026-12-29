"""Render an anonymous review comparison from an intentionally small scorecard."""
import argparse
import json
import statistics
import string
from pathlib import Path


def require(condition):
    if not condition:
        raise ValueError("Invalid scorecard. Check fields, issue IDs and groups against the example.")


def unique_fields(pairs):
    result = dict(pairs)
    require(len(pairs) == len(result))
    return result


def issues(values):
    require(type(values) is list and all(type(n) is int and 1 <= n <= 99 for n in values))
    require(len(values) == len(set(values)))
    return set(values)


def validate(card):
    require(type(card) is dict and card.keys() == {"reference", "documented", "runs"})
    reference = issues(card["reference"])
    issues(card["documented"])
    runs = card["runs"]
    require(reference and type(runs) is list and 1 <= len(runs) <= 200)
    for run in runs:
        require(type(run) is dict and {"group", "seconds"} <= run.keys())
        group = run["group"]
        require(type(group) is str and len(group) == 1 and group in string.ascii_uppercase)
        require(type(run["seconds"]) in (int, float) and 0 < run["seconds"] <= 86400)
        allowed = {"group", "seconds"}
        if "invalid" in run:
            allowed.update(("invalid", "reason"))
            require(run["invalid"] is True)
            if "reason" in run:
                require(type(run["reason"]) is str and run["reason"] in REASONS)
            if run.keys() <= allowed:
                continue
        else:
            allowed.add("anchor")
        require({"fix", "minor"} <= run.keys() <= allowed | {"fix", "minor", "proposed"})
        fixes = issues(run["fix"])
        minor = issues(run["minor"])
        require(fixes.isdisjoint(minor))
        if "proposed" in run:
            issues(run["proposed"])
        if "anchor" in run:
            require(run["anchor"] is True and fixes == reference)
    require(sum("anchor" in run for run in runs) <= 1)


def state(run, issue):
    if "fix" not in run:
        return "—"
    if issue in run["fix"]:
        return "Fix"
    if issue in run["minor"]:
        return "Minor"
    if issue in run.get("proposed", []):
        return "Dropped"
    return "Absent"


def summaries(card):
    reference = set(card["reference"])
    for group in sorted({run["group"] for run in card["runs"]}):
        fresh = [r for r in card["runs"] if r["group"] == group and not r.get("anchor")]
        valid = [r for r in fresh if not r.get("invalid")]
        elapsed = [r["seconds"] for r in valid]
        fixed = sum(reference.issubset(r["fix"]) for r in valid)
        mentioned = sum(reference.issubset(r["fix"] + r["minor"]) for r in valid)
        timing = f"{statistics.median(elapsed):.1f} s" if valid else "—"
        span = f"{min(elapsed):.1f}–{max(elapsed):.1f} s" if len(valid) > 1 else "—"
        yield (group, len(valid), len(fresh) - len(valid), fixed, mentioned, timing, span)


def table(headers, rows):
    head = "".join(f'<th scope="col">{value}</th>' for value in headers)
    body = []
    for name, *cells in rows:
        values = "".join(f'<td class="{CELL_CLASSES.get(value, "")}">{value}</td>' for value in cells)
        body.append(f'<tr><th scope="row">{name}</th>{values}</tr>')
    return f'<div tabindex="0"><table><thead><tr>{head}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'


REASONS = {"limit": "Output limit", "timeout": "Timeout",
           "fallback": "Fallback", "incomplete": "Incomplete", "mismatch": "Mismatch"}
STATES = ("Fix", "Minor", "Dropped", "Absent")
CELL_CLASSES = {state: state for state in STATES}
CELL_CLASSES.update(dict.fromkeys([*REASONS.values(), "Invalid"], "Invalid"))


def render(card):
    validate(card)
    reference, known, runs = card["reference"], card["documented"], card["runs"]

    def coverage(run, targets):
        if "fix" not in run or not targets:
            return "—"
        return f'{len(set(run["fix"]).intersection(targets))}/{len(targets)}'

    def trial_rows():
        for index, run in enumerate(runs, 1):
            status = "Original" if run.get("anchor") else "Complete"
            if run.get("invalid"):
                status = REASONS.get(run.get("reason"), "Invalid")
            yield (f'{run["group"]} · {index}', status, f'{run["seconds"]:.1f} s',
                   len(run["fix"]) if "fix" in run else "—",
                   coverage(run, reference), coverage(run, known),
                   *(state(run, issue) for issue in reference))

    all_issues = set(reference + known)
    valid = [run for run in runs if not run.get("anchor") and not run.get("invalid")]
    for run in valid:
        for key in ("fix", "minor", "proposed"):
            all_issues.update(run.get(key, []))

    def issue_rows():
        groups = sorted({run["group"] for run in valid})
        for issue in sorted(all_issues):
            label = " + ".join(tag for tag, ids in (("Original", reference), ("Documented", known))
                               if issue in ids) or "Other"
            for group in groups:
                outcomes = [state(run, issue) for run in valid if run["group"] == group]
                yield (f"I{issue} · {group}", label, *(outcomes.count(s) for s in STATES))

    style = Path(__file__).with_name("report.css").read_text(encoding="utf-8")
    totals = list(summaries(card))
    fresh_count = sum(row[1] + row[2] for row in totals)
    complete = sum(row[1] for row in totals)
    full = sum(row[3] for row in totals)
    headline = (f"{full} of {fresh_count} fresh attempts returned every original issue as a fix. "
                f"{complete} of {fresh_count} produced valid reviews.") if fresh_count else "No fresh attempts yet."
    warning = "<p><strong>Invalid attempts present.</strong> These count against reliability. Partial verdicts appear below for context. Only valid reviews contribute to the timing and issue summaries.</p>" if complete < fresh_count else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>Review repeatability</title><style>{style}</style></head><body>
<main><small>REVIEW REPEATABILITY &nbsp; / &nbsp; ONE CHANGE</small>
<h1>Did the same issues come back?</h1>
<p>{len(runs)} reviews · {len(reference)} original issues · {len(known)} independently documented issues</p>
<p class="result">{headline}</p>
{warning}
<h2>Fresh reviews</h2>
<p>Each letter represents a configuration. The review that defined the original list is excluded from these counts. Times run from submission to verdict.</p>
{table(["Group", "Valid", "Invalid", "All as fixes", "All at any severity", "Median", "Range"], totals)}
<h2>Individual results</h2>
<p>Fixes count distinct actionable issues. Original and documented show how many fixes match each list. The lists can overlap.</p>
{table(["Review", "Status", "Time", "Fixes", "Original", "Documented", *[f"I{i}" for i in reference]], trial_rows())}
<p class="key"><b>Minor</b> includes cleanup. <b>Dropped</b> means proposed but excluded from the verdict. <b>Absent</b> means missing from the verdict with no proposal recorded.</p>
<h2>How often each issue appeared</h2>
<p>Counts cover valid fresh attempts. Each issue has one ID across all reviews, even if its wording or line number changed.</p>
{table(["Issue · group", "Source", *STATES], issue_rows()) if valid else "<p>No valid fresh reviews yet.</p>"}
<footer>Single-change diagnostic. Timing and agreement can vary with reviewers, the independent judge and system load. Use multiple changes and clean controls to rank models.</footer>
</main></body></html>
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scorecard", type=Path)
    parser.add_argument("--public", required=True, type=Path, metavar="REPORT.html")
    args = parser.parse_args()
    try:
        with args.scorecard.open("rb") as source:
            data = source.read(1_000_001)
        require(len(data) <= 1_000_000 and args.public.suffix == ".html")
        page = render(json.loads(data, object_pairs_hook=unique_fields))
        with args.public.open("x", encoding="utf-8") as output:
            output.write(page)
    except (ValueError, OSError, RecursionError):
        parser.error("Check the numeric scorecard and use a new .html destination.")
