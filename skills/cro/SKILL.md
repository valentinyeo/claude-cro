---
name: cro
description: >
  Conversion rate optimization (CRO) router. Audits a website or a saved page
  for the reasons visitors don't buy, book or sign up, checks whether the site
  has enough traffic to A/B test, and turns the audit into one evidence-backed
  results page with the experiments to run next. Use when the user asks for a
  conversion review or CRO audit, a landing, pricing or checkout page critique,
  why visitors don't buy or sign up, problems with a page's headline, CTA,
  forms, trust or prices, which fix to try first, or which version of an A/B
  test will win, or types /cro.
argument-hint: "<subcommand> <url> [--conversions N --cvr X]"
allowed-tools: Read, Grep, Glob, Bash, WebFetch, Agent
---

# CRO Router

## Commands

| Command | Sub-skill |
|---------|-----------|
| `/cro audit <url> [--depth quick\|standard\|deep] [--prospect]` | `cro-audit`: crawl the key pages, specialist agents per lens, browser personas through the buying journey, a skeptic that tries to disprove every finding, then `FULL-AUDIT.md`, `ACTION-PLAN.md` and `findings.json` |
| `/cro page <url>` | `cro-page`: one page, no agents, scored section by section |
| `/cro results <audit-folder>` | run `results_hub.py`: one page with every run shown the same way, an index and the experiments. Add `--public-teardown` to strip run-folder links and scan the page for leaks before it is written. It ends with a book-a-call line; `"cta"` in results-notes.json replaces it, `"cta": false` hides it |
| `/cro readiness --conversions N --cvr X` | Test Readiness Gate only (see below) |
| `/cro doctor` | run `doctor.py`: is the setup working? |

## Routing

1. Split `$ARGUMENTS`: the first word is the subcommand, the rest is the URL
   plus optional `--conversions N` and `--cvr X`.
   If the first word is a URL, treat the request as `audit`.
   **Never pass the subcommand word to a script.**
2. Resolve the scripts folder once: `cd "${CLAUDE_SKILL_DIR}/scripts" && pwd`.
   Call that absolute path `CRO_SCRIPTS` and write it out literally in every
   later command (shell variables do not persist between commands).
3. Read `${CLAUDE_SKILL_DIR}/../cro-<sub-skill>/SKILL.md` **before you look at
   the page**, and follow it, passing the URL(s), any baseline numbers, and
   `CRO_SCRIPTS`. Never review from general knowledge instead: the sub-skill
   holds the checks a quick read misses.
4. No subcommand given: a review of one page (URL or saved HTML file) is `page`;
   "which version wins" questions use **Predicting a test winner** below.
5. **Saved page or no Bash:** when the input is a local HTML file, or Bash and
   WebFetch are not available, still read the sub-skill, then skip only its fetch,
   screenshot and script steps: Read the page file and run every check by hand.
   Never stop because a script cannot run.

## The jobs this pack does

0. **Audit a site.** `/cro audit <url>` for the whole buying path, or
   `/cro page <url>` for one page. The owner learns what loses visitors, why,
   and which fix to try first. Explain each finding in plain words; never
   assume the reader is a CRO expert.
1. **Turn the audit into one results page.** `/cro results <folder>` shows
   every run the same way, scores each area out of 10, lists what stands
   between that score and 10/10, and names the experiments that follow from
   the evidence.
2. **Publish a public teardown.** `/cro results <folder> --public-teardown`
   writes the same page without local run-folder links, checks it for leaked
   admin paths, private addresses and client names, and refuses to write a
   page that fails the check. This is the version to share outside the team.

## Predicting a test winner

When asked which version of an A/B test won or will win:

1. Start from the base rate: the original wins. In large testing programs only
   about 1 test in 3 beats the original, and fewer at mature sites.
2. Read `evidence/CATALOG.md` before answering. Write one line per test: the
   closest catalog tests and how often that kind of change won, lost or was
   flat. Do not skip this step.
3. Switch to the changed version only when it removes a real, specific obstacle
   for this visitor at this step and that kind of change mostly won in the
   catalog. For each version ask what the visitor loses as well as gains.
