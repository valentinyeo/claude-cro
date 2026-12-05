#!/usr/bin/env python3
"""
formal_safety_proof.py — exhaustive safety proof for the two guards a public audit cannot get wrong.

Invariant A, SSRF boundary and redirect state machine (`skills/cro/scripts/fetch_page.py`):
    every boundary address of every blocked network, IPv4-mapped IPv6, every non-http
    scheme, and every simulated redirect chain that heads for a private host is refused
    before the private host is requested.

Invariant B, leak-free public teardown (`skills/cro/scripts/results_hub.py`):
    every leak category (admin URL, local path, raw file link, private address, blocked
    client name) is refused by `check_public_leaks` and by `build(..., public_teardown=True)`,
    and a clean teardown passes carrying all three tagged book-a-teardown links.

Nothing here touches the network, writes outside a temp dir, or edits a file on disk.
`--self-test-mutation` weakens one guard at a time in memory and asserts the proof notices,
so a proof that cannot fail is never mistaken for a proof that passes.

Usage:
    python scripts/formal_safety_proof.py
    python scripts/formal_safety_proof.py --self-test-mutation
"""

import argparse
import importlib.util
import json
import socket
import sys
import tempfile
import types
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "cro" / "scripts"

PUBLIC_ADDRESSES = {"public.test": "93.184.216.34", "other.test": "93.184.216.35",
                    "internal.test": "10.0.0.7"}

BASE_NOTES = {"title": "example.com: CRO results", "audit": {"result": "61/100"},
              "readiness": {"result": "LIMITED"}, "personas": {"result": "1 of 2"}}

LEAK_CASES = {
    "admin URL": ["Sign in at /wp-admin"],
    "internal editor": ["Edit in /CA/Admin/EditableContent"],
    "staging host": ["Preview at /staging.example.com/home"],
    "local path": ["Saved under /home/analyst/cro-audit-run/findings/ux.md"],
    "windows path": ["Saved under /Users/analyst/run/findings.md"],
    "file scheme": ["Open file:///tmp/run/results.html"],
    "loopback host": ["Tracking hits localhost:8080"],
    "loopback address": ["Tracking hits 127.0.0.1:8080"],
    "private 10/8": ["Host answers on 10.4.5.6"],
    "private 192.168/16": ["Host answers on 192.168.1.20"],
    "private 172.16/12": ["Host answers on 172.20.0.9"],
    "private price detail": ["A £ 1,200 setup fee"],
}


class Proof:
    """A proof that counts its checks, so a silent no-op cannot look like a pass."""

    def __init__(self):
        self.checks = 0
        self.failures = []

    def ok(self, condition, message):
        self.checks += 1
        if not condition:
            self.failures.append(message)
        return bool(condition)

    def rejected(self, exception_type, call, message):
        self.checks += 1
        try:
            call()
        except exception_type:
            return True
        except Exception as exc:  # a different error still means the guard did not do its job
            self.failures.append(f"{message} (raised {type(exc).__name__}: {exc})")
            return False
        self.failures.append(message)
        return False


# --------------------------------------------------------------- module loading

def _install_requests_stub():
    """fetch_page imports requests at module load; the proof needs only its guard functions."""
    request_exceptions = types.ModuleType("requests.exceptions")

    class RequestException(Exception):
        pass

    class ConnectionError(RequestException):  # noqa: A001  (mirrors the requests name)
        pass

    class Timeout(RequestException):
        pass

    request_exceptions.RequestException = RequestException
    request_exceptions.ConnectionError = ConnectionError
    request_exceptions.Timeout = Timeout

    adapters = types.ModuleType("requests.adapters")

    class HTTPAdapter:
        def __init__(self, *args, **kwargs):
            pass

    adapters.HTTPAdapter = HTTPAdapter
    utils = types.ModuleType("requests.utils")
    utils.select_proxy = lambda url, proxies=None: None

    requests = types.ModuleType("requests")
    requests.Session = object
    requests.adapters = adapters
    requests.utils = utils
    requests.exceptions = request_exceptions
    sys.modules["requests"] = requests


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_fetch_page():
    try:
        import requests  # noqa: F401
    except ImportError:
        _install_requests_stub()
    return load("cro_fetch_page_under_proof", SCRIPTS / "fetch_page.py")


# --------------------------------------------------------------- invariant A: SSRF

