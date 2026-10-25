# mvp-slice-builder

Build the smallest evidence-producing MVP slice from an idea or source document.

Core flow:

```text
frame -> eval first -> choose surface -> vertical slice -> build -> verify -> decide
```

The skill is safe by tier: R0 local proofs, R1 shared/API demos, and R2
customer-data/side-effect systems. It uses standard-library Python scripts for bounded,
secret-redacted source ingest and packet validation.

Run tests:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
```
