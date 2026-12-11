---
name: verify
description: >
  Drive the shipped Claude CRO skill pack the way a user does: install it into a
  throwaway HOME, run the doctor, audit a page, build the results page, and prove
  the public teardown refuses to emit a page that leaks. Use before merging a
  change to the skills, the agents or the scripts, and when a ticket claims an
  audit or a teardown works.
---

# Verify the CRO toolkit

Unit tests prove the code runs somewhere. This skill proves the pack works for a person who
installs it and types `/cro`. Work in a throwaway HOME so nothing touches your real install.

## Launch

1. `T="$(mktemp -d)"` and export `HOME="$T"`, plus
   `PLAYWRIGHT_BROWSERS_PATH="$HOME/.cache/ms-playwright"` and `UV_CACHE_DIR="$HOME/.cache/uv"`.
2. Run `bash install.sh` from the repo root. It must print `Installation Complete` and
   `10 installed` under Skills.
3. Check that the ten skill folders and eight agents landed: `ls "$T/.claude/skills"` and
   `ls "$T/.claude/agents"`. Expect `cro`, `cro-audit`, `cro-page`, `cro-funnel`,
   `cro-tracking`, `cro-testing`, `cro-research`, `cro-wireframe`, `cro-build-test`,
   `cro-benchmark` and eight `cro-*.md` agents.

## Doctor

1. Run `"$T/.claude/skills/cro/scripts/cro-py" doctor.py --quick`. It must print `DOCTOR OK`
   and no fix lines. A fix line names the exact command that repairs it.
2. Confirm the wrapper found its env: run `"$T/.claude/skills/cro/scripts/cro-py" test_readiness.py
   --conversions 300 --cvr 2` and expect `Verdict: LIMITED`.

## Drive

1. Fetch a real page: `cro-py fetch_page.py https://example.com --output "$T/page.html" --json`.
   The JSON must carry `"final_url"` and `"blocked"`.
2. Prove the private-address block still bites: `cro-py fetch_page.py http://127.0.0.1/` must
   fail with a non-zero exit and an SSRF message.
3. Parse it: `cro-py parse_cro.py "$T/page.html" --json`, then read one heading and one CTA
   out of the output to show the extractor ran.
4. Build a results page: `cro-py results_hub.py "$T/run"` on a folder with
   `results-notes.json`, then open `results.html` and confirm the index, the scores and the
   experiments render.
5. Build the public teardown: `cro-py results_hub.py "$T/run" --public-teardown`, and confirm
   there is no `href` ending in `.md`, `.json` or `.txt`, and that the readiness, critical and
   footer teardown links are present with their `src` tags.
6. Prove the guard fails closed: put `/admin` in a note, rebuild with `--public-teardown` and
   confirm a non-zero exit and no `results.html` written.

## Evidence

Capture, for the pull request: the installer summary block, the `DOCTOR OK` line, the fetch
JSON keys, the readiness verdict, the teardown slot tags, and the refusal message with its exit
code. One screenshot of the public page at phone width, plus the refused-run terminal output,
is enough to show the feature works and its guard holds.

## Cleanup

Delete the throwaway HOME and every run folder (`rm -rf "$T"`). Unset `HOME` back to the real
one before running anything else. Leave no `results.html` and no `cro-audit-*` folder in the
repo. `git status` must show only the change under test.

## Helpers

- `skills/cro/scripts/results_hub.py` builds both versions of the results page.
- `scripts/formal_safety_proof.py` proves the SSRF and teardown guards exhaustively.
- `tests/smoke_install.sh` is the CI version of the Launch and Doctor steps.
- Feature map, one file per user journey: `.claude/skills/verify/features/README.md`.
