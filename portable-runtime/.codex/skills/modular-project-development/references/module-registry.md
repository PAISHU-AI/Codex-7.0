# Optional module registry

Use `.paishu-modules.json` only when the project has stable module roots and
dependency relationships that benefit from machine checks. Small projects can
use `MODULE.md` files alone.

```json
{
  "schema_version": "paishu-modules/v1",
  "line_limit": 1000,
  "excluded_paths": ["generated/", "vendor/"],
  "modules": [
    {
      "id": "orders",
      "root": "src/orders",
      "dependencies": ["catalog"],
      "validation": ["cargo test -p orders"]
    },
    {
      "id": "catalog",
      "root": "src/catalog",
      "dependencies": [],
      "validation": ["cargo test -p catalog"]
    }
  ]
}
```

Rules:

- `schema_version` must be `paishu-modules/v1`.
- Module IDs and normalized roots are unique.
- Roots are project-relative directories and may not overlap.
- Dependencies name declared module IDs and must form an acyclic graph.
- Each module has at least one validation command.
- When a changed file is a public-entry candidate (`index.*`, `lib.*`,
  `mod.rs`, `main.*`, `package.json`, `Cargo.toml`, or `MODULE.md`), every
  declared reverse dependent must also have validation evidence.
- `excluded_paths` is for generated or third-party trees with a concrete
  project reason. It is not a general suppression list.

