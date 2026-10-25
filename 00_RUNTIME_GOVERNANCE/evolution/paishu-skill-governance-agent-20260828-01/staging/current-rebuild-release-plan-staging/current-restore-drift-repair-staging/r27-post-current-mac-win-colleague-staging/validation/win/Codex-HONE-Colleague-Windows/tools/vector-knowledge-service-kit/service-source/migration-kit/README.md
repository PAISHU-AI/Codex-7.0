# <UserName> Vector Knowledge · macOS Installation Kit

This kit installs a production-grade, localhost-only vector knowledge service and exactly these three Codex skills:

- `paihang-vector-knowledge-service`: operates service health, ingestion, hybrid search, and governance checks.
- `knowledge-base-architect`: turns reviewed source material into governed knowledge assets and explicitly hands approved source roots to the vector service.
- `structured-text-pipeline`: normalizes and parses repeated or semi-structured source text into auditable structured records.

## What the kit includes

- Inspectable <UserName> vector-service source, PostgreSQL/pgvector migration files, tests, and local service installer.
- The two canonical portable skill directories and their references.
- Installation and ingestion scripts, plus checksums.

## What the kit deliberately excludes

- Existing `knowledge-retrieval/` source documents and any other business corpus.
- PostgreSQL databases, backups, API token, database password, SiliconFlow API key, OAuth state, browser data, and plugin caches.

The target Mac generates its own local credentials. The default text embedding provider is SiliconFlow `Qwen/Qwen3-Embedding-0.6B`; provide the API key through the local shell only during installation so it can be written to the protected runtime config.

## Preconditions

- macOS with internet access during installation and during online embedding requests.
- Homebrew installed and usable.
- Python 3.12 installed: `brew install python@3.12`.
- A SiliconFlow API key in the local shell as `SILICONFLOW_API_KEY`.
- Enough local disk space for PostgreSQL and Python dependencies (allow at least 5 GB free before importing knowledge).

## Install

1. Verify the ZIP checksum before unpacking.
2. Unpack the ZIP, open Terminal in the unpacked directory, then run:

```bash
chmod +x INSTALL-macOS.sh INGEST-KNOWLEDGE.sh
./INSTALL-macOS.sh --dry-run
SILICONFLOW_API_KEY='...' ./INSTALL-macOS.sh --apply
```

If the target Mac already has any same-named packaged skill and you intentionally want this kit’s version, append `--replace-existing-skills`. It only replaces those three skill directories; it does not touch other Codex skills.

Only the `--apply` invocation performs these approved local changes:

- installs PostgreSQL 17 and pgvector through Homebrew;
- creates a least-privileged local database role and database;
- registers two user launch agents: the localhost service and a daily local backup;
- copies the service to `~/Library/Application Support/<UserName>/knowledge-service/` and creates credentials there with restrictive permissions;
- installs the three skills under `~/.codex/skills/`.

## Ingest approved source material

Copy or prepare a reviewed `knowledge-retrieval/` directory on the target Mac, then run:

```bash
./INGEST-KNOWLEDGE.sh "/absolute/path/to/knowledge-retrieval"
```

The source directory remains the authority. The vector database is a rebuildable search projection, not a replacement for source approval, access tier, ownership, or review status.

## Verify

```bash
~/.local/bin/paihang-kb health
~/.local/bin/paihang-kb search "你的测试问题" --top-k 5
launchctl print "gui/$(id -u)/com.paihang.vector-knowledge-service"
```

Restart Codex or start a new task after installation so its skill registry can discover the two new skills.
