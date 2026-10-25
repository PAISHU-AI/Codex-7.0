# Google Data Provider Adapter

Read When: The user explicitly selects Google data products or current project evidence establishes them. Read `provider-contract.md` first.

## Capability Gate

Check whether the runtime exposes an authorized BigQuery/Google Analytics/Data Lineage client, SDK/API, MCP server, connector, or documented manual workflow. Without one, keep work to portable SQL/pseudocode, local fixtures, analytical contracts, architecture, and clearly unexecuted commands.

## Mapping

Verify current official documentation, then map:

- warehouse/query governance → BigQuery projects, datasets, tables/views, locations, partitioning/clustering, dry runs, and maximum-bytes-billed controls;
- analytical AI/ML → currently supported BigQuery AI/ML functions, model dependencies, regions, data transfer, pricing, and evaluation requirements;
- analytics API → Google Analytics properties, read-only access, date/field scope, metadata, and metric/dimension compatibility;
- lineage → Google Cloud asset identifiers, projects, locations, upstream/downstream traversal, depth/result caps, and collection metadata.

Never enable APIs, launch authentication, install dependencies, query/export private data, create/replace resources, run paid models, change IAM, or search every region merely because this adapter is present. Product functions, regions, quotas, prices, and commands must be refreshed for the actual task.
