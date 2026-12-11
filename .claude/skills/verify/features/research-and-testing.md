# Journey: research and testing

Proves the decide stage keeps its promise: the gate sizes the test from your own traffic, the
research step cites published tests, and the test briefs obey the verdict.

## Setup

```bash
T="$(mktemp -d)"; export HOME="$T"
bash install.sh
C="$T/.claude/skills/cro/scripts/cro-py"
W="$T/run"; mkdir -p "$W"
```

## Drive the readiness gate

```bash
"$C" test_readiness.py --conversions 300 --cvr 2
"$C" test_readiness.py --conversions 20000 --cvr 3
```

Pass criteria:

- the low-traffic run prints `Verdict: LIMITED` or `Verdict: NOT_TESTABLE`, never `READY`;
- the high-traffic run prints `Verdict: READY`;
- both print the minimum detectable lift for a 2, 4, 6 and 8 week test, and the visitors and
  conversions needed per variant;
- the verdict matches the numbers in its own table. A brief that recommends a test backlog for
  `NOT_TESTABLE` is a regression, not a style choice.

## Drive the research step

```bash
"$C" evidence.py stats
"$C" evidence.py search --page-type product --element cta-copy --json > "$W/search.json"
"$C" evidence.py validate
```

Pass criteria:

- `evidence.py stats` reports 253 records, so the installed pack carries the whole database;
- `search.json` parses and returns records with a `source_url`, a `result` and an
  `evidence_strength`;
- `evidence.py validate` passes on every record;
- a search that matches nothing returns an explicit "No matching published test found" rather
  than invented evidence.

## Check the briefs against the verdict

Read `skills/cro-testing/SKILL.md` and confirm a filled `TEST-PLAN.md` carries, for each test:

- the hypothesis in the if/then/because form;
- the ICE score and the metric;
- the sample size and the duration the gate gave for that expected lift;
- a `NOT_TESTABLE` run that ships a research plan instead of a backlog.

## Pass criteria

- the gate's verdicts and tables agree with each other at both traffic levels;
- the research step answers only from the catalog and says so when it has nothing;
- the brief template demands the sample size and duration for every test;
- `skills/cro/evidence/CATALOG.md` and `skills/cro/evidence/SCHEMA.md` are both present in the
  installed pack.
