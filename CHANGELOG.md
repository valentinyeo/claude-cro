# Changelog

All notable changes to Claude CRO will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [3.0.0] - 2026-02-05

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
