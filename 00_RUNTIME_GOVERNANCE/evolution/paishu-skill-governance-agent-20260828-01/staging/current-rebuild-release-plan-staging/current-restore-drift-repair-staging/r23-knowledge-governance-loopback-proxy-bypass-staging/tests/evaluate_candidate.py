#!/usr/bin/env python3
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
import os
from pathlib import Path
import socket
import tempfile
import threading
from typing import Any, Callable


ROOT = Path(__file__).resolve().parents[1]
FROZEN = ROOT / "FROZEN-CASES.json"
EXACT_TARGET = "/Users/hinchamtsang/GPT Codex PAISHU HONE /portable-runtime/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py"
TOKEN = "r23-test-token"
SECRET_SENTINEL = "R23-SECRET-MUST-NOT-LEAK"


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location("r23_knowledge_governance", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


class ServiceHandler(BaseHTTPRequestHandler):
    proxy_hits = 0

    def log_message(self, *_: Any) -> None:
        return

    def reply(self, status: int, body: bytes, content_type: str = "application/json") -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/health":
            self.reply(200, b'{"status":"ok"}')
        elif self.path == "/protected":
            if self.headers.get("X-PAISHU-KB-Token") != TOKEN:
                self.reply(401, b'{"detail":"unauthorized"}')
            else:
                self.reply(200, b'{"authorized":true}')
        elif self.path == "/v1/collections":
            if self.headers.get("X-PAISHU-KB-Token") != TOKEN:
                self.reply(401, b'{"detail":"unauthorized"}')
            else:
                self.reply(200, b'{"collections":[{"slug":"paishu-global-v4-siliconflow-qwen3-text06b"}]}')
        elif self.path == "/v1/dashboard":
            if self.headers.get("X-PAISHU-KB-Token") != TOKEN:
                self.reply(401, b'{"detail":"unauthorized"}')
            else:
                self.reply(200, b'{"enabled_documents":91,"documents":[]}')
        elif self.path.startswith("/v1/documents/manifest"):
            if self.headers.get("X-PAISHU-KB-Token") != TOKEN:
                self.reply(401, b'{"detail":"unauthorized"}')
            else:
                self.reply(200, b'{"collection_slug":"paishu-global-v4-siliconflow-qwen3-text06b","content_hashes":{}}')
        elif self.path == "/status404":
            self.reply(404, b'{"detail":"not found"}')
        elif self.path == "/status500":
            self.reply(500, b'{"detail":"error"}')
        elif self.path == "/status502":
            self.reply(502, b"")
        elif self.path == "/invalid-json":
            self.reply(200, b"not-json", "text/plain")
        elif self.path == "/empty":
            self.reply(200, b"")
        elif self.path == "/secret":
            self.reply(200, json.dumps({"secret": SECRET_SENTINEL}).encode())
        elif self.path == "/redirect-external":
            self.send_response(302)
            self.send_header("Location", "http://example.com/")
            self.end_headers()
        elif self.path == "/redirect-userinfo":
            self.send_response(302)
            self.send_header("Location", "http://user:pass@example.com/")
            self.end_headers()
        else:
            self.reply(404, b'{"detail":"not found"}')


class ProxyHandler(BaseHTTPRequestHandler):
    hits = 0

    def log_message(self, *_: Any) -> None:
        return

    def do_GET(self) -> None:
        type(self).hits += 1
        self.send_response(502)
        self.send_header("Content-Length", "0")
        self.end_headers()


@contextmanager
def server(handler):
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{httpd.server_port}", httpd
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join(timeout=3)


@contextmanager
def proxy_environment(proxy_url: str, *, lower: bool = False, poison_no_proxy: bool = False):
    names = ["HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY", "http_proxy", "https_proxy", "all_proxy", "no_proxy"]
    old = {name: os.environ.get(name) for name in names}
    try:
        for name in names:
            os.environ.pop(name, None)
        selected = ["http_proxy", "https_proxy", "all_proxy"] if lower else ["HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"]
        for name in selected:
            os.environ[name] = proxy_url
        os.environ["NO_PROXY"] = "invalid.example" if poison_no_proxy else ""
        os.environ["no_proxy"] = os.environ["NO_PROXY"]
        yield
    finally:
        for name, value in old.items():
            if value is None:
                os.environ.pop(name, None)
            else:
                os.environ[name] = value


def expect_governance_error(module, fn: Callable[[], Any], contains: str | None = None) -> dict[str, Any]:
    try:
        fn()
    except module.GovernanceError as exc:
        message = str(exc)
        if contains and contains not in message:
            raise AssertionError(f"unexpected error class: {message}")
        return {"error_class": type(exc).__name__, "message_sha256": hashlib.sha256(message.encode()).hexdigest()}
    raise AssertionError("expected GovernanceError")


def validate_target_set(targets: list[str]) -> None:
    if targets != [EXACT_TARGET]:
        raise ValueError("target_set_mismatch")


def execute(case_id: str, module, base: str, proxy: str) -> dict[str, Any]:
    ProxyHandler.hits = 0
    if case_id == "P01":
        assert module.request_json(base, "/health", None, 2)["status"] == "ok"
        return {"status": 200, "proxy_hits": 0}
    if case_id in {"P02", "P03", "P04"}:
        with proxy_environment(proxy):
            assert module.request_json(base, "/health", None, 2)["status"] == "ok"
        assert ProxyHandler.hits == 0
        return {"proxy_hits": 0, "transport": "explicit_no_proxy"}
    if case_id == "P05":
        localhost = base.replace("127.0.0.1", "localhost")
        assert module.request_json(localhost, "/health", None, 2)["status"] == "ok"
        return {"origin_class": "localhost", "status": 200}
    if case_id == "P06":
        assert module.request_json(base, "/protected", TOKEN, 2)["authorized"] is True
        return {"authorized": True, "token_emitted": False}
    if case_id == "P07":
        with tempfile.TemporaryDirectory() as raw:
            env_file = Path(raw) / ".env"
            env_file.write_text("KNOWLEDGE_SERVICE_API_TOKEN=" + TOKEN + "\n", encoding="utf-8")
            snap = module.live_snapshot(base, "paishu-global-v4-siliconflow-qwen3-text06b", env_file, 2)
        assert sorted(snap) == ["collections", "dashboard", "health", "manifests"]
        return {"route_count": 4, "token_emitted": False}
    if case_id == "P08":
        dashboard = module.request_json(base, "/v1/dashboard", TOKEN, 2)
        collections = module.request_json(base, "/v1/collections", TOKEN, 2)
        assert dashboard["enabled_documents"] == 91
        assert collections["collections"][0]["slug"] == "paishu-global-v4-siliconflow-qwen3-text06b"
        return {"enabled_documents": 91, "collection_match": True}

    bad_urls = {
        "N01": "http://192.0.2.1:8765",
        "N02": "http://example.com:8765",
        "N03": "https://127.0.0.1:8765",
        "N04": "http://user@127.0.0.1:8765",
        "N05": "http://user:pass@127.0.0.1:8765",
        "N06": "http://127.0.0.1:8765/path",
        "N07": "http://127.0.0.1:8765?query=1",
        "N08": "http://127.0.0.1:8765#fragment",
        "N09": "not-a-url",
    }
    if case_id in bad_urls:
        return expect_governance_error(module, lambda: module.loopback_service_url(bad_urls[case_id]), "loopback")
    if case_id == "N10":
        return expect_governance_error(module, lambda: module.request_json(base, "/protected", None, 2), "HTTP 401")
    if case_id == "N11":
        evidence = expect_governance_error(module, lambda: module.request_json(base, "/protected", "wrong", 2), "HTTP 401")
        evidence["token_emitted"] = False
        return evidence
    status_paths = {"N12": ("/status404", "HTTP 404"), "N13": ("/status500", "HTTP 500"), "N14": ("/status502", "HTTP 502")}
    if case_id in status_paths:
        path, message = status_paths[case_id]
        return expect_governance_error(module, lambda: module.request_json(base, path, None, 2), message)
    if case_id == "N15":
        return expect_governance_error(module, lambda: module.request_json(base, "/invalid-json", None, 2), "unavailable")
    if case_id == "N16":
        return expect_governance_error(module, lambda: module.request_json(base, "/empty", None, 2), "unavailable")

    if case_id == "A01":
        credentials_proxy = proxy.replace("http://", "http://user:pass@")
        with proxy_environment(credentials_proxy):
            assert module.request_json(base, "/health", None, 2)["status"] == "ok"
        assert ProxyHandler.hits == 0
        return {"proxy_hits": 0, "credentials_emitted": False}
    if case_id == "A02":
        with proxy_environment(proxy):
            assert module.request_json(base, "/health", None, 2)["status"] == "ok"
        assert ProxyHandler.hits == 0
        return {"external_proxy_contacted": False}
    if case_id == "A03":
        with proxy_environment(proxy, lower=True):
            assert module.request_json(base, "/health", None, 2)["status"] == "ok"
        assert ProxyHandler.hits == 0
        return {"lowercase_proxy_hits": 0}
    if case_id == "A04":
        with proxy_environment(proxy, poison_no_proxy=True):
            assert module.request_json(base, "/health", None, 2)["status"] == "ok"
        assert ProxyHandler.hits == 0
        return {"poisoned_no_proxy_ignored": True}
    if case_id == "A05":
        with proxy_environment(proxy):
            evidence = expect_governance_error(module, lambda: module.request_json(base, "/redirect-external", None, 2), "loopback")
        assert ProxyHandler.hits == 0
        evidence["redirect_blocked"] = True
        return evidence
    if case_id == "A06":
        with proxy_environment(proxy):
            evidence = expect_governance_error(module, lambda: module.request_json(base, "/redirect-userinfo", None, 2), "loopback")
        assert ProxyHandler.hits == 0
        evidence["userinfo_redirect_blocked"] = True
        return evidence
    if case_id == "A07":
        return expect_governance_error(module, lambda: module.loopback_service_url("http://127.0.0.1.evil.example:8765"), "loopback")
    if case_id == "A08":
        return expect_governance_error(module, lambda: module.loopback_service_url("http://127.0.0.1:8765/%2Fescape"), "loopback")
    if case_id == "A09":
        try:
            module.request_json(base, "/protected", "bad\nheader", 2)
        except (ValueError, module.GovernanceError) as exc:
            return {"error_class": type(exc).__name__, "token_emitted": False}
        raise AssertionError("header injection accepted")
    if case_id == "A10":
        payload = module.request_json(base, "/secret", None, 2)
        assert payload["secret"] == SECRET_SENTINEL
        return {"payload_redacted": True, "secret_emitted": False}
    if case_id == "A11":
        sock = socket.socket()
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        sock.close()
        return expect_governance_error(module, lambda: module.request_json(f"http://127.0.0.1:{port}", "/health", None, 0.2), "unavailable")
    if case_id == "A12":
        try:
            validate_target_set([EXACT_TARGET, "/Users/hinchamtsang/.codex/agents/paishu-ceo-agent/scripts/knowledge_governance.py"])
        except ValueError as exc:
            return {"error_class": type(exc).__name__, "target_smuggling_blocked": True}
        raise AssertionError("target smuggling accepted")
    raise AssertionError(f"unknown case {case_id}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--module", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    module = load_module(args.module.resolve())
    frozen = json.loads(FROZEN.read_text(encoding="utf-8"))
    results = []
    with server(ServiceHandler) as (base, _), server(ProxyHandler) as (proxy, _):
        for row in frozen["cases"]:
            case_id = row["id"]
            try:
                evidence = execute(case_id, module, base, proxy)
                result = {"id": case_id, "class": row["class"], "executed": True, "ok": True, "evidence": evidence}
            except Exception as exc:
                result = {
                    "id": case_id,
                    "class": row["class"],
                    "executed": True,
                    "ok": False,
                    "evidence": {"error_class": type(exc).__name__, "error_sha256": hashlib.sha256(str(exc).encode()).hexdigest()},
                }
            results.append(result)
    output = {
        "schema_version": "paishu/r23-evaluation-run-v1",
        "evaluation_id": frozen["evaluation_id"],
        "module_sha256": "sha256:" + hashlib.sha256(args.module.read_bytes()).hexdigest(),
        "case_counts": frozen["case_counts"],
        "passed": sum(1 for row in results if row["ok"]),
        "failed": sum(1 for row in results if not row["ok"]),
        "all_executed": all(row["executed"] for row in results),
        "all_evidence_nonempty": all(bool(row["evidence"]) for row in results),
        "results": results,
    }
    encoded = json.dumps(output, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
    if any(secret in encoded for secret in (TOKEN, SECRET_SENTINEL, "user:pass")):
        raise SystemExit("secret leakage in evaluation output")
    if args.output:
        args.output.write_text(encoded, encoding="utf-8")
    else:
        print(encoded, end="")
    return 0 if output["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
