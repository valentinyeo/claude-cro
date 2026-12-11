<img src="assets/hero.svg" width="1200" alt="Claude CRO v3 pipeline: crawl and capture in a real browser, test readiness gate, 8-agent audit with a skeptic, wireframe and variant code, leak-checked results page" />

<h1 align="center">Claude CRO</h1>

<p align="center">Open-source CRO toolkit for Claude Code: real browser audits, live pixel tracking, statistical test sizing, 253 published A/B tests, before/after wireframes, and variant code.</p>

<p align="center">
  <a href="#install">Install</a> ·
  <a href="#workflow">Workflow</a> ·
  <a href="#commands">Commands</a> ·
  <a href="#why-this-exists">Why It Works</a> ·
  <a href="#evidence">Evidence</a> ·
  <a href="#teardown">Teardown</a>
</p>

<p align="center">
  <a href="https://github.com/valentinyeo/claude-cro/actions/workflows/ci.yml"><img src="https://github.com/valentinyeo/claude-cro/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <img src="https://img.shields.io/badge/Claude%20Code-plugin-6e56cf" alt="Claude Code plugin" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2ea043" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/version-3.0.0-58a6ff" alt="Version 3.0.0" />
  <img src="https://img.shields.io/badge/formal%20safety%20checks-143-2ea043" alt="143 formal safety checks" />
</p>

A conversion audit engine for Claude Code. Point it at a site and it crawls the buying path in a real browser, finds the specific things that stop visitors from buying, booking or signing up, tells you which fix to try first, and says whether your traffic is large enough to prove the fix with an A/B test.

Every finding has to survive a skeptic review, or it is cut.

## Why this exists

Plain Claude already spots the obvious single-page HTML defects: a dead CTA, a welcome-to-our-website headline, a nine-field form. We measured it. On the blind eval tier both arms found 15 of 15 planted defects, and plain Claude did it in fewer turns.

So v3 does not sell prose review rules. Every skill here does deterministic work a model cannot do from memory:

- Real Chromium captures and full-page screenshots, plus Core Web Vitals from PageSpeed
  Insights.
- A live Playwright network audit showing which pixels and trackers actually fire.
- Statistical test sizing: MDE, sample size and duration from your own traffic.
- 253 source-linked published A/B tests, losses included, searchable per element.
- Annotated mobile and desktop before/after wireframes.
- A live-DOM variant preview with control and variant screenshots.
- Public teardowns that scan the finished page and fail closed.

The eval method, the fixtures, every committed score and the honest ceiling are in [`evals/README.md`](evals/README.md). Read it before you trust any number on this page.

## Install

Claude Code 2.1.275 or later:

```
/plugin install cro --marketplace valentinyeo/claude-cro
```

Older Claude Code: `/plugin marketplace add valentinyeo/claude-cro`, then `/plugin install cro@valentinyeo-cro`. Or clone the repo and run `./install.sh` (Windows: `install.ps1`).

Check the setup with `/cro doctor`. The first run builds a private Python env and a headless browser, about a minute. Cloud sessions block most websites by default: set network access to **Full**, or allow your own site plus `cdn.playwright.dev` and `www.googleapis.com`.

## Quick start

Three minutes, on your own site:

| Step | Command | What it gives you |
|------|---------|-------------------|
| 1 | `/cro doctor` | Setup health, one fix per problem |
| 2 | `/cro audit https://your-site.com` | Scored findings, skeptic-checked, plus an action plan |
| 3 | `/cro wireframe https://your-site.com` | Annotated mobile and desktop before/after |
| 4 | `/cro build-test https://your-site.com "H-1"` | Deployable variant, preview page and test spec |
| 5 | `/cro results <audit-folder> --public-teardown` | One shareable results page, leak-checked |

The maintainer's own site, audited and published with this pack: [worked example](https://valentinyeo.github.io/claude-cro/examples/valentinyeo.com/).

## Workflow

<img src="assets/workflow.svg" width="1200" alt="Three stages: diagnose with audit, page, funnel, tracking and benchmark; decide with readiness, test and research; build and ship with wireframe, build-test and results. The Test Readiness Gate sends low-traffic sites to research and direct fixes and high-traffic sites to powered A/B tests" />

## Commands

Every command runs from one router. Sub-skills load only when their step runs.

<details open>
<summary><strong>1. Diagnose and audit</strong></summary>

