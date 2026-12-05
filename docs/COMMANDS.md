# Command Reference

Five commands. Each one runs on its own from Claude Code.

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

## `/cro doctor`

**Is the setup working?**

```
/cro doctor
/cro doctor --quick
```

Checks the Python env, the required packages, the headless browser and the scripts, then
prints one fix per problem. `--quick` does the cheap checks only.
