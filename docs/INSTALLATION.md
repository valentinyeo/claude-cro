# Installation Guide

## Prerequisites

- **Python 3.9 or later** for the scripts
- **Claude Code** 2.1.275 or later for the plugin install
- **uv** (recommended) or `python3-venv`, to build the private Python env
- **Playwright** and its Chromium browser, installed by the installer

## Plugin install (recommended)

```
/plugin install cro --marketplace valentinyeo/claude-cro
```

Older Claude Code: add the marketplace with `/plugin marketplace add`, then install
`cro` from it. The README has the exact commands.

A plugin install ships the skills and agents. The first script run builds the Python env
from the repo's `requirements.txt`, which takes about a minute.

## Script install

Linux and macOS:

```bash
git clone https://github.com/valentinyeo/claude-cro.git
cd claude-cro
./install.sh
```

Windows, in PowerShell:

```powershell
git clone https://github.com/valentinyeo/claude-cro.git
cd claude-cro
powershell -ExecutionPolicy Bypass -File install.ps1
```

The installer copies each skill whole, so scripts, references, assets and evidence travel
with the skill that reads them:

```
~/.claude/skills/cro/              router, 17 scripts, references, evidence, Python env
~/.claude/skills/cro-audit/        full site audit
~/.claude/skills/cro-page/         single page audit
~/.claude/skills/cro-funnel/       conversion across funnel steps
~/.claude/skills/cro-tracking/     which pixels and trackers really fire
~/.claude/skills/cro-testing/      A/B test briefs sized to traffic
~/.claude/skills/cro-research/     published tests and sources (plus its own references)
~/.claude/skills/cro-wireframe/    before/after wireframes (plus assets and references)
~/.claude/skills/cro-build-test/   variant code (plus scripts, assets and references)
~/.claude/skills/cro-benchmark/    two sites scored on one rubric
~/.claude/agents/cro-*.md          8 agents
```

Then it builds `~/.claude/skills/cro/.venv` from `requirements.txt` and installs Chromium.
Running it again is safe: it overwrites the skill files and keeps the existing env.

## Verify

```
/cro doctor
```

You should see `DOCTOR OK` and no fix lines. Then run `/cro audit https://your-site.com`.

## Manual install

```bash
mkdir -p ~/.claude/skills ~/.claude/agents
cp -r skills/* ~/.claude/skills/
cp agents/*.md ~/.claude/agents/
chmod +x ~/.claude/skills/cro/scripts/*.py ~/.claude/skills/cro/scripts/cro-py
python3 -m venv ~/.claude/skills/cro/.venv
~/.claude/skills/cro/.venv/bin/pip install -r requirements.txt
~/.claude/skills/cro/.venv/bin/python -m playwright install chromium
```

## Updating

```bash
cd claude-cro
git pull
./install.sh
```

## Uninstalling

```bash
./uninstall.sh
```

It removes the router, the nine sub-skills and the eight agents, and asks before deleting
anything. System-wide Python packages are left alone.

## Cloud sessions

Cloud sessions block most outbound requests by default. Set network access to **Full** in the
environment settings, or allow your own site plus `cdn.playwright.dev` and
`www.googleapis.com`.

## Troubleshooting

### Skills do not appear

```bash
ls ~/.claude/skills/cro/SKILL.md
ls ~/.claude/skills/cro-audit/SKILL.md
ls ~/.claude/skills/cro-page/SKILL.md
ls ~/.claude/skills/cro-wireframe/SKILL.md
ls ~/.claude/skills/cro-build-test/SKILL.md
```

If any is missing, run the installer again and restart Claude Code. Skills load at startup.
The installer prints `Skills: 10 installed` when all ten are in place.

### `pip not found`

```bash
sudo apt install python3-pip        # Ubuntu or Debian
python3 -m ensurepip --upgrade      # macOS
python -m ensurepip --upgrade       # Windows
```

### The Python env will not build

Install uv, which works where `python3-venv` is missing:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Chromium will not install

Screenshots are optional; every other check works from HTML. Retry, or install the system
dependencies:

```bash
~/.claude/skills/cro/.venv/bin/python -m playwright install chromium
~/.claude/skills/cro/.venv/bin/python -m playwright install-deps chromium
```

### `lxml` will not install

```bash
sudo apt install libxml2-dev libxslt-dev python3-dev   # Ubuntu or Debian
brew install libxml2                                   # macOS
```

`parse_cro.py` falls back to Python's built-in `html.parser` when lxml is missing.
