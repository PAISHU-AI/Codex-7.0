#!/usr/bin/env python3
"""Export only user and visible Agent text through supported Codex app-server APIs.

This helper never reads the Codex session filesystem. Export is an A4 operation and
requires an approval JSON bound to exact thread IDs and a new absolute output path.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import queue
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from typing import Any, Iterable


APPROVAL_SCHEMA = "paishu-ceo-agent/conversation-export-approval-v1"
EXPORT_SCHEMA = "paishu-ceo-agent/visible-conversations-v1"
SOURCE_METHODS = ["thread/list", "thread/read"]
AGENT_ROLE = "paishu-ceo-agent"
SOURCE_KINDS = [
    "cli",
    "vscode",
    "exec",
    "appServer",
    "subAgent",
    "subAgentReview",
    "subAgentCompact",
    "subAgentThreadSpawn",
    "subAgentOther",
    "unknown",
]
MAX_THREADS = 500
MAX_MESSAGE_CHARS = 1_000_000
MAX_TOTAL_CHARS = 100_000_000
THREAD_ID_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{7,199}")
SHA256_PATTERN = re.compile(r"sha256:[0-9a-f]{64}")
VISIBLE_AGENT_PHASES = {None, "commentary", "final_answer"}
KNOWN_OMITTED_ITEM_TYPES = {
    "hookPrompt",
    "plan",
    "reasoning",
    "commandExecution",
    "fileChange",
    "mcpToolCall",
    "dynamicToolCall",
    "collabAgentToolCall",
    "subAgentActivity",
    "webSearch",
    "imageView",
    "sleep",
    "imageGeneration",
    "enteredReviewMode",
    "exitedReviewMode",
    "contextCompaction",
}
KNOWN_OMITTED_USER_INPUTS = {"image", "localImage", "skill", "mention"}

SECRET_PATTERNS = (
    (
        "private-key",
        re.compile(
            r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----.*?-----END [A-Z0-9 ]*PRIVATE KEY-----",
            re.DOTALL,
        ),
    ),
    ("bearer", re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/=-]{12,}")),
    ("openai-key", re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b")),
    ("github-token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b")),
    (
        "assigned-secret",
        re.compile(
            r"(?i)\b(api[_-]?key|access[_-]?token|refresh[_-]?token|password|passwd|secret|cookie)"
            r"\s*[:=]\s*([^\s,;]{6,})"
        ),
    ),
)


class ExportError(RuntimeError):
    """Raised when a supported, private export cannot be completed safely."""


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def canonical_new_output(output: Path) -> Path:
    if not output.is_absolute():
        raise ExportError("output path must be absolute")
    if output.suffix.lower() != ".json":
        raise ExportError("output must be a .json file")
    if output.exists() or output.is_symlink():
        raise ExportError("output already exists; overwrite is intentionally unsupported")
    parent = output.parent
    if not parent.is_dir() or parent.is_symlink():
        raise ExportError("output parent must be an existing non-symlink directory")
    resolved_parent = parent.resolve(strict=True)
    resolved = resolved_parent / output.name
    parts = resolved.parts
    for index in range(len(parts) - 1):
        if parts[index] == ".codex" and parts[index + 1] in {"sessions", "archived_sessions"}:
            raise ExportError("output may not be placed in a raw Codex session store")
    return resolved


def validate_thread_ids(thread_ids: Iterable[str]) -> list[str]:
    ids = list(thread_ids)
    if not ids:
        raise ExportError("at least one exact thread ID is required")
    if len(ids) > MAX_THREADS:
        raise ExportError(f"at most {MAX_THREADS} threads may be exported per approval")
    for thread_id in ids:
        if not isinstance(thread_id, str) or not THREAD_ID_PATTERN.fullmatch(thread_id):
            raise ExportError(f"invalid thread ID: {thread_id!r}")
    if len(set(ids)) != len(ids):
        raise ExportError("thread IDs must be unique")
    return ids


def validate_approval(approval: Any, output: Path, thread_ids: list[str]) -> None:
    if not isinstance(approval, dict):
        raise ExportError("approval root must be an object")
    required = {
        "schema_version",
        "approved",
        "action_class",
        "source_methods",
        "output_realpath",
        "thread_ids",
        "plan_digest",
        "data_leaves_device",
    }
    if not required.issubset(approval):
        raise ExportError(f"approval missing fields: {sorted(required.difference(approval))}")
    if approval.get("schema_version") != APPROVAL_SCHEMA:
        raise ExportError("approval schema mismatch")
    if approval.get("approved") is not True or approval.get("action_class") != "A4":
        raise ExportError("conversation export requires explicit A4 approval")
    if approval.get("source_methods") != SOURCE_METHODS:
        raise ExportError("approval must bind thread/list and thread/read")
    if approval.get("output_realpath") != str(output):
        raise ExportError("approval output_realpath does not match the exact output")
    if approval.get("thread_ids") != thread_ids:
        raise ExportError("approval thread_ids do not match the exact ordered request")
    if not SHA256_PATTERN.fullmatch(str(approval.get("plan_digest", ""))):
        raise ExportError("approval requires a sha256 plan_digest")
    if approval.get("data_leaves_device") is not False:
        raise ExportError("this local helper cannot authorize data leaving the device")


def redact_text(text: str) -> tuple[str, int]:
    if not isinstance(text, str):
        raise ExportError("visible message text must be a string")
    if "\x00" in text:
        raise ExportError("visible message contains a NUL byte")
    if len(text) > MAX_MESSAGE_CHARS:
        raise ExportError("visible message exceeds the maximum size")
    redacted = text
    count = 0
    for label, pattern in SECRET_PATTERNS:
        def replacement(match: re.Match[str], marker: str = label) -> str:
            nonlocal count
            count += 1
            if marker == "assigned-secret" and match.lastindex and match.lastindex >= 1:
                return f"{match.group(1)}=[REDACTED:{marker}]"
            return f"[REDACTED:{marker}]"

        redacted = pattern.sub(replacement, redacted)
    return redacted, count


def extract_visible_thread(thread: Any, expected_id: str) -> dict[str, Any]:
    if not isinstance(thread, dict) or thread.get("id") != expected_id:
        raise ExportError("thread/read returned an unexpected thread")
    if thread.get("agentRole") != AGENT_ROLE:
        raise ExportError("thread/read returned a thread outside paishu-ceo-agent")
    turns = thread.get("turns")
    if not isinstance(turns, list):
        raise ExportError("thread/read did not include turns")

    messages: list[dict[str, Any]] = []
    omitted_inputs = 0
    omitted_items = 0
    redactions = 0
    for turn in turns:
        if not isinstance(turn, dict) or not isinstance(turn.get("items"), list):
            raise ExportError("thread/read returned a malformed turn")
        turn_id = turn.get("id")
        if not isinstance(turn_id, str):
            raise ExportError("thread/read turn is missing an ID")
        for item in turn["items"]:
            if not isinstance(item, dict) or not isinstance(item.get("type"), str):
                raise ExportError("thread/read returned a malformed item")
            item_type = item["type"]
            if item_type == "userMessage":
                content = item.get("content")
                if not isinstance(content, list):
                    raise ExportError("userMessage content must be a list")
                for user_input in content:
                    if not isinstance(user_input, dict) or not isinstance(user_input.get("type"), str):
                        raise ExportError("userMessage contains malformed input")
                    input_type = user_input["type"]
                    if input_type == "text":
                        text, count = redact_text(user_input.get("text"))
                        redactions += count
                        messages.append({"role": "user", "turn_id": turn_id, "text": text})
                    elif input_type in KNOWN_OMITTED_USER_INPUTS:
                        omitted_inputs += 1
                    else:
                        raise ExportError(f"unsupported user input type: {input_type}")
            elif item_type == "agentMessage":
                phase = item.get("phase")
                if phase not in VISIBLE_AGENT_PHASES:
                    raise ExportError(f"unsupported agent message phase: {phase}")
                text, count = redact_text(item.get("text"))
                redactions += count
                message: dict[str, Any] = {"role": "agent", "turn_id": turn_id, "text": text}
                if phase is not None:
                    message["phase"] = phase
                messages.append(message)
            elif item_type in KNOWN_OMITTED_ITEM_TYPES:
                omitted_items += 1
            else:
                raise ExportError(f"unknown thread item type: {item_type}")

    title = thread.get("name")
    safe_title = None
    if title is not None:
        safe_title, count = redact_text(title)
        redactions += count
    return {
        "thread_id": expected_id,
        "title": safe_title,
        "created_at": thread.get("createdAt") if isinstance(thread.get("createdAt"), int) else None,
        "updated_at": thread.get("updatedAt") if isinstance(thread.get("updatedAt"), int) else None,
        "message_count": len(messages),
        "omitted_nontext_input_count": omitted_inputs,
        "omitted_nonvisible_item_count": omitted_items,
        "redaction_count": redactions,
        "messages": messages,
    }


def build_export(threads: list[dict[str, Any]], approval_digest: str) -> dict[str, Any]:
    total_chars = sum(len(message["text"]) for thread in threads for message in thread["messages"])
    if total_chars > MAX_TOTAL_CHARS:
        raise ExportError("approved export exceeds the total text size limit")
    return {
        "schema_version": EXPORT_SCHEMA,
        "generated_at": utc_now(),
        "archive_only": True,
        "restorable_runtime_state": False,
        "source": "codex-app-server",
        "source_methods": SOURCE_METHODS,
        "visible_roles": ["user", "agent"],
        "raw_session_access": False,
        "approval_plan_digest": approval_digest,
        "thread_count": len(threads),
        "message_count": sum(thread["message_count"] for thread in threads),
        "redaction_count": sum(thread["redaction_count"] for thread in threads),
        "omitted_nontext_input_count": sum(thread["omitted_nontext_input_count"] for thread in threads),
        "omitted_nonvisible_item_count": sum(thread["omitted_nonvisible_item_count"] for thread in threads),
        "threads": threads,
    }


def write_new_private_json(output: Path, payload: dict[str, Any]) -> None:
    serialized = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    descriptor, temporary_name = tempfile.mkstemp(prefix=".paishu-ceo-export-", dir=str(output.parent))
    temporary = Path(temporary_name)
    try:
        os.fchmod(descriptor, 0o600)
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(serialized)
            handle.flush()
            os.fsync(handle.fileno())
        os.link(temporary, output)
        mode = stat.S_IMODE(output.stat().st_mode)
        if mode != 0o600:
            raise ExportError(f"private archive mode is {oct(mode)}, expected 0o600")
    except FileExistsError as exc:
        raise ExportError("output appeared during export; refusing to overwrite") from exc
    finally:
        temporary.unlink(missing_ok=True)


class AppServerClient:
    """Minimal sequential JSONL client for read-only thread/list and thread/read."""

    def __init__(self, codex_bin: str = "codex", timeout: float = 20.0) -> None:
        resolved = shutil.which(codex_bin)
        if resolved is None:
            raise ExportError(f"Codex executable not found: {codex_bin}")
        self.timeout = timeout
        self._next_id = 1
        self._messages: queue.Queue[Any] = queue.Queue()
        self._process = subprocess.Popen(
            [resolved, "app-server", "--listen", "stdio://", "--strict-config"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        if self._process.stdin is None or self._process.stdout is None:
            self.close()
            raise ExportError("failed to open app-server stdio")
        self._reader = threading.Thread(target=self._read_messages, daemon=True)
        self._reader.start()
        self.request(
            "initialize",
            {
                "clientInfo": {
                    "name": "paishu_ceo_visible_export",
                    "title": "PAISHU CEO Visible Conversation Export",
                    "version": "1.0.0",
                }
            },
        )
        self.notify("initialized", {})

    def _read_messages(self) -> None:
        assert self._process.stdout is not None
        try:
            for line in self._process.stdout:
                try:
                    self._messages.put(json.loads(line))
                except json.JSONDecodeError:
                    self._messages.put(ExportError("app-server emitted non-JSON protocol output"))
                    return
        finally:
            self._messages.put(ExportError("app-server closed its output stream"))

    def _send(self, message: dict[str, Any]) -> None:
        if self._process.poll() is not None or self._process.stdin is None:
            raise ExportError("app-server is not running")
        self._process.stdin.write(json.dumps(message, separators=(",", ":")) + "\n")
        self._process.stdin.flush()

    def notify(self, method: str, params: dict[str, Any]) -> None:
        self._send({"method": method, "params": params})

    def request(self, method: str, params: dict[str, Any]) -> Any:
        request_id = self._next_id
        self._next_id += 1
        self._send({"method": method, "id": request_id, "params": params})
        deadline = time.monotonic() + self.timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise ExportError(f"app-server request timed out: {method}")
            try:
                message = self._messages.get(timeout=remaining)
            except queue.Empty as exc:
                raise ExportError(f"app-server request timed out: {method}") from exc
            if isinstance(message, BaseException):
                raise ExportError(str(message))
            if not isinstance(message, dict):
                raise ExportError("app-server returned a malformed protocol message")
            if "id" not in message:
                continue
            if message.get("id") != request_id:
                raise ExportError("app-server returned an unexpected response ID")
            if "error" in message:
                error = message["error"]
                safe_message = error.get("message", "unknown app-server error") if isinstance(error, dict) else "app-server error"
                raise ExportError(f"app-server rejected {method}: {safe_message}")
            if "result" not in message:
                raise ExportError("app-server response has no result")
            return message["result"]

    def list_threads(self, archived: bool) -> list[dict[str, Any]]:
        cursor: str | None = None
        pages = 0
        threads: list[dict[str, Any]] = []
        while True:
            pages += 1
            if pages > 100:
                raise ExportError("thread/list pagination exceeded the safety limit")
            params: dict[str, Any] = {
                "archived": archived,
                "limit": 100,
                "sortKey": "updated_at",
                "sortDirection": "desc",
                "useStateDbOnly": True,
                "sourceKinds": SOURCE_KINDS,
            }
            if cursor is not None:
                params["cursor"] = cursor
            result = self.request("thread/list", params)
            if not isinstance(result, dict) or not isinstance(result.get("data"), list):
                raise ExportError("thread/list returned a malformed result")
            for thread in result["data"]:
                if not isinstance(thread, dict) or not isinstance(thread.get("id"), str):
                    raise ExportError("thread/list returned a malformed thread")
                scoped = dict(thread)
                scoped["_archive_scope"] = archived
                threads.append(scoped)
            cursor = result.get("nextCursor")
            if cursor is None:
                return threads
            if not isinstance(cursor, str) or not cursor:
                raise ExportError("thread/list returned a malformed cursor")

    def read_thread(self, thread_id: str) -> dict[str, Any]:
        result = self.request("thread/read", {"threadId": thread_id, "includeTurns": True})
        if not isinstance(result, dict) or not isinstance(result.get("thread"), dict):
            raise ExportError("thread/read returned a malformed result")
        return result["thread"]

    def close(self) -> None:
        process = getattr(self, "_process", None)
        if process is None or process.poll() is not None:
            return
        if process.stdin is not None:
            try:
                process.stdin.close()
            except OSError:
                pass
        process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=3)

    def __enter__(self) -> "AppServerClient":
        return self

    def __exit__(self, exc_type: object, exc: object, traceback: object) -> None:
        self.close()


def ceo_threads(threads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Restrict every inventory/export surface to this custom Agent only."""
    return [thread for thread in threads if thread.get("agentRole") == AGENT_ROLE]


