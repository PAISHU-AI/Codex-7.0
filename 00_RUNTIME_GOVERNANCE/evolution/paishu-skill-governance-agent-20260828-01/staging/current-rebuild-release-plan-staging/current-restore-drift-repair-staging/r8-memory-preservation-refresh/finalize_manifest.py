#!/usr/bin/env python3
import json
from pathlib import Path
R=Path(__file__).resolve().parent;a=json.loads((R/"SNAPSHOT-1.json").read_text());b=json.loads((R/"SNAPSHOT-2.json").read_text())
if a!=b:raise SystemExit("snapshot_drift")
out={"schema_version":"paishu/restore-memory-preservation-refresh-v1","source_root_inventory_digest":a["source_inventory_digest"],"live_root_realpath":a["live_realpath"],"target_only_count":a["count"],"target_only_digest":a["digest"],"snapshot_1_digest":a["digest"],"snapshot_2_digest":b["digest"],"r7_shell_sha256":"3e29990d8771901699e94248f540119396a127ba73feff74a90225c780400d4b","r7_transform_manifest_sha256":"b86dd5943cf24cacac187594bed23a48539511ba3bc2def9eb1b59008a3cffa6","r6_empty_manifest_sha256":"62f076f7dbc0d11bacb714c9817ddb9019fd3b5356ca9cfc7dd2cef0c4b83d03","candidate_zip_sha256":"610699eb433599899257e2e02e17d24fee8103db82c1398cdc3a5debfe23b066","entries":a["entries"],"content_copied":False,"mutation_authority":False}
(R/"MEMORY-PRESERVATION-MANIFEST.json").write_text(json.dumps(out,sort_keys=True,indent=2)+"\n")
