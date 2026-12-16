# Desensitisation Checklist

Run this over **every** file, screenshot, post, and message derived
from this repository before it leaves your machine. One failed item
blocks publication until it is fixed and the check is re-run.

The sensitive strings themselves are deliberately **not** written in
this checklist; they are described by category so the checklist can be
published without leaking them.

## Values that must never appear

- [ ] No real landing address that was harvested, classified, or dialled.
- [ ] No real exit address in full. Masked forms only: `*.*.*.*`, or at
      most a broad network prefix with the host part removed.
- [ ] No credential, token, or UUID from any live deployment.
- [ ] No address (IP or hostname) of any privately operated server,
      relay, gateway, or subscription host.
- [ ] No live subscription URL, and no screenshot of one.
- [ ] No name, operator, IP, or ASN of any privately operated
      residential line, in any country, in any form — not as an
      example, a comparison, or a hint.

## Places

- [ ] Hong Kong is the only place used as a worked example, and only
      in the masked form given in `README.md`.
- [ ] No other place is named as a tested result — not in a list, not
      in a count, not in a screenshot, not by implication.

## Claims

- [ ] The text says, plainly, that the exit is borrowed from a public
      pool and belongs to a stranger's machine.
- [ ] The text says the exit can rotate or disappear without notice.
- [ ] No wording presents the result as owning a residential IP.
- [ ] Every "verified" claim traces to a recorded real dial: response
      received, exit equal to the landing host itself, location
      matching the classification.

## Mechanical sweep

- [ ] A text search has been run over the whole publication for each
      sensitive category above, and every search returned **zero hits**.
- [ ] Images and screenshots have been visually inspected — text
      search does not cover images.
- [ ] File names themselves contain none of the sensitive values.

## Sign-off

- [ ] Checked by: ____________________
- [ ] Date: ____________________
- [ ] Result: zero hits / all boxes ticked, or publication stopped.
