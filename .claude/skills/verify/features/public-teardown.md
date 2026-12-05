# Journey: public teardown

Proves the shareable results page carries the attribution links and refuses to publish a page
that leaks anything private.

## Setup

```bash
T="$(mktemp -d)"; export HOME="$T"
bash install.sh
C="$T/.claude/skills/cro/scripts/cro-py"
W="$T/run"; mkdir -p "$W/pages/home" "$W/findings"
```

Write `$W/results-notes.json` with a title, an overall verdict, an `audit` result and a
`readiness` result, plus `$W/readiness.txt` holding a `Verdict:` line and
`$W/pages/home/speed.json` so the speed run appears. Then:

## Drive the internal page

```bash
"$C" results_hub.py "$W"
grep -c "Files in the run folder" "$W/results.html"
```

The internal page must link the run files, so the count must be at least 1.

## Drive the public page

```bash
"$C" results_hub.py "$W" --public-teardown -o "$T/public.html"
grep -c "Files in the run folder" "$T/public.html"
grep -o "src=claude-cro-[a-z]*" "$T/public.html" | sort -u
grep -c "metadata\[src\]=claude-cro-" "$T/public.html"
```

Pass criteria:

- the first count is 0 and `grep` exits non-zero, because no run-folder line survives;
- no `href` in the page ends in `.md`, `.json` or `.txt`;
- the slot list is exactly `claude-cro-critical`, `claude-cro-footer` and
  `claude-cro-readiness`;
- `metadata[src]=` appears for each slot, so the link carries both tags.

## Prove the guard fails closed

```bash
python3 - "$W" <<'PY'
import json, sys
from pathlib import Path
p = Path(sys.argv[1]) / "results-notes.json"
n = json.loads(p.read_text())
n["audit"]["found"] = ["Sign in at /CA/Admin/EditableContent", "Host answers on 127.0.0.1"]
p.write_text(json.dumps(n))
PY
"$C" results_hub.py "$W" --public-teardown -o "$T/unsafe.html"; echo "exit=$?"
test -f "$T/unsafe.html" && echo "LEAK WRITTEN" || echo "nothing written"
```

Expect a non-zero exit, one line per violation, and `nothing written`. Repeating the run with
the note removed must succeed again, which proves the refusal came from the content and not
from a broken command.

## Regression bar

If any leak category stops being refused, `python scripts/formal_safety_proof.py` fails. Run it
before believing this journey.
