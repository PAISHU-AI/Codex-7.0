# MVP Packet Schema 1.0

Top-level JSON fields:

```text
schema_version    "1.0"
source            {name, sha256, type, redactions}
mode              frame | slice | build | red-blue | refresh
risk_tier         R0 | R1 | R2
brief             normalized product frame
assumptions       string[]
slice             {surface, entry, core_action, visible_result, not_now[]}
evals             {success[], failure[], edge[], protected_constraints[]}
scope             {now[], next[], later[], not_now[]}
red_blue          {attack_paths[], controls[], containment[], rollback[]} or null
decision          {status, next_48_hours[]}
```

Every eval case contains `id`, `scenario`, `expected`, and `evidence`. `BUILD` packets
may add implementation paths and executed verification results after implementation.

Validate with:

```bash
python3 scripts/validate_packet.py packet.json
```
