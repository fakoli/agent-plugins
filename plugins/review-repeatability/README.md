# Review Repeatability

Do two reviews with the same number of findings catch the same issues?
Compare fresh reviews of one change by issue ID and time to verdict.
The report runs offline with Python 3.10 or newer and the standard library.

## Install in Codex

Register the marketplace once with `codex plugin marketplace add fakoli/agent-plugins`.
If you already have it, run `codex plugin marketplace upgrade fakoli-agent-plugins`.
Then install the plugin.

```sh
codex plugin add review-repeatability@fakoli-agent-plugins
```

Open a fresh Codex session in a writable project. Use the full skill name to select
the plugin even if a standalone copy is also installed.

> Use $review-repeatability:review-repeatability to render the bundled example as report.html here. Use existing data only.

## Try the example offline

From the root of this repository, you can also run the renderer directly.

```sh
skill=plugins/review-repeatability/skills/review-repeatability
python3 "$skill/scripts/report.py" "$skill/assets/example.json" --public report.html
```

Open `report.html` in a browser. The [synthetic example](skills/review-repeatability/assets/example.json)
has one original review and four fresh attempts. Only one fresh attempt recovered
all three original issues as fixes. Group A's first repeat found three fixes,
but it missed issue 2 and added issue 4. Group B's first attempt mentioned
issue 3 as minor. The median times are 103.5 seconds for A and 94 seconds for B.

## Compare your reviews

Copy the example into your project and follow the [scoring guide](skills/review-repeatability/SKILL.md).
Assign a stable number to each distinct issue and a letter to each configuration.
Keep the original review and failed attempts visible. Only valid fresh attempts
contribute to median times and per-issue counts. One change cannot rank models.

Use your scorecard in place of the example and choose a new `.html` file.
The renderer refuses extra fields, duplicate IDs in a list and existing destinations.
It makes no model calls and uploads nothing.

**Before sharing**, inspect the HTML and its filename. Timings, group letters,
issue numbers and their patterns can identify a change. Keep the key, original
reviews, model settings and evidence private. The `--public` option writes a
local file. Share it only with the owner's approval.

## Remove

Run `codex plugin remove review-repeatability@fakoli-agent-plugins` and open a
fresh session. The marketplace stays registered.
