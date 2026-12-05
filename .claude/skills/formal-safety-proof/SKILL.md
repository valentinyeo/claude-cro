---
name: formal-safety-proof
description: >
  Exhaustive, deterministic safety proof for the two guards a public audit cannot
  get wrong: the SSRF boundary and redirect state machine in the page fetcher, and
  the leak-free public teardown in the results page. Use before shipping a change
  to fetch_page.py, results_hub.py, the blocked network list or the teardown
  scan, and when a ticket claims a public page is safe to share.
---

# Formal safety proof

## Scope

Two invariants, both at a trust boundary, both expensive to get wrong once a page is public:

- **A, SSRF boundary and redirect state machine**, in `skills/cro/scripts/fetch_page.py`.
  Every boundary address of every blocked network, IPv4-mapped IPv6, every non-http scheme,
  and every redirect chain that heads for a private host is refused before the private host
  is requested.
- **B, leak-free public teardown**, in `skills/cro/scripts/results_hub.py`. Every leak
  category is refused by the scan and by the builder, and a clean teardown passes carrying
  its three tagged book-a-teardown links.

Sync commit: pending

## Bounds

- Blocked ranges: all 18 networks in `BLOCKED_NETWORKS`, walked at the network address, the
  broadcast address, the last address and the midpoint.
- IPv4-mapped IPv6: `::ffff:127.0.0.1`, `::ffff:10.0.0.1`, `::ffff:169.254.169.254`.
- Schemes: `file:`, `ftp:`, `gopher:`, `javascript:`, `data:`, in lower and upper case.
- Redirects: direct private target, private target at the end of a chain, endless public
  chain bounded by `MAX_REDIRECTS`, and one clean public chain that must still work.
- Leaks: admin and internal URLs, a staging host, local and Windows paths, a `file:` URL,
  loopback hosts and addresses, all three private IPv4 ranges, a private price detail, raw
  `.md` and `.json` links, and blocked client names.
- Address space, traffic shape and browser behaviour are out of scope. The proof covers the
  guards, not the audit quality.

## Coverage record

Every run prints the number of checks, the number of blocked ranges walked, the six redirect
chains, the leak categories refused and the three teardown slots. Paste that block into the
pull request. A check count that drops without a matching code change means coverage was lost.

## How to run

```bash
python scripts/formal_safety_proof.py
python scripts/formal_safety_proof.py --self-test-mutation
```

The first must print `FORMAL PROOF PASS` and exit 0. The second weakens each guard in memory
and must print `MUTATION SELF-TEST PASS`. CI runs both, on every push.

## How to prove it catches a break

`--self-test-mutation` disables `is_private_ip`, then `resolve_and_check`, then
`check_public_leaks`, one at a time, without editing a file on disk. After each mutation the
proof must report failures; if it reports none the script exits non-zero with
`MUTATION SURVIVED`. That is the evidence the proof can fail, which is what makes a pass
worth reading.

To reconfirm by hand: comment out the redirect re-check in `fetch_page.py`, run the proof,
expect failures, then restore the line. The working tree, not the commit, is what the proof
reads.

## Maintaining it

When the code changes, update the model here and rerun. A new blocked range, a new leak
category or a changed `MAX_REDIRECTS` is drift; a failing proof after a refactor is either
drift or a real regression, and the failure text says which invariant broke. Move `Sync
commit` forward to the revision you verified.
