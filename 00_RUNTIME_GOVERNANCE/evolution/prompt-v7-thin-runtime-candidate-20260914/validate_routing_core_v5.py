#!/usr/bin/env python3
from __future__ import annotations
import importlib.util,json
from pathlib import Path
P=Path(__file__).resolve().parents[3];S=Path(__file__).resolve().parent;V=P/"scripts/validate_runtime_routing_controls.py"
def main()->int:
 spec=importlib.util.spec_from_file_location("v5_routing_validator",V);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 m.ROUTING_CORE=(S/"payload-v5/portable-runtime/.codex/skills/yonghu-preferences/user-skills/routing-core.md").resolve();m.ROLE_HOST_STYLE=(P/"portable-runtime/.codex/skills/yonghu-preferences/user-skills/role-host-style.md").resolve();m.CEO_AGENT_RUNTIME=(P/"portable-runtime/.codex/agents/paishu-ceo-agent/AGENT_RUNTIME.md").resolve();errors=m.validate_host_project_control_static_contract(P);print(json.dumps({"ok":not errors,"errors":errors},ensure_ascii=False,indent=2));return 0 if not errors else 1
if __name__=="__main__":raise SystemExit(main())
