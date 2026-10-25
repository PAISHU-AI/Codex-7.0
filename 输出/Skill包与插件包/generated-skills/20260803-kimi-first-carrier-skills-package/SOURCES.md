# Sources And Boundary

Active route: `PAISHU Source Route`

## Primary Binding

- `kimi-cli-adapter` and `paishu-motion-visual-system` are the two bound skills.
- `paishu-content-file-design` is included as the carrier-rule dependency because it owns the final HTML/PPTX/PDF output rule.
- `output/generated-skills/kimi-native-skills/` is the Kimi CLI native skills root paired with this Codex-side bundle through `--skills-dir`.

## Provider Boundary

This package does not include Kimi CLI, provider credentials, login state, sessions, logs, browser profiles, API keys, or private knowledge-base content. Kimi CLI is the replaceable first-pass carrier source generator when approved; Codex/PAISHU owns local materialization and QA.

## Data Boundary

Kimi receives only a redacted prompt envelope built from approved summaries, carrier requirements, complete approved visual plans, and relevant motion-contract excerpts. Secrets, raw private corpora, unredacted customer records, payment/contact data, and unapproved local files must stay local.

## Carrier Boundary

HTML, PPTX, and PDF use Kimi K3 first-pass carrier source generation when external send is allowed, then are locally materialized and validated by Codex/PAISHU workflows under `paishu-content-file-design`. PPTX remains editable 16:9 native output; PDF remains HTML-source plus Chrome print route when formal PDF is requested; dynamic effects require a motion contract plus reduced-motion/static fallback.
