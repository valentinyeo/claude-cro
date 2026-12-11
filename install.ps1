#
# install.ps1 — Install Claude CRO skill package (Windows)
#
# Copies the router (with its scripts, references and evidence), the nine
# sub-skills with their own assets, references and scripts, and the agents to
# $env:USERPROFILE\.claude\, then installs Python dependencies.
#
# Usage:
#   .\install.ps1
#   powershell -ExecutionPolicy Bypass -File install.ps1
#

$ErrorActionPreference = "Stop"

# Resolve source directory (where this script lives)
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Target directories
$ClaudeDir = Join-Path $env:USERPROFILE ".claude"
$SkillsDir = Join-Path $ClaudeDir "skills"
$AgentsDir = Join-Path $ClaudeDir "agents"

Write-Host "========================================"
Write-Host "  Claude CRO - Installer (Windows)"
Write-Host "========================================"
Write-Host ""
Write-Host "Source:  $ScriptDir"
Write-Host "Target:  $ClaudeDir"
Write-Host ""

# -- Create target directories -----------------------------------------------

Write-Host "Creating directories..."
foreach ($dir in @($SkillsDir, $AgentsDir)) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
    }
}

# -- Copy skills (each whole, so scripts and references travel with it) -------

Write-Host "Installing skills..."
$SkillCount = 0
$skillsSource = Join-Path $ScriptDir "skills"
if (Test-Path $skillsSource) {
    Get-ChildItem -Path $skillsSource -Directory | ForEach-Object {
        $targetSkillDir = Join-Path $SkillsDir $_.Name
        New-Item -ItemType Directory -Path $targetSkillDir -Force | Out-Null
        Copy-Item -Path (Join-Path $_.FullName "*") -Destination $targetSkillDir -Recurse -Force
        $SkillCount++
    }
}

# -- Copy agents --------------------------------------------------------------

Write-Host "Installing agents..."
$AgentCount = 0
$agentsSource = Join-Path $ScriptDir "agents"
if (Test-Path $agentsSource) {
    Get-ChildItem -Path $agentsSource -Filter "*.md" | ForEach-Object {
        Copy-Item $_.FullName (Join-Path $AgentsDir $_.Name) -Force
        $AgentCount++
    }
}

$ScriptCount = (Get-ChildItem -Path (Join-Path $SkillsDir "cro\scripts") -Filter "*.py" -ErrorAction SilentlyContinue).Count

# -- Install Python dependencies -----------------------------------------------

Write-Host ""
Write-Host "Installing Python dependencies..."
$requirementsFile = Join-Path $ScriptDir "requirements.txt"

$pipCmd = $null
if (Get-Command "pip3" -ErrorAction SilentlyContinue) {
    $pipCmd = "pip3"
} elseif (Get-Command "pip" -ErrorAction SilentlyContinue) {
    $pipCmd = "pip"
} else {
    Write-Host "  Warning: pip not found. Install Python dependencies manually:"
    Write-Host "    pip install -r $requirementsFile"
}

if ($pipCmd) {
    try {
        & $pipCmd install -r $requirementsFile 2>$null
        Write-Host "  Python dependencies installed."
    } catch {
        Write-Host "  Warning: Some Python dependencies failed to install."
        Write-Host "  Install manually: $pipCmd install -r $requirementsFile"
    }
}

# -- Install Playwright browsers (optional) ------------------------------------

Write-Host ""
Write-Host "Installing Playwright browser (optional)..."
try {
    if (Get-Command "playwright" -ErrorAction SilentlyContinue) {
        & playwright install chromium 2>$null
        Write-Host "  Chromium browser installed for Playwright."
    } else {
        & python -m playwright install chromium 2>$null
        Write-Host "  Chromium browser installed for Playwright."
    }
} catch {
    Write-Host "  Playwright not found. Screenshot capture is optional."
    Write-Host "  To enable later: pip install playwright; playwright install chromium"
}

# -- Summary -------------------------------------------------------------------

Write-Host ""
Write-Host "========================================"
Write-Host "  Installation Complete"
Write-Host "========================================"
Write-Host ""
Write-Host "  Router:         cro\SKILL.md"
Write-Host "  Skills:         $SkillCount installed"
Write-Host "  Agents:         $AgentCount installed"
Write-Host "  Scripts:        $ScriptCount installed"
Write-Host ""
Write-Host "  Installed skills:"
Get-ChildItem -Path $SkillsDir -Directory | Where-Object { Test-Path (Join-Path $_.FullName "SKILL.md") } | ForEach-Object {
    Write-Host "    - $($_.Name)"
}
Write-Host ""
Write-Host "  Installed agents:"
Get-ChildItem -Path $AgentsDir -Filter "cro-*.md" | ForEach-Object {
    Write-Host "    - $($_.BaseName)"
}
Write-Host ""
Write-Host "  Usage: Open Claude Code and type /cro audit <url>"
Write-Host ""
