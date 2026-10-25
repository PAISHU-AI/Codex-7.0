# Capabilities And Safety

## Reviewed CLI surface

| Area | Reviewed commands/capability | Gate |
| --- | --- | --- |
| Project | `agentarts init`, templates `basic`, `langchain`, `langgraph`, `google-adk` | Confirm target directory before writing |
| Local dev | `agentarts dev`, local `/ping` and `/invocations` endpoints | Local/reversible; disclose bound port |
| Config | `agentarts config` / `configure` | Read first; secrets never written inline |
| Cloud lifecycle | `agentarts deploy` / `launch`, `destroy` | Fresh explicit confirmation |
| Runtime | `agentarts invoke` | Disclose remote payload/cost; confirm sensitive uploads |
| Gateway | `agentarts gateway` | Confirm create/update/delete and exposed network surface |
| SDK | memory, code interpreter, identity, monitoring, framework adapters | Use only when current SDK/help confirms availability |

Docker is required for build/deploy. Python 3.10+ is required. Framework extras are optional and must be selected to match the existing project.

## Safe command pattern

```bash
agentarts --help
agentarts config --help
agentarts deploy --help
agentarts invoke --help
```

Never copy credential examples into `.agentarts_config.yaml`. Prefer environment injection or an approved secret manager. If an existing config contains plaintext secrets, stop and report the finding instead of echoing it.

