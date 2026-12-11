#!/usr/bin/env bash
#
# install.sh — Install Claude CRO skill package
#
# Copies the router (with its scripts, references and evidence), the nine
# sub-skills with their own assets, references and scripts, and the agents to
# ~/.claude/, then installs Python dependencies.
#
# Usage:
#   ./install.sh
#   bash install.sh

set -euo pipefail

# Resolve the directory where this script lives
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Target directories
CLAUDE_DIR="${HOME}/.claude"
SKILLS_DIR="${CLAUDE_DIR}/skills"
AGENTS_DIR="${CLAUDE_DIR}/agents"

echo "========================================"
echo "  Claude CRO — Installer"
echo "========================================"
echo ""
echo "Source:  ${SCRIPT_DIR}"
echo "Target:  ${CLAUDE_DIR}"
echo ""

# ── Create target directories ──────────────────────────────────────────

echo "Creating directories..."
mkdir -p "${SKILLS_DIR}" "${AGENTS_DIR}"

# ── Copy skills ────────────────────────────────────────────────────────
# The router (cro) plus every audit skill beside it. Copied whole, so scripts,
# references, evidence and assets always travel with the skill that reads them.

echo "Installing skills..."
SKILL_COUNT=0
for skill_dir in "${SCRIPT_DIR}/skills/"*/; do
    if [ -d "${skill_dir}" ]; then
        skill_name="$(basename "${skill_dir}")"
        mkdir -p "${SKILLS_DIR}/${skill_name}"
        # Copy the visible entries only, so a reinstall keeps the router's .venv.
        cp -r "${skill_dir}"* "${SKILLS_DIR}/${skill_name}/"
        SKILL_COUNT=$((SKILL_COUNT + 1))
    fi
done

echo "Installing Python scripts as executable..."
SCRIPT_COUNT=0
for script_file in "${SKILLS_DIR}/cro/scripts/"*.py; do
    if [ -f "${script_file}" ]; then
        chmod +x "${script_file}"
        SCRIPT_COUNT=$((SCRIPT_COUNT + 1))
    fi
done
chmod +x "${SKILLS_DIR}/cro/scripts/cro-py" 2>/dev/null || true

# ── Copy agents ────────────────────────────────────────────────────────

echo "Installing agents..."
AGENT_COUNT=0
for agent_file in "${SCRIPT_DIR}/agents/"*.md; do
    if [ -f "${agent_file}" ]; then
        cp "${agent_file}" "${AGENTS_DIR}/"
        AGENT_COUNT=$((AGENT_COUNT + 1))
    fi
done

# ── Install Python dependencies (private venv: system pip is often locked) ──

echo ""
echo "Installing Python dependencies into ${SKILLS_DIR}/cro/.venv ..."
VENV="${SKILLS_DIR}/cro/.venv"
make_env() {
    # uv works even where python3-venv/ensurepip is missing (common on Ubuntu servers)
    if command -v uv &>/dev/null; then
        uv venv -q --allow-existing "${VENV}" && uv pip install -q --python "${VENV}/bin/python" -r "${SCRIPT_DIR}/requirements.txt"
    else
        python3 -m venv "${VENV}" && "${VENV}/bin/pip" install -q -r "${SCRIPT_DIR}/requirements.txt"
    fi
}
if make_env; then
    echo "  Python dependencies installed."
    if "${VENV}/bin/python" -m playwright install chromium >/dev/null; then
        echo "  Chromium installed for screenshots."
    else
        echo "  Warning: Chromium install failed; screenshots will be skipped."
        echo "    Retry: ${VENV}/bin/python -m playwright install chromium"
    fi
else
    echo "  ERROR: could not build the Python env. Scripts will not run."
    echo "    Install uv (https://docs.astral.sh/uv/) or python3-venv, then retry: python3 -m venv ${VENV} && ${VENV}/bin/pip install -r ${SCRIPT_DIR}/requirements.txt"
    exit 1
fi

# ── Summary ────────────────────────────────────────────────────────────

echo ""
echo "========================================"
echo "  Installation Complete"
echo "========================================"
echo ""
echo "  Router:         skills/cro/SKILL.md"
echo "  Skills:         ${SKILL_COUNT} installed"
echo "  Agents:         ${AGENT_COUNT} installed"
echo "  Scripts:        ${SCRIPT_COUNT} installed"
echo ""
echo "  Installed skills:"
for skill_dir in "${SKILLS_DIR}/"*/; do
    if [ -f "${skill_dir}SKILL.md" ]; then
        echo "    - $(basename "${skill_dir}")"
    fi
done
echo ""
echo "  Installed agents:"
for agent_file in "${AGENTS_DIR}/cro-"*.md; do
    if [ -f "${agent_file}" ]; then
        echo "    - $(basename "${agent_file}" .md)"
    fi
done
echo ""
echo "  Usage: Open Claude Code and type /cro audit <url>"
echo ""
echo "  Or install as a plugin:"
echo "    /plugin install cro --marketplace valentinyeo/claude-cro"
echo ""
