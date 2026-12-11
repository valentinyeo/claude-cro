# Journey: funnel and tracking

Proves the two measurement skills still do what their `SKILL.md` promises: `/cro funnel` reads
the steps in order and finds the friction between them, and `/cro tracking` reports the pixels
the browser really requested.

## Setup

```bash
T="$(mktemp -d)"; export HOME="$T"
bash install.sh
C="$T/.claude/skills/cro/scripts/cro-py"
W="$T/run"; mkdir -p "$W"
```

## Drive the funnel

```bash
"$C" analyze_funnel.py https://example.com https://example.com/pricing --json > "$W/funnel.json"
```

Pass criteria:

- `funnel.json` parses, `funnel_steps` equals the number of URLs given, and `funnel_map`
  carries one entry per step in the order given, each with its `step`, `url`, `title`,
  `cta_count`, `form_count`, `nav_links`, `exit_links` and `trust_signals`;
- `transitions` holds one entry per adjacent pair, each with `from_step`, `to_step` and a
  `risk_level`, so a claim can quote the two steps it is about;
- `friction_points` lists the high and critical transitions with their risk factors, and
  `leaks` names the exit links each step offers;
- a single URL is refused with `At least 2 URLs are required`, because a funnel needs two steps.

Then read `skills/cro-funnel/SKILL.md` and confirm the report it describes can be filled from
`funnel.json`: per-step conversion, friction between steps, navigation leaks and the drop-off
step.

## Drive the tracking audit

```bash
"$C" tracking_audit.py https://example.com --out "$W/tracking.json" --md "$W/TRACKING.md" --json > /dev/null
```

Pass criteria:

- `tracking.json` parses and lists the page URLs it loaded in `pages`;
- every entry in `inventory` names the vendor, the IDs found, the page count, the tag loads and
  the hits, so each detected tracker carries its evidence instead of a guess;
- `issues` names each problem with its severity, its detail and the page that showed it;
- `access_requests` lists what to ask the site owner for, including the tags that only fire
  after consent or from a server;
- `TRACKING.md` repeats the same findings in prose, and with no tracker seen it says so plainly;
- with Chromium unavailable the run says so and continues from HTML instead of failing silently.

## Prove the boundary still holds

```bash
if "$C" tracking_audit.py http://127.0.0.1/ > /dev/null 2>&1; then
  echo "private address was not blocked"; exit 1
fi
```

The exit must be non-zero. That guard is never disabled.

## Pass criteria

- the funnel output covers every step given and names its friction observations;
- the tracking output is built from real network requests, not from the raw HTML alone;
- both commands refuse a private address;
- nothing is written outside the throwaway `HOME` and `$W`.
