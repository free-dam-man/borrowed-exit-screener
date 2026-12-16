# The minimal door: one verified landing in, one usable node link out

You have a landing that passed `pipeline/verify_dial.py`. This
directory turns it, on the spot, into one node link you can use.
That moment — verified landing + generic door = one working borrowed
node — is what "a code" means in this repository.

## What the door is

`worker.js` is a small Cloudflare Worker. Deployed as a Pages
project's function or as a standalone Worker, it:

1. accepts your client's WebSocket connection and checks your UUID;
2. hands the raw TLS stream your client sends — SNI and all,
   untouched — to the **one** landing host you filled in;
3. pipes the reply back.

The landing routes by SNI and the traffic exits from the landing's
own address. The door contains no list of landings, chooses nothing,
and stores nothing.

## Deploy it (your own account, your own values)

1. Copy `config.example.env` to a private file. Generate a fresh
   UUID, and fill in `LANDING_HOST` with the one landing you just
   verified. Keep the filled file out of any repository.
2. Create a new Pages project (or Worker) in your own Cloudflare
   account, with `worker.js` as its code.
3. Set the environment variables `UUID` and `LANDING_HOST` (and
   optionally `LANDING_PORT`) from your private config, then deploy.
4. Note your door's hostname — its `pages.dev` / `workers.dev`
   address. Use that hostname in the node link, not a custom domain.

## Build the node link

One landing behind one door is one VLESS link:

```
vless://YOUR-UUID@your-door.example.pages.dev:443?encryption=none&security=tls&sni=your-door.example.pages.dev&type=ws&host=your-door.example.pages.dev&path=%2F#Borrowed-HK
```

Replace `YOUR-UUID` with the UUID you generated, and
`your-door.example.pages.dev` with your door's real hostname (three
places). The label after `#` is yours to choose; name it after what
verification actually showed — place plus the honest word for what
it is: a borrowed exit.

Then verify the finished node the way this repository verifies
everything: through the node, request a `generate_204` endpoint
(expect HTTP 204) and an IP-lookup endpoint, and confirm the exit is
still the landing you verified — before you call it usable, and
again before each use. Borrowed exits are re-verified, not assumed.

## The boundary, stated plainly

This door is a **temporary door**: one landing, filled in by hand,
good for exactly as long as that landing stays alive and answering.
When it dies — and borrowed landings die without notice — the node
fails, honestly, with no fallback dressed up as the landing.

Making an exit stay put, and everything that comes after that, is a
different matter, and is not covered here.
