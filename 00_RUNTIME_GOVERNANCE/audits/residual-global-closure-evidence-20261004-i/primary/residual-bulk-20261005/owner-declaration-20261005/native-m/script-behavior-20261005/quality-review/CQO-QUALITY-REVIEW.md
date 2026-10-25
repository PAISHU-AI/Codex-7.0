# CQO bounded script evidence review

Status: complete for read-only evidence review; full script/backend/restore/newCurrent acceptance remains partial.

41 exact task input files hashed and read. Source hashes match candidate post hashes and CAS receipt. All 10 repaired aggregate records match their per-command JSON and stdout/stderr bytes. Existing regression log records 14 tests passed; the test source invokes backend methods and checks shell text, without running shell CLI.

First closeout failure remains visible: minimal title/summary call exited 1 with MEMORY_ARGS unbound before expected stage2 exit73. The repaired stage2 call adds --deliverable, so the distinct candidate minimal case (exit0) supplies the relevant minimal-argument evidence. Old verifier unknown argument reached injected mktemp exit79. Candidate unknown/extra args reject exit2; accepted guard still reaches injected trap79. Nested accepted modes emit stub0. These are finite control-flow checks, not full restore success.

Recovery appends a second proposal path. Existing proposals are not an idempotent no-op or rollback. Nonmutation/fixture cleanup claims remain receipt assertions because fixture state and harness are outside this readset.

NewCurrent semantic gates SC1-SC6 and genuinely untested public behaviors are frozen in the JSON. No scripts, Queue, Runtime, Memory, Current, Source or Root artifacts were changed. No CLI cases, regression suite, CRC or 953 run was repeated.
