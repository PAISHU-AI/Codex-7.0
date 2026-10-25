# <UserName> Vector Knowledge · Cross-Platform Installation Kit

This kit deploys the same localhost-only production vector knowledge service on macOS or Windows, and installs exactly three Codex skills:

- `knowledge-base-architect`: cleans, governs, reviews, and hands approved source assets to vector projection.
- `structured-text-pipeline`: deterministically normalizes and parses repeated or semi-structured source text before review.
- `paihang-vector-knowledge-service`: operates the local service, governed ingestion, hybrid search, and health checks.

## Included and excluded boundaries

Included: inspectable service source, PostgreSQL/pgvector migrations, tests, three complete skill directories, installers, ingestion scripts, and checksums.

Excluded: the current `knowledge-retrieval/` corpus, PostgreSQL data/backups, API token, database password, SiliconFlow API key, OAuth state, browser data, and plugin caches. Each target computer generates fresh local credentials; its own reviewed knowledge root must be ingested explicitly.

## Smart path behavior

- Unpack the kit anywhere. Both installers resolve the unpacked kit directory from their own script location; they do not assume Downloads, a username, a drive letter, or a project folder.
- macOS derives all target locations from the current user's `$HOME`; Windows derives them from the current user's `%LOCALAPPDATA%` and `%USERPROFILE%`.
- Before making changes, each installer prints its resolved package directory, service source/runtime location, skill target, database choice, and persistence plan. It stops instead of replacing an existing service; same-named skills require an explicit replacement flag.
- The knowledge root is intentionally not auto-discovered. Choose an approved `knowledge-retrieval/` directory only after the infrastructure is healthy, then pass that exact directory to the separate ingestion command.

## What gets installed

| Component | macOS | Windows |
|---|---|---|
| Vector database | Homebrew PostgreSQL 17 + pgvector | Docker Desktop `pgvector/pgvector:pg17-bookworm` |
| Retrieval API | FastAPI on `127.0.0.1:8765` | Same |
| Embedding model | SiliconFlow `Qwen/Qwen3-Embedding-0.6B` for text retrieval | Same |
| Skills | Three directories under `$HOME/.codex/skills/` | Three directories under `%USERPROFILE%/.codex/skills/` |
| Startup | Current-user launch agent | Current-user scheduled task |
| Backup | 03:20 verified local PostgreSQL backup, 14-day retention | Same |
| Credentials | Fresh local token/password outside the package | Same |

## macOS

Prerequisites: macOS, Homebrew, Python 3.12, internet access for dependencies and SiliconFlow embeddings, a SiliconFlow API key, and at least 5 GB free disk space.

Open Terminal **inside the unpacked kit folder**. It may be anywhere on disk, then run:

```bash
brew install python@3.12
chmod +x INSTALL-macOS.sh INGEST-KNOWLEDGE.sh
./INSTALL-macOS.sh --dry-run
SILICONFLOW_API_KEY='...' ./INSTALL-macOS.sh --apply
# Only after reviewing/choosing the source root:
./INGEST-KNOWLEDGE.sh "/absolute/path/to/knowledge-retrieval"
```

The macOS installer uses Homebrew PostgreSQL 17 + pgvector, local launch agents, and a daily verified local backup.

## Windows

Prerequisites: supported 64-bit Windows 10/11, Docker Desktop started with Linux containers and the WSL2 backend, Python 3.12 with the Python Launcher, internet access for dependencies/image and SiliconFlow embeddings, a SiliconFlow API key, and at least 8 GB free disk space.

Open a normal PowerShell window **inside the unpacked kit folder**. It may be anywhere on disk, then run:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\INSTALL-Windows.ps1
$env:SILICONFLOW_API_KEY = '...'
.\INSTALL-Windows.ps1 -Apply
# Only after reviewing/choosing the source root:
.\INGEST-KNOWLEDGE.ps1 -KnowledgeRoot 'C:\absolute\path\to\knowledge-retrieval'
```

The Windows installer uses the official `pgvector/pgvector:pg17-bookworm` Linux image through Docker Desktop, binds PostgreSQL and the API to loopback only, creates current-user scheduled tasks for the service and a 03:20 verified local backup, and installs the three skills under `%USERPROFILE%\.codex\skills`.

If any same-named packaged skill already exists, the installer stops. Add `-ReplaceExistingSkills` only after intentionally reviewing that replacement; it affects only those three skill directories. Without `--apply` on macOS or `-Apply` on Windows, the installers remain read-only and report `writes_performed=false`. Deprecated `--download-model` / `-DownloadModel` flags are ignored for compatibility.

## Verify after either platform installation

```text
macOS:   paihang-kb health
Windows: & "$HOME\.local\bin\paihang-kb.ps1" health
```

Restart Codex or start a new task after installation so its skill registry discovers the new skills.
