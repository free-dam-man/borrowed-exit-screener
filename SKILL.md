---
name: borrowed-exit-screener
description: Screen a public ProxyIP landing pool down to dial-verified residential exit candidates, then put one verified landing behind a generic door to produce a usable node link. Use when the user wants to reproduce the harvest -> classify -> real-dial verification -> minimal deploy method described in this repository.
---

# Borrowed-Exit Screening

## What this is, honestly

This is a **borrowed exit**, not an owned residential line.

- Public landing pools are mostly datacentre machines. Genuinely
  residential landings exist but are rare.
- A landing host relays a raw TLS stream addressed by SNI, and the
  relayed traffic exits from the host's own address.
- The landing host is a stranger's machine. It can go offline, change
  address, or be replaced by the pool maintainer at any time. You
  control nothing about it.
- Never describe a result to the user as "your own residential IP" or
  anything equivalent, and never promise a residential find before a
  real dial has produced one.

## Method (four steps, in order)

1. **Harvest** — `pipeline/harvest.py`
   Pull landing addresses from public pool sources the user supplies
   (DNS pool families whose A records are landings, and plain-text
   list APIs/files). Dedupe. The script refuses to replace a healthy
   list with a collapsed fetch.
   Output is *unverified candidates*, and must be reported as such.

2. **Classify** — `pipeline/classify.py`
   Batch-query a public IP-intelligence API for ASN/ISP plus
   hosting/proxy flags. A candidate survives only if hosting and proxy
   are both false and the ISP/AS text looks like a consumer access
   network rather than hosting stock.
   Classification is a screen, not proof. Report counts as
   "candidates", never as finds.

3. **Verify by real dial** — `pipeline/verify_dial.py`
   For each candidate, open TLS to the candidate on port 443 while
   resolving a Cloudflare-fronted hostname to the candidate itself,
   and read that hostname's `/cdn-cgi/trace`.
   PASS requires all three: a response, trace exit IP equal to the
   candidate itself, and trace location equal to the classified
   country. Anything else is FAIL with its reason recorded.
   A PASS is a verified borrowed exit candidate.

4. **Deploy the minimal door** — `door/`
   Take ONE landing that passed step 3. Fill it into the door's
   configuration yourself (`door/config.example.env` shows the
   shape; the filled values stay private and out of any repository),
   deploy `door/worker.js` on the user's own Cloudflare account,
   and build the single VLESS node link from the door's hostname
   and the user's own UUID, exactly as `door/README.md` shows.
   A verified landing + this generic door = one usable borrowed
   node. That is a code, and that is where this method stops.
   The door is temporary: it serves that one landing for as long as
   the landing lives, with no fallback. Verify the finished node
   through the node itself (204 + exit lookup showing the same
   landing) before reporting it as usable.

## Judgement rules

- A fail is a fail. Never relabel, average away, or carry a failed
  candidate as "probably fine".
- Expect scarcity, and say so before running: most harvests verify
  few or none.
- A PASS is perishable. State, in every report, that the host is a
  stranger's machine and the result must be re-dialled before use.
- Only the Hong Kong worked example in `README.md` may be cited as a
  public case, in the masked form given there. Do not name any other
  region's result.

## Desensitisation gate

Before any document, screenshot, post, or repository derived from a
run leaves the user's machine, apply `DESENSITIZATION-CHECKLIST.md`:
no real landing address, no real exit address in full, no private
infrastructure address of any kind, in any file. If a check fails,
fix it and re-run the check.

## Reporting back

Report, in this order:

1. How many addresses were harvested.
2. How many survived classification (as candidates).
3. How many passed real-dial verification, each with masked exit,
   ISP/AS, and location.
4. For each node built: the door hostname, and the through-the-node
   verification result (204 result, masked exit). Report the node
   link itself only to the user, never in a public output.
5. Anything not verified, stated as not verified.
