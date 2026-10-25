# Document Merge Plan v1

```json
{
  "schema_version": "document-merge-plan/v1",
  "status": "validated",
  "batch_id": "welcome-20260718-v1",
  "template": {"reference": "templates/welcome.html", "sha256": "sha256:example", "format": "html"},
  "data_source": {"reference": "data/recipients.csv", "sha256": "sha256:example", "format": "csv"},
  "key_field": "customer_id",
  "record_count": 2,
  "available_fields": ["customer_id", "full_name", "email"],
  "placeholders": ["full_name"],
  "required_fields": ["customer_id", "full_name", "email"],
  "output_pattern": "{key}-welcome.html",
  "sample_ids": ["C001", "C002"],
  "duplicate_keys": [],
  "validation_errors": [],
  "outputs": [],
  "privacy": {"classification": "internal", "allowed_fields": ["customer_id", "full_name", "email"], "retention": "30 days"},
  "delivery": {"mode": "local-files", "authorized": false, "provider": "", "recipient_field": "", "idempotency_key": ""},
  "receipt_count": 0
}
```

Statuses: `needs-input`, `validated`, `generated`, `ready-to-send`, `sent`, `blocked`.
Delivery modes: `local-files`, `remote-email`.

