"""Evaluate JS in a live page over CDP using only the stdlib.

No websocket library: we speak the protocol by hand. Enough for reading a DOM
node's textContent and the document title -- which is all our verdict pages need.

Run:  python charttools/tools/cdp_eval.py "<js expression>"
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import socket
import struct
import sys
import urllib.request

PORT = int(os.environ.get("CDP_PORT", "9333"))


def page_ws() -> str:
    targets = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/list", timeout=5))
    pages = [t for t in targets if t.get("type") == "page"]
    if not pages:
        raise SystemExit("no page target")
    return pages[0]["webSocketDebuggerUrl"]


class WS:
    """Minimal websocket client (client->server frames MUST be masked)."""

    def __init__(self, url: str):
        assert url.startswith("ws://")
        rest = url[5:]
        hostport, _, path = rest.partition("/")
        host, _, port = hostport.partition(":")
        self.sock = socket.create_connection((host, int(port or 80)), timeout=15)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET /{path} HTTP/1.1\r\n"
            f"Host: {hostport}\r\n"
            "Upgrade: websocket\r\n"
            "Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            "Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode())
        # read headers
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise SystemExit("handshake failed")
            buf += chunk
        self.buf = buf.split(b"\r\n\r\n", 1)[1]

    def send(self, text: str):
        data = text.encode()
        header = bytearray([0x81])  # FIN + text
        n = len(data)
        mask = os.urandom(4)
        if n < 126:
            header.append(0x80 | n)
        elif n < 65536:
            header.append(0x80 | 126)
            header += struct.pack(">H", n)
        else:
            header.append(0x80 | 127)
            header += struct.pack(">Q", n)
        header += mask
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        self.sock.sendall(bytes(header) + masked)

    def _read(self, n: int) -> bytes:
        while len(self.buf) < n:
            chunk = self.sock.recv(65536)
            if not chunk:
                raise SystemExit("socket closed")
            self.buf += chunk
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def recv(self) -> str:
        while True:
            b0, b1 = self._read(2)
            opcode = b0 & 0x0F
            n = b1 & 0x7F
            if n == 126:
                n = struct.unpack(">H", self._read(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._read(8))[0]
            payload = self._read(n)
            if opcode == 0x1:
                return payload.decode("utf-8", "replace")
            # ignore ping/pong/close


def main() -> int:
    expr = sys.argv[1] if len(sys.argv) > 1 else "document.title"
    which = sys.argv[2] if len(sys.argv) > 2 else "0"

    targets = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/list", timeout=5))
    pages = [t for t in targets if t.get("type") == "page"]
    if not pages:
        raise SystemExit("no page target")

    # Multiple tabs are normal (repeated loads). Picking pages[0] silently reads a
    # STALE tab -- the bug that made a freshly patched page look unpatched. Let the
    # caller choose: index, or 'newest' (highest id suffix is not reliable, so use
    # the last created by sorting on the target's own 'id' only as a hint) -- the
    # explicit index is the safe path.
    try:
        page = pages[int(which)]
    except (ValueError, IndexError):
        page = pages[0]
    if len(pages) > 1:
        print(f"[cdp_eval] {len(pages)} tabs; using #{which}: {page.get('url')}")

    ws = WS(page["webSocketDebuggerUrl"])
    ws.send(json.dumps({
        "id": 1,
        "method": "Runtime.evaluate",
        "params": {"expression": expr, "returnByValue": True, "awaitPromise": True},
    }))
    for _ in range(200):
        msg = json.loads(ws.recv())
        if msg.get("id") == 1:
            res = msg.get("result", {}).get("result", {})
            if res.get("subtype") == "error":
                print("JS ERROR:", res.get("description"))
                return 1
            val = res.get("value")
            print(val if isinstance(val, str) else json.dumps(val, indent=2))
            return 0
    print("no response")
    return 1


if __name__ == "__main__":
    sys.exit(main())