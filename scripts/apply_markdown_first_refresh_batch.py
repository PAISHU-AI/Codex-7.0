#!/usr/bin/env python3
"""Spec-bound 1–5 asset Markdown-first landing; no cutover or vector writes."""
from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts import apply_markdown_first_refresh_pilot as pilot

# Reuse the reviewed filesystem primitives without modifying pilot globals.
candidate, ledger, validator = pilot.candidate, pilot.ledger, pilot.validator
LandingError, PrestateDrift, TransactionFailure = (
    pilot.LandingError, pilot.PrestateDrift, pilot.TransactionFailure
)
adapt, nonlink, safe_relative, exact = pilot.adapt, pilot.nonlink, pilot.safe_relative, pilot.exact
cjson, ident, file_rows, tree_digest = pilot.cjson, pilot.ident, pilot.file_rows, pilot.tree_digest
directory_rows, root_state, legacy_hash = pilot.directory_rows, pilot.root_state, pilot.legacy_hash
parent_fd, stat_at, rename_exclusive = pilot.parent_fd, pilot.stat_at, pilot.rename_exclusive
cleanup_dirs = pilot.cleanup_dirs
O_DIRECTORY, O_NOFOLLOW, SHA_RE, TOKEN = pilot.O_DIRECTORY, pilot.O_NOFOLLOW, pilot.SHA_RE, pilot.TOKEN

SPEC_SCHEMA = "paishu/knowledge-refresh-batch-landing-spec-v1"
RECEIPT_SCHEMA = "paishu/knowledge-refresh-batch-landing-receipt-v1"
FAILURE_SCHEMA = "paishu/knowledge-refresh-batch-landing-failure-v1"
SCOPE = "bounded_batch_landing_no_cutover_no_vector"


def fd_location(fd: int) -> str | None:
    """Darwin F_GETPATH locates a held inode even after its parent is renamed."""
    try:
        return os.fsdecode(fcntl.fcntl(fd, 50, bytes(1024)).split(b"\0", 1)[0])
    except (OSError, ValueError):
        return None


def entry_record(st: os.stat_result) -> dict:
    # Directory mtimes/link counts legitimately change when owned children move.
    return {"identity": ident(st), "mode": st.st_mode}


