# Journey: audit engine

Proves the two audit skills still do what their `SKILL.md` promises, without spending an agent
budget: drive the scripts and the report checks they depend on.

## Setup

```bash
T="$(mktemp -d)"; export HOME="$T"
bash install.sh
C="$T/.claude/skills/cro/scripts/cro-py"
W="$T/run"; mkdir -p "$W/pages" "$W/findings"
```

## Drive the single page skill

```bash
"$C" fetch_page.py https://example.com --output "$W/page.html" --json > "$W/fetch.json"
"$C" parse_cro.py "$W/page.html" --json > "$W/elements.json"
"$C" capture_screenshot.py https://example.com -o "$W/desktop.png"
```

`fetch.json` must carry `final_url`, `status_code` and `blocked`. `elements.json` must carry a
non-empty `headings` list and one `ctas` entry. `desktop.png` must be non-empty, or the run must
say Playwright is unavailable and the journey continues from HTML.

Then read `skills/cro-page/SKILL.md` and confirm the report it describes can be filled from
`elements.json`: above the fold, value proposition, CTAs, trust, forms, speed, mobile.

## Drive the readiness gate

```bash
"$C" test_readiness.py --conversions 120 --cvr 1.5
```

Expect `Verdict: NOT_TESTABLE` and a table of durations. A report that recommends an A/B test
backlog for that verdict is a regression, not a style choice.

## Drive the full audit's report check

```bash
"$C" validate_report.py "$W"
```

With no `FULL-AUDIT.md` in `$W` it must fail loudly and name the missing file. Then copy the
templates out of `skills/cro-audit/SKILL.md`, fill them with the numbers from the readiness run,
and run it again until it prints `PASS`. That is the same gate the audit runs before hand-off.

## Pass criteria

- the page fetch, the parse and the screenshot each produce their file or their stated skip;
- the readiness verdict matches the numbers in its own table;
- `validate_report.py` fails on an empty folder and passes on a filled report whose headline
  score equals its weighted total;
- every finding in the filled report carries an `Evidence:` line.
