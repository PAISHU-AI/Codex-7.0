# Source Safety

The bundled ingest tool is local and standard-library only.

Limits:

- source file: 5 MiB;
- ZIP entries inspected: 100 maximum;
- selected text entries: 20 maximum;
- each ZIP member: 1 MiB uncompressed;
- selected ZIP text total: 4 MiB;
- compression ratio: 100:1 maximum.

The tool reads ZIP members directly and never extracts them. It rejects encrypted,
oversized, suspiciously compressed, absolute, or traversal-style member names.

Before parsing, it redacts common API keys, bearer tokens, passwords, secrets,
authorization values, and private-key blocks. Output contains the source basename and
SHA-256, not the local absolute source path.

No heuristic redactor is perfect. Review output before sharing it.
