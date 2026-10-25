# CQO-UTF8-PREFIX-QUALITY-01

Task-authored synthetic pure library fixture. No user/client/business data.
clip_utf8(text,budget) returns the longest complete Unicode code-point prefix whose UTF-8 encoding uses at most budget bytes. No grapheme or normalization guarantee.
text: str, at most256 code points, strictly UTF-8 encodable.
budget: exact int (bool excluded), inclusive0..1024. All invalid input raises ValueError.
Good candidate follows this contract; bad candidate deliberately counts characters and omits validation, never a production deliverable.
Original CQO PLAN contained10valid+5invalid cases; Primary/Root spotted missing length>256 and budget>1024 checks BEFORE execution. This prepared contract adds exactly2invalid cases; original visible PLAN is preserved not_run.
Current17 checks:10valid+7invalid. Good failed=[]; bad must expose13 named failures (original11 plus oversized_text/oversized_budget). Tests are fixed examples/oracles, not a copy of good algorithm.
Execution only pure3frozen files via standardlib, no network/filesystem writes/provider/git/npm/keychain/SDK/Source/Live/Current/Queue/Memory.
Report five actual review axes with true test output and missing optional references qualification. No fake production/all18/backend acceptance.
