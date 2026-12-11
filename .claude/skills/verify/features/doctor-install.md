# Journey: doctor and install

Proves a fresh machine gets a working pack from `install.sh` alone, and that the doctor tells
the truth about it.

## Setup

```bash
T="$(mktemp -d)"; export HOME="$T"
export PLAYWRIGHT_BROWSERS_PATH="$HOME/.cache/ms-playwright"
export UV_CACHE_DIR="$HOME/.cache/uv"
```

## Drive the install

```bash
bash install.sh
echo "exit=$?"
```

Pass criteria:

- the summary prints `Skills:         10 installed`, `Agents:         8 installed` and a script
  count of at least 17;
- the installed list names exactly `cro`, `cro-audit`, `cro-page`, `cro-funnel`, `cro-tracking`,
  `cro-testing`, `cro-research`, `cro-wireframe`, `cro-build-test` and `cro-benchmark`;
- `$T/.claude/skills/cro/scripts/analyze_funnel.py`, `render_wireframe.py` and
  `preview_variant.py` exist, so the restored sub-skills have their scripts;
- `$T/.claude/skills/cro/evidence/tests` holds the evidence records, so the installed pack can
  answer a "which version wins" question;
- `$T/.claude/skills/cro/references/test-readiness.md` exists, because the audit reads it before
  it looks at a page;
- every `cro-*.md` agent file is in `$T/.claude/agents`.

## Drive the doctor

```bash
"$T/.claude/skills/cro/scripts/cro-py" doctor.py --quick
echo "exit=$?"
```

Pass criteria: `DOCTOR OK`, exit 0, and no line that starts with a fix instruction. Then break
it on purpose by moving the venv aside (`mv "$T/.claude/skills/cro/.venv" "$T/venv-backup"`) and
run the doctor again: it must report the missing env and name the command that rebuilds it, not
crash. Put the venv back the way it was.

## Drive the reinstall

```bash
bash install.sh
```

A second run must succeed and must not delete the existing `.venv`. Confirm with
`test -x "$T/.claude/skills/cro/.venv/bin/python"` and expect success.

## Cleanup

```bash
rm -rf "$T"
```

`tests/smoke_install.sh` is the CI version of this journey. It runs the same install into a
throwaway HOME and then drives every script through the wrapper.
