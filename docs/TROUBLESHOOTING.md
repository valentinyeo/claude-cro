# Troubleshooting

Solutions to the problems people hit most often.

---

## Skills not appearing

**Symptom:** typing `/cro` in Claude Code does nothing.

1. **Check the install:**
   ```bash
   ls ~/.claude/skills/cro/SKILL.md
   ls ~/.claude/skills/cro-audit/SKILL.md
   ls ~/.claude/skills/cro-page/SKILL.md
   ls ~/.claude/skills/cro-wireframe/SKILL.md
   ls ~/.claude/skills/cro-build-test/SKILL.md
   ```
   Any missing file means the installer did not finish. Run `./install.sh` again. It prints
   `Skills: 10 installed` when all ten are in place.

2. **Restart Claude Code.** Skills load at startup.

3. **Check where Claude Code looks for skills.** Some setups use a different path:
   ```bash
   cat ~/.claude/config.json | grep skills
   ```

---

## Playwright not working

**Symptom:** `capture_screenshot.py` fails, or reports Playwright is missing.

1. **Install it into the skill's own env:**
   ```bash
   ~/.claude/skills/cro/.venv/bin/python -m playwright install chromium
   ```

2. **Install the system libraries (Linux):**
   ```bash
   ~/.claude/skills/cro/.venv/bin/python -m playwright install-deps chromium
   ```

3. **Screenshots are optional.** Every other check works from HTML. The audit marks the
   visual category as partial when screenshots are unavailable. The wireframe, funnel,
   tracking and build-test steps still need Chromium: they read the rendered page, not the
   source HTML.

---

## SSRF errors

**Symptom:** `fetch_page.py` refuses a URL with an error naming SSRF protection.

Every script that makes a request refuses private and reserved addresses. That is a security
feature and it is never disabled.

**Blocked ranges:**
- `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`: private networks
- `127.0.0.0/8`: loopback
- `169.254.0.0/16`: link-local, including cloud metadata endpoints
- `0.0.0.0/8`, `100.64.0.0/10`, `192.0.0.0/24`, `198.18.0.0/15`: reserved and carrier NAT
- `192.0.2.0/24`, `198.51.100.0/24`, `203.0.113.0/24`: documentation ranges
- `224.0.0.0/4`, `240.0.0.0/4`: multicast and reserved
- `::1/128`, `fc00::/7`, `fe80::/10`, `::ffff:0:0/96`: IPv6 loopback, unique local,
  link-local and IPv4-mapped
- Any scheme other than `http` or `https`

**Expected when:** the URL points at a local dev server, resolves to an internal DNS entry, or
uses a scheme such as `file://`.

**What to do:** fetch the page yourself and analyse the saved file.

```bash
curl https://your-site.com > page.html
```

Then run `/cro page page.html`, or point `parse_cro.py` at the file.

---

## A page looks blocked or empty

**Symptom:** the capture exits with code 3, or the audit says the page was blocked.

`fetch_page.py` retries in a browser automatically when plain HTTP looks blocked. If the
browser render is blocked too:

- Open `pages/<type>/desktop.png`. If the real site is visible, audit from the screenshots and
  record the gap.
- If a bot wall is visible, drop that page and say so in the report. Never audit a block page.

---

## Slow audits

**Symptom:** `/cro audit` takes a long time.

1. **The standard depth runs six agents, personas and a skeptic.** That is the cost of a
   review that survives scrutiny. On large pages it is slower.

2. **Reduce scope.** `--depth quick` covers the homepage with one pass of each lens.
   `/cro page <url>` skips agents entirely.

3. **Network timeouts.** Raise the fetch timeout:
   ```bash
   ~/.claude/skills/cro/scripts/cro-py fetch_page.py https://your-site.com --timeout 15
   ```

4. **Very large DOMs** take longer to parse. `parse_cro.py` uses lxml when it is installed and
   falls back to `html.parser`.

---

## Tracking looks empty

**Symptom:** the tracking check does not detect analytics that you know are installed.

1. **Consent-gated tags.** Many sites load tracking only after cookie acceptance. Static
   fetching sees nothing. Note it in the report as consent-gated.
2. **Tag Manager.** GTM injects tags at runtime. The check sees the container, not what it
   fires. `tracking_audit.py` watches real network requests in a browser, which catches most
   of these.
3. **Server-side tagging** is invisible from the page. Note it as undetectable from HTML.
4. **Async or deferred scripts** that are injected by JavaScript may be missing from the raw
   HTML but present in the rendered page. The tracker inventory reads the rendered page.

---

## A score looks wrong

1. **Scores come from the page, not from user testing.** They measure what the page does
   against known conversion practice, not your conversion rate.
2. **Category weights are fixed:** UX 25%, Copy 20%, Trust 15%, Visual 15%, Forms 10%,
   Performance 10%, Tracking 5%. A missing category is dropped and the rest is rescaled.
3. **Single-page apps** may score low because the initial HTML is nearly empty. Use the
   rendered page or a saved pre-rendered file.
4. **Consent-gated tracking** scores low even when it works. Say so in the report.

---

## Report validation fails

**Symptom:** `skills/cro/scripts/validate_report.py` reports errors.

Common causes:

1. **Missing files.** The validator needs `FULL-AUDIT.md` and `ACTION-PLAN.md` with those
   exact names in the audit folder.
2. **Headline score does not match the table.** The `CRO Health Score` line must equal the
   weighted total.
3. **Missing priority sections.** The plan needs Critical, High, Medium and Low headings.
4. **Placeholders left in.** `[Domain Name]` and similar tokens fail the check.
5. **A test backlog on a `NOT_TESTABLE` site.** An `A/B Test Backlog` section there fails the
   check by design.

---

## Public teardown refused to write

**Symptom:** `results_hub.py --public-teardown` exits non-zero with a list of leaks.

That is the guard working. Each line names the category and the offending text. Common
causes:

1. A finding quotes a local path, such as a run-folder file or a home directory.
2. A note or a link points at `/admin`, a staging host, or an internal editor.
3. A page mentions a loopback or private address.
4. A blocked client name appears in the page text.

Fix the wording in `results-notes.json`, `experiments.json` or the run files, then rebuild.
Do not publish the internal page instead.

---

## Python dependencies

```bash
~/.claude/skills/cro/.venv/bin/pip install -r requirements.txt
```

Required packages: `requests`, `beautifulsoup4`, `lxml`, `playwright`. If `lxml` will not
build, install the system libraries:

```bash
sudo apt install libxml2-dev libxslt-dev python3-dev   # Ubuntu or Debian
brew install libxml2                                   # macOS
```
