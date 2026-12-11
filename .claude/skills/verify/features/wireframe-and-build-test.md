# Journey: wireframe and build-test

Proves the build stage keeps its promise: `/cro wireframe` renders annotated before and after at
both widths, `/cro build-test` emits a variant whose selectors match the live DOM, and
`/cro benchmark` scores two sites on one rubric.

## Setup

```bash
T="$(mktemp -d)"; export HOME="$T"
bash install.sh
C="$T/.claude/skills/cro/scripts/cro-py"
W="$T/run"; mkdir -p "$W/evidence" "$W/tests"
```

## Drive the wireframe

Write a small local before page, the proposed after page and the annotation list, then render:

```bash
cat > "$W/before.html" <<'HTML'
<!doctype html><html lang="en"><meta name="viewport" content="width=device-width,initial-scale=1"><h1>Daily walking shoes</h1><a href="#shoes">Shop men</a></html>
HTML
sed 's#Daily walking shoes#<span data-annotation="1">1</span>Comfort for daily walks#' "$W/before.html" > "$W/after.html"
printf '%s' '[{"number":1,"finding_id":"H-1","change":"Move the benefit above the image","evidence":"mobile.png: headline below the image"}]' > "$W/annotations.json"
"$C" render_wireframe.py "$W/before.html" --after "$W/after.html" --annotations "$W/annotations.json" --output "$W/renders"
```

Pass criteria:

- `renders/render-manifest.json` parses and lists the four page renders plus both comparisons;
- `before-mobile.png` is 390x844 and `before-desktop.png` is 1440x900, and the after pair matches;
- every change in `after.html` carries a numbered marker traceable to `annotations.json`;
- a comparison HTML file cannot be used as an input on a rerun;
- with Chromium unavailable the run says so instead of inventing a render.

## Drive the build-test bundle

```bash
"$C" test_readiness.py --conversions 20000 --cvr 3 --json > "$W/readiness.json"
"$C" ../../cro-build-test/scripts/render_test.py "$W/specs/H-1.json" --readiness "$W/readiness.json" --output "$W/tests/H-1"
```

Pass criteria:

- the bundle holds `test-brief.md`, `variant.js`, `goals.js`, `test.json` and `readiness.json`;
- `variant.js` carries its `CRO_TEST` selector manifest with a count per selector, and refusing
  a selector that does not match the page exactly is the expected behaviour, not a bug;
- `test.json` states the sample size and duration the gate produced, and the brief names the
  primary metric, its denominator, the attribution window and the decision rule;
- a spec whose expected lift the traffic cannot support is refused, not warned about;
- a second render into a non-empty folder is refused, so prior evidence is never overwritten.

Preview it against the live DOM, on a site you own:

```bash
"$C" preview_variant.py https://your-site.com "$W/tests/H-1/variant.js" --output "$W/tests/H-1/preview"
```

The run writes `preview-desktop/` and `preview-mobile/`, each with control and variant viewport
and full-page PNGs, the selector counts, console errors and `report.json`. Require exit zero,
`ok: true`, the exact expected selector count and `runtime.applied: true`. A variant that
changes the page beyond its declared selectors must be reported, not hidden.

## Drive the benchmark

Read `skills/cro-benchmark/SKILL.md` and confirm the report it describes can be filled from two
page captures: the same checks on both sites, where the competitor is ahead, which tactic is
worth adopting, and the published tests that support or contradict each recommendation.

## Pass criteria

- the wireframe renders four page PNGs and two comparisons, with marker numbers matching the
  annotations;
- the build-test bundle is complete and its manifest counts match the page;
- nothing is proposed as a measured win: proposals stay labelled as proposals;
- every command refuses a private address, and nothing is written outside `$T`.