def safe_inventory(threads: list[dict[str, Any]]) -> list[dict[str, Any]]:
    inventory: list[dict[str, Any]] = []
    seen: set[str] = set()
    for thread in threads:
        thread_id = thread.get("id")
        if not isinstance(thread_id, str) or thread_id in seen:
            continue
        seen.add(thread_id)
        inventory.append(
            {
                "thread_id": thread_id,
                "created_at": thread.get("createdAt") if isinstance(thread.get("createdAt"), int) else None,
                "updated_at": thread.get("updatedAt") if isinstance(thread.get("updatedAt"), int) else None,
                "archived": bool(thread.get("_archive_scope", False)),
            }
        )
    return inventory


def list_command(args: argparse.Namespace) -> int:
    with AppServerClient(args.codex_bin, args.timeout) as client:
        threads = ceo_threads(client.list_threads(False) + client.list_threads(True))
    print(json.dumps({"source_methods": SOURCE_METHODS, "threads": safe_inventory(threads)}, indent=2))
    return 0


def export_command(args: argparse.Namespace) -> int:
    output = canonical_new_output(Path(args.output))
    thread_ids = validate_thread_ids(args.thread_id)
    try:
        approval = json.loads(Path(args.approval).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ExportError(f"cannot read approval: {exc}") from exc
    validate_approval(approval, output, thread_ids)

    with AppServerClient(args.codex_bin, args.timeout) as client:
        listed = ceo_threads(client.list_threads(False) + client.list_threads(True))
        listed_ids = {thread.get("id") for thread in listed if isinstance(thread, dict)}
        missing = [thread_id for thread_id in thread_ids if thread_id not in listed_ids]
        if missing:
            raise ExportError(f"approved thread IDs are not visible through thread/list: {missing}")
        threads = [extract_visible_thread(client.read_thread(thread_id), thread_id) for thread_id in thread_ids]

    payload = build_export(threads, approval["plan_digest"])
    write_new_private_json(output, payload)
    digest = hashlib.sha256(output.read_bytes()).hexdigest()
    print(
        json.dumps(
            {
                "ok": True,
                "output": str(output),
                "sha256": digest,
                "thread_count": payload["thread_count"],
                "message_count": payload["message_count"],
                "redaction_count": payload["redaction_count"],
            },
            ensure_ascii=False,
        )
    )
    return 0


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--codex-bin", default="codex")
    root.add_argument("--timeout", type=float, default=20.0)
    commands = root.add_subparsers(dest="command", required=True)
    list_parser = commands.add_parser("list", help="list supported thread IDs without message bodies")
    list_parser.set_defaults(func=list_command)
    export_parser = commands.add_parser("export", help="export exact A4-approved visible messages")
    export_parser.add_argument("--output", required=True)
    export_parser.add_argument("--approval", required=True)
    export_parser.add_argument("--thread-id", action="append", required=True)
    export_parser.set_defaults(func=export_command)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if not (0 < args.timeout <= 120):
        print(json.dumps({"ok": False, "error": "timeout must be between 0 and 120 seconds"}), file=sys.stderr)
        return 2
    try:
        return int(args.func(args))
    except ExportError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
