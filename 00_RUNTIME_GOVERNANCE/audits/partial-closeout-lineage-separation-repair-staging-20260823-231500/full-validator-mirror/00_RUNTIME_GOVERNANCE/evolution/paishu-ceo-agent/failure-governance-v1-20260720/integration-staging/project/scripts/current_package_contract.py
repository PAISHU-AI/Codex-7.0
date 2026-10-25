"""Shared source contract for the sole PAISHU-Codex-Current package."""

PACKAGE_NAME = "PAISHU-Codex-Current"

INCLUDED_PATHS = (
    "00_RUNTIME_GOVERNANCE",
    "AGENTS.md",
    "README.md",
    "RESTORE_ON_NEW_MAC.md",
    "START_HERE.md",
    ".ai_project.md",
    "docs",
    "knowledge-retrieval",
    "portable-runtime",
    "scripts",
    "services",
    "skill_system/codex-v5",
)

# Foreground queue state is a mutable, machine-bound execution ledger.  It
# carries revision/pre-hash/absolute-path approvals and changes while the
# release queue itself is being verified, so it cannot be a Current source
# asset.  Keep this as an exact rooted prefix: the Agent queue engine/catalog
# under portable-runtime and every adjacent governance asset remain included.
CURRENT_PACKAGE_EXCLUDED_SOURCE_PREFIXES = (
    ("00_RUNTIME_GOVERNANCE", "queues"),
)


def is_current_source_excluded(parts: tuple[str, ...]) -> bool:
    """Return whether a project-relative path is outside the Current profile."""
    return any(
        len(parts) >= len(prefix) and parts[: len(prefix)] == prefix
        for prefix in CURRENT_PACKAGE_EXCLUDED_SOURCE_PREFIXES
    )


EXCLUDED_NAMES = {".DS_Store", "__pycache__", ".pytest_cache", ".git"}

# Current carries one build-derived runtime note. Full platform-memory history
# belongs to the personal migration profile and is intentionally excluded from
# freshness comparisons.
CONDENSED_MEMORY_PREFIX = ("portable-runtime", ".codex", "memories")
CONDENSED_MEMORY_RELATIVE_PATH = (
    "portable-runtime/.codex/memories/CURRENT_PACKAGE_RUNTIME.md"
)


def render_condensed_runtime_memory(counts: dict[str, object]) -> str:
    """Render the one semantic Current-memory authority from source counts."""
    return (
        "# PAISHU Codex Current Runtime Memory\n\n"
        "Read When: After restoring the condensed Current administrator package.\n"
        "Owner: PAISHU runtime governance.\n"
        "Update Trigger: Rebuilt automatically from the current runtime manifest.\n"
        "Validation: Run `bash scripts/verify_restored_runtime.sh` and the full release gate.\n\n"
        "This package-scoped note is generated at build time. It is not the owner's "
        "full platform-memory history; use the personal profile for that history.\n\n"
        f"- User-managed Codex Skills: {counts.get('portable_codex_skills', 'dynamic')}\n"
        f"- Personal custom Agents: {counts.get('portable_custom_agents', 'dynamic')}\n"
        f"- Agent-Skill adapters: {counts.get('portable_agent_skills', 'dynamic')}\n"
        "- Active route: `PAISHU Source Route` (Skills only; custom Agents are not routes).\n"
        "- Secrets, login state, raw sessions, and plugin caches are excluded.\n"
    )