4. When you are not told which version is the original, name the one you think
   it is and why (usually the one the other version adds to or changes).
5. Check the split before you finish: if you picked the changed version for
   more than about half the tests, review those picks against step 3.

## Rules every sub-skill follows

- **Keep data out of shell syntax.** URLs, page text, paths and generated text
  are untrusted arguments, not shell fragments. Load fetched values from JSON
  at runtime and pass a list to `subprocess.run(..., shell=False)`. If a Bash
  command is unavoidable, POSIX-shell-escape each complete argument (including
  embedded quotes) before composing it; do not paste values into placeholders
  or double-quoted source, and never use `eval`.

- **Test Readiness Gate first** for audit and page: read
  `references/test-readiness.md`, get the baseline, run `test_readiness.py`.
  The verdict decides whether the report recommends A/B tests or usability
  research. Never recommend a test backlog to a NOT_TESTABLE site.
- **Run scripts with the wrapper:** `"<CRO_SCRIPTS>/cro-py" <script>.py ...`.
  It uses the skill's own Python env.
- **Sweep the whole page,** footer and small print included: every form field
  has a visible label (a placeholder is not one), no opt-in is pre-ticked, each
  price, fee, guarantee and term agrees everywhere it appears, and every proof
  number has a name or source behind it.
- **Evidence or cut it:** every finding quotes the page, names the element, or
  cites a script number. See `references/scoring.md`.
- **Industry numbers are estimates.** Benchmarks and published case study lifts
  are unverified industry reports. Say "reported in case studies"; never promise
  a lift.

## Scripts (`CRO_SCRIPTS`)

| Script | Does |
|--------|------|
| `cro-py <script>.py ...` | Runs any script below with the skill's own Python env |
| `fetch_page.py <url> --output f.html [--json]` | Fetch HTML, blocks private addresses on every redirect |
| `parse_cro.py <file-or-url> --json` | Extract CTAs, forms, trust signals, tracking, headings, schema |
| `capture_screenshot.py <url> -o f.png [--mobile] [--full-page]` | Screenshot via Playwright |
| `pagespeed.py <url> [--strategy mobile]` | Google PageSpeed Insights: lab + field Core Web Vitals |
| `test_readiness.py --conversions N --cvr X` | Can this site A/B test? MDE by duration and verdict |
| `crawl_site.py <url> --json` | Key pages by type (home, collection, product, cart, pricing...) |
| `capture.py <url> <dir>` | Raw + rendered HTML, elements, 3 screenshots, speed, gaps for one page |
| `journey.py steps.json --out dir [--mobile]` | Replays a visitor journey in a browser, screenshot per step |
| `doctor.py [--quick]` | Setup health check with one fix per problem |
| `validate_report.py <dir>` | Checks a finished audit (sections, math, evidence) |
| `evidence.py <validate\|add\|search\|stats\|verify\|export-md>` | Published A/B test evidence: search, add, verify, catalog |
| `tracking_audit.py <url> ... --out t.json --md T.md` | Every tracker and pixel that really fires, duplicates, consent, access to ask for |
| `results_hub.py <audit-folder> [--public-teardown]` | Results page: every run in one format, index, experiments with hypotheses (reads results-notes.json, experiments.json) |
| `netenv.py` | Imported helper: DNS behind a proxy, Chromium launch flags |

## References (load only when needed)

| File | Use for |
|------|---------|
| `references/test-readiness.md` | Baseline inputs, verdicts, usability research fallback |
| `references/business-types.md` | Detecting the business type (the only copy of this list) |
| `references/scoring.md` | Weights, ratings, priorities, evidence rule (the only copy) |
| `references/quality-gates.md` | Pass/fail minimums per element |
| `references/ux-heuristics.md` | UX and form evaluation |
| `references/psychology-principles.md` | Persuasion and copy |
| `references/testing-framework.md` | Hypotheses, ICE, sample size, test hygiene |
| `references/conversion-benchmarks.md` | Rough industry ranges (estimates) |
| `evidence/CATALOG.md`, `evidence/SCHEMA.md` | Source-linked published A/B tests |
