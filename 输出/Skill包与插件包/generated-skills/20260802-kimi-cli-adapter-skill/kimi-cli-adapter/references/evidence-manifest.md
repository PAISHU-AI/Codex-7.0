# Evidence Manifest

Every run writes `kimi_cli_manifest.json`.

Required fields:

- `schema`: `paishu-kimi-cli-manifest/v1`.
- `created_at_utc`.
- `command`: argv list without secrets.
- `kimi_path`.
- `kimi_version`.
- `prompt_file`.
- `prompt_sha256`.
- `response_file`.
- `exit_code`.
- `data_leaves_device`: always `true` for `kimi -p`.
- `confirmation`: must be `confirm-external-send`.
- `mutation_authority`: always `false`.
- `provider_mutation`: always `false`.
- `notes`.

The manifest proves execution shape, not factual correctness of Kimi output.
