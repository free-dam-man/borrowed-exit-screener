// Borrowed-Exit Screener - minimal generic door (Cloudflare Worker)
//
// What this door does, and nothing more:
//   1. Accepts a VLESS-style WebSocket connection from your client.
//   2. Checks the UUID you configured.
//   3. Takes the raw payload stream your client sends (a TLS stream
//      whose SNI names the target) and hands that stream, untouched,
//      to ONE landing host: the one you filled in yourself, after you
//      verified it with pipeline/verify_dial.py.
//   4. Pipes whatever comes back to your client.
//
// The landing host routes by the SNI inside the stream, and the
// traffic exits from the landing host's own address. That is the
// whole mechanism. The door holds no list, makes no choices, and
// remembers nothing between connections: which landing stands behind
// it is exactly the one value you set, for as long as you leave it.
//
// Configuration (environment variables, set them yourself):
//   UUID         - a fresh UUID you generate. Placeholder in the
//                  example config; never a real one in this repo.
//   LANDING_HOST - the single verified landing you are using right
//                  now, as an IP or hostname you fill in at deploy
//                  time. Nothing real is shipped in this repo.
//   LANDING_PORT - optional, defaults to 443.
//
// Scope note: this only works for targets the landing can route by
// SNI (in practice, Cloudflare-fronted targets). If the landing is
// offline, the connection simply fails - the door does not fall back
// to anything, and never pretends another exit is the landing.

import { connect } from 'cloudflare:sockets';

function uuidToBytes(uuid) {
  const hex = uuid.replace(/-/g, '');
  const bytes = new Uint8Array(16);
  for (let i = 0; i < 16; i++) bytes[i] = parseInt(hex.slice(i * 2, i * 2 + 2), 16);
  return bytes;
}

function bytesEqual(a, b) {
  if (a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a[i] ^ b[i];
  return diff === 0;
}

// First-message header: version(1) uuid(16) addonLen(1) command(1)
// port(2) addrType(1) addr(...) payload(...)
// The door does not need the target address itself - the landing
// routes by SNI inside the payload - but the header must be parsed
// to find where the payload starts and to check the UUID.
function parseHeader(buf, expectedUuid) {
  const data = new Uint8Array(buf);
  if (data.length < 24) return null;
  if (!bytesEqual(data.slice(1, 17), uuidToBytes(expectedUuid))) return null;
  let offset = 17;
  offset += 1 + data[offset]; // addon length byte + addons
  offset += 1;                // command
  offset += 2;                // port
  const addrType = data[offset++];
  if (addrType === 1) offset += 4;
  else if (addrType === 2) offset += 1 + data[offset];
  else if (addrType === 3) offset += 16;
  else return null;
  return data.slice(offset);
}

export default {
  async fetch(request, env) {
    const uuid = (env.UUID || '').trim();
    const landing = (env.LANDING_HOST || '').trim();
    if (!uuid || !landing) {
      return new Response('Door is not configured: set UUID and LANDING_HOST.', { status: 500 });
    }
    if (request.headers.get('Upgrade') !== 'websocket') {
      return new Response('Borrowed-exit door is running. Connect with a WebSocket client.', { status: 200 });
    }

    const pair = new WebSocketPair();
    const [client, server] = Object.values(pair);
    server.accept();

    let remote = null;
    let writer = null;
    let first = true;

    server.addEventListener('message', async (event) => {
      try {
        if (first) {
          first = false;
          const payload = parseHeader(event.data, uuid);
          if (!payload) { server.close(1008, 'bad header or uuid'); return; }
          const port = parseInt(env.LANDING_PORT || '443', 10);
          remote = connect({ hostname: landing, port });
          await remote.opened;
          writer = remote.writable.getWriter();
          server.send(new Uint8Array([0, 0])); // response header: version + addon length
          if (payload.length) await writer.write(payload);
          remote.readable.pipeTo(new WritableStream({
            write(chunk) { server.send(chunk); },
          })).catch(() => { try { server.close(); } catch {} });
        } else if (writer) {
          await writer.write(new Uint8Array(event.data));
        }
      } catch (err) {
        try { server.close(1011, 'door relay error'); } catch {}
      }
    });

    server.addEventListener('close', async () => {
      try { await writer?.close(); } catch {}
      try { await remote?.close(); } catch {}
    });

    return new Response(null, { status: 101, webSocket: client });
  },
};
