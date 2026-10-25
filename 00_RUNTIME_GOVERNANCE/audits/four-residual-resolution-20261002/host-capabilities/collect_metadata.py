from pathlib import Path
import hashlib,json,tomllib,os,stat,re,datetime
out=Path("00_RUNTIME_GOVERNANCE/audits/four-residual-resolution-20261002/host-capabilities")
source=Path("portable-runtime/.codex/agents")
live=Path.home()/".codex/agents"
rows=[]
for p in sorted(source.glob("*.toml")):
    b=p.read_bytes(); d=tomllib.loads(b.decode()); q=live/p.name
    sh=hashlib.sha256(b).hexdigest(); lh=hashlib.sha256(q.read_bytes()).hexdigest() if q.is_file() else None
    rows.append(dict(agent_name=d.get("name",p.stem),file=p.name,source_path=str(p),source_sha256=sh,live_path=str(q),live_sha256=lh,parity=sh==lh,source_keys=sorted(d)))
metadata=[]
for p in [Path.home()/".codex/config.toml",Path.home()/".codex/auth.json",Path.home()/".codex/credentials.json",Path(".codex/config.toml"),Path("portable-runtime/.codex/config.toml")]:
    row=dict(path=str(p),exists=p.exists(),content_access="none")
    if p.exists():
        s=p.lstat()
        row.update(mode=oct(stat.S_IMODE(s.st_mode)),size=s.st_size,is_symlink=p.is_symlink())
        if p.name=="config.toml" and not p.is_symlink():
            keys=[];tables=[]
            for line in p.open():
                stripped=line.strip()
                if stripped.startswith("[") and stripped.endswith("]"):
                    if re.match(r"^\[(mcp_servers|plugins|agents|features|sandbox_workspace_write|shell_environment_policy)(\.|\])", stripped):
                        tables.append(stripped)
                else:
                    match=re.match(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*=",stripped)
                    if match: keys.append(match.group(1))
            row.update(content_access="key and table names only; no values retained",key_names=sorted(set(keys)),table_names=sorted(set(tables)))
    metadata.append(row)
observed=datetime.datetime.now(datetime.timezone.utc).isoformat()
(out/"agent-config-metadata.json").write_text(json.dumps(dict(observed_at=observed,agent_count=len(rows),parity_count=sum(r["parity"] for r in rows),agents=rows,scope="18 registered TOMLs only; no runtime invocation inferred"),ensure_ascii=False,indent=2)+"\n")
(out/"external-tool-privacy-metadata.json").write_text(json.dumps(dict(observed_at=observed,files=metadata,environment_key_names=sorted(k for k in os.environ if re.search("TOKEN|SECRET|API_KEY|OAUTH|AUTH|PROVIDER|PROXY|CODEX",k,re.I)),account_identity="unknown",backend_identity="unknown",credential_values_accessed=False,auth_content_accessed=False,remote_calls=0,external_writes=0,source_live_current_queue_host_memory_writes=0,scope="selected exact config/auth paths only; no home scan, browser or session access"),ensure_ascii=False,indent=2)+"\n")
print(json.dumps(dict(agent_count=len(rows),parity_count=sum(r["parity"] for r in rows),metadata_files=len(metadata),outputs=[str(out/"agent-config-metadata.json"),str(out/"external-tool-privacy-metadata.json")])))
