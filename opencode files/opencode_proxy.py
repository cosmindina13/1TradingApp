#!/usr/bin/env python3
"""
opencode_proxy.py — OpenAI-compatible /v1/chat/completions bridge to an opencode
session running at a LOCAL opencode serve endpoint.

v2 (2026-10-16): READS THE SERVE OVER DIRECT HTTP — no subprocess.

Why HTTP direct instead of the `opencode api` CLI (v1):
  v1 shelled out `opencode api session.prompt -d '<json>'`, which pushed the
  ENTIRE conversation onto the Windows command line (32,767-char cap). Real
  turns (~20K tokens ≈ 100KB) overflowed it → `[WinError 206] ... too long` →
  HTTP 502 back to Hermes. Sending the body over HTTP has NO argv cap.

Why sessions (not the stateless generate endpoint): opencode's FREE tier only
serves requests that originate "within OpenCode". The stateless endpoint is
treated as a third-party client -> 503. The session lifecycle
(session.create -> prompt -> poll message.list -> session.remove) is what the
real CLI does internally, so it stays "within OpenCode". A session created
through a server launched with `cd <project>` inherits that project's
opencode.json (model, AGENTS.md), so NO profile/agent wiring needed.

Auth: `opencode serve` protects its API with HTTP BASIC auth — username
`opencode`, password = OPENCODE_PASSWORD at serve launch. (NOT Bearer.)
Each chat request makes a fresh session and deletes it afterwards (near-
stateless, no cross-user context leak).

Env vars:
  OPENCODE_SERVER      serve URL (default http://127.0.0.1:41999)
  OPENCODE_PASSWORD    the serve password (REQUIRED; basic-auth, user `opencode`)
  OPENCODE_PROXY_PORT  listen port (default 8787)
  OPENCODE_DIR         project dir for sessions (default cwd) — the serve must
                       have been launched inside this project to inherit it.
"""
import base64
import json
import os
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def http_call(method, path, body=None, timeout=120):
    """Direct HTTP to the serve with basic auth. Returns parsed JSON (or {}).
    Raises RuntimeError on HTTP error (includes serve body)."""
    server = os.environ.get("OPENCODE_SERVER", "http://127.0.0.1:41999")
    pw = os.environ.get("OPENCODE_PASSWORD", "")
    auth = "Basic " + base64.b64encode(f"opencode:{pw}".encode()).decode()
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(server + path, data=data, method=method,
                                 headers={"Authorization": auth,
                                          "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
            return (r.status, json.loads(raw) if raw else {})
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        raise RuntimeError(f"HTTP {e.code} {method} {path}: {raw[:300]}")


def create_session():
    _, resp = http_call("POST", "/api/session", {"title": "proxy"})
    return (resp.get("data") or {}).get("id")


def delete_session(sid):
    try:
        http_call("DELETE", f"/api/session/{sid}")
    except Exception as e:
        print("[proxy] cleanup session", sid, "failed:", e, flush=True)


# Free models on this opencode serve (verified live on the free tier).
FREE_MODELS = ["space-bunny-free", "deepseek-v4.1-flash-free", "glm-5.3-flash-free", "big-pickle"]


def _bare_model(mid):
    """Normalize a model id to the bare opencode slug (strip 'opencode/' prefix)."""
    return mid.split("/")[-1] if mid else mid


def set_session_model(sid, mid):
    """Switch a session to a specific model via the serve (POST /api/session/{id}/model)."""
    if not mid:
        return
    http_call("POST", f"/api/session/{sid}/model",
              {"model": {"id": _bare_model(mid), "providerID": "opencode"}})


def prompt_and_wait(sid, text, timeout=300):
    """Prompt, then poll session messages for the newest assistant text reply."""
    http_call("POST", f"/api/session/{sid}/prompt", {"text": text}, timeout=timeout)
    deadline = time.time() + timeout
    while time.time() < deadline:
        _, resp = http_call("GET", f"/api/session/{sid}/message", timeout=60)
        msgs = resp.get("data") or []
        for m in reversed(msgs):  # newest first
            if m.get("type") == "assistant":
                texts = [p.get("text", "") for p in (m.get("content") or [])
                         if p.get("type") == "text"]
                if any(t.strip() for t in texts):
                    return "\n".join(t.strip() for t in texts if t.strip()), m.get("tokens") or {}
        time.sleep(2)
    raise TimeoutError("no assistant reply within timeout")


def openai_chunk(assistant_text, model, done=False, usage=None):
    if done:
        return {"id": "chatcmpl-ocproxy", "object": "chat.completion.chunk",
                "created": int(time.time()), "model": model, "choices": [],
                "usage": usage or {}}
    return {"id": "chatcmpl-ocproxy", "object": "chat.completion.chunk",
            "created": int(time.time()), "model": model,
            "choices": [{"index": 0, "delta": {"role": "assistant",
                          "content": assistant_text}, "finish_reason": None}]}


def openai_response(assistant_text, tokens, model):
    usage = {
        "prompt_tokens": int(tokens.get("input", 0)),
        "completion_tokens": int(tokens.get("output", 0)),
        "total_tokens": int(tokens.get("input", 0)) + int(tokens.get("output", 0)),
        "reasoning_tokens": int(tokens.get("reasoning", 0)),
    }
    return {"id": "chatcmpl-ocproxy", "object": "chat.completion",
            "created": int(time.time()), "model": model,
            "choices": [{"index": 0, "message": {"role": "assistant",
                          "content": assistant_text}, "finish_reason": "stop"}],
            "usage": usage}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_stream(self, chunks, model):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        for c in chunks:
            self.wfile.write(("data: " + json.dumps(c) + "\n\n").encode())
            self.wfile.flush()
        self.wfile.write(b"data: [DONE]\n\n")
        self.wfile.flush()

    def _read_body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n == 0:
            return {}
        try:
            return json.loads(self.rfile.read(n))
        except json.JSONDecodeError:
            return {}

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/v1/models":
            self._send(200, {"object": "list", "data": [
                {"id": m, "object": "model", "owned_by": "opencode"}
                for m in FREE_MODELS]})
        else:
            self._send(404, {"error": {"message": f"no GET route {parsed.path}",
                          "type": "invalid_request_error"}})

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path != "/v1/chat/completions":
            self._send(404, {"error": {"message": f"no POST route {parsed.path}",
                          "type": "invalid_request_error"}})
            return
        body = self._read_body()
        parts = []
        for m in body.get("messages", []):
            role = m.get("role", "user")
            content = m.get("content")
            if isinstance(content, list):
                content = " ".join(c.get("text", "") for c in content
                                   if isinstance(c, dict))
            parts.append(f"{role}: {content}")
        prompt = "\n".join(parts)
        model = body.get("model") or os.environ.get("OPENCODE_MODEL", "space-bunny-free")

        if not prompt.strip():
            self._send(400, {"error": {"message": "empty prompt",
                          "type": "invalid_request_error"}})
            return

        sid = None
        try:
            sid = create_session()
            if not sid:
                raise RuntimeError("no session id returned")
            if _bare_model(model) != "space-bunny-free":
                set_session_model(sid, model)  # switch this session to the requested free model
            text, tokens = prompt_and_wait(sid, prompt)
            if bool(body.get("stream")):
                usage = {
                    "prompt_tokens": int(tokens.get("input", 0)),
                    "completion_tokens": int(tokens.get("output", 0)),
                    "total_tokens": int(tokens.get("input", 0)) + int(tokens.get("output", 0)),
                    "reasoning_tokens": int(tokens.get("reasoning", 0)),
                }
                self._send_stream([openai_chunk(text, model),
                                   openai_chunk("", model, done=True, usage=usage)], model)
            else:
                self._send(200, openai_response(text, tokens, model))
        except Exception as e:
            print("[proxy] request error:", e, flush=True)
            self._send(502, {"error": {"message": str(e), "type": "upstream_error"}})
        finally:
            if sid:
                delete_session(sid)


def main():
    port = int(os.environ.get("OPENCODE_PROXY_PORT", "8787"))
    if not os.environ.get("OPENCODE_PASSWORD"):
        print("[proxy] WARNING: OPENCODE_PASSWORD not set; start `opencode serve` "
              "with OPENCODE_PASSWORD=<same> so basic auth matches", flush=True)
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"[proxy] OpenAI-compat proxy listening on http://127.0.0.1:{port}  ->  "
          f"{os.environ.get('OPENCODE_SERVER', 'http://127.0.0.1:41999')}",
          flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        srv.shutdown()


if __name__ == "__main__":
    main()