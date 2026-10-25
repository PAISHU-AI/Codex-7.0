"""Compare governed Skill source while preserving Quark's Live-only runtime state.

This is additive to rights_source_selection v1. Its frozen policy, four rights
exclusions, and package projection remain unchanged. The Quark `codex` tree is
checked by path and type before it is skipped; its private bytes are never read.
"""

from __future__ import annotations

import os
import stat
import unicodedata
from pathlib import Path

import rights_source_selection as v1


QUARK_STATE = "quarkclouddrive/codex"
QUARK_TOP = {"config.json", "search", "storage"}


def checked_quark_state(live_root: Path) -> int:
    """Return the entry count of the exact operational tree without body reads."""
    root = live_root / QUARK_STATE
    if not root.exists():
        return 0
    v1.need(root.is_dir() and not root.is_symlink(), "quark_state_type")
    v1.need({entry.name for entry in root.iterdir()} == QUARK_TOP, "quark_state_shape")
    v1.need((root / "config.json").is_file() and not (root / "config.json").is_symlink(), "quark_config_type")
    v1.need(all((root / name).is_dir() and not (root / name).is_symlink() for name in ("search", "storage")), "quark_data_type")
    count = 1
    def onerror(error: OSError) -> None:
        raise error

    for folder, children, files in os.walk(root, followlinks=False, onerror=onerror):
        for name in children + files:
            path = Path(folder) / name
            v1.need(not path.is_symlink(), "quark_state_symlink")
            v1.need(path.is_dir() or (path.is_file() and path.suffix in {".json", ".jsonl"}), "quark_state_entry")
            count += 1
    return count


def live_source_inventory(live_root: Path) -> tuple[list[dict[str, object]], int]:
    """Inventory Live Skill code without hashing the operational Quark tree."""
    root = v1.pathcheck(live_root, live_root, True)
    runtime_count = checked_quark_state(root)
    rows: list[dict[str, object]] = []
    seen: set[str] = set()

    def walk(folder: Path) -> None:
        entries = sorted(os.scandir(folder), key=lambda entry: entry.name)
        for entry in entries:
            path = Path(entry.path)
            relative = path.relative_to(root).as_posix()
            folded = unicodedata.normalize("NFC", relative).casefold()
            v1.need(relative == unicodedata.normalize("NFC", relative) and folded not in seen, "name_alias")
            seen.add(folded)
            v1.need(not entry.is_symlink(), "symlink")
            if relative == QUARK_STATE and runtime_count:
                continue
            if entry.is_dir(follow_symlinks=False):
                if entry.name in v1.IGNORED:
                    continue
                rows.append({"path": relative, "type": "directory", "mode": stat.S_IMODE(path.stat().st_mode), "size": 0, "sha256": v1.sha(b"")})
                walk(path)
            elif entry.is_file(follow_symlinks=False):
                if entry.name in v1.IGNORED or entry.name.endswith((".pyc", ".pyo")):
                    continue
                data = v1.read(path, root)
                rows.append({"path": relative, "type": "file", "mode": stat.S_IMODE(path.stat().st_mode), "size": len(data), "sha256": v1.sha(data)})
            else:
                v1.need(False, "entry_type")

    walk(root)
    return sorted(rows, key=lambda row: str(row["path"])), runtime_count


class Selection(v1.Selection):
    """Keep v1 policy/projection; add a truthful code-source parity receipt."""

    def recheck(self) -> "Selection":
        return type(self)(self.project, self.path, self.digest)

    def parity(self, live_root: Path | None = None) -> dict[str, object]:
        return self.source_parity(live_root)

    def source_parity(self, live_root: Path | None = None) -> dict[str, object]:
        live = live_root or Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))) / "skills"
        live = v1.pathcheck(Path(live), Path(live), True)
        portable = v1.inventory(self.project / "portable-runtime/.codex/skills", True)
        observed, runtime_count = live_source_inventory(live)
        for excluded in self.policy["excluded"]:
            state = v1.inventory(live / Path(excluded["relative_root"]).name)
            v1.need(v1.packed(state) == v1.packed(excluded["inventory"]) and v1.sha(v1.packed(state)) == excluded["tree_sha256"], "live_excluded_tree_drift")

        raw_equal = v1.packed(v1.parity_view(portable)) == v1.packed(v1.parity_view(observed))
        expected = [dict(row) for row in self.selected]
        actual = [dict(row) for row in observed if str(row["path"]).split("/")[0] not in v1.NAMES]
        index_path = "yonghu-preferences/user-skills/installed-professional-skills-index.md"
        live_index = v1.project_index(v1.read(live / index_path, live))
        for table, index in ((expected, self.projected_index), (actual, live_index)):
            for row in table:
                if row["path"] == index_path:
                    row.update(size=len(index), sha256=v1.sha(index))
        selected_equal = v1.packed(v1.parity_view(expected)) == v1.packed(v1.parity_view(actual))
        v1.need(raw_equal and selected_equal, "unexpected_selected_live_source_diff")

        portable_modes = {row["path"]: row["mode"] for row in portable}
        mode_differences = sorted(row["path"] for row in observed if row["path"] in portable_modes and row["mode"] != portable_modes[row["path"]])
        return {
            "code_source_parity": True,
            "selected_code_source_parity": True,
            "raw_disk_parity": runtime_count == 0,
            "quark_runtime_entries_preserved": runtime_count,
            "directory_or_file_mode_differences": mode_differences,
            "runtime_state_content_read": False,
            "memory_mutation_authority": False,
        }