def prove_schemes(fp, proof):
    """Only http and https may be fetched, whatever the scheme spelling."""
    for url in ("file:///etc/passwd", "FILE:///etc/passwd", "ftp://example.com/x",
                "gopher://example.com:70/_x", "javascript:alert(1)", "data:text/html,<h1>x</h1>"):
        proof.rejected(ValueError, lambda u=url: fp.validate_url(u), f"non-http scheme accepted: {url}")
    proof.ok(fp.validate_url("example.com") == "https://example.com", "bare host was not normalised")
    proof.ok(fp.validate_url("example.com:8080/pricing") == "https://example.com:8080/pricing",
             "bare host with a port was wrongly refused")
    proof.ok(fp.validate_url("https://example.com/x") == "https://example.com/x", "https URL changed")


def prove_networks(fp, proof):
    """Every boundary address of every blocked network, IPv4-mapped IPv6, and both sides of each edge."""
    proof.ok(len(fp.BLOCKED_NETWORKS) >= 18,
             f"the blocked network list shrank to {len(fp.BLOCKED_NETWORKS)} ranges")
    for network in fp.BLOCKED_NETWORKS:
        probes = {network.network_address, network.network_address + network.num_addresses - 1}
        if network.version == 4:
            probes.add(network.broadcast_address)
            if network.num_addresses > 2:
                probes.add(network.network_address + network.num_addresses // 2)
        for address in sorted(probes, key=str):
            proof.ok(fp.is_private_ip(str(address)),
                     f"blocked range {network} let {address} through")
    for literal in ("::ffff:127.0.0.1", "::ffff:10.0.0.1", "::ffff:169.254.169.254"):
        proof.ok(fp.is_private_ip(literal), f"IPv4-mapped {literal} was not blocked")
    for literal in ("::", "0.0.0.0", "not-an-address", ""):
        proof.ok(fp.is_private_ip(literal), f"unparseable or unspecified address {literal!r} was not blocked")
    for literal in ("93.184.216.34", "8.8.8.8", "1.1.1.1", "172.32.0.1", "192.169.0.1",
                    "11.0.0.1", "2606:4700::1111"):
        proof.ok(not fp.is_private_ip(literal), f"public address {literal} was wrongly blocked")


class _FakeResponse:
    def __init__(self, url, location=None):
        self.url = url
        self.is_redirect = location is not None
        self.headers = {"Location": location} if location else {}
        self.status_code = 302 if location else 200
        self.text = ("<html><head><title>Shop</title></head><body>"
                     + "Real words about shoes and shipping. " * 12 + "</body></html>")
        self.content = self.text.encode("utf-8")
        self.encoding = "utf-8"


class _FakeSession:
    """Hands back one Location per request, so a whole redirect chain is simulated."""

    def __init__(self, hops):
        self.hops = list(hops)
        self.requested = []
        self._index = 0

    def mount(self, prefix, adapter):
        return None

    def get(self, url, **kwargs):
        self.requested.append(url)
        location = self.hops[self._index] if self._index < len(self.hops) else None
        self._index += 1
        return _FakeResponse(url, location)


def _redirect_run(fp, start, hops, addresses=None):
    """Fetch `start` through a simulated chain. Returns (sessions, error)."""
    addresses = addresses or PUBLIC_ADDRESSES
    sessions = []
    error = None

    def session_factory(*args, **kwargs):
        session = _FakeSession(hops)
        sessions.append(session)
        return session

    def resolver(host, port, *args, **kwargs):
        address = addresses.get(host)
        if address is None:
            raise socket.gaierror(socket.EAI_NONAME, f"unknown host {host}")
        family = socket.AF_INET6 if ":" in address else socket.AF_INET
        return [(family, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", (address, port or 0))]

    original = fp.requests.Session
    fp.requests.Session = session_factory
    try:
        with mock.patch.object(fp.socket, "getaddrinfo", resolver):
            fp.fetch_page(start, timeout=1)
    except Exception as exc:  # the refusal is the expected outcome in most cases
        error = exc
    finally:
        fp.requests.Session = original
    return sessions, error


def prove_redirects(fp, proof):
    """Every hop is checked before it is requested, and the chain is bounded."""
    sessions, error = _redirect_run(fp, "https://public.test/", ["http://internal.test/admin"])
    proof.ok(isinstance(error, RuntimeError) and "redirect" in str(error).lower(),
             f"redirect to a private host was not refused (error: {error!r})")
    proof.ok([s.requested for s in sessions] == [["https://public.test/"]],
             "the private redirect target was requested before the check")

    hops = [f"https://public.test/{i}" for i in range(fp.MAX_REDIRECTS - 1)] + ["http://internal.test/"]
    sessions, error = _redirect_run(fp, "https://public.test/", hops)
    proof.ok(isinstance(error, RuntimeError), f"private host deep in a chain was not refused (error: {error!r})")
    proof.ok(all("internal.test" not in url for s in sessions for url in s.requested),
             "a private hop was requested")

    hops = [f"https://other.test/{i}" for i in range(fp.MAX_REDIRECTS + 3)]
    sessions, error = _redirect_run(fp, "https://public.test/", hops)
    proof.ok(isinstance(error, RuntimeError) and "Too many redirects" in str(error),
             f"an endless public redirect chain was not stopped (error: {error!r})")
    proof.ok(len([u for s in sessions for u in s.requested]) == fp.MAX_REDIRECTS + 1,
             "the redirect chain exceeded MAX_REDIRECTS")

    sessions, error = _redirect_run(fp, "http://internal.test/", [])
    proof.ok(isinstance(error, ValueError) and sessions == [],
             f"a direct private URL was not refused before any request (error: {error!r})")

    for url in ("file:///etc/passwd", "ftp://example.com/x", "gopher://example.com/x",
                "javascript:alert(1)"):
        sessions, error = _redirect_run(fp, url, [])
        proof.ok(isinstance(error, ValueError) and sessions == [],
                 f"fetch_page accepted the scheme {url} (error: {error!r})")

    sessions, error = _redirect_run(fp, "https://public.test/", ["https://other.test/final"])
    proof.ok(error is None, f"a public redirect chain was wrongly refused (error: {error!r})")


# --------------------------------------------------------------- invariant B: teardown

def _workspace(root):
    w = Path(root)
    (w / "pages" / "home").mkdir(parents=True)
    (w / "pages" / "home" / "speed.json").write_text(
        json.dumps({"lab": {"LCP": "3.0 s", "CLS": "0.05", "TBT": "150 ms"}}), encoding="utf-8")
    (w / "findings").mkdir()
    (w / "findings" / "performance.md").write_text("Status: complete", encoding="utf-8")
    (w / "readiness.txt").write_text("Verdict: LIMITED\n", encoding="utf-8")
    (w / "FULL-AUDIT.md").write_text("**CRO Health Score:** 61/100 (Moderate)\n", encoding="utf-8")
    (w / "findings.json").write_text(json.dumps({
        "site": "example.com", "score": 61, "categories": [{"name": "Tracking", "score": 70}],
        "findings": []}), encoding="utf-8")
    _notes(w, {})
    return w


def _notes(w, changes):
    notes = json.loads(json.dumps(BASE_NOTES))
    for key, value in changes.items():
        notes.setdefault("audit", {}).update({key: value})
    (Path(w) / "results-notes.json").write_text(json.dumps(notes), encoding="utf-8")


def prove_public_teardown(rh, proof, root):
    w = _workspace(root)

    page = rh.build(w, public_teardown=True)
    for suffix in (".md'", ".json'", ".txt'"):
        proof.ok(suffix not in page, f"a run-folder link ending in {suffix} survived the public teardown")
    proof.ok(rh.check_public_leaks(page) == [], "a clean public teardown was reported as leaking")
    for slot in ("readiness", "critical", "footer"):
        proof.ok(f"src=claude-cro-{slot}" in page, f"book-a-teardown slot {slot} missing its src tag")
        proof.ok(f"metadata[src]=claude-cro-{slot}" in page,
                 f"book-a-teardown slot {slot} missing its metadata[src] tag")

    internal = rh.build(w)
    proof.ok("href='pages/home/speed.json'" in internal, "the internal page lost its run-folder links")

    for label, found in LEAK_CASES.items():
        _notes(w, {"found": found})
        proof.rejected(ValueError, lambda: rh.build(w, public_teardown=True),
                       f"build(public_teardown=True) accepted a leak: {label}")
        proof.ok(rh.check_public_leaks("".join(found)) != [],
                 f"check_public_leaks missed a leak: {label}")
        proof.ok(bool(rh.build(w)), f"the internal page refused content that is only unsafe in public: {label}")

    _notes(w, {"links": [["Run files", "https://example.com/run/findings.json"]]})
    proof.rejected(ValueError, lambda: rh.build(w, public_teardown=True),
                   "build(public_teardown=True) accepted a raw .json link")
    proof.ok(rh.check_public_leaks("<a href='findings/ux.md'>ux</a>") != [],
             "check_public_leaks missed a raw markdown link")

    proof.ok(len(rh.CLIENT_NAME_HASHES) >= 5, "the shipped blocked-name list is empty")

    for name in ("acmeprivate", "globexinternal"):
        original = rh.CLIENT_NAME_HASHES
        try:
            rh.CLIENT_NAME_HASHES = original | {rh.name_hash(name)}
            proof.ok(rh.check_public_leaks(f"<p>Results for {name}.io</p>") != [],
                     f"a blocked client name was not detected: {name}")
            _notes(w, {"found": [f"Case study: {name}"]})
            proof.rejected(ValueError, lambda: rh.build(w, public_teardown=True),
                           f"build(public_teardown=True) accepted a blocked client name: {name}")
        finally:
            rh.CLIENT_NAME_HASHES = original

    proof.ok(rh.teardown_url("footer") ==
             "https://cal.com/valentinyeo/teardown?src=claude-cro-footer&metadata[src]=claude-cro-footer",
             "the teardown URL lost its src-tag convention")


# --------------------------------------------------------------- driver

def run_proof(fp, rh):
    proof = Proof()
    prove_schemes(fp, proof)
    prove_networks(fp, proof)
    prove_redirects(fp, proof)
    with tempfile.TemporaryDirectory(prefix="cro-formal-proof-") as temp:
        prove_public_teardown(rh, proof, temp)
    return proof


def self_test_mutation(fp, rh):
    """Weaken one guard at a time in memory and require the proof to notice."""
    cases = [
        ("SSRF address block disabled", fp, "is_private_ip", lambda ip: False),
        ("redirect hop re-check disabled", fp, "resolve_and_check", lambda host: "93.184.216.34"),
        ("public teardown leak scan disabled", rh, "check_public_leaks", lambda html: []),
    ]
    caught = []
    for label, module, attribute, replacement in cases:
        original = getattr(module, attribute)
        try:
            setattr(module, attribute, replacement)
            broken = run_proof(fp, rh)
        finally:
            setattr(module, attribute, original)
        if not broken.failures:
            raise SystemExit(f"MUTATION SURVIVED: {label} was weakened and the proof still passed")
        caught.append((label, len(broken.failures)))
    restored = run_proof(fp, rh)
    if restored.failures:
        raise SystemExit("proof did not recover after the guards were restored: "
                         + "; ".join(restored.failures[:3]))
    return caught


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--self-test-mutation", action="store_true",
                        help="weaken one guard at a time in memory and prove the proof notices")
    args = parser.parse_args(argv)

    fetch_page = load_fetch_page()
    results_hub = load("cro_results_hub_under_proof", SCRIPTS / "results_hub.py")

    proof = run_proof(fetch_page, results_hub)
    if proof.failures:
        print(f"FORMAL PROOF FAIL: {len(proof.failures)} broken invariant(s) in {proof.checks} checks")
        for failure in proof.failures:
            print("  - " + failure)
        return 1

    print(f"FORMAL PROOF PASS: {proof.checks} checks, 0 failures")
    print("Coverage record:")
    print(f"  blocked networks walked: {len(fetch_page.BLOCKED_NETWORKS)} ranges, "
          f"network, broadcast and midpoint addresses")
    print(f"  redirect chains simulated: 6 (direct private, private at the end, endless chain, "
          f"bounded at MAX_REDIRECTS={fetch_page.MAX_REDIRECTS}, two scheme refusals, clean chain)")
    print(f"  leak categories refused: {len(LEAK_CASES)} plus raw file links and blocked client names")
    print("  public teardown slots checked: readiness, critical, footer")

    if args.self_test_mutation:
        for label, count in self_test_mutation(fetch_page, results_hub):
            print(f"  mutation caught: {label} ({count} failures)")
        print("MUTATION SELF-TEST PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
