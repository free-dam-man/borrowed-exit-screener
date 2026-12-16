# Borrowed-Exit Screener

Find a genuinely residential exit hiding inside a public landing pool —
with a method you can run yourself, and a standard you do not loosen.

Hand this repository to your Muse and ask it to follow `SKILL.md`.

## The idea, in one paragraph

Public ProxyIP landing pools are mostly datacentre machines. Mixed in,
rarely, are landing hosts that sit on real consumer broadband. A landing
host speaks a simple protocol: it accepts a raw TLS stream addressed by
SNI, and whatever it relays leaves the internet from **its own address**.
So the exit of such a host is the host itself. The whole game is
screening: harvest a pool, throw away the datacentre stock by ASN and
flags, then dial what is left and keep only the hosts that answer in
person. This repository publishes exactly that screening method, with
runnable code, and stops at a dial-verified candidate.

## What this is — and what it is not

- **This is a borrowed exit.** The landing host is a stranger's machine,
  volunteered into a public pool. It is not your server, not your home
  broadband, and not under your control.
- **It can disappear at any time.** If the host goes offline or changes
  address, the exit changes or vanishes with it.
- **Residential exits are rare.** In a pool of hundreds of addresses,
  genuine consumer-broadband landings are a handful at best. Many
  harvests find none. Zero is a normal, honest result.
- **Classification is not proof.** Pool labels and IP databases are a
  first screen only. A candidate counts only after a real dial shows
  the exit is the landing host itself, in the place it was classified
  under.

## The pipeline

```
public pool sources
      |  pipeline/harvest.py      A records / plain-text lists, deduped
      v
candidates-raw.csv
      |  pipeline/classify.py     ASN/ISP + hosting/proxy flags
      v
candidates-classified.json
      |  pipeline/verify_dial.py  SNI direct dial, trace check
      v
verified.jsonl                    PASS = a verified borrowed exit
```

Run it:

```bash
cd pipeline
cp sources.example.txt sources.txt   # your own public sources
python3 harvest.py     --sources sources.txt --out candidates-raw.csv
python3 classify.py    --in candidates-raw.csv --out candidates-classified.json
python3 verify_dial.py --in candidates-classified.json --out verified.jsonl
```

Requirements: Python 3 and `curl`. No accounts, no keys, no server.
Details and judgement standards: `pipeline/README.md`.

## Worked example: Hong Kong (the only public case)

In the author's testing, one Hong Kong candidate survived all three
steps: consumer broadband classification with hosting/proxy flags clear,
and repeated dials where the exit was the landing host itself, located
in Hong Kong. Its real address is not published here, and no other
region's result is published, by design.

Note what the example does **not** show: that the same host will still
exit residentially tomorrow. Borrowed exits are re-verified, not assumed.

## Contents

| File | Purpose |
|---|---|
| `SKILL.md` | The Muse skill: run the pipeline, judge the results, report honestly. |
| `pipeline/harvest.py` | Harvest public pool sources into a deduped candidate list. |
| `pipeline/sources.example.txt` | Example public sources. Bring your own. |
| `pipeline/classify.py` | Batch classification via a public IP-intelligence API. |
| `pipeline/verify_dial.py` | Real-dial verification. The decisive step. |
| `pipeline/README.md` | Pipeline details and judgement standards. |
| `DESENSITIZATION-CHECKLIST.md` | Run this before publishing anything derived from this repo. |

## Risks

- **Scarcity risk:** you may screen thousands of addresses and verify
  none. That is the method working, not failing.
- **Exit risk:** a verified host rotates, degrades, or disappears
  without notice. Re-dial before you rely on it.
- **Disclosure risk:** publishing a real landing address burns it for
  everyone using it. Keep real values private; run the checklist in
  this repo before sharing anything derived from it.
- **No guarantees:** this repo describes a mechanism and a verification
  method. It does not guarantee that any reader will find a residential
  exit in a public pool, or how long one will last.

---

Pinning and upkeep are a different matter, and are not covered here.
