# Screening pipeline: from a public pool to a verified borrowed exit

This is the complete public method, in three runnable steps. It stops
exactly where it says it stops: at a dial-verified candidate.

```
public pool sources
      |  harvest.py      pull A records / plain-text lists, dedupe
      v
candidates-raw.csv        (unverified addresses, mostly datacentre)
      |  classify.py     ip-api batch: ASN/ISP + hosting/proxy flags
      v
candidates-classified.json (rare consumer-access candidates)
      |  verify_dial.py  SNI direct dial, trace check
      v
verified.jsonl            (PASS = exit is the landing host in person,
                           loc matches classification)
```

## Run it

```bash
cd pipeline
cp sources.example.txt sources.txt      # edit: your own public sources
python3 harvest.py  --sources sources.txt --out candidates-raw.csv
python3 classify.py --in candidates-raw.csv --out candidates-classified.json
python3 verify_dial.py --in candidates-classified.json --out verified.jsonl
```

Requirements: Python 3, `curl`. No accounts, no keys, no server.

## Judgement standards (do not loosen them)

- Classification alone proves nothing. Flags can be wrong, stale, or
  gamed. Only a real dial decides.
- A dial PASS requires all three: response received, exit IP equals
  the candidate itself, location matches the classification.
- Expect scarcity. In a public pool of hundreds of addresses, genuine
  consumer-broadband landings are a handful at best, and many harvests
  find none. Zero is a normal, honest result.
- A PASS is perishable. The landing is a stranger's machine in a
  public pool: no control, no notice, no SLA. Re-dial before use.

## Worked example: Hong Kong (the only public case)

One Hong Kong candidate survived all three steps in the author's
testing: consumer broadband classification with hosting/proxy flags
clear, and repeated dials where the exit was the landing host itself
with `loc` matching Hong Kong. Its real address is not published here,
and no other region's result is published, by design. See the main
README for the honest framing of what a borrowed exit is and is not.