| Command | What you get |
|---------|--------------|
| `/cro audit <url> [--depth quick\|standard\|deep] [--prospect]` | Crawl the key pages, one agent per lens, browser personas through the buying journey, a skeptic that tries to disprove every finding, then `FULL-AUDIT.md`, `ACTION-PLAN.md` and `findings.json` |
| `/cro page <url>` | One page, no agents, scored section by section |
| `/cro funnel <url1> <url2> [url3...]` | Per-step conversion, friction and navigation leaks between steps, where visitors drop out |
| `/cro tracking <url>` | Every tracker and pixel that really fires, duplicates, consent state, missing events, the access to ask for |
| `/cro benchmark <url> <competitor-url>` | Both pages scored on one rubric, where the competitor is ahead, what is worth adopting |

</details>

<details>
<summary><strong>2. Measure and research</strong></summary>

| Command | What you get |
|---------|--------------|
| `/cro readiness --conversions N --cvr X` | The Test Readiness Gate alone: MDE by test duration and the verdict |
| `/cro test <url>` | A/B test briefs with hypothesis, ICE, sample size, duration and guardrails, sized to your traffic |
| `/cro research [topic \| find <finding>]` | Published tests and sources for one finding, searched from the evidence database |

</details>

<details>
<summary><strong>3. Design and build tests</strong></summary>

| Command | What you get |
|---------|--------------|
| `/cro wireframe <url> [finding ids]` | Annotated mobile and desktop before/after wireframes from the audit evidence |
| `/cro build-test <url> "<hypothesis or finding id>"` | A deployable test: variant JS, a preview page, a manifest and the test spec |
| `/cro results <audit-folder> [--public-teardown]` | One results page: scores out of ten, fixes to reach ten, next experiments |
| `/cro doctor` | Is the setup working? |

</details>

Full reference: [docs/COMMANDS.md](docs/COMMANDS.md).

## How the method holds up

- **Traffic decides the method.** An A/B test needs roughly 100 conversions per variant to mean anything. The readiness gate runs first, so small sites get research and before-and-after checks rather than a test they cannot power.
- **Evidence or it is cut.** Every finding quotes the page, names the element, or cites a measured number. The skeptic agent re-checks each one against screenshots and the live site.
- **Real visitors beat opinions.** Browser personas walk the buying journey and show where people actually stop.
- **Industry numbers are estimates.** Benchmarks and published case study lifts are labelled as such. The pack never promises a lift.
- **A published page is checked, not trusted.** The public teardown scan runs on the finished HTML and fails closed.

The reasoning lives in [`skills/cro/references/`](skills/cro/references/): test readiness, scoring, UX heuristics, persuasion principles, testing framework and conversion benchmarks.

## What is inside

- **10 tool-backed skills:** the `/cro` router plus nine sub-skills for audit, page, funnel, tracking, testing, research, wireframe, build-test and benchmark, in [`skills/`](skills/)
- **8 agents:** UX, copy, trust, visual, performance and tracking specialists, a browser persona and a skeptic, in [`agents/`](agents/)
- **17 Python scripts:** page fetching with private-address blocking on every redirect, real-browser capture, funnel analysis, tracking audit, readiness maths, wireframe and variant rendering, report validation, evidence search and the results page, in [`skills/cro/scripts/`](skills/cro/scripts/)
- **253 published A/B tests** with source links, 130 wins, 84 losses and 39 flat, in [`skills/cro/evidence/`](skills/cro/evidence/)

Requirements: Claude Code, Python 3.9+. Playwright and its browser install themselves on first run.

<a id="evidence"></a>
## Evidence

- **Published tests:** [`skills/cro/evidence/CATALOG.md`](skills/cro/evidence/CATALOG.md), 253 source-linked published A/B tests with the source and the reported result for each.
- **Evals:** [`evals/README.md`](evals/README.md), the ablation runs, the blind tier, every committed score and the caveats.

## Tests

CI runs on Linux, macOS and Windows: the skill linter, the unit tests, the sub-skill unit tests, a byte-compile pass, a formal safety proof over the SSRF and public-teardown guards (143 checks, plus a mutation self-test), the eval fixtures, and an install smoke test in a throwaway HOME. It also checks that no client name ever ships in the pack.

## Contributing

Fork, branch, change, then open a pull request. `python tests/lint_skills.py` and `python -m unittest discover -s tests -p "test_*.py"` must pass, and so must `python scripts/formal_safety_proof.py`.

<a id="teardown"></a>
## Teardown

If you want the audit walked through with you, book a free 20 minute teardown: [cal.com/valentinyeo/teardown](https://cal.com/valentinyeo/teardown?src=claude-cro-readme&metadata[src]=claude-cro-readme).

More at [valentinyeo.com](https://valentinyeo.com).

## License

MIT. See [LICENSE](LICENSE).
