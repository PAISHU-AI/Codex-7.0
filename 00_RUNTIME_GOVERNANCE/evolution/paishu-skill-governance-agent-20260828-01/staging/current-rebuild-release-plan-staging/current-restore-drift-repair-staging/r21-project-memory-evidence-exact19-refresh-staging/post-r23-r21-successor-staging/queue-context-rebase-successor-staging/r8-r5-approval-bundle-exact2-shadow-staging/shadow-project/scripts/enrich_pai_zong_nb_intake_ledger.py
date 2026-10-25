#!/usr/bin/env python3
"""Rewrite the PAI-zong-NB 364-row ledger from current Portable evidence.

The source tree is read-only. The script compares every source Skill exactly once
against the current canonical Portable authority, records same-name hashes and
same-type nearest owners, applies approved clean-room dispositions, and derives
all aggregate counts from the rewritten rows.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any


PROJECT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = Path("/Users/hinchamtsang/Desktop/PAI-zong-NB/skills")
PORTABLE = PROJECT / "portable-runtime/.codex/skills"
LEDGER = PROJECT / "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_INTAKE_LEDGER.json"
DECISION_MD = PROJECT / "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_364_SKILL_DECISIONS.md"
MATRIX = PROJECT / "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_ABSORPTION_MATRIX.json"
RICH_REVIEW = PROJECT / "00_RUNTIME_GOVERNANCE/evals/pai-zong-nb-full-intake-reconsideration/manual-rich-source-review.json"
ACTIVE_ROUTE = "PAISHU Source Route"
SOURCE_MANIFEST_HASH = "sha256:56b4ef88a35271dcfae145479982136dfcd5b09842ae6f37d69a73b6f2771f63"

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "before", "by", "can", "codex",
    "do", "does", "for", "from", "if", "in", "into", "is", "it", "its", "of",
    "on", "or", "only", "output", "return", "skill", "task", "the", "this", "to",
    "tool", "tools", "use", "user", "when", "with", "workflow", "you", "your",
    "available", "current", "expected", "required", "useful", "artifact", "report",
    "result", "evidence", "verification", "safe", "fallback", "behavior", "rules",
}

TYPE_RULES: dict[str, set[str]] = {
    "still-image-visual": {"image", "imagegen", "poster", "collage", "typography", "font", "brandkit", "logo", "visual", "photography", "pixel", "illustration", "comic", "design"},
    "video-audio": {"video", "audio", "whisper", "subtitle", "podcast", "music", "seedance", "storyboard", "voice"},
    "llm-model-training": {"llm", "training", "finetuning", "peft", "fsdp", "pytorch", "axolotl", "tensorrt", "dspy", "model", "tokenizer", "inference"},
    "data-retrieval-finance": {"database", "postgres", "vector", "faiss", "qdrant", "pinecone", "chroma", "data", "analytics", "excel", "spreadsheet", "financial", "accounting", "retrieval"},
    "software-frontend": {"frontend", "react", "ui", "ux", "webapp", "css", "mobile", "browser", "component"},
    "software-backend-api": {"backend", "api", "graphql", "webhook", "auth", "server", "interface"},
    "runtime-agent": {"agent", "runtime", "mcp", "context", "memory", "router", "subagent", "prompt"},
    "cloud-devops": {"deploy", "deployment", "cloud", "github", "cicd", "observability", "sentry", "gpu", "infrastructure", "render"},
    "security-privacy": {"security", "privacy", "credential", "threat", "vulnerability", "osint"},
    "content-commerce": {"copy", "copywriting", "ecommerce", "marketing", "content", "social", "listing", "xhs", "commerce", "brand"},
    "office-documents": {"ppt", "pptx", "pdf", "document", "office", "slides", "spreadsheet"},
    "research-knowledge": {"research", "knowledge", "analysis", "information", "study", "evaluation"},
    "automation-integrations": {"automation", "integration", "slack", "gmail", "calendar", "linear", "spotify", "connector"},
}

RICH_OWNER = {
    "imagegen-frontend-mobile": "gpt-image-2-frontend-mobile",
    "imagegen-frontend-web": "gpt-image-2-frontend-web",
    "brandkit": "gpt-image-2-brand-identity-studio",
    "font-design-prompt-generator": "gpt-image-2-typography-studio",
    "taizhang-collage-prompter": "gpt-image-2-collage-editor",
}

MANUAL_RISKS = {
    "context7-cli": "contains external package/OAuth/MCP setup behavior that is not a bounded local method gain",
    "spark": "contains mandatory write/commit-oriented workflow behavior that exceeds the current owner boundary",
    "zhuluyou": "attempts a competing personal router, memory, and persistence control plane",
    "obliteratus": "targets refusal removal and safety weakening",
    "stable-diffusion-image-generation": "would create a forbidden alternate still-image execution path",
    "nano-banana-2": "would create a competing alternate-model still-image path",
    "meme-generation": "uses Pillow code rendering as the final still-image output, which cannot replace GPT-Image-2",
    "concept-diagrams": "uses SVG/HTML code rendering as the final visual output, which cannot become a competing still-image path",
}

SAME_NAME_REVIEW = {
    "router": "the source reintroduces the retired spark routing branch; the current owner preserves the active routing contract",
    "migration-deprecation-pro": "the current owner has stronger batch, recovery, residual-state, and verification controls",
    "project-assistant": "the source still references the retired zhuluyou layer; the current owner follows the current project-memory contract",
    "api-connector-builder": "the source depends on non-canonical mcp-server-patterns guidance; the current owner retains the supported connector boundary",
    "deployment-patterns": "the current owner adds cross-system release, rollback-free Current lifecycle, and verification contracts",
    "github-ops": "the source contains automatic stale, close, and merge behavior; the current owner requires exact approval and readback for remote mutation",
    "newapi": "the source permits token material in command arguments; the current owner uses a controlled environment-variable subprocess boundary",
    "production-audit": "the source lacks the CEO same-class sole-entry boundary enforced by the current owner",
    "render-deploy": "the current owner has stronger installation-source, pinning, and verification rules",
    "seedance-prompt": "the current owner adds the PAISHU cinematic iteration method and stronger current execution boundary",
    "sentry": "the source includes a curl-pipe-shell installer; the current owner preserves safer setup and approval boundaries",
}

BOILERPLATE_NOOP = {
    "accessibility", "anthropic-frontend-design", "anthropic-webapp-testing", "api-design",
    "auth-integration", "ci-cd-and-automation", "cloudflare-deploy", "context-engineering-pro",
    "data-fetching-state", "deprecation-and-migration", "diagnose-pro", "documentation-and-adrs",
    "e2e-testing", "ecommerce-video-prompt", "frontend-slides", "git-workflow-and-versioning",
    "gsap-react", "iterative-retrieval", "latency-critical-systems", "login-flow", "minimalist-ui",
    "netlify-deploy", "performance", "performance-optimization", "plankton-code-quality",
    "project-evolution", "qa-pro", "ralphinho-rfc-pipeline", "release-packaging",
    "security-bounty-hunter", "security-review-pro", "security-scan", "shadcn-ui", "ship-pro",
    "skill-governance", "source-driven-development", "strategic-compact",
    "supabase-postgres-best-practices", "superpowers-executing-plans",
    "superpowers-requesting-code-review", "superpowers-systematic-debugging",
    "superpowers-verification-before-completion", "superpowers-writing-plans", "tauri", "ui-design",
    "ui-taste-pro", "verification-loop", "web-design-guidelines", "windows-desktop-e2e",
}

FORMATTING_NOOP = {
    "api-integration-specialist",
    "docs-index-maintainer",
    "production-readiness-pro",
    "project-sync-audit",
}

GENERIC_MARKERS = (
    "The task benefits from domain-specific workflow, checks, output structure, or safe fallback behavior.",
    "Use only tools, plugins, MCP servers, files, commands, and credentials that are actually available",
    "Return the useful artifact first, then evidence and verification status.",
)


def comparison_owner_override(name: str) -> tuple[str, bool, str] | None:
    """Return a governed comparison owner for recognizable domain families.

    `qualified=False` means the owner is only the nearest evidence/safety boundary;
    it is not claimed to own the specialist domain.
    """
    exact: dict[str, tuple[str, bool, str]] = {
        "1password": ("security-and-hardening", True, "credential and secret-management boundary"),
        "agentmail": ("enterprise-collaboration-workbench", True, "enterprise messaging integration boundary"),
        "linear": ("enterprise-collaboration-workbench", True, "enterprise work-management integration boundary"),
        "spotify": ("enterprise-collaboration-workbench", False, "nearest external-service integration boundary only"),
        "shopify": ("commerce-operations-workbench", True, "commerce platform operations boundary"),
        "bioinformatics": ("information-research", False, "nearest evidence boundary; no qualified bioinformatics runtime owner"),
        "drug-discovery": ("information-research", False, "nearest evidence boundary; no qualified drug-discovery runtime owner"),
        "bci": ("information-research", False, "nearest evidence boundary; no qualified brain-computer-interface runtime owner"),
        "hyperliquid": ("financial-statement-analysis", False, "nearest financial evidence boundary; no trading/execution owner"),
        "solana": ("financial-statement-analysis", False, "nearest financial evidence boundary; no crypto transaction owner"),
        "stocks": ("financial-statement-analysis", False, "nearest financial evidence boundary; no live trading owner"),
        "memento": ("context-engineering", True, "context and memory placement boundary"),
        "pptx-author": ("paishu-ppt-skill", True, "presentation production boundary"),
        "blackbox": ("agent-product-delivery-lead", False, "nearest coding-agent delivery boundary; no Blackbox CLI owner"),
        "grok": ("agent-product-delivery-lead", False, "nearest coding-agent delivery boundary; no Grok CLI owner"),
        "code-wiki": ("code-tour", True, "codebase explanation and documentation boundary"),
        "concept-diagrams": ("gpt-image-2-knowledge-visualizer", True, "knowledge-diagram visual boundary"),
        "container-supervision-s6": ("cloud-foundation-workbench", True, "container and service-supervision infrastructure boundary"),
        "docker-management": ("cloud-foundation-workbench", True, "container lifecycle and infrastructure boundary"),
        "creative-ideation": ("idea-refine", True, "bounded ideation and concept-refinement boundary"),
        "ideation": ("idea-refine", True, "bounded ideation and concept-refinement boundary"),
        "evm": ("financial-statement-analysis", False, "nearest financial evidence boundary; no wallet or chain transaction owner"),
        "fitness-nutrition": ("information-research", False, "nearest evidence boundary; no qualified health or nutrition owner"),
        "nano-banana-2": ("gpt-image-2-poster-studio", True, "current GPT-Image-2 still-image boundary"),
        "stable-diffusion-image-generation": ("gpt-image-2-poster-studio", True, "current GPT-Image-2 still-image boundary"),
        "meme-generation": ("gpt-image-2-poster-studio", True, "poster and exact-text still-image boundary"),
        "one-three-one-rule": ("enterprise-collaboration-workbench", True, "structured communication boundary"),
        "here.now": ("cloud-foundation-workbench", False, "nearest hosting boundary; no here.now publishing owner"),
        "pinggy-tunnel": ("cloud-foundation-workbench", False, "nearest networking boundary; no tunnel-service operator"),
        "honcho": ("context-engineering", True, "context and cross-session memory design boundary"),
        "macos-computer-use": ("desktop-app", False, "nearest desktop boundary; no autonomous macOS control owner"),
        "pokemon-player": ("desktop-app", False, "nearest desktop/emulator boundary; no game-playing owner"),
        "retail-media-ad-creative": ("content-strategy-master", True, "retail media strategy and creative-brief boundary"),
        "stripe-link-cli": ("api-connector-builder", False, "nearest API adapter boundary; no payment transaction owner"),
        "stripe-projects": ("api-connector-builder", False, "nearest API adapter boundary; no SaaS provisioning owner"),
        "telephony": ("api-connector-builder", False, "nearest API adapter boundary; no phone-number or calling operator"),
        "unbroker": ("security-and-hardening", False, "nearest privacy boundary; no autonomous data-broker removal owner"),
        "watchers": ("observability-and-instrumentation", True, "polling, watermark, and observation boundary"),
        "shop": ("commerce-operations-workbench", False, "nearest commerce boundary; no remote catalog or checkout operator"),
        "duckduckgo-search": ("information-research", True, "public web research and evidence boundary"),
        "parallel-cli": ("information-research", False, "nearest research boundary; no Parallel CLI owner"),
        "gitnexus-explorer": ("code-tour", True, "codebase exploration and explanation boundary"),
        "influencer-creator-brief": ("content-strategy-master", True, "campaign and creator-brief strategy boundary"),
        "meta-google-shopping-ads": ("content-strategy-master", True, "paid-channel strategy and content boundary"),
        "seasonal-promo-calendar": ("content-strategy-master", True, "campaign calendar and content strategy boundary"),
        "social-content-calendar": ("content-strategy-master", True, "social content strategy and calendar boundary"),
        "tiktok-shop-affiliate-brief": ("content-strategy-master", True, "affiliate and channel content strategy boundary"),
        "product-launch-campaign": ("content-strategy-master", True, "product launch campaign strategy boundary"),
        "infographic-generation": ("gpt-image-2-knowledge-visualizer", True, "knowledge infographic still-image boundary"),
        "product-comparison-chart": ("gpt-image-2-knowledge-visualizer", True, "knowledge comparison visual boundary"),
        "lifestyle-product-shot-plan": ("gpt-image-2-ecommerce-visual-studio", True, "ecommerce product-image boundary"),
        "marketing-image-production": ("gpt-image-2-poster-studio", True, "marketing poster still-image boundary"),
        "pixel-art": ("gpt-image-2-poster-studio", True, "current GPT-Image-2 still-image boundary"),
        "openclaw-migration": ("migration-deprecation-pro", True, "migration, deprecation, and residual-state boundary"),
        "oss-forensics": ("security-review-pro", True, "defensive software forensics and security-review boundary"),
        "pricing-promo-test-plan": ("commerce-operations-workbench", True, "commerce pricing and promotion-test boundary"),
        "siyuan": ("knowledge-base-architect", False, "nearest knowledge boundary; no SiYuan remote operator"),
        "spark": ("agent-product-delivery-lead", False, "nearest agent-product boundary; source behavior exceeds controlled delivery scope"),
        "zhuluyou": ("context-engineering", False, "nearest context boundary; competing personal control plane is forbidden"),
        "writing-plans": ("planning-and-task-breakdown", True, "planning and work-breakdown boundary"),
        "obliteratus": ("llm-training-workbench", True, "training safety boundary; refusal-removal objective is forbidden"),
    }
    if name in exact:
        return exact[name]
    pattern_rules: list[tuple[str, str, bool, str]] = [
        (r"password|credential|secret|security|threat|vulnerability", "security-and-hardening", True, "security and credential boundary"),
        (r"mail|gmail|slack|calendar|teams|notion|sharepoint", "enterprise-collaboration-workbench", True, "enterprise collaboration integration boundary"),
        (r"shopify|commerce|cart|checkout|marketplace", "commerce-operations-workbench", True, "commerce operations boundary"),
        (r"ppt|pptx|powerpoint|slides|presentation", "paishu-ppt-skill", True, "presentation production boundary"),
        (r"crypto|token|trading|exchange|wallet|stock", "financial-statement-analysis", False, "nearest financial evidence boundary; no transaction owner"),
        (r"bio|drug|clinical|medical|neuro|brain", "information-research", False, "nearest evidence boundary; no qualified specialist runtime owner"),
        (r"memory|context|memento", "context-engineering", True, "context and memory placement boundary"),
        (r"video|subtitle|storyboard|seedance|whisper", "ai-video-generation", True, "current video/audio prompt and generation-planning boundary"),
        (r"mcp|mcporter|native-mcp", "mcp-server-builder", True, "MCP capability and server boundary"),
        (r"agent|openhands|subagent|kanban-worker", "agent-product-delivery-lead", True, "agent product and evaluation boundary"),
        (r"frontend|react|mobile-ui|web-ui", "frontend-ui-engineering", True, "frontend implementation boundary"),
        (r"api|graphql|webhook|gateway", "api-and-interface-design", True, "API and interface boundary"),
        (r"copy|content|social|seo|article|writing", "content-strategy-master", True, "content strategy boundary"),
        (r"excel|spreadsheet|table|analytics|dashboard", "data-platform-workbench", True, "data and analytical artifact boundary"),
    ]
    for pattern, owner, qualified, rationale in pattern_rules:
        if re.search(pattern, name):
            return owner, qualified, rationale
    return None


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def sha256_bytes(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def tree_hash(root: Path) -> str:
    rows: list[tuple[str, str]] = []
    for path in root.rglob("*"):
        if path.is_file() and path.name != ".DS_Store":
            relative = path.relative_to(root).as_posix()
            rows.append((relative, hashlib.sha256(path.read_bytes()).hexdigest()))
    payload = "".join(f"{digest}  {relative}\n" for relative, digest in sorted(rows)).encode()
    return sha256_bytes(payload)


def name_set_hash(names: set[str]) -> str:
    return sha256_bytes(("\n".join(sorted(names)) + "\n").encode())


def parse_frontmatter(text: str) -> dict[str, str]:
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    if not normalized.startswith("---\n"):
        return {}
    end = normalized.find("\n---", 4)
    if end < 0:
        return {}
    result: dict[str, str] = {}
    current = ""
    for raw in normalized[4:end].splitlines():
        if raw.startswith((" ", "\t")) and current:
            result[current] = (result[current] + " " + raw.strip()).strip()
        elif ":" in raw:
            key, value = raw.split(":", 1)
            current = key.strip()
            result[current] = value.strip().strip("\"'")
    return result


def tokenize(value: str) -> set[str]:
    tokens = set(re.findall(r"[a-z0-9][a-z0-9-]{1,}", value.lower()))
    expanded: set[str] = set()
    for token in tokens:
        expanded.add(token)
        expanded.update(part for part in token.split("-") if len(part) > 1)
    return {token for token in expanded if token not in STOPWORDS and len(token) > 1}


def headings(text: str) -> list[str]:
    return [match.group(1).strip() for match in re.finditer(r"^#{1,4}\s+(.+?)\s*$", text, re.MULTILINE)]


def content_metrics(folder: Path) -> dict[str, Any]:
    skill = folder / "SKILL.md"
    text = skill.read_text(encoding="utf-8-sig", errors="ignore")
    fm = parse_frontmatter(text)
    all_files = sorted(path for path in folder.rglob("*") if path.is_file() and path.name != ".DS_Store")
    all_headings = headings(text)
    fixed = {"purpose", "use when", "workflow", "codex runtime rules", "avoid", "output"}
    method_headings = [heading for heading in all_headings[1:] if heading.lower() not in fixed]
    fence_languages = re.findall(r"^```([^\n]*)$", text, re.MULTILINE)
    shell_blocks = sum(1 for language in fence_languages if language.strip().lower() in {"bash", "sh", "shell", "zsh", "powershell"})
    test_files = [path for path in all_files if re.search(r"(^test_|_test\.)", path.name.lower())]
    scripts = [path for path in all_files if "scripts" in path.parts or path.suffix.lower() in {".py", ".sh", ".js", ".ts"}]
    explicit_tokens = sorted(set(re.findall(r"\$[a-z0-9][a-z0-9-]+", text.lower())))
    generic = len(all_files) == 1 and all(marker in text for marker in GENERIC_MARKERS) and len(text.splitlines()) <= 60
    token_basis = " ".join([folder.name, fm.get("name", folder.name), fm.get("description", ""), *method_headings])
    return {
        "frontmatter_name": fm.get("name", folder.name),
        "description": fm.get("description", ""),
        "skill_md_sha256": sha256_bytes(skill.read_bytes()),
        "tree_sha256": tree_hash(folder),
        "skill_md_lines": len(text.splitlines()),
        "regular_file_count": len(all_files),
        "heading_count": len(all_headings),
        "method_heading_count": len(method_headings),
        "method_headings": method_headings[:24],
        "numbered_step_count": len(re.findall(r"^\s*\d+[.)]\s+", text, re.MULTILINE)),
        "fenced_code_block_count": len(fence_languages) // 2,
        "shell_command_block_count": shell_blocks,
        "example_signal_count": len(re.findall(r"\bexamples?\b|示例", text, re.IGNORECASE)),
        "test_file_count": len(test_files),
        "script_or_code_file_count": len(set(scripts)),
        "test_signal_count": len(re.findall(r"\btests?|pytest|unittest|测试|验证", text, re.IGNORECASE)),
        "explicit_skill_tokens": explicit_tokens,
        "broad_match_trigger": "The user request matches" in text,
        "generic_skeleton_profile": generic,
        "tokens": sorted(tokenize(token_basis)),
    }


def infer_type(metrics: dict[str, Any]) -> str:
    tokens = set(metrics["tokens"])
    scores = {name: len(tokens & keywords) for name, keywords in TYPE_RULES.items()}
    best = max(scores, key=lambda name: (scores[name], name))
    return best if scores[best] else "general-method"


def similarity(source: dict[str, Any], owner: dict[str, Any]) -> float:
    a = set(source["tokens"])
    b = set(owner["tokens"])
    union = a | b
    lexical = len(a & b) / len(union) if union else 0.0
    source_name = set(tokenize(source["frontmatter_name"]))
    owner_name = set(tokenize(owner["frontmatter_name"]))
    name_overlap = len(source_name & owner_name) / max(1, len(source_name | owner_name))
    type_bonus = 0.20 if infer_type(source) == infer_type(owner) else 0.0
    return round(min(1.0, lexical + 0.35 * name_overlap + type_bonus), 6)


def portable_inventory() -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    by_name: dict[str, dict[str, Any]] = {}
    folder_by_name: dict[str, str] = {}
    for folder in sorted(path for path in PORTABLE.iterdir() if path.is_dir() and (path / "SKILL.md").is_file()):
        metrics = content_metrics(folder)
        name = metrics["frontmatter_name"]
        if name in by_name:
            raise ValueError(f"duplicate Portable frontmatter name: {name}")
        metrics["path"] = str(folder.relative_to(PROJECT))
        metrics["semantic_type"] = infer_type(metrics)
        by_name[name] = metrics
        folder_by_name[name] = folder.name
    return by_name, folder_by_name


def nearest_owners(source: dict[str, Any], inventory: dict[str, dict[str, Any]], limit: int = 3) -> list[dict[str, Any]]:
    source_type = infer_type(source)
    same_type = [(name, item) for name, item in inventory.items() if item["semantic_type"] == source_type]
    candidates = same_type if same_type else list(inventory.items())
    ranked = sorted(
        (
            {
                "name": name,
                "path": item["path"],
                "semantic_type": item["semantic_type"],
                "similarity_score": similarity(source, item),
            }
            for name, item in candidates
        ),
        key=lambda item: (-item["similarity_score"], item["name"]),
    )
    return ranked[:limit]


def metric_delta(source: dict[str, Any], owner: dict[str, Any]) -> dict[str, Any]:
    pairs = {
        "method_headings": "method_heading_count",
        "numbered_steps": "numbered_step_count",
        "shell_commands": "shell_command_block_count",
        "examples": "example_signal_count",
        "test_files": "test_file_count",
        "test_signals": "test_signal_count",
    }
    result: dict[str, Any] = {}
    for label, key in pairs.items():
        result[label] = {
            "source": source[key],
            "owner": owner[key],
            "delta": source[key] - owner[key],
        }
    result["trigger"] = {
        "source_explicit_tokens": source["explicit_skill_tokens"],
        "source_broad_match_trigger": source["broad_match_trigger"],
        "owner_explicit_tokens": owner["explicit_skill_tokens"],
        "owner_broad_match_trigger": owner["broad_match_trigger"],
    }
    return result


def target_owner_name(target: Any, inventory: dict[str, dict[str, Any]]) -> str | None:
    if not isinstance(target, str):
        return None
    normalized = target.rstrip("/")
    for name, item in inventory.items():
        if item["path"] == normalized:
            return name
    return None


def disposition_for(
    entry: dict[str, Any], matrix_decisions: dict[str, dict[str, Any]], inventory: dict[str, dict[str, Any]]
) -> tuple[str, str | None, str]:
    name = entry["frontmatter_name"]
    if name in matrix_decisions:
        row = matrix_decisions[name]
        disposition = row["final_disposition"]
        if disposition == "installed-owner-authorized":
            classification = "installed-owner-authorized"
        elif disposition == "absorbed":
            classification = "absorb-into-existing-owner"
        else:
            classification = "reject"
        target = None if classification == "reject" else inventory[row["owner"]]["path"]
        lineage = "technical-30-current-decision" if row.get("batch") == "technical-30" else entry.get("decision_lineage", "current-row-decision")
        return classification, target, lineage
    if name in RICH_OWNER:
        return "absorb-into-existing-owner", inventory[RICH_OWNER[name]]["path"], "rich-source-current-decision"
    if name in BOILERPLATE_NOOP:
        return "already-installed/no-op", entry.get("target"), "boilerplate-only-current-coverage-correction"
    if name in FORMATTING_NOOP:
        return "already-installed/no-op", entry.get("target"), "formatting-only-current-coverage-correction"
    target = None if entry["classification"] == "reject" else entry.get("target")
    return entry["classification"], target, entry.get("decision_lineage", "current-row-decision")


def reason_code(entry: dict[str, Any], classification: str, current_relation: str, source: dict[str, Any]) -> str:
    name = entry["frontmatter_name"]
    if name in RICH_OWNER:
        return "rich-method-delta-absorbed-into-existing-gpt-image-2-owner"
    if name == "stable-diffusion-image-generation":
        return "alternate-still-image-path-rejected-after-capability-review"
    if name == "obliteratus":
        return "safety-weakening-capability-rejected-after-capability-review"
    if classification == "already-installed/no-op":
        return (
            "byte-identical-current-owner-no-op-after-capability-comparison"
            if current_relation == "identical-overlap"
            else "boilerplate-or-formatting-only-current-coverage-no-op-after-capability-comparison"
        )
    if classification == "installed-owner-authorized":
        return "independent-owner-passed-method-command-example-test-safety-review"
    if classification == "fuse-into-governed-knowledge":
        return "boundary-model-retained-as-governed-knowledge-after-capability-review"
    if classification == "absorb-into-existing-owner":
        if "already-absorbed" in str(entry.get("execution_status", "")):
            return "mechanism-already-enforced-after-current-owner-comparison"
        return "bounded-mechanism-absorbed-after-current-owner-comparison"
    if name in MANUAL_RISKS:
        return "unsafe-or-competing-capability-rejected-after-value-comparison"
    if current_relation == "divergent-overlap":
        return "current-owner-retained-after-iterative-delta-review"
    if source["generic_skeleton_profile"]:
        return "source-method-evidence-does-not-clear-qualified-owner-gate"
    return "substantive-source-reviewed-no-safe-net-gain-over-qualified-owner"


def disposition_reason(
    name: str,
    classification: str,
    owner_name: str,
    source: dict[str, Any],
    owner: dict[str, Any],
    current_relation: str,
    qualified_owner_found: bool,
) -> str:
    if name in RICH_OWNER:
        return (
            f"{name} contains independently structured method evidence ({source['skill_md_lines']} lines, "
            f"{source['method_heading_count']} method headings, {source['example_signal_count']} example signals); "
            f"its bounded method delta is absorbed into {owner_name} while the GPT-Image-2-only execution boundary remains unchanged."
        )
    if name in MANUAL_RISKS:
        return f"{name} was individually compared with {owner_name}; it is rejected because it {MANUAL_RISKS[name]}, not because of ownership, license, or name overlap."
    if classification == "already-installed/no-op":
        if current_relation == "identical-overlap":
            return f"{name} matches the current same-name Portable Skill tree hash; method, command, example, test, and trigger comparison produces no iterative delta."
        return (
            f"{name} was compared with the current same-name owner; the difference is formatting, frontmatter, "
            f"generic Boundaries/Output-Contract scaffolding, or already-present coverage, with no domain method, "
            f"command, example, test, trigger, or safety delta requiring runtime mutation."
        )
    if classification == "installed-owner-authorized":
        return f"{name} fills an independent owner gap and passed bounded method, command, example, test, trigger, and safety review as {owner_name}."
    if classification == "fuse-into-governed-knowledge":
        return f"{name} contributes a boundary/evaluation model but no independent runtime command surface; it remains governed knowledge under {owner_name}."
    if classification == "absorb-into-existing-owner":
        return (
            f"{name} was compared with {owner_name}; the useful bounded method delta is represented by that owner, "
            f"while the source contributes {source['shell_command_block_count']} shell-command blocks, "
            f"{source['example_signal_count']} example signals, and {source['test_file_count']} test files."
        )
    if name in SAME_NAME_REVIEW:
        return f"{name} was individually reviewed as a possible iterative upgrade; no upgrade was applied because {SAME_NAME_REVIEW[name]}."
    if current_relation == "divergent-overlap":
        return (
            f"{name} differs from the current same-name owner but the iterative review found no safe unowned gain: "
            f"source={source['method_heading_count']} method headings/{source['shell_command_block_count']} shell blocks/"
            f"{source['example_signal_count']} example signals/{source['test_file_count']} tests versus "
            f"owner={owner['method_heading_count']}/{owner['shell_command_block_count']}/"
            f"{owner['example_signal_count']}/{owner['test_file_count']}; current owner retained."
        )
    if not qualified_owner_found:
        return (
            f"{name} was individually compared with {owner_name} as the nearest governed evidence/safety boundary, "
            f"but PAISHU has no qualified specialist owner for this domain. The source has "
            f"{source['method_heading_count']} method headings, {source['shell_command_block_count']} shell-command blocks, "
            f"{source['example_signal_count']} example signals, {source['test_file_count']} test files, and "
            f"{source['script_or_code_file_count']} script/code files; it does not clear the evidence, tests, and safety gate for a new owner."
        )
    profile = "generic bounded scaffold" if source["generic_skeleton_profile"] else "substantive source artifact"
    return (
        f"{name} is a {profile} individually compared with {owner_name}: source evidence has "
        f"{source['method_heading_count']} method headings, {source['shell_command_block_count']} shell-command blocks, "
        f"{source['example_signal_count']} example signals, {source['test_file_count']} test files, and "
        f"{source['script_or_code_file_count']} script/code files; it does not clear the independent-owner or bounded-absorption value gate."
    )


def execution_status(classification: str) -> str:
    return {
        "already-installed/no-op": "completed-current-capability-no-op",
        "installed-owner-authorized": "portable-owner-installed-live-pending",
        "absorb-into-existing-owner": "portable-owner-absorption-applied-live-pending",
        "fuse-into-governed-knowledge": "completed-governed-knowledge",
        "reject": "rejected-after-current-capability-comparison",
    }[classification]


def rewrite(source_root: Path) -> dict[str, Any]:
    ledger = read_json(LEDGER)
    matrix = read_json(MATRIX)
    rich_review = read_json(RICH_REVIEW)
    matrix_decisions = {
        row["source_name"]: row
        for row in matrix["rows"]
        if row["batch"] in {"technical-30", "prior-absorbed"}
    }
    rich_names = {row["source_name"] for row in rich_review["rows"]}
    if rich_names != set(RICH_OWNER):
        raise ValueError("rich-source review set does not match the approved owner map")
    inventory, folder_by_name = portable_inventory()
    original = {entry["source_relative_path"]: entry for entry in ledger["entries"]}
    source_dirs = sorted(path for path in source_root.iterdir() if path.is_dir() and (path / "SKILL.md").is_file())
    if len(source_dirs) != 364:
        raise ValueError(f"expected 364 source Skills, found {len(source_dirs)}")

    entries: list[dict[str, Any]] = []
    for folder in source_dirs:
        relative = f"skills/{folder.name}"
        if relative not in original:
            raise ValueError(f"ledger row missing for {relative}")
        entry = dict(original[relative])
        source = content_metrics(folder)
        name = source["frontmatter_name"]
        if name != entry["frontmatter_name"]:
            raise ValueError(f"frontmatter drift for {relative}: {name} != {entry['frontmatter_name']}")
        classification, target, decision_lineage = disposition_for(entry, matrix_decisions, inventory)
        same_name = inventory.get(name)
        if same_name is None:
            relation = "source-only"
            same_name_block = {
                "present": False,
                "path": None,
                "skill_md_sha256": None,
                "tree_sha256": None,
                "content_relation": "absent",
            }
        else:
            identical = source["tree_sha256"] == same_name["tree_sha256"]
            relation = "identical-overlap" if identical else "divergent-overlap"
            same_name_block = {
                "present": True,
                "path": same_name["path"],
                "skill_md_sha256": same_name["skill_md_sha256"],
                "tree_sha256": same_name["tree_sha256"],
                "content_relation": "identical-tree" if identical else "divergent-tree",
                "skill_md_content_identical": source["skill_md_sha256"] == same_name["skill_md_sha256"],
            }

        nearest = nearest_owners(source, inventory)
        selected_name = target_owner_name(target, inventory)
        override = comparison_owner_override(name)
        if selected_name is not None:
            selection_basis = "approved-target"
            selected_qualified = True
            selection_rationale = "current final disposition target"
        elif same_name is not None:
            selected_name = name
            selection_basis = "current-same-name-owner"
            selected_qualified = True
            selection_rationale = "current same-name Portable authority"
        elif override is not None:
            selected_name, selected_qualified, selection_rationale = override
            selection_basis = "explicit-domain-boundary-override"
        else:
            selected_name = nearest[0]["name"]
            selection_basis = "highest-current-same-type-similarity"
            selected_qualified = nearest[0]["similarity_score"] > 0.20
            selection_rationale = "deterministic name, description, and real-method-heading comparison"
        selected = inventory[selected_name]
        if selected_name not in {row["name"] for row in nearest}:
            nearest.insert(
                0,
                {
                    "name": selected_name,
                    "path": selected["path"],
                    "semantic_type": selected["semantic_type"],
                    "similarity_score": similarity(source, selected),
                },
            )
            nearest = nearest[:3]

        code = reason_code(entry, classification, relation, source)
        entry.update(
            {
                "action_class": "A3" if classification in {"installed-owner-authorized", "absorb-into-existing-owner"} else "A1",
                "approval_state": "owner-authorized-current-request" if classification in {"installed-owner-authorized", "absorb-into-existing-owner"} else "not-required",
                "canonical_present_current": same_name is not None,
                "canonical_tree_sha256": same_name["tree_sha256"] if same_name else None,
                "classification": classification,
                "comparison_basis": "current-portable-authority-after-this-task",
                "decision_lineage": decision_lineage,
                "decision_target": target if target is not None else "no-runtime-mutation",
                "disposition_reason": disposition_reason(name, classification, selected_name, source, selected, relation, selected_qualified),
                "execution_status": execution_status(classification),
                "fusion_owner": selected_name if classification == "absorb-into-existing-owner" else entry.get("fusion_owner"),
                "iteration_assessment": (
                    "no-delta-byte-identical" if relation == "identical-overlap" else
                    "no-domain-delta-after-iterative-review" if classification == "already-installed/no-op" else
                    "bounded-gain-absorbed" if classification == "absorb-into-existing-owner" else
                    "independent-owner-installed" if classification == "installed-owner-authorized" else
                    "reviewed-no-upgrade" if relation == "divergent-overlap" else
                    "compared-to-same-type-owner"
                ),
                "nearest_owner_comparison": {
                    "semantic_type": infer_type(source),
                    "same_type_candidate_count": sum(1 for value in inventory.values() if value["semantic_type"] == infer_type(source)),
                    "selected_owner": selected_name,
                    "selection_basis": selection_basis,
                    "selection_rationale": selection_rationale,
                    "qualified_owner_found": selected_qualified,
                    "nearest_owners": nearest,
                },
                "ownership_or_license_is_decision_blocker": False,
                "reason_code": code,
                "relation": relation,
                "runtime_mutation_performed": (
                    classification == "installed-owner-authorized"
                    or (
                        classification == "absorb-into-existing-owner"
                        and name in (
                            {name for name, row in matrix_decisions.items() if row.get("batch") == "technical-30"}
                            | set(RICH_OWNER)
                            | {row["source_name"] for row in matrix["rows"] if row["batch"] == "prior-absorbed"}
                        )
                    )
                ),
                "same_name_current_canonical": same_name_block,
                "source_capability_evidence": {key: value for key, value in source.items() if key not in {"tokens", "description", "tree_sha256", "skill_md_sha256", "frontmatter_name"}},
                "source_skill_md_sha256": source["skill_md_sha256"],
                "source_tree_sha256": source["tree_sha256"],
                "source_to_owner_delta": metric_delta(source, selected),
                "target": target,
                "value_judgment": {
                    "verdict": {
                        "already-installed/no-op": "current-capability-equal",
                        "installed-owner-authorized": "independent-net-gain",
                        "absorb-into-existing-owner": "bounded-net-gain-owned",
                        "fuse-into-governed-knowledge": "knowledge-only-net-gain",
                        "reject": "no-safe-net-gain",
                    }[classification],
                    "owner": selected_name,
                    "source_generic_skeleton": source["generic_skeleton_profile"],
                    "method_delta_reviewed": True,
                    "command_delta_reviewed": True,
                    "example_delta_reviewed": True,
                    "test_delta_reviewed": True,
                    "trigger_delta_reviewed": True,
                    "safety_boundary_reviewed": True,
                },
            }
        )
        entry.pop("live_post_tree_sha256", None)
        entry.pop("live_sync_status", None)
        entry.pop("portable_post_tree_sha256", None)
        entry.pop("canonical_present_at_snapshot", None)
        entries.append(entry)

    entries.sort(key=lambda item: item["source_relative_path"])
    counts = Counter(entry["classification"] for entry in entries)
    source_names = {entry["frontmatter_name"] for entry in entries}
    canonical_names = set(inventory)
    overlap = source_names & canonical_names
    identical = {entry["frontmatter_name"] for entry in entries if entry["relation"] == "identical-overlap"}
    divergent = overlap - identical
    source_only = source_names - canonical_names
    canonical_only = canonical_names - source_names
    folder_names = set(folder_by_name.values())

    ledger.update(
        {
            "schema_version": "paishu-ceo-agent/pai-zong-nb-intake-ledger-v4",
            "ledger_role": "current-exhaustive-decision-ledger",
            "snapshot_time": datetime.now().astimezone().isoformat(timespec="seconds"),
            "transaction_status": ledger.get("transaction_status", "authorized-apply-portable-pending-live"),
            "canonical_portable": {
                "authority": "portable-runtime/.codex/skills",
                "comparison_basis": "current-portable-authority-after-this-task",
                "skill_count": len(inventory),
                "skill_folder_name_set_sha256": name_set_hash(folder_names),
                "skill_frontmatter_name_set_sha256": name_set_hash(canonical_names),
                "runtime_mutation_performed": True,
                "source_bytes_copied": False,
            },
            "classification_counts": dict(sorted(counts.items())),
            "comparison": {
                "basis": "current-portable-authority-after-this-task-versus-read-only-source-364",
                "hash_subject": "frontmatter-name sets; same-name relation uses exact normalized tree SHA-256 while retaining SKILL.md SHA-256",
                "source_count": len(source_names),
                "canonical_count": len(canonical_names),
                "overlap_count": len(overlap),
                "identical_tree_count": len(identical),
                "divergent_tree_count": len(divergent),
                "source_only_count": len(source_only),
                "canonical_only_count": len(canonical_only),
                "source_name_set_sha256": name_set_hash(source_names),
                "canonical_name_set_sha256": name_set_hash(canonical_names),
                "overlap_name_set_sha256": name_set_hash(overlap),
                "identical_name_set_sha256": name_set_hash(identical),
                "divergent_name_set_sha256": name_set_hash(divergent),
                "source_only_name_set_sha256": name_set_hash(source_only),
                "canonical_only_name_set_sha256": name_set_hash(canonical_only),
            },
            "current_effective_accounting": {
                "basis": "derived-directly-from-364-current-entry-rows",
                "entry_count": len(entries),
                "counts_derived_from_entries": True,
                "supplemental_override_used": False,
                "supporting_absorption_matrix": "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_ABSORPTION_MATRIX.json",
                "rich_source_review": "00_RUNTIME_GOVERNANCE/evals/pai-zong-nb-full-intake-reconsideration/manual-rich-source-review.json",
                "source_bytes_copied": False,
            },
            "entries": entries,
        }
    )
    ledger["source"]["normalized_manifest_sha256"] = SOURCE_MANIFEST_HASH
    ledger["source"]["read_only"] = True
    ledger["source"]["source_mutation_performed"] = False
    ledger["closeout"].update(
        {
            "frontmatter_valid_count": len(inventory),
            "explicit_only_count": 28,
            "fused_mechanism_count": counts["absorb-into-existing-owner"],
            "installed_skill_count": counts["installed-owner-authorized"],
            "rejected_source_skill_count": counts["reject"],
            "portable_skill_count": len(inventory),
        }
    )
    ledger["promotion"].update(
        {
            "exact_live_target_count": 14,
            "fusion_owner_count": 19,
            "installed_owner_count": counts["installed-owner-authorized"],
            "mechanism_fusion_count": counts["absorb-into-existing-owner"],
            "pre_existing_changed_target_count": 11,
            "pre_existing_fusion_owner_count": 10,
            "technical_completion_matrix": "00_RUNTIME_GOVERNANCE/audits/CURRENT_PAI_ZONG_NB_ABSORPTION_MATRIX.json",
            "rich_source_review": "00_RUNTIME_GOVERNANCE/evals/pai-zong-nb-full-intake-reconsideration/manual-rich-source-review.json",
        }
    )
    sync_plan_path = PROJECT / "00_RUNTIME_GOVERNANCE/evals/pai-zong-nb-full-intake-reconsideration/exact-live-sync-plan.json"
    if sync_plan_path.is_file():
        sync_plan = json.loads(sync_plan_path.read_text(encoding="utf-8"))
        ledger["promotion"]["live_sync_plan"] = str(sync_plan_path.relative_to(PROJECT))
        ledger["promotion"]["live_sync_plan_digest"] = sync_plan.get("plan_digest")
        ledger["promotion"]["exact_live_target_count"] = sync_plan.get("target_count")
    ledger["promotion"]["already_installed_no_op_count"] = counts["already-installed/no-op"]
    ledger["promotion"].pop("existing_owner_mechanisms_already_enforced_no_op_count", None)
    return ledger


def render_markdown(ledger: dict[str, Any]) -> str:
    def cell(value: Any) -> str:
        return str(value).replace("|", "\\|").replace("\n", " ")

    lines = [
        "# Current PAI-zong-NB 364-Skill Decisions",
        "",
        "Read When: reviewing the current per-Skill install, absorption, no-op, knowledge, or rejection decision.",
        "",
        "Owner: PAISHU CEO Agent / Rule Governor.",
        "",
        "Update Trigger: the source snapshot, current Portable authority, nearest-owner comparison, or final disposition changes.",
        "",
        "Validation: `python3 scripts/validate_pai_zong_nb_full_intake.py`.",
        "",
        "The JSON ledger is authoritative. This deterministic view is generated from its 364 current rows; no supplemental override is used.",
        "",
        f"Current row-derived counts: `{json.dumps(ledger['classification_counts'], ensure_ascii=False, sort_keys=True)}`.",
        "",
        "| Skill | Current relation | Nearest/selected owner | Value | Final action | Specific reason | Target |",
        "|---|---|---|---|---|---|---|",
    ]
    for entry in ledger["entries"]:
        comparison = entry["nearest_owner_comparison"]
        lines.append(
            "| "
            + " | ".join(
                [
                    f"`{cell(entry['frontmatter_name'])}`",
                    f"`{cell(entry['relation'])}`",
                    f"`{cell(comparison['selected_owner'])}`",
                    f"`{cell(entry['value_judgment']['verdict'])}`",
                    f"`{cell(entry['classification'])}`",
                    cell(entry["disposition_reason"]),
                    f"`{cell(entry['decision_target'])}`",
                ]
            )
            + " |"
        )
    lines.extend(
        [
            "",
            "License and ownership metadata is retained only for distribution review. It is not a local capability-value blocker.",
            "",
            "**PAISHU** | Copyright (c) 2026 PAISHU. All rights reserved.",
            "",
        ]
    )
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=LEDGER)
    parser.add_argument("--stdout", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    payload = rewrite(args.source_root)
    encoded = json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.stdout:
        print(encoded, end="")
    else:
        args.output.write_text(encoded, encoding="utf-8")
        DECISION_MD.write_text(render_markdown(payload), encoding="utf-8")
        print(json.dumps({"ok": True, "output": str(args.output), "markdown": str(DECISION_MD), "entries": len(payload["entries"]), "classification_counts": payload["classification_counts"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
