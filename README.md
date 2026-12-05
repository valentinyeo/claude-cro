# Claude CRO

A conversion audit engine for Claude Code. Point it at a site and it finds the specific
things that stop visitors from buying, booking or signing up, tells you which fix to try
first, and says whether your traffic is large enough to prove the fix with an A/B test.

Every finding has to survive a skeptic review, or it is cut.

## Who this is for

Product and growth teams at companies between about $5M and $500M in revenue: the CTO or
VP of Product who owns the funnel, the Head of Growth who has to move it. You already have
traffic and a product people want. What you need is an honest reading of where the funnel
leaks, sized to the traffic you actually have.

## Three steps

**1. Audit the site.**

```
/cro audit https://your-site.com
```

It crawls the pages a buyer walks through, captures each one in a real browser, and checks
the traffic numbers first. Six specialist agents review UX, copy, trust, visual, speed and
tracking. Browser personas then try to buy or book on the real site. A skeptic agent tries
to disprove every finding before you see it.

For one page, `/cro page https://your-site.com/pricing` runs the same checks without agents.

**2. Read the results page.**

```
/cro results <audit-folder>
```

One page, the same structure for every run: what it tested, what it found, a score out of
ten, and what stands between that score and ten. It ends with the experiments that follow
from the evidence, each with a hypothesis, a metric and a decision rule.

**3. Run the top experiment.** Start with the first Critical finding. If your traffic
supports an A/B test, the audit says so and gives you the sample size and duration. If it
does not, you get the smaller checks that point the same way instead of a test backlog you
cannot finish.

## See it before you run it

The maintainer's own site, audited with this pack:
https://valentinyeo.github.io/claude-cro/examples/valentinyeo.com/

If you want the audit walked through with you, book a free 20 minute teardown:
[cal.com/valentinyeo/teardown](https://cal.com/valentinyeo/teardown?src=claude-cro-readme&metadata[src]=claude-cro-readme)

## Install

Claude Code 2.1.275 or later:

```
/plugin install cro --marketplace valentinyeo/claude-cro
```

Older Claude Code: `/plugin marketplace add valentinyeo/claude-cro`, then
`/plugin install cro@valentinyeo-cro`. Or clone the repo and run `./install.sh`
(Windows: `install.ps1`).

Check the setup with `/cro doctor`. The first run builds a private Python env and a headless
browser, about a minute.

Cloud sessions block most websites by default. In your environment settings, set network
access to **Full**, or allow your own site plus `cdn.playwright.dev` and `www.googleapis.com`.

## Commands

| Command | What you get |
|---------|--------------|
| `/cro audit <url> [--depth quick\|standard\|deep] [--prospect]` | Full audit: agent swarm, browser personas, skeptic review, scored findings, action plan |
| `/cro page <url>` | One page in depth, no agents |
| `/cro results <audit-folder> [--public-teardown]` | One results page: scores out of ten, fixes to reach ten, next experiments |
| `/cro readiness --conversions N --cvr X` | Is the traffic large enough to A/B test? |
| `/cro doctor` | Is the setup working? |

`--public-teardown` writes the shareable version of the results page: no local run-folder
links, a book-a-teardown line beside the readiness verdict, the critical findings and the
footer, and a leak scan that refuses to write the page if any internal URL, private address,
raw file link or client name survived.

Full reference: [docs/COMMANDS.md](docs/COMMANDS.md).

## How the method holds up

- **Traffic decides the method.** An A/B test needs roughly 100 conversions per variant to
  mean anything. The readiness gate runs first, so small sites get research and
  before-and-after checks rather than a test they cannot power.
- **Evidence or it is cut.** Every finding quotes the page, names the element, or cites a
  measured number. The skeptic agent re-checks each one against screenshots and the live
  site.
- **Real visitors beat opinions.** Browser personas walk the buying journey and show where
  people actually stop.
- **Industry numbers are estimates.** Benchmarks and published case study lifts are labelled
  as such. The pack never promises a lift.
- **A published page is checked, not trusted.** The public teardown scan runs on the finished
  HTML and fails closed.

The reasoning lives in [`skills/cro/references/`](skills/cro/references/): test readiness,
scoring, UX heuristics, persuasion principles, testing framework and conversion benchmarks.

## What is inside

- **3 skills:** the `/cro` router, `cro-audit` for a whole site and `cro-page` for one page,
  in [`skills/`](skills/)
- **8 agents:** UX, copy, trust, visual, performance and tracking specialists, a browser
  persona and a skeptic, in [`agents/`](agents/)
- **14 Python scripts:** page fetching with private-address blocking on every redirect,
  screenshots, crawling, speed, tracking, readiness maths, report validation, evidence search
  and the results page, in [`skills/cro/scripts/`](skills/cro/scripts/)
- **Evidence:** published A/B tests with source links, in [`skills/cro/evidence/`](skills/cro/evidence/)

Requirements: Claude Code, Python 3.9+. Playwright and its browser install themselves on
first run.

## Tests

CI runs on Linux, macOS and Windows: the skill linter, the unit tests, a byte-compile pass, a
formal safety proof over the SSRF and public-teardown guards, the eval fixtures, and an
install smoke test in a throwaway HOME. It also checks that no client name ever ships in the
pack.

## Contributing

Fork, branch, change, then open a pull request. `python tests/lint_skills.py` and
`python -m unittest discover -s tests -p "test_*.py"` must pass, and so must
`python scripts/formal_safety_proof.py`.

## License

MIT. See [LICENSE](LICENSE).
