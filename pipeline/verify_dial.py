#!/usr/bin/env python3
"""Real-dial verification of classified candidates - the decisive step.

Principle: a landing host accepts a raw TLS stream addressed by SNI.
So, from any machine with direct internet access, open TLS to
<candidate>:443 while resolving a Cloudflare-fronted hostname to the
candidate itself, and read that hostname's /cdn-cgi/trace page.

PASS iff ALL of these hold:
  - the trace responds at all (host is alive and speaks this protocol),
  - trace field  ip  == the candidate IP itself
      (the exit is the landing host in person, not a fallback),
  - trace field  loc == the country you classified the candidate under.
Anything else is FAIL, with a reason: timeout / tls_fail / conn_refused /
empty_reply / exit_mismatch / loc_mismatch. A fail is a fail - it is
never relabelled, averaged away, or carried as "probably fine".

A PASS is the end of the public method in this pack: you now hold a
verified borrowed exit candidate ("a code").

Honest nature, restated: the landing host is a stranger's machine from
a public pool. Zero control, may go offline at any moment, may rotate.
Re-dial before you rely on it; yesterday's PASS proves nothing today.

Usage:
  python3 verify_dial.py --in candidates-classified.json --out verified.jsonl
Resumable: results append to the JSONL immediately; reruns skip IPs
already recorded.
"""
import argparse, json, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor

FAIL = {6: "dns_fail", 7: "conn_refused", 28: "timeout", 35: "tls_fail",
        52: "empty_reply", 56: "recv_fail", 60: "cert_fail"}
lock = threading.Lock()

def probe(cand, sni_host):
    ip = cand["ip"]
    r = subprocess.run(["curl", "-s", "--max-time", "10",
                        "--resolve", f"{sni_host}:443:{ip}",
                        f"https://{sni_host}/cdn-cgi/trace"],
                       capture_output=True, text=True)
    kv = dict(l.split("=", 1) for l in r.stdout.splitlines() if "=" in l)
    rec = {"ip": ip, "country": cand.get("country"), "isp": cand.get("isp"),
           "as": cand.get("as"), "hosting": cand.get("hosting"),
           "proxy": cand.get("proxy"), "src": cand.get("src"),
           "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z")}
    exit_ip, loc = kv.get("ip"), kv.get("loc")
    if exit_ip == ip and loc == cand.get("country"):
        rec.update(verdict="pass", exit_ip=exit_ip, loc=loc)
    elif exit_ip == ip:
        rec.update(verdict="fail", reason="loc_mismatch", exit_ip=exit_ip, loc=loc)
    elif exit_ip:
        rec.update(verdict="fail", reason="exit_mismatch", exit_ip=exit_ip, loc=loc)
    else:
        rec.update(verdict="fail", reason=FAIL.get(r.returncode, f"curl_exit_{r.returncode}"))
    return rec

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sni-host", default="cloudflare.com")
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()

    data = json.load(open(args.inp, encoding="utf-8"))
    cands = data["consumer_candidates"] if isinstance(data, dict) else data
    done = {}
    try:
        for line in open(args.out, encoding="utf-8"):
            if line.strip():
                rec = json.loads(line); done[rec["ip"]] = rec
    except FileNotFoundError:
        pass
    todo = [c for c in cands if c["ip"] not in done]
    print(f"total={len(cands)} already_done={len(done)} todo={len(todo)}", flush=True)

    out = open(args.out, "a", encoding="utf-8")
    def work(c):
        rec = probe(c, args.sni_host)
        with lock:
            out.write(json.dumps(rec, ensure_ascii=False) + "\n"); out.flush()
        return rec
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        list(ex.map(work, todo))
    out.close()

    allrecs = [json.loads(l) for l in open(args.out, encoding="utf-8") if l.strip()]
    passed = [r for r in allrecs if r["verdict"] == "pass"]
    print(json.dumps({"records": len(allrecs), "pass": len(passed),
                      "fail": len(allrecs) - len(passed)}, ensure_ascii=False))
    for r in passed:
        print(f"PASS {r['ip']} loc={r.get('loc')} isp={r.get('isp')} as={r.get('as')}")
    print("status: a PASS is a verified borrowed exit candidate. "
          "It is a stranger's machine; it can vanish at any time.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
