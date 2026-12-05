# Architecture

Claude CRO is three layers: one router, two audit skills and a set of agents the audit
skill fans out. Everything the layers share lives once, in the router.

## Layers

```
Layer 1: Router
    skills/cro/SKILL.md
    |
    |-- Parses /cro <subcommand> and routes to the right skill
    |-- Owns the docs every skill obeys: the evidence rule, the readiness gate, shell safety
    |-- Holds the 14 shared scripts, the reference files and the evidence database
    |
Layer 2: Audit skills
    skills/cro-audit/SKILL.md   whole site, agents, personas, skeptic
    skills/cro-page/SKILL.md    one page, no agents
    |
    |-- Each holds its own checks, scoring and output format
    |-- Read the router's references and run the router's scripts
    |
Layer 3: Agents
    agents/cro-*.md
    |
    |-- Spawned only by cro-audit, in one parallel wave
    |-- Each returns a category score and findings with an evidence line
```

Keeping the evidence rule, the readiness gate and the scripts in one place is what lets the
pack stay small: a rule written twice drifts, and a script copied into two skills is two
scripts to fix.

## Routing

`/cro <subcommand> ...` resolves in the router:

```
/cro audit    -> skills/cro-audit/SKILL.md   (plus the router's scripts and references)
/cro page     -> skills/cro-page/SKILL.md
/cro results  -> skills/cro/scripts/results_hub.py
/cro readiness-> skills/cro/scripts/test_readiness.py
/cro doctor   -> skills/cro/scripts/doctor.py
```

The subcommand word is never passed to a script. A bare URL means `audit`.

## Parallel agent waves (`/cro audit`)

```
1. Crawl the key pages, capture each in a browser, inventory trackers
   |
2. Read the baseline, run the Test Readiness Gate
   |
3. Fan out in one message:
   |   cro-ux, cro-copy, cro-trust, cro-visual, cro-performance, cro-tracking
   |   cro-persona (one per buyer the business type implies)
   |
4. Merge duplicates, keep every source that hit the same finding
   |
5. cro-skeptic re-checks each finding against screenshots and the live site
   |
6. Score, write FULL-AUDIT.md, ACTION-PLAN.md and findings.json
   |
7. validate_report.py until it passes, then results_hub.py
```

The lenses are independent, so they run at the same time and the audit finishes in about
the time of the slowest one. The skeptic runs after the merge, because its job is to attack
one combined list rather than eight separate ones.

Each agent writes its own findings file (`W/findings/<lens>.md`, or
`W/findings/persona-<id>.md`) so a failed agent leaves a partial file rather than nothing.

## Scoring

The CRO Health Score is a weighted average across the categories the audit could measure:

```
Score = (UX * 0.25) + (Copy * 0.20) + (Trust * 0.15) + (Visual * 0.15)
      + (Forms * 0.10) + (Performance * 0.10) + (Tracking * 0.05)
```

A category with no evidence is dropped and the remaining weights are rescaled. With several
pages, a category score is the average across pages and the conversion page counts twice.
`skills/cro/references/scoring.md` is the only copy of the weights and the evidence rule.

## Data flow

```
URL
 |
 v
fetch_page.py ------> HTML, every redirect re-checked before it is requested
 |                     (blocks private addresses, non-http schemes)
 v
capture.py ---------> raw.html, page.html, elements.json, screenshots, speed.json
 |
 +--> parse_cro.py -> CTAs, forms, trust signals, tracking, headings, schema
 +--> tracking_audit.py -> what really fires, duplicates, consent, access to ask for
 +--> test_readiness.py -> verdict, sample size, minimum detectable lift by duration
 |
 v
agents + skeptic --> findings, scores, priority
 |
 v
results_hub.py ----> results.html (internal) or results.html (--public-teardown)
```

## SSRF prevention

Every script that makes an outbound request refuses private and reserved addresses:

1. Parse the hostname, resolve it, and check every resolved address against the blocked
   network list in `BLOCKED_NETWORKS`.
2. Refuse non-http(s) schemes outright, including `file://`, `ftp://`, `gopher://` and
   `javascript:`.
3. Follow redirects by hand, re-checking each hop before it is requested, up to
   `MAX_REDIRECTS`.
4. Pin the connection to the address that was checked, so DNS cannot change between the
   check and the request.
5. In browser mode, abort any request (page, redirect, subresource) to a private address.

`scripts/formal_safety_proof.py` proves this boundary exhaustively: every boundary address
of every blocked range, IPv4-mapped IPv6, non-http schemes, and redirect chains that try to
reach a private host.

## Public teardown safety

`results_hub.py --public-teardown` produces the page you can share outside the team:

- run-folder links are dropped, so nothing points at a local `.md`, `.json` or `.txt`;
- three tagged book-a-teardown lines are added, each with its own slot tag;
- the finished HTML is scanned for internal URLs, local paths, raw file links, loopback and
  private addresses, and blocked client names;
- a single hit raises, and the command exits non-zero without writing the file.

The scan is fail-closed: it runs on the finished page, after every other step. Blocked
client names ship as SHA-256 digests, so the pack can recognise a name it must never print
without printing it.

## Evidence database

`skills/cro/evidence/` holds published A/B tests as JSON, each with a source URL and a
verification status. `evidence.py` validates, searches, verifies and regenerates the catalog.
Answers about which test will win start from the base rate and cite this catalog, never from
memory.
