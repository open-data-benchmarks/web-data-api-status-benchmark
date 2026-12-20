#!/usr/bin/env python3
"""Zero-auth reproducible status & /terms live probe for vendor_benchmark_81.csv.

Usage:
  python3 probe_vendor_status_csv.py --csv vendor_benchmark_81.csv --limit 15
  python3 probe_vendor_status_csv.py --csv vendor_benchmark_81.csv --check-terms --json
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import json
import time
import urllib.error
import urllib.request
from pathlib import Path


def probe_url(url: str, timeout: int = 10) -> dict[str, object]:
    if not url:
        return {"url": "", "http_status": None, "latency_ms": None, "error": "empty"}
    t0 = time.monotonic()
    req = urllib.request.Request(url, headers={"User-Agent": "OpenStatusBenchmark/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            _ = resp.read(2048)
            return {
                "url": url,
                "http_status": int(resp.status),
                "latency_ms": round((time.monotonic() - t0) * 1000, 1),
                "error": None,
            }
    except urllib.error.HTTPError as exc:
        return {
            "url": url,
            "http_status": int(exc.code),
            "latency_ms": round((time.monotonic() - t0) * 1000, 1),
            "error": f"HTTP {exc.code}",
        }
    except Exception as exc:
        return {
            "url": url,
            "http_status": None,
            "latency_ms": round((time.monotonic() - t0) * 1000, 1),
            "error": str(exc)[:120],
        }


def check_row(row: dict[str, str], check_terms: bool = False) -> dict[str, object]:
    st = probe_url(row.get("status_url", ""))
    out = {
        "vendor_key": row.get("vendor_key", ""),
        "recorded_state": row.get("state", ""),
        "status_probe": st,
    }
    if check_terms and row.get("domain"):
        out["terms_probe"] = probe_url(f"https://{row['domain']}/terms")
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Re-verify vendor benchmark CSV endpoints locally (zero auth).")
    ap.add_argument("--csv", type=Path, default=Path(__file__).with_name("vendor_benchmark_81.csv"))
    ap.add_argument("--limit", type=int, default=20, help="Max vendors to probe (0 = all).")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--check-terms", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    with args.csv.open("r", encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    target = rows if args.limit <= 0 else rows[: args.limit]
    with cf.ThreadPoolExecutor(max_workers=args.workers) as pool:
        results = list(pool.map(lambda r: check_row(r, check_terms=args.check_terms), target))

    if args.json:
        print(json.dumps({"probed": len(results), "results": results}, ensure_ascii=False, indent=2))
    else:
        for item in results:
            sp = item["status_probe"]
            print(f"{item['vendor_key']:14s} recorded={item['recorded_state']:11s} live={sp['http_status']} ({sp['latency_ms']}ms)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
