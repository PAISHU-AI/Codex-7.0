# Database Memory Entry

## Read When

Before changing the PAISHU vector-service schema, migrations, PostgreSQL role setup, backup/recovery, or database credential handling.

## Owner

Runtime Agent Expert + Database owner + Security Expert.

## Update Trigger

A migration, index, extension, role/permission boundary, backup policy, or database secret-transport path changes.

## Validation

Use the service migration tests, localhost health, schema status, backup validation, and the static secret-argv checks; do not run a deployment without A2 authorization.

## Current Scope

This workspace does not claim a separate project-wide application database. Database memory here routes to the canonical vector-service source:

- service source: `services/paishu-vector-knowledge-service/`;
- durable service contract: `docs/knowledge/global-vector-knowledge-service.md`;
- architecture decision: `docs/decisions/global-vector-knowledge-service.md`;
- migrations: `services/paishu-vector-knowledge-service/migrations/`.

The direct installer creates or updates the PostgreSQL role only in explicit apply mode. The generated password is supplied to `psql` through a command-scoped environment variable and `\getenv`, not a secret-bearing command argument or shell-expanded SQL string.

No credential value, connection secret, database dump, or raw runtime log belongs in this document, project evidence, or the knowledge graph.
