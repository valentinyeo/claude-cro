# Command Reference

Twelve commands. Each one runs on its own from Claude Code.

| Stage | Commands |
|-------|----------|
| Diagnose and audit | `audit`, `page`, `funnel`, `tracking`, `benchmark` |
| Measure and research | `readiness`, `test`, `research` |
| Design and build tests | `wireframe`, `build-test`, `results`, `doctor` |

---

## `/cro audit <url>`

**Full site audit with agents.**

Crawls the pages a buyer walks through, captures each one in a real browser, checks the
traffic baseline, then fans out six specialist agents, one or more browser personas and a
skeptic that tries to disprove every finding.

```
/cro audit https://www.example.com
/cro audit https://www.example.com --depth deep
/cro audit https://www.example.com --conversions 240 --cvr 2.4
/cro audit https://www.example.com --prospect
```

| Flag | Effect |
|------|--------|
| `--depth quick` | Homepage only, one pass of each lens agent, no personas |
| `--depth standard` | Default. Up to 4 key pages, 6 lens agents, 2 personas |
| `--depth deep` | Up to 7 key pages, one wave of lens agents per page, 4 personas |
| `--conversions N --cvr X` | Confirms the baseline instead of asking for it |
| `--prospect` | The site is not yours and nobody shared its numbers: baseline ASSUMED |

**Output** in the audit folder:

- `FULL-AUDIT.md`: score, per-page findings, persona outcomes, copy rewrites, gaps
- `ACTION-PLAN.md`: Critical, High, Medium and Low fixes, plus the test or research plan the
  readiness verdict allows
- `findings.json`: the same findings as data, for the results page and the experiments
- `pages/<type>/`: raw HTML, rendered HTML, screenshots, elements and speed per page
- `tracking.json`, `TRACKING.md`, `readiness.txt`, `personas/<id>/`, `findings/*.md`

---

## `/cro page <url>`

**One page in depth, no agents.**

Scores one page section by section: above the fold, value proposition, CTAs, trust signals,
forms, readability, speed and mobile.

```
/cro page https://www.example.com/pricing
```

Use it when the question is about a single page and you do not need the swarm. The readiness
gate still runs first, so the recommendation matches the traffic.

---

## `/cro funnel <url1> <url2> [url3...]`

**Conversion across the steps of one funnel.**

Fetches every step in order, extracts the same elements from each, and analyses the
transitions: where the offer changes, where the CTA language drifts, where navigation offers
an exit, and where the trust signals stop carrying over.

```
/cro funnel https://www.example.com/product https://www.example.com/cart https://www.example.com/checkout
/cro funnel https://www.example.com/pricing https://www.example.com/signup
```

Runs `analyze_funnel.py`, which returns per-step elements and the friction between steps as
JSON. The readiness gate uses the conversions of the final step. Every observation quotes the
step it came from.

---

## `/cro tracking <url>`

**Which pixels and trackers really fire.**

Watches real network requests in a browser, then reports what loaded, what was duplicated,
what consent state let it through, which conversion events are missing, and what access to ask
the site owner for.

```
/cro tracking https://www.example.com
```

Runs `tracking_audit.py`, which writes `tracking.json` and `TRACKING.md`. Static HTML is not
enough: tag managers inject tags at runtime, so this step reads what the browser actually
requested. Server-side tagging is invisible from the page and is reported as undetectable.

---

## `/cro benchmark <url> <competitor-url>`

**Two sites scored on one rubric.**

Audits your page and a competitor's against the same checks, then reports where the
competitor is ahead, which of their tactics are worth adopting, and which are not worth the
cost.

```
/cro benchmark https://www.example.com https://www.competitor.com
```

The output names the evidence for every gap and searches the published tests before
recommending any competitor tactic.

---

## `/cro readiness --conversions N --cvr X`

**Is the traffic large enough to A/B test?**

```
/cro readiness --conversions 240 --cvr 2.4
```

Prints the minimum detectable lift for a 2, 4, 6 and 8 week test at that conversion rate,
the visitors and conversions needed per variant, and one verdict:

