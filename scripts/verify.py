#!/usr/bin/env python3
"""
verify.py — reads inscriptions from an `ord` server (or a compatible one) and checks the hash.

For each ID it:
  · downloads the raw content from  <server>/content/<ID>
  · computes its sha256 and its size
  · asks for metadata at           <server>/inscription/<ID>  (Accept: application/json)
  · if you pass --expect FILE, compares the hash with the local file

Usage:
  python3 verify.py <ID> --server http://127.0.0.1:80
  python3 verify.py <ID> --expect ./inscribe/01-preface.md
  python3 verify.py <ID1> <ID2> <ID3> --out ./downloads --json
  python3 verify.py <ID> --server https://ordinals.com     # may fail behind anti-bot

Exit codes:
  0  everything fine (and, with --expect, the hash matches)
  1  a download failed or the hash does not match
  2  usage error
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

UA = "books-on-bitcoin/1.0 (+https://github.com/)"


def request(url: str, accept: str | None = None, attempts: int = 3) -> bytes:
    headers = {"User-Agent": UA}
    if accept:
        headers["Accept"] = accept
    last: Exception | None = None
    for n in range(1, attempts + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as exc:
            # 404 is final: do not retry
            if exc.code == 404:
                raise
            last = exc
        except Exception as exc:  # network, timeout, TLS…
            last = exc
        if n < attempts:
            time.sleep(1.5 * n)
    raise RuntimeError(f"could not read {url}: {last}")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def safe_name(inscription_id: str, content_type: str) -> str:
    ext = {
        "text/markdown": ".md", "text/plain": ".txt", "text/html": ".html",
        "application/pdf": ".pdf", "application/epub+zip": ".epub",
        "image/png": ".png", "image/jpeg": ".jpg", "image/svg+xml": ".svg",
        "application/json": ".json", "audio/mpeg": ".mp3", "video/mp4": ".mp4",
    }.get((content_type or "").split(";")[0].strip(), ".bin")
    return f"{inscription_id}{ext}"


def process(inscription_id: str, server: str, expect: Path | None,
            out: Path | None, as_json: bool) -> tuple[bool, dict]:
    server = server.rstrip("/")
    info: dict = {"id": inscription_id, "server": server}

    # 1) metadata (may not be available: not fatal)
    try:
        raw = request(f"{server}/inscription/{inscription_id}", "application/json")
        meta = json.loads(raw)
        info.update({
            "number": meta.get("number"),
            "content_type": meta.get("content_type"),
            "declared_bytes": meta.get("content_length"),
            "parent": meta.get("parent"),
            "children": meta.get("children"),
            "sat": meta.get("sat"),
            "block": meta.get("genesis_height"),
            "fee": meta.get("genesis_fee"),
        })
    except urllib.error.HTTPError as exc:
        info["metadata_error"] = f"HTTP {exc.code}"
    except Exception as exc:
        info["metadata_error"] = str(exc)

    # 2) content
    try:
        data = request(f"{server}/content/{inscription_id}")
    except Exception as exc:
        info["error"] = str(exc)
        if not as_json:
            print(f"x {inscription_id}: could not download the content ({exc})")
            print("  Check that the server is running and that the ID exists.")
        return False, info

    info["bytes"] = len(data)
    info["sha256"] = sha256(data)

    if out:
        out.mkdir(parents=True, exist_ok=True)
        target = out / safe_name(inscription_id, info.get("content_type", ""))
        target.write_bytes(data)
        info["saved_to"] = str(target)

    ok = True
    if expect:
        if not expect.exists():
            info["error"] = f"no such file: {expect}"
            ok = False
        else:
            local = hashlib.sha256(expect.read_bytes()).hexdigest()
            info["expected_sha256"] = local
            info["matches"] = (local == info["sha256"])
            ok = info["matches"]

    if as_json:
        print(json.dumps(info, ensure_ascii=False, indent=2))
    else:
        print(f"{'ok' if ok else 'FAIL'} {inscription_id}")
        if info.get("number") is not None:
            print(f"   number        : {info['number']}")
        print(f"   type          : {info.get('content_type', 'unknown')}")
        print(f"   bytes         : {info['bytes']:,}"
              + (f"  (declared: {info['declared_bytes']:,})"
                 if info.get("declared_bytes") is not None else ""))
        print(f"   sha256        : {info['sha256']}")
        if info.get("parent"):
            print(f"   parent        : {info['parent']}")
        if info.get("children"):
            print(f"   children      : {len(info['children'])}")
        if info.get("block") is not None:
            print(f"   block         : {info['block']}")
        if info.get("fee") is not None:
            print(f"   fee           : {info['fee']:,} sats")
        if info.get("saved_to"):
            print(f"   saved to      : {info['saved_to']}")
        if expect:
            print(f"   expected hash : {info.get('expected_sha256')}")
            print(f"   matches       : {'yes' if info.get('matches') else 'NO'}")
        if info.get("metadata_error"):
            print(f"   (metadata unavailable: {info['metadata_error']})")

    return ok, info


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Reads and verifies Ordinals inscriptions from an ord server.")
    ap.add_argument("ids", nargs="+", help="one or more inscription IDs (txidi0)")
    ap.add_argument("--server", default="http://127.0.0.1:80",
                    help="ord or compatible server (default http://127.0.0.1:80)")
    ap.add_argument("--expect", "--expected", type=Path, default=None, dest="expect",
                    help="local file whose sha256 must match (single ID)")
    ap.add_argument("--out", type=Path, default=None,
                    help="folder where downloaded content is saved")
    ap.add_argument("--json", action="store_true", dest="as_json",
                    help="JSON output")
    args = ap.parse_args()

    if args.expect and len(args.ids) > 1:
        print("ERROR: --expect only makes sense with a single ID", file=sys.stderr)
        return 2

    failures = 0
    for i, inscription_id in enumerate(args.ids):
        ok, _ = process(inscription_id, args.server, args.expect, args.out, args.as_json)
        failures += 0 if ok else 1
        if i < len(args.ids) - 1 and not args.as_json:
            print()
    return 0 if failures == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
