#!/usr/bin/env python3
"""Check IPTV m3u streams: reachable, playlist type, segment fetch.

A stream that responds is not a stream that plays. This tool fetches
the playlist AND its first segment, so dead or scrambled lines show up.

Stdlib only, Python 3.10+.

Usage:
    python3 iptv_check.py list.m3u
    python3 iptv_check.py https://example.com/list.m3u --limit 100
    python3 iptv_check.py list.m3u --out clean.m3u   # keep only OK lines
    python3 iptv_check.py list.m3u --json            # machine-readable
"""
import argparse
import json
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin

UA = {"User-Agent": "Mozilla/5.0 iptv-check/0.2"}


def fetch(url, timeout, limit=65536):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.headers.get_content_type(), r.read(limit)


def parse(text):
    """Return [(name, url, extinf_line)] from m3u text."""
    name, extinf, out = "", "", []
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("#EXTINF"):
            extinf = line
            name = line.rsplit(",", 1)[-1].strip()
        elif line and not line.startswith("#"):
            out.append((name or line[:40], line, extinf))
            name, extinf = "", ""
    return out


def check(item, timeout):
    name, url, extinf = item
    result = {"name": name, "url": url, "extinf": extinf}
    try:
        status, ctype, body = fetch(url, timeout)
    except Exception as e:  # dead line, DNS, TLS, timeout...
        return {**result, "status": "FAIL", "detail": str(e)[:80]}
    text = body.decode("utf-8", "ignore")
    if "#EXTM3U" in text or ".ts" in text or ".m4s" in text:
        segments = [l.strip() for l in text.splitlines()
                    if l.strip() and not l.startswith("#")]
        if not segments:
            return {**result, "status": "WARN", "detail": "playlist empty"}
        try:
            s2, _, b2 = fetch(urljoin(url, segments[0]), timeout, 8192)
            if not b2:
                return {**result, "status": "WARN",
                        "detail": "segment empty (possible scramble)"}
            return {**result, "status": "OK",
                    "detail": f"playlist+segment {s2} {len(b2)}B"}
        except Exception as e:
            return {**result, "status": "WARN",
                    "detail": f"playlist ok, segment fail {str(e)[:60]}"}
    if not body:
        return {**result, "status": "WARN", "detail": "empty response"}
    return {**result, "status": "OK",
            "detail": f"{status} {ctype} {len(body)}B"}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("source", help="m3u file path or http(s) URL")
    ap.add_argument("--limit", type=int, default=20,
                    help="max channels to check (0 = all, default 20)")
    ap.add_argument("--timeout", type=float, default=8,
                    help="per-request timeout seconds (default 8)")
    ap.add_argument("--workers", type=int, default=8,
                    help="parallel checks (default 8)")
    ap.add_argument("--out", metavar="FILE",
                    help="write a cleaned m3u with only OK channels")
    ap.add_argument("--json", action="store_true",
                    help="print results as JSON")
    a = ap.parse_args()

    if a.source.startswith("http"):
        _, _, body = fetch(a.source, a.timeout, 1 << 20)
        text = body.decode("utf-8", "ignore")
    else:
        with open(a.source, encoding="utf-8", errors="ignore") as f:
            text = f.read()

    items = parse(text)
    if a.limit > 0:
        items = items[:a.limit]
    if not items:
        print("No channels found.", file=sys.stderr)
        return 1

    with ThreadPoolExecutor(max_workers=max(1, a.workers)) as pool:
        results = list(pool.map(lambda it: check(it, a.timeout), items))

    ok = [r for r in results if r["status"] == "OK"]
    if a.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(f"{r['status']:4} {r['name'][:30]:30} {r['detail']}")
        print(f"\n{len(ok)}/{len(results)} OK")

    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write("#EXTM3U\n")
            for r in ok:
                f.write((r["extinf"] or f"#EXTINF:-1,{r['name']}") + "\n")
                f.write(r["url"] + "\n")
        print(f"Wrote {len(ok)} OK channels to {a.out}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