| Verdict | What the report recommends |
|---------|----------------------------|
| `READY` | A/B tests, 3 to 5 ranked hypotheses |
| `LIMITED` | Research first, then at most two big-swing tests |
| `NOT_TESTABLE` | Usability research and before-and-after checks. No test backlog |

Never recommend a test backlog to a `NOT_TESTABLE` site.

---

## `/cro test <url>`

**A/B test briefs sized to your traffic.**

Generates hypotheses from the page, scores them with ICE, and writes `TEST-PLAN.md` with
control and variant descriptions, the metric, the sample size and the duration the calculator
gives for each expected lift.

```
/cro test https://www.example.com/pricing
```

The readiness gate runs first. A `NOT_TESTABLE` site gets a usability research plan and a
ship-and-measure list instead of a backlog it cannot finish.

---

## `/cro research <topic | find <finding>>`

**Published tests and sources for one finding.**

Searches the 253-record evidence database, shows how often that kind of change won, lost or
was flat, and returns the sources.

```
/cro research find "sticky add to cart"
/cro research --page-type product --element cta-copy --principle clarity
/cro research weekly
```

Runs `evidence.py search`, `stats` and `export-md`. New records go through `evidence.py add`
and `evidence.py verify`, which checks that the source loads and the quote matches. Reported
results are labelled industry-reported, never a promised lift.

---

## `/cro wireframe <url> [finding ids]`

**Annotated mobile and desktop before and after.**

Draws the current section and the proposed one side by side, marks each change with a
numbered annotation tied to a finding ID, and renders both at 390px and 1440px.

```
/cro wireframe https://www.example.com
/cro wireframe https://www.example.com H-1 H-3
```

Runs `render_wireframe.py` and writes `renders/` with both device pairs, the comparison images
and `render-manifest.json`. Proposals are unvalidated designs, not measured wins.

---

## `/cro build-test <url> "<hypothesis or finding id>"`

**A deployable test.**

Writes the variant JavaScript with its selector manifest, a preview page, the test spec and an
index, then previews the variant against the live DOM and keeps control and variant
screenshots.

```
/cro build-test https://www.example.com "H-1"
/cro build-test https://www.example.com "Move the price under the CTA" --conversions 240 --cvr 2.4
/cro build-test suite https://www.example.com ./cro-audit-example.com/ACTION-PLAN.md
```

Runs `render_test.py`, `preview_variant.py` and `render_index.py`. Refuses to emit a variant
whose selectors do not match the live page exactly.

---

## `/cro results <audit-folder>`

**One page with every run shown the same way.**

Reads the run folder and writes `results.html`: an index, a score out of ten per area, what
stands between each score and ten, the experiments that follow from the evidence, and how
results get verified when traffic is too low for an A/B test.

```
/cro results ./cro-audit-example.com-2026-01-14
/cro results ./cro-audit-example.com-2026-01-14 --public-teardown
```

The agent's reading of each run comes from `results-notes.json` in the folder:

```json
{
  "title": "example.com: CRO results",
  "overall": {"result": "One sentence verdict.", "next": "The one action to take."},
  "audit": {"result": "...", "status": "done", "confidence": "high", "found": ["..."]},
  "personas": {"result": "1 of 2 buyers reached booking", "score": [5, "buyers who reached the goal"]},
  "verify": ["Rescore the same page after the fix"]
}
```

Experiments live in `experiments.json`, one object per experiment with `id`, `title`,
`hypothesis`, `evidence`, `method`, `metric`, `steps`, `duration`, `decide` and `priority`.

### `--public-teardown`

The shareable version of the same page:

- run-folder links are dropped, so no local `.md`, `.json` or `.txt` path ships;
- a calm book-a-teardown line appears beside the readiness verdict, the critical findings and
  the footer, each tagged with its own slot;
- the finished HTML is scanned for internal URLs, local paths, raw file links, loopback and
  private addresses, and blocked client names.

One hit and the command exits non-zero without writing the file. Fix the page, do not
publish it.

---

## `/cro doctor`

**Is the setup working?**

```
/cro doctor
/cro doctor --quick
```

Checks the Python env, the required packages, the headless browser and the scripts, then
prints one fix per problem. `--quick` does the cheap checks only.
