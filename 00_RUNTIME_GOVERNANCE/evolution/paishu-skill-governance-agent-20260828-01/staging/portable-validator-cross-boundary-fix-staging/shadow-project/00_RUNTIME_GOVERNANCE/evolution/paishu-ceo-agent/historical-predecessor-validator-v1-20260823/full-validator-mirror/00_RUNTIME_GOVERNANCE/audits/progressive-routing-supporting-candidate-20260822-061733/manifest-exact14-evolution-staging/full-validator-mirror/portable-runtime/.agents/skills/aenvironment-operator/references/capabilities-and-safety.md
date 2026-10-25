# Capabilities And Safety

## Reviewed CLI map

```text
aenv config show
aenv init <name>
aenv run
aenv build
aenv push
aenv list
aenv get <name>
aenv instance create|list|get|delete
aenv service create|list|get|update|delete
```

An environment spec uses `<name>@<version>`. Instances are temporary and usually TTL-bound; services are persistent, can expose a domain, support replicas, and may attach storage. Storage may constrain replicas to one.

## Confirmation card

Before a remote mutation show:

- action and exact resource/spec;
- backend/system URL and owner, with secrets redacted;
- image registry and whether a push occurs;
- instance TTL or service replicas/port/storage;
- environment variable names only, never values;
- expected persistence, cost, and deletion behavior.

Do not use example internal domains or sample credentials from the upstream Skill as real defaults. Do not retry a failed create/delete automatically when the first result may have succeeded; inspect current state first.

