#!/usr/bin/env python3
"""Classify harvested candidates with a public IP-intelligence batch API.

Method (the whole screening standard, nothing hidden):
  For every candidate IP, query ip-api.com/batch (public, no key) with
  fields: query,status,countryCode,isp,as,hosting,mobile,proxy.
  A candidate survives this stage only if ALL of these hold:
    - hosting == false
    - proxy   == false
    - the ISP / AS text looks like a consumer access provider, judged by
      generic access-network words (broadband, fibre/fiber, cable,
      telecommunications, communications, mobile, residential, home)
      and NOT by any hosting/cloud/datacentre word.
  Classification is a *screen*, not proof. A classified candidate is
  still not an exit until verify_dial.py passes it. In real runs the
  overwhelming majority of a public pool is datacentre stock and is
  discarded here; genuine consumer candidates are rare.

Usage:
  python3 classify.py --in candidates-raw.csv --out candidates-classified.json
"""
import argparse, csv, json, re, sys, urllib.request

DATACENTRE_WORDS = re.compile(
    r"hosting|datacenter|data center|cloud|server|vps|dedicated|colo|web hosting", re.I)
CONSUMER_WORDS = re.compile(
    r"broadband|fibre|fiber|cable|telecommunications|communications|mobile|"
    r"residential|home internet|access provider|internet service", re.I)

def batch_lookup(ips):
    payload = json.dumps([{"query": ip,
                           "fields": "query,status,countryCode,isp,as,hosting,mobile,proxy"}
                          for ip in ips]).encode()
    req = urllib.request.Request("http://ip-api.com/batch", data=payload,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    entries = {}
    for row in csv.reader(open(args.inp, encoding="utf-8")):
        if len(row) >= 2 and re.fullmatch(r"(?:\d{1,3}\.){3}\d{1,3}", row[1].strip()):
            entries.setdefault(row[1].strip(), set()).add(row[0].strip())

    ips = sorted(entries)
    results, candidates = [], []
    for i in range(0, len(ips), 100):
        for item in batch_lookup(ips[i:i+100]):
            ip = item.get("query")
            if not ip:
                continue
            rec = {"ip": ip, "src": sorted(entries.get(ip, [])),
                   "country": item.get("countryCode", ""), "isp": item.get("isp", ""),
                   "as": item.get("as", ""), "hosting": bool(item.get("hosting")),
                   "mobile": bool(item.get("mobile")), "proxy": bool(item.get("proxy"))}
            results.append(rec)
            text = f"{rec['isp']} {rec['as']}"
            if (not rec["hosting"] and not rec["proxy"]
                    and CONSUMER_WORDS.search(text) and not DATACENTRE_WORDS.search(text)):
                candidates.append(rec)
        print(f"batch {i//100}: cumulative candidates {len(candidates)}", file=sys.stderr)

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"classified": results, "consumer_candidates": candidates},
                  f, indent=1, ensure_ascii=False)
    print(f"classified {len(results)}; consumer candidates {len(candidates)} -> {args.out}")
    print("status: candidates only. Dial verification is the next and decisive step.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
