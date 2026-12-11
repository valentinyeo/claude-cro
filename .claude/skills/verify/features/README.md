# Feature map

One file per user journey the pack claims to support. Each names the exact commands to drive
it and what a correct run looks like. Drive them in a throwaway HOME, in this order.

| Journey | File | The claim it proves |
|---------|------|---------------------|
| Install and health check | `doctor-install.md` | `bash install.sh` puts ten skills and eight agents in place, and the doctor says the env works |
| Audit engine | `audit-engine.md` | `/cro audit` and `/cro page` crawl, capture, read readiness and produce a validated report |
| Public teardown | `public-teardown.md` | `--public-teardown` strips local links, adds three tagged teardown links, and refuses to write a page that leaks |
| Funnel and tracking | `funnel-and-tracking.md` | `/cro funnel` finds the friction between steps and `/cro tracking` reports the pixels that really fire |
| Research and testing | `research-and-testing.md` | `/cro readiness` sizes the test, `/cro research` cites published tests, `/cro test` writes briefs that obey the verdict |
| Wireframe and build-test | `wireframe-and-build-test.md` | `/cro wireframe` renders annotated before and after, `/cro build-test` emits a variant that matches the live DOM, `/cro benchmark` scores two sites on one rubric |
| Formal guards | `../../formal-safety-proof/SKILL.md` | The SSRF boundary and the teardown leak scan hold across every boundary input |

Rules for every journey:

- Run from a clean checkout of the branch under test, with `HOME` pointing at a throwaway dir.
- Never point a run at a site you do not own, and never at a private address.
- A journey passes only when the command output is shown, not inferred. Paste the line.
- Anything that writes files writes them under the throwaway `HOME`.

The repo paths each journey names are real files at the commit the verify skill was last
synced to. `python scripts/formal_safety_proof.py` fails when the guards those paths hold
stop holding.
