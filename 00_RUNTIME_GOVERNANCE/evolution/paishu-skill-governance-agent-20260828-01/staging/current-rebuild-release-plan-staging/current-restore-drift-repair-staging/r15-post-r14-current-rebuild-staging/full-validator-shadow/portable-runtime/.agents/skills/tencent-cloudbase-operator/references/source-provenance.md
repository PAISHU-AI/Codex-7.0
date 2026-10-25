# Source provenance

Reviewed on 2026-07-17. This skill is an independent, concise operator adaptation; it does not vendor upstream source code or claim that an upstream MCP is installed.

| Official source | Snapshot | License | Used for |
|---|---|---|---|
| [TencentCloudBase/CloudBase-MCP](https://github.com/TencentCloudBase/CloudBase-MCP) | `2d7f96f2504338011c5f44c0f33629077d46948e` | MIT | CloudBase MCP scope, environment/database/functions/hosting/CloudRun/storage/diagnostic surface, CLI and Agent SDK routing |
| [CloudBase official AI ToolKit docs](https://docs.cloudbase.net/ai/cloudbase-ai-toolkit/) | live documentation | Site terms | Official product and setup documentation |
| [TencentCloudCommunity/mcp-server](https://github.com/TencentCloudCommunity/mcp-server) | `103eb5909d5aa3bb22e28e5de5f9f4137ab43ebd` | Apache-2.0 | Tencent Cloud MCP catalog and boundary between CloudBase and product-specific connectors |

Relevant upstream skill material reviewed inside CloudBase-MCP: `config/source/skills/cloudbase-platform`, `cloudbase-agent`, `cloudbase-cli`, and `ops-inspector`.

At execution time, the active tool schema, installed CLI help, authenticated account, and canonical resource identifiers override this static capability summary. Re-check official sources before changing the supported surface.
