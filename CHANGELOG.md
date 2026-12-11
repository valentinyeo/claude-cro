# Changelog

All notable changes to Claude CRO will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [3.0.0] - 2026-12-11

### Added
- Seven tool-backed sub-skills restored and rebuilt: `cro-funnel`, `cro-tracking`,
  `cro-testing`, `cro-research`, `cro-wireframe`, `cro-build-test`, `cro-benchmark`.
  Ten skills in total, each one backed by a script, a test or a data set.
- Three deterministic scripts back in the router: `analyze_funnel.py` (funnel friction
  and navigation leaks between steps), `render_wireframe.py` (390px and 1440px
  before/after wireframes with annotation markers) and `preview_variant.py` (a variant
  run against the live DOM, control and variant screenshots).
- Sub-skill unit tests run in CI on Linux, macOS and Windows, with Chromium installed
  for the render tests.
- `assets/hero.svg` and `assets/workflow.svg`: the pipeline and the three-stage
  workflow, drawn as self-contained vector cards that read on light and dark themes.
- Three user-driving verify guides: funnel and tracking, research and testing,
  wireframe and build-test.

### Changed
- `skills/cro/SKILL.md` routes all ten skills plus `results`, `readiness` and `doctor`,
  grouped by workflow stage, and lists every one of the 17 scripts.
- `install.sh`, `install.ps1` and `uninstall.sh` copy and remove all ten skill folders
  with their own scripts, assets and references.
- README rewritten around the pipeline, the three-minute quick start, the twelve
  commands and the eval evidence. The honest eval ceiling is stated up front.
- Sub-skills point at `evidence/CATALOG.md` for published tests. The `proven-tests-*.md`
  idea lists stay removed.

### Kept
- `results_hub.py --public-teardown`: strips run-folder links, adds three tagged
  book-a-teardown lines, and refuses to write a page that leaks an internal URL, a local
  path, a private address, a raw file link or a blocked client name.
- `scripts/formal_safety_proof.py`: 143 checks over the SSRF boundary and the public
  teardown leak scan, with `--self-test-mutation` to prove the proof can fail.
- The `verify` and `formal-safety-proof` skills, both checked in CI.
- The 253-record evidence database remains the only source of published test results.

### Removed
- Nothing more. The ten prose and agency skills cut in the audit rebuild stay cut:
  copy, ux, forms, trust, ecommerce, plan, slides, program, synthetic, message-test.

## [3.0.0-audit] - 2026-02-05

### Changed
- The pack is now an audit engine for product and growth teams: 3 skills instead of 20
  (`cro` router, `cro-audit` for a whole site, `cro-page` for one page)
- 14 shared Python scripts, all in the router, so no script is copied into two skills
- README and docs describe the audit, results and public teardown workflow only

### Added
- `results_hub.py --public-teardown`: strips run-folder links, adds three tagged
  book-a-teardown lines, and refuses to write a page that leaks an internal URL, a local
  path, a private address, a raw file link or a blocked client name
- `scripts/formal_safety_proof.py`: exhaustive proof of the SSRF boundary and the public
  teardown leak scan, with `--self-test-mutation` to prove the proof can fail
- A user-driving `verify` skill and a `formal-safety-proof` skill, both checked in CI

### Removed
- 17 skills: benchmark, build-test, copy, ecommerce, forms, funnel, message-test, plan,
  program, research, slides, synthetic, testing, tracking, trust, ux, wireframe
- 7 scripts: `analyze_funnel.py`, `build_slides.py`, `message_test.py`, `preview_variant.py`,
  `program.py`, `render_wireframe.py`, `synthetic.py`
- The three `proven-tests-*.md` idea lists. The evidence database is the only source of
  published test results.

## [2.1.0] - 2026-10-17

### Added
- Works in Claude Code cloud sessions (proxy-aware fetching, preinstalled Chromium fallback)
- Free teardown line at the end of every audit report and results page
- Evals: scores the pack against plain Claude on planted defects and held-out test winners

### Changed
- Plugin renamed to `cro` in marketplace `valentinyeo-cro`
- The cro skill triggers on page reviews; cro-page and cro-forms check more defects

## [1.0.0] - 2026-03-01

### Added
- Initial release of Claude CRO skill package
- Main orchestrator (`cro/SKILL.md`) with routing for 12 sub-commands
- 12 sub-skills: audit, page, funnel, test, copy, ux, forms, ecommerce, trust, tracking, benchmark, plan
- 6 parallel subagents for full site audits: cro-ux, cro-copy, cro-tracking, cro-visual, cro-performance, cro-trust
- CRO Health Score (0-100) with weighted category scoring
- Industry detection for SaaS, E-commerce, Lead Gen, Subscription, Local Service, and Agency sites
- 5 reference files: conversion benchmarks, psychology principles, testing framework, UX heuristics, quality gates
- 4 Python utility scripts:
  - `fetch_page.py` — URL fetcher with SSRF prevention
  - `parse_cro.py` — HTML CRO element extractor
  - `capture_screenshot.py` — Playwright-based screenshot capture
  - `analyze_funnel.py` — Multi-page funnel analyzer
- Install/uninstall scripts for Linux, macOS, and Windows
- Report validation hook (`validate-cro-report.sh`)
- Comprehensive documentation: architecture, commands, installation, troubleshooting
