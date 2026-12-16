#!/usr/bin/env python3
"""Harvest landing candidates from public ProxyIP pool sources.

Public sources used as *examples* (bring your own list in sources.txt):
  - DNS pool families: one hostname per region, whose A records are
    landing addresses. Example families named in public projects:
    cmliussss regional subdomains, bestcf regional subdomains.
  - Plain-text list APIs/files: one IP (optionally IP:port or IP#CC)
    per line, e.g. the ipdb "bestproxy" list.

Output: candidates-raw.csv with columns  source_tag,ip
No real landing address is shipped in this file. Everything harvested
is an *unverified candidate* until classify.py and verify_dial.py
have both passed it.

Usage:
  python3 harvest.py --sources sources.example.txt --out candidates-raw.csv
sources file format, one per line:
  dns  <hostname>            <tag>
  list <https://...>         <tag>
Lines starting with # are comments.
"""
import argparse, csv, json, re, sys, urllib.request

IP_RE = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")

def valid_ip(ip):
    try:
        parts = [int(x) for x in ip.split(".")]
        return len(parts) == 4 and all(0 <= p <= 255 for p in parts)
    except ValueError:
        return False

def fetch_dns_a(hostname):
    url = ("https://cloudflare-dns.com/dns-query?name="
           + urllib.parse.quote(hostname) + "&type=A")
    req = urllib.request.Request(url, headers={"accept": "application/dns-json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.load(r)
    return [a["data"] for a in data.get("Answer", []) if a.get("type") == 1]

def fetch_list(url):
    req = urllib.request.Request(url, headers={"User-Agent": "borrowed-exit-harvest/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sources", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--min-lines", type=int, default=20,
                    help="refuse to overwrite output with a collapsed fetch")
    args = ap.parse_args()

    rows = {}
    for line in open(args.sources, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split()
        if len(parts) != 3:
            print(f"skip malformed source line: {line}", file=sys.stderr); continue
        kind, target, tag = parts
        try:
            ips = fetch_dns_a(target) if kind == "dns" else IP_RE.findall(fetch_list(target))
        except Exception as e:
            print(f"source failed ({tag}): {e}", file=sys.stderr); continue
        for ip in ips:
            if valid_ip(ip):
                rows.setdefault(ip, set()).add(tag)

    if len(rows) < args.min_lines:
        print(f"HARVEST GUARD: only {len(rows)} unique IPs (< {args.min_lines}); "
              "not writing output. A collapsed fetch must never replace a healthy list.",
              file=sys.stderr)
        return 1
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        for ip in sorted(rows):
            for tag in sorted(rows[ip]):
                w.writerow([tag, ip])
    print(f"harvested {len(rows)} unique candidate IPs -> {args.out}")
    print("status: ALL entries are unverified candidates, not exits.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