def complete_inventory(fd: int) -> dict:
    """Deletion inventory: no ignored names, no followed symlinks or opened FIFOs."""
    result = {"": entry_record(os.fstat(fd))}
    for name in sorted(os.listdir(fd)):
        before = stat_at(fd, name)
        row = entry_record(before)
        if stat.S_ISDIR(before.st_mode):
            child = pilot.open_dir_at(fd, name)
            try:
                if ident(os.fstat(child)) != ident(before):
                    raise LandingError("inventory directory identity changed")
                subtree = complete_inventory(child)
                result.update({name + ("/" + key if key else ""): value for key, value in subtree.items()})
            finally:
                os.close(child)
        elif stat.S_ISREG(before.st_mode):
            child = os.open(name, os.O_RDONLY | O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
            try:
                started = os.fstat(child)
                if ident(started) != ident(before) or not stat.S_ISREG(started.st_mode):
                    raise LandingError("inventory file identity changed")
                digest = hashlib.sha256()
                while chunk := os.read(child, 1024 * 1024):
                    digest.update(chunk)
                ended = os.fstat(child)
                if (started.st_size, started.st_mtime_ns, started.st_ctime_ns) != (
                    ended.st_size, ended.st_mtime_ns, ended.st_ctime_ns
                ):
                    raise LandingError("inventory file changed while reading")
                row.update(size=ended.st_size, sha256="sha256:" + digest.hexdigest(), links=ended.st_nlink)
                result[name] = row
            finally:
                os.close(child)
        else:
            if stat.S_ISLNK(before.st_mode):
                row["link_target"] = os.readlink(name, dir_fd=fd)
            result[name] = row
        if entry_record(stat_at(fd, name)) != entry_record(before):
            raise LandingError("inventory entry changed while reading")
    return result


def unlink_owned_file(parent: int, name: str, expected: dict) -> None:
    """Reopen and hash immediately before unlink, keeping the verified inode open."""
    fd = os.open(name, os.O_RDONLY | O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    try:
        before = os.fstat(fd)
        row = entry_record(before)
        row.update(size=before.st_size, links=before.st_nlink)
        if not stat.S_ISREG(before.st_mode) or row != {key: expected[key] for key in row}:
            raise LandingError("stage cleanup file identity/type/size/link count changed")
        digest = hashlib.sha256()
        while chunk := os.read(fd, 1024 * 1024):
            digest.update(chunk)
        after = os.fstat(fd)
        stable = lambda st: (st.st_dev, st.st_ino, st.st_mode, st.st_size, st.st_nlink,
                             st.st_mtime_ns, st.st_ctime_ns)
        if stable(before) != stable(after):
            raise LandingError("stage cleanup file changed while hashing")
        row["sha256"] = "sha256:" + digest.hexdigest()
        if row != expected:
            raise LandingError("stage cleanup file content changed; unlink refused")
        # Confirm the name still denotes the same complete file identity directly
        # before deletion; the held fd is retained through the unlink syscall.
        if stable(stat_at(parent, name)) != stable(after):
            raise LandingError("stage cleanup file name or content changed before unlink")
        os.unlink(name, dir_fd=parent)
    finally:
        os.close(fd)


class StageOwnership:
    """Record entries at our own exclusive creation/write, never adopt a scan."""

    def __init__(self, path: Path):
        self.path = path
        self.fd = os.open(path, os.O_RDONLY | O_DIRECTORY | O_NOFOLLOW)
        self.parent = os.open(path.parent, os.O_RDONLY | O_DIRECTORY | O_NOFOLLOW)
        self.owned = {"": entry_record(os.fstat(self.fd))}
        self.deleted = False

    def close(self):
        os.close(self.fd)
        os.close(self.parent)

    def assert_binding(self):
        if (entry_record(stat_at(self.parent, self.path.name)) != self.owned[""]
            or ident(os.stat(self.path, follow_symlinks=False)) != self.owned[""]["identity"]):
            raise LandingError("stage identity or location changed")

    def mkdirs(self, relative: str):
        fd, prefix = os.dup(self.fd), []
        try:
            for name in relative.split("/") if relative else []:
                prefix.append(name)
                key = "/".join(prefix)
                if key not in self.owned:
                    os.mkdir(name, dir_fd=fd)
                    self.owned[key] = entry_record(stat_at(fd, name))
                child = pilot.open_dir_at(fd, name)
                if entry_record(os.fstat(child)) != self.owned[key]:
                    os.close(child)
                    raise LandingError("owned stage directory replaced")
                os.close(fd)
                fd = child
        finally:
            os.close(fd)

    def write(self, relative: str, data: bytes, *, replace=False):
        self.assert_binding()
        parent = relative.rpartition("/")[0]
        self.mkdirs(parent)
        fd, name = parent_fd(self.fd, relative, create=False, created=[])
        stream = None
        try:
            if replace:
                if relative not in self.owned:
                    raise LandingError("cannot rewrite an unowned stage entry")
                stream = os.open(name, os.O_WRONLY | O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
                if entry_record(os.fstat(stream)) != {k: self.owned[relative][k] for k in ("identity", "mode")}:
                    raise LandingError("owned stage file replaced")
                os.ftruncate(stream, 0)
            else:
                stream = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | O_NOFOLLOW, 0o600, dir_fd=fd)
            self.owned[relative] = entry_record(os.fstat(stream))
            view = memoryview(data)
            while view:
                view = view[os.write(stream, view):]
            after = os.fstat(stream)
            self.owned[relative].update(size=len(data), sha256="sha256:" + hashlib.sha256(data).hexdigest(), links=after.st_nlink)
        finally:
            if stream is not None:
                os.close(stream)
            os.close(fd)

    def subtree(self, relative: str) -> dict:
        return {key[len(relative):].lstrip("/"): value for key, value in self.owned.items()
                if key == relative or key.startswith(relative + "/")}

    def inventory_for_stage(self, moved: list[dict]) -> dict:
        absent = [p["target"]["target_relative_path"] for p in moved if not p.get("restored")]
        return {key: value for key, value in self.owned.items()
                if not any(key == prefix or key.startswith(prefix + "/") for prefix in absent)}

    def cleanup(self, moved: list[dict]) -> None:
        """Only bounded dir-FD unlink/rmdir; never call path-based rmtree."""
        self.assert_binding()
        expected = self.inventory_for_stage(moved)
        if complete_inventory(self.fd) != expected:
            raise LandingError("stage complete ownership inventory mismatch; cleanup refused")
        for relative in sorted((key for key in expected if key), key=lambda x: (x.count("/"), x), reverse=True):
            self.assert_binding()
            fd, name = parent_fd(self.fd, relative, create=False, created=[])
            try:
                row = expected[relative]
                if entry_record(stat_at(fd, name)) != {k: row[k] for k in ("identity", "mode")}:
                    raise LandingError("stage cleanup entry identity changed")
                if stat.S_ISDIR(row["mode"]):
                    os.rmdir(name, dir_fd=fd)  # Unknown children make rmdir fail, never recurse.
                else:
                    if not stat.S_ISREG(row["mode"]):
                        raise LandingError("unowned special stage entry")
                    unlink_owned_file(fd, name, row)
            finally:
                os.close(fd)
        self.assert_binding()
        os.rmdir(self.path.name, dir_fd=self.parent)
        self.deleted = True

    def recovery(self) -> dict:
        result = {"staging_path": str(self.path), "held_stage_location": fd_location(self.fd),
                  "stage_identity": list(self.owned[""]["identity"]), "expected_owned_inventory": self.owned}
        try:
            result["observed_complete_inventory"] = complete_inventory(self.fd)
        except Exception as exc:
            result["inventory_error"] = str(exc)
        return result


def copy_asset(source: Path, rows: list[dict], stage: Path, relative: str, *, owner: StageOwnership) -> Path:
    owner.mkdirs(relative)
    for row in rows:
        snap = adapt(lambda: candidate.frozen_file(source / row["path"]), drift=True)
        if snap["sha256"] != row["sha256"] or len(snap["bytes"]) != row["size"]:
            raise PrestateDrift("candidate changed while staging")
        owner.write(relative + "/" + row["path"], snap["bytes"])
    return stage / relative


def assert_parent_lineage(root: Path, root_fd: int, relative: str, parent: int) -> None:
    """No-follow is insufficient: verify the held parent's current named lineage."""
    if ident(os.stat(root, follow_symlinks=False)) != ident(os.fstat(root_fd)):
        raise LandingError("controlled root location changed")
    fd, _ = parent_fd(root_fd, relative, create=False, created=[])
    try:
        if ident(os.fstat(fd)) != ident(os.fstat(parent)):
            raise LandingError("opened target parent relocated or replaced")
        expected = str(root / relative.rpartition("/")[0])
        if fd_location(parent) != expected:
            raise LandingError("opened target parent escaped bound root lineage")
    finally:
        os.close(fd)


def ledger_digest(root: Path, business_date: str) -> str:
    try:
        return str(ledger.build_ledger(root, business_date)["ledger_digest"])
    except (ledger.LedgerError, OSError, UnicodeError, KeyError) as exc:
        raise LandingError("unable to build settled W0 ledger") from exc


def read_spec_snapshot(path_arg: Path, authorization: str) -> tuple[dict, dict, Path]:
    path = nonlink(path_arg, "spec", False)
    snap = adapt(lambda: candidate.frozen_file(path), drift=True)
    try:
        raw = json.loads(bytes(snap["bytes"]).decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise LandingError("spec must be UTF-8 JSON") from exc
    spec = exact(raw, {
        "schema_version", "authorization_class", "authorization_id", "scope",
        "business_date", "batch_id", "expected_ledger_digest",
        "expected_candidate_tree_sha256", "expected_candidate_file_count", "targets",
    }, "spec")
    if (spec["schema_version"], spec["authorization_class"], spec["authorization_id"], spec["scope"]) != (
        SPEC_SCHEMA, "A2", authorization, SCOPE
    ):
        raise LandingError("spec authority, scope, or authorization does not match")
    for key in ("authorization_id", "batch_id"):
        if not isinstance(spec[key], str) or not spec[key].strip() or any(c in spec[key] for c in "\r\n`"):
            raise LandingError(f"invalid {key}")
    day = spec["business_date"]
    if not isinstance(day, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day):
        raise LandingError("business_date must be YYYY-MM-DD")
    try:
        dt.date.fromisoformat(day)
    except ValueError as exc:
        raise LandingError("invalid business_date") from exc
    for key in ("expected_ledger_digest", "expected_candidate_tree_sha256"):
        if not isinstance(spec[key], str) or not SHA_RE.fullmatch(spec[key]):
            raise LandingError("invalid spec digest")
    count = spec["expected_candidate_file_count"]
    if type(count) is not int or count <= 0:
        raise LandingError("expected_candidate_file_count must be a positive integer")
    if not isinstance(spec["targets"], list) or not 1 <= len(spec["targets"]) <= 5:
        raise LandingError("spec requires one to five targets")
    source_ids, final_ids = set(), set()
    paths = {key: set() for key in ("legacy_asset", "candidate_relative_path", "target_relative_path")}
    for index, row in enumerate(spec["targets"], 1):
        target = exact(row, {
            "legacy_asset", "expected_legacy_tree_sha256", "candidate_relative_path",
            "target_relative_path", "id_map",
        }, f"targets[{index}]")
        for key, seen in paths.items():
            value = safe_relative(target[key], key)
            if value in seen or any(value.startswith(x + "/") or x.startswith(value + "/") for x in seen):
                raise LandingError("duplicate or nested " + key)
            seen.add(value)
        digest = target["expected_legacy_tree_sha256"]
        if not isinstance(digest, str) or not SHA_RE.fullmatch(digest):
            raise LandingError("invalid legacy digest")
        if not isinstance(target["id_map"], dict) or not target["id_map"]:
            raise LandingError("invalid id_map")
        for old, new in target["id_map"].items():
            if (not isinstance(old, str) or not isinstance(new, str)
                or not old.startswith("KB-CANDIDATE-") or "CANDIDATE" in new
                or not validator.ID_RE.fullmatch(old) or not validator.ID_RE.fullmatch(new)):
                raise LandingError("invalid ID map")
            if old in source_ids or new in final_ids:
                raise LandingError("duplicate source/final knowledge ID")
            source_ids.add(old)
            final_ids.add(new)
    return spec, snap, path


def require_noncurrent(root: Path) -> None:
    if any(root.rglob("CURRENT_SELECTION.md")):
        raise LandingError("CURRENT_SELECTION is not authorized")


def require_landing_target(root: Path, relative: str, config: dict) -> None:
    """A landing spec cannot repurpose a provider, projection, or runtime zone."""
    reserved = {".git", ".codex", ".agents", "portable-runtime", "runtime",
                "provider", "providers", "vector", "vector-publish", "current_selection.md"}
    if any(part.casefold() in reserved for part in Path(relative).parts):
        raise LandingError("target is outside the knowledge landing scope")
    final = root / relative
    for projection in config.get("vector_projections", []):
        if not isinstance(projection, dict):
            raise LandingError("invalid vector projection")
        for key in ("manifest", "publish_root"):
            protected = root / safe_relative(projection.get(key), "projection " + key)
            if candidate.is_within(final, protected) or candidate.is_within(protected, final):
                raise LandingError("target overlaps a registered vector projection")


def validate_assets(root: Path, business_date: str, paths: list[str] | None = None) -> dict:
    assets = validator.discover_assets(root)
    if paths is not None and set(assets) != {root / path for path in paths}:
        raise LandingError("validator discovered unexpected assets")
    errors, ids = [], set()
    counts = {"sources": 0, "knowledge_documents": 0, "indexes": 0}
    for asset in sorted(assets):
        issues, totals = validator.validate_asset(asset, root, dt.date.fromisoformat(business_date))
        errors.extend(issues)
        for key in counts:
            counts[key] += totals[key]
        for path in sorted((asset / validator.KNOWLEDGE_DIR).rglob("*.md")):
            try:
                kid = validator.parse_frontmatter(path).get("knowledge_id")
            except (OSError, UnicodeError, ValueError) as exc:
                raise LandingError("invalid document frontmatter") from exc
            if kid in ids:
                errors.append("duplicate knowledge ID across assets: " + str(kid))
            ids.add(kid)
    if errors:
        raise LandingError("Markdown-first validation failed: " + "; ".join(errors))
    return {"ok": True, "validator": "paishu/markdown-first-knowledge-assets-v1",
            "assets": len(assets), **counts}


def rewrite_stage(asset: Path, target: dict, spec: dict, legacy_prehash: str, *, owner: StageOwnership) -> dict:
    source = asset / validator.SOURCE_DIR
    source_hashes = {r["path"]: r["sha256"] for r in file_rows(source)}
    markdown = sorted(p for p in asset.rglob("*.md") if not candidate.is_within(p, source))
    docs = sorted((asset / validator.KNOWLEDGE_DIR).rglob("*.md"))
    try:
        fronts = [validator.parse_frontmatter(p) for p in docs]
    except (OSError, UnicodeError, ValueError) as exc:
        raise LandingError("invalid candidate document frontmatter") from exc
    ids = [front.get("knowledge_id") for front in fronts]
    if len(ids) != len(set(ids)) or set(ids) != set(target["id_map"]):
        raise LandingError("ID map must exactly cover candidate document IDs")
    for front in fronts:
        if (front.get("status") != "review" or front.get("freshness_status") != "pending_review"
            or front.get("last_verified_at") != "null"):
            raise LandingError("landing requires review/pending_review/null")
    for path in markdown:
        text = path.read_text(encoding="utf-8")
        for old, new in target["id_map"].items():
            text = re.sub(TOKEN.format(re.escape(old)), new, text)
        owner.write(path.relative_to(owner.path).as_posix(), text.encode("utf-8"), replace=True)
    gov = asset / validator.GOVERNANCE_DIR / "GOVERNANCE.md"
    text = gov.read_text(encoding="utf-8")
    for key, value in (("mapping_status", "accepted_for_landing"),
                       ("owner_acceptance", "accepted_by_" + spec["authorization_id"]),
                       ("candidate_scope", "landed_review_noncurrent")):
        text, count = re.subn(rf"(?m)^- {key}: `[^`]*`$", lambda _: f"- {key}: `{value}`", text)
        if count != 1:
            raise LandingError("required governance field invalid: " + key)
    if "- projection_status: `not_requested`" not in text or "- current_selection: `not_authorized`" not in text:
        raise LandingError("non-current governance boundary invalid")
    owner.write(gov.relative_to(owner.path).as_posix(), text.encode("utf-8"), replace=True)
    after = "\n".join(p.read_text(encoding="utf-8") for p in markdown)
    if "KB-CANDIDATE-" in after:
        raise LandingError("unmapped candidate ID residue")
    for path, before in zip(docs, fronts):
        front = validator.parse_frontmatter(path)
        if (front.get("knowledge_id") != target["id_map"][before["knowledge_id"]]
            or front.get("id") != front.get("knowledge_id")
            or any(front.get(key) != before.get(key) for key in ("status", "freshness_status", "last_verified_at"))):
            raise LandingError("final document ID or review state changed unexpectedly")
    if source_hashes != {r["path"]: r["sha256"] for r in file_rows(source)}:
        raise LandingError("SOURCE bytes changed while finalizing")
    staged_hash = tree_digest(asset)
    receipt = asset / validator.GOVERNANCE_DIR / "LANDING_RECEIPT.md"
    values = {
        "batch_id": spec["batch_id"], "authorization_id": spec["authorization_id"],
        "business_date": spec["business_date"], "legacy_prehash": legacy_prehash,
        "staged_target_tree_sha256_before_receipt": staged_hash,
        "final_ids": ", ".join(sorted(target["id_map"].values())),
        "source_byte_parity": "true", "content_applicability_verified": "false",
        "current_selection_changed": "false", "vector_changed": "false",
    }
    content = "# Landing Receipt\n\n" + "\n".join(f"- {key}: `{value}`" for key, value in values.items()) + "\n"
    owner.write(receipt.relative_to(owner.path).as_posix(), content.encode("utf-8"))
    return {"final_ids": sorted(target["id_map"].values()), "source_hashes": source_hashes,
            "pre_receipt_hash": staged_hash, "final_hash": tree_digest(asset)}


def check_delta(root: Path, before: dict, plans: list[dict], expected_ledger: str, day: str) -> None:
    after = root_state(root)
    allowed_files, allowed_dirs = {}, set(before["dirs"])
    for plan in plans:
        relative = plan["target"]["target_relative_path"]
        for row in file_rows(plan["final"]):
            allowed_files[relative + "/" + row["path"]] = row["sha256"]
        parts = relative.split("/")
        allowed_dirs.update("/".join(parts[:index]) for index in range(1, len(parts) + 1))
        allowed_dirs.update(relative + "/" + path for path in directory_rows(plan["final"]) if path)
        if tree_digest(plan["final"]) != plan["facts"]["final_hash"]:
            raise LandingError("target post-tree differs from verified stage")
        source = {r["path"]: r["sha256"] for r in file_rows(plan["final"] / validator.SOURCE_DIR)}
        if source != plan["facts"]["source_hashes"]:
            raise LandingError("landed SOURCE bytes differ from staged source")
    if {k: v for k, v in after["files"].items() if k in before["files"]} != before["files"]:
        raise LandingError("pre-existing controlled file changed")
    if {k: v for k, v in after["files"].items() if k not in before["files"]} != allowed_files:
        raise LandingError("unexpected root file delta")
    if any(after["dirs"].get(path) != value for path, value in before["dirs"].items()):
        raise LandingError("pre-existing directory changed")
    if set(after["dirs"]) != allowed_dirs:
        raise LandingError("unexpected root directory delta")
    require_noncurrent(root)
    if ledger_digest(root, day) != expected_ledger:
        raise LandingError("settled W0 ledger changed")


def failure_receipt(primary: Exception, moved: list, created: list, rollback: dict, spec: dict) -> dict:
    result = pilot.failure_receipt(primary, moved, created, rollback, spec["authorization_id"])
    result.update(schema_version=FAILURE_SCHEMA, batch_id=spec["batch_id"],
                  authorization_class="A2", scope=SCOPE, business_date=spec["business_date"],
                  target_count=len(spec["targets"]), cleanup_status=rollback.get("cleanup_status", "preserved"),
                  recovery_evidence=rollback.get("recovery_evidence"),
                  primary_exit_code=3 if isinstance(primary, PrestateDrift) and not moved and not created else 1)
    return result


def recovery_evidence(owner: StageOwnership, moved: list[dict]) -> dict:
    targets = []
    for plan in moved:
        parent = plan["source_parent_fd"] if plan.get("restored") else plan["target_parent_fd"]
        location = fd_location(parent)
        targets.append({"target_relative_path": plan["target"]["target_relative_path"],
                        "held_parent_location": location,
                        "actual_location": str(Path(location) / plan["leaf"]) if location else None,
                        "held_parent_identity": list(ident(os.fstat(parent))),
                        "landed_identity": list(plan["moved_identity"]),
                        "restored_to_stage": bool(plan.get("restored")),
                        "expected_complete_inventory": plan["owned_tree"]})
    return {"stage": owner.recovery(), "targets": targets}


def rollback_transaction(root_fd: int, owner: StageOwnership, moved: list[dict],
                         created: list[dict], *, restore=True) -> dict:
    """Held parent FDs recover live relocated ancestors without touching replacements."""
    rollback = {"errors": [], "remaining": [], "status": "complete", "cleanup_status": "not_attempted"}
    for plan in reversed(moved) if restore else []:
        child = None
        try:
            target_fd, source_fd, name = plan["target_parent_fd"], plan["source_parent_fd"], plan["leaf"]
            # Never reacquire a relocated target through its former root-relative name.
            child = pilot.open_dir_at(target_fd, name)
            if (ident(os.fstat(child)) != plan["moved_identity"]
                or complete_inventory(child) != plan["owned_tree"]):
                raise LandingError("rollback conflict: complete landed ownership tree changed")
            rename_exclusive(target_fd, name, source_fd, name)
            plan["restored"] = True
            if ident(stat_at(source_fd, name)) != plan["moved_identity"]:
                raise LandingError("rollback destination changed")
        except Exception as exc:
            rollback["errors"].append(plan["target"]["target_relative_path"] + ": " + str(exc))
        finally:
            if child is not None:
                os.close(child)
    rollback["remaining"] = [p["target"]["target_relative_path"] for p in moved if not p.get("restored")]
    if restore:
        try:
            rollback["errors"].extend(cleanup_dirs(root_fd, created))
        except Exception as exc:
            rollback["errors"].append("parent_cleanup: " + str(exc))
    if rollback["errors"] or not restore:
        rollback["status"] = "partial_preserved"
    else:
        try:
            owner.cleanup(moved)
            rollback["cleanup_status"] = "complete"
        except Exception as exc:
            rollback["errors"].append("stage_cleanup: " + str(exc))
            rollback.update(status="partial_preserved", cleanup_status="refused_or_failed")
    if not owner.deleted:
        rollback["stage"] = fd_location(owner.fd) or str(owner.path)
        rollback["recovery_evidence"] = recovery_evidence(owner, moved)
    return rollback


def apply(root_arg: Path, candidate_arg: Path, spec_arg: Path, authorization: str) -> dict:
    context = {}
    try:
        return _apply(root_arg, candidate_arg, spec_arg, authorization, context)
    except TransactionFailure:
        raise
    except Exception as primary:
        if not context:
            raise
        rollback = {"errors": [], "remaining": [], "status": "not_started", "cleanup_status": "not_started"}
        raise TransactionFailure(failure_receipt(primary, [], [], rollback, context)) from primary


def _apply(root_arg: Path, candidate_arg: Path, spec_arg: Path, authorization: str, context: dict) -> dict:
    root = nonlink(root_arg, "knowledge root", True)
    try:
        root, config = ledger.validate_root(root)
    except ledger.LedgerError as exc:
        raise LandingError(str(exc)) from exc
    candidates = nonlink(candidate_arg, "candidate root", True)
    spec, spec_snap, spec_path = read_spec_snapshot(spec_arg, authorization)
    context.update(spec)
    day = spec["business_date"]
    if (candidate.is_within(candidates, root) or candidate.is_within(root, candidates)
        or candidate.is_within(spec_path, root)):
        raise LandingError("candidate/spec must be disjoint from controlled root")
    require_noncurrent(root)
    require_noncurrent(candidates)
    if (len(file_rows(candidates)) != spec["expected_candidate_file_count"]
        or tree_digest(candidates) != spec["expected_candidate_tree_sha256"]):
        raise PrestateDrift("candidate tree digest/count drift")
    expected_ledger = ledger_digest(root, day)
    if expected_ledger != spec["expected_ledger_digest"]:
        raise PrestateDrift("settled W0 ledger digest drift")
    validate_assets(candidates, day, [t["candidate_relative_path"] for t in spec["targets"]])
    validate_assets(root, day)
    metadata, _ = ledger.metadata_paths(root, config)
    legacy_roots = {x.parent for x in metadata}
    plans = []
    for target in spec["targets"]:
        require_landing_target(root, target["target_relative_path"], config)
        legacy = root / target["legacy_asset"]
        src = candidates / target["candidate_relative_path"]
        final = root / target["target_relative_path"]
        if final.exists() or final.is_symlink():
            raise LandingError("target already exists: " + target["target_relative_path"])
        if candidate.has_symlink_component(final):
            raise LandingError("target ancestor contains symlink")
        if legacy not in legacy_roots:
            raise LandingError("legacy asset is not registered")
        if any(candidate.is_within(final, old) or candidate.is_within(old, final) for old in legacy_roots):
            raise LandingError("target overlaps a legacy asset")
        src = nonlink(src, "candidate asset", True)
        if not candidate.is_within(src, candidates):
            raise LandingError("invalid candidate asset")
        digest = legacy_hash(legacy, legacy_roots)
        if digest != target["expected_legacy_tree_sha256"]:
            raise PrestateDrift("legacy tree digest drift: " + target["legacy_asset"])
        plans.append({"target": target, "legacy": legacy, "legacy_hash": digest,
                      "candidate_hash": tree_digest(src), "candidate_rows": file_rows(src),
                      "candidate": src, "final": final})
    stage_parent = nonlink(candidates.parent, "candidate staging parent", True)
    if os.stat(stage_parent).st_dev != os.stat(root).st_dev:
        raise LandingError("external staging must share root filesystem")
    root_fd = os.open(root, os.O_RDONLY | O_DIRECTORY | O_NOFOLLOW)
    stage = None
    owner = None
    moved, created = [], []
    cleanup_started = False
    try:
        before = root_state(root)
        if ident(os.fstat(root_fd)) != before["dirs"][""]:
            raise PrestateDrift("controlled root identity drift")
        stage = Path(tempfile.mkdtemp(prefix=".landing-", dir=stage_parent))
        owner = StageOwnership(stage)
        marker = adapt(lambda: candidate.frozen_file(root / ".paishu-knowledge-root.json"), drift=True)
        owner.write(".paishu-knowledge-root.json", marker["bytes"])
        for plan in plans:
            plan["staged"] = copy_asset(plan["candidate"], plan["candidate_rows"], stage,
                                         plan["target"]["target_relative_path"], owner=owner)
            plan["facts"] = rewrite_stage(plan["staged"], plan["target"], spec, plan["legacy_hash"], owner=owner)
        validation = validate_assets(stage, day, [p["target"]["target_relative_path"] for p in plans])
        owner.assert_binding()
        if complete_inventory(owner.fd) != owner.owned:
            raise LandingError("stage complete ownership inventory changed before landing")
        if root_state(root) != before or ledger_digest(root, day) != expected_ledger:
            raise PrestateDrift("controlled root prestate drift before landing")
        if adapt(lambda: candidate.read_frozen(spec_snap), drift=True) != spec_snap["bytes"]:
            raise PrestateDrift("spec drift before landing")
        if (len(file_rows(candidates)) != spec["expected_candidate_file_count"]
            or tree_digest(candidates) != spec["expected_candidate_tree_sha256"]):
            raise PrestateDrift("candidate root drift before landing")
        for plan in plans:
            if (tree_digest(plan["candidate"]) != plan["candidate_hash"]
                or legacy_hash(plan["legacy"], legacy_roots) != plan["legacy_hash"]):
                raise PrestateDrift("candidate or legacy asset drift before landing")
        if ident(os.fstat(root_fd)) != before["dirs"][""]:
            raise PrestateDrift("controlled root fd identity drift")
        stage_fd = os.dup(owner.fd)
        try:
            for plan in plans:
                target_fd = source_fd = None
                try:
                    relative = plan["target"]["target_relative_path"]
                    target_fd, target_name = parent_fd(root_fd, relative, create=True, created=created)
                    source_fd, source_name = parent_fd(stage_fd, relative, create=False, created=[])
                    moved_identity = ident(stat_at(source_fd, source_name))
                    owner.assert_binding()
                    assert_parent_lineage(root, root_fd, relative, target_fd)
                    plan["owned_tree"] = owner.subtree(relative)
                    child = pilot.open_dir_at(source_fd, source_name)
                    try:
                        if complete_inventory(child) != plan["owned_tree"]:
                            raise LandingError("stage asset complete ownership tree changed")
                    finally:
                        os.close(child)
                    # Acquire recovery handles before the irreversible name change.
                    plan["target_parent_fd"] = os.dup(target_fd)
                    plan["source_parent_fd"] = os.dup(source_fd)
                    plan["leaf"], plan["moved_identity"] = target_name, moved_identity
                    try:
                        rename_exclusive(source_fd, source_name, target_fd, target_name)
                    except OSError as exc:
                        raise LandingError("atomic landing move failed") from exc
                    moved.append(plan)
                    assert_parent_lineage(root, root_fd, relative, target_fd)
                    if ident(stat_at(target_fd, target_name)) != moved_identity:
                        raise LandingError("landed identity changed immediately after move")
                finally:
                    if source_fd is not None:
                        os.close(source_fd)
                    if target_fd is not None:
                        os.close(target_fd)
        finally:
            os.close(stage_fd)
        registered_validation = validate_assets(root, day)
        check_delta(root, before, plans, expected_ledger, day)
        receipt = {
            "schema_version": RECEIPT_SCHEMA, "ok": True, "batch_id": spec["batch_id"],
            "authorization_id": authorization, "authorization_class": "A2", "scope": SCOPE,
            "business_date": day, "target_count": len(plans),
            "prestates": {"ledger_digest": expected_ledger,
                          "candidate_tree_sha256": spec["expected_candidate_tree_sha256"],
                          "spec_sha256": spec_snap["sha256"], "root_files": before["files"],
                          "root_directories": sorted(before["dirs"])},
            "targets": [{"legacy_asset": p["target"]["legacy_asset"],
                         "candidate_relative_path": p["target"]["candidate_relative_path"],
                         "target_relative_path": p["target"]["target_relative_path"],
                         "legacy_prehash": p["legacy_hash"], "candidate_tree_sha256": p["candidate_hash"],
                         "id_map": p["target"]["id_map"], "source_hashes": p["facts"]["source_hashes"],
                         "staged_target_tree_sha256": p["facts"]["final_hash"],
                         "post_target_tree_sha256": tree_digest(p["final"]),
                         "final_ids": p["facts"]["final_ids"]} for p in plans],
            "counts": {"assets": len(plans), "candidate_files": spec["expected_candidate_file_count"],
                       **{key: validation[key] for key in ("sources", "knowledge_documents", "indexes")}},
            "validation": validation, "registered_root_validation": registered_validation,
            "rollback_status": "not_needed", "current_selection_changed": False,
            "vector_changed": False, "tool_vector_provider_runtime_writes": "not_called",
            "mutation_authority_consumed": True,
        }
        cleanup_started = True
        owner.cleanup(moved)
        return receipt
    except Exception as primary:
        if stage is None:
            raise
        if owner is None:
            rollback = {"errors": ["stage ownership initialization failed; preserved"], "remaining": [],
                        "status": "partial_preserved", "stage": str(stage), "cleanup_status": "not_attempted"}
        else:
            rollback = rollback_transaction(root_fd, owner, moved, created, restore=not cleanup_started)
            if not moved and not created and owner.deleted:
                rollback["status"] = "not_started"
            if cleanup_started:
                rollback["cleanup_status"] = "refused_or_failed"
        raise TransactionFailure(failure_receipt(primary, moved, created, rollback, spec)) from primary
    finally:
        os.close(root_fd)
        for plan in plans:
            for key in ("target_parent_fd", "source_parent_fd"):
                if key in plan:
                    os.close(plan[key])
        if owner is not None:
            owner.close()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--candidate-root", type=Path, required=True)
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument("--authorization-id", required=True)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args(argv)
    if not args.apply:
        parser.error("--apply is required; this tool has no default mutation")
    return args


def main(argv: list[str] | None = None) -> int:
    try:
        args = parse_args(argv)
    except SystemExit as exc:
        return int(exc.code)
    try:
        receipt = apply(args.root, args.candidate_root, args.spec, args.authorization_id)
        code = 0
    except TransactionFailure as exc:
        receipt, code = exc.receipt, exc.receipt.get("primary_exit_code", 1)
    except (LandingError, OSError, UnicodeError, ValueError, ledger.LedgerError) as exc:
        receipt = {"schema_version": FAILURE_SCHEMA, "ok": False, "authorization_id": args.authorization_id,
                   "primary_error": str(exc), "rollback_status": "not_started",
                   "remaining_landed_targets": [], "mutation_authority_consumed": False,
                   "current_selection_changed": False, "vector_changed": False,
                   "tool_vector_provider_runtime_writes": "not_called"}
        code = 3 if isinstance(exc, PrestateDrift) else 1
    output = json.dumps(receipt, ensure_ascii=False, sort_keys=True)
    if args.format == "markdown":
        output = "# Knowledge Refresh Batch Landing Receipt\n\n```json\n" + output + "\n```"
    print(output)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
