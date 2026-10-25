import ast,collections,hashlib,json,re
from pathlib import Path
OUT=Path(__file__).resolve().parent;root=Path.cwd()/'portable-runtime'
m=ast.parse((Path.cwd()/'scripts/audit_portable_runtime.py').read_text());ns={'Path':Path,'re':re}
for name in ['is_under_excluded_dir','scan_for_sensitive_names']:
 n=next(n for n in m.body if isinstance(n,ast.FunctionDef) and n.name==name);exec(compile(ast.Module(body=[n],type_ignores=[]),'<reviewed-readonly-function>','exec'),ns)
hits=ns['scan_for_sensitive_names'](root,exclude_dirs={'.git'});assert len(hits)==22
legacy=re.compile(r'(sk-[A-Za-z0-9]{20,}|OPENAI_API_KEY\s*=|api[_-]?key\s*[:=]\s*[\x22\x27][A-Za-z0-9._-]{20,}|access[_-]?token\s*[:=]\s*[\x22\x27][A-Za-z0-9._-]{20,}|refresh[_-]?token\s*[:=]\s*[\x22\x27][A-Za-z0-9._-]{20,}|BEGIN (RSA|OPENSSH|PRIVATE) KEY|client_secret\s*[:=]\s*[\x22\x27][A-Za-z0-9._-]{20,}|Bearer [A-Za-z0-9._-]{20,})',re.I)
rows=[]
for rel in hits:
 p=root/rel; r={'path_sha256':hashlib.sha256(rel.encode()).hexdigest(),'name_terms':sorted(set(re.findall(r'token|secret|oauth|session',rel,re.I))),'symlink':p.is_symlink(),'type':'directory' if p.is_dir() else 'file'}
 if r['symlink']:r['classification']='unknown_symlink';rows.append(r);continue
 if p.is_dir():r.update(classification='documentation_directory',coverage='metadata_and_exact_hit_children');rows.append(r);continue
 raw=p.read_bytes();t=raw.decode('utf-8');r.update(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),utf8=True,complete_file_read=True)
 if '/memories/rollout_summaries/' in rel:c='private_memory_narrative'
 elif '/tests/' in rel:c='test_source'
 elif rel.endswith('.css') or 'token-creation.md' in rel or 'createSemanticTokens.js' in rel:c='design_token_source_or_reference'
 elif '/secrets-store/' in rel:c='provider_secret_store_reference'
 elif 'exec-token.js' in rel:c='credential_handling_program'
 elif 'SAMPLE-session-output.md' in rel:c='sample_workflow_output'
 else:c='operational_reference'
 r['classification']=c
 r['legacy_content_pattern_hits']=len(legacy.findall(re.sub(r'OPENAI_API_KEY\s*=\s*__NEWAPI_TOKEN_\d+__','__NEWAPI_TOKEN_PLACEHOLDER__',t)))
 r['structure']={'markdown_heading':bool(re.search(r'^#{1,6} ',t,re.M)),'code_fence': '```' in t,'javascript_source':rel.endswith('.js'),'css_custom_properties':bool(re.search(r'--[a-zA-Z][\w-]*\s*:',t)),'unittest_class':bool(re.search(r'class \w+\([^\n]*(?:TestCase|Harness)',t)),'thread_metadata':all(re.search(r'^'+k+r':',t,re.M) for k in ['thread_id','updated_at','cwd','rollout_path']),'example_marker':bool(re.search(r'\b(example|placeholder|sample)\b|示例|占位',t,re.I)),'env_reference':bool(re.search(r'process\.env|os\.environ|\$\{?[A-Z][A-Z_]*(?:TOKEN|KEY|SECRET)',t))}
 r['public_reference_domains']=sorted(set(d for d in re.findall(r'https?://([^/\s)\]>]+)',t) if d in {'developers.cloudflare.com','developer.mozilla.org','www.figma.com','developers.figma.com','github.com','docs.newapi.pro','docs.newapi.ai'}))
 r['private_key_block']=bool(re.search(r'-----BEGIN [^-]*(?:PRIVATE KEY|OPENSSH)',t))
 # Identify assignments without exporting their values. Classification is conservative.
 literals=[]
 for mt in re.finditer(r'(?i)\b(?:api[_-]?key|access[_-]?token|refresh[_-]?token|client_secret|password|authorization)\b[\x22\x27]?\s*[:=]\s*([\x22\x27])([^\n]*?)\1',t):
  v=mt.group(2)
  placeholder=bool(re.search(r'your|example|placeholder|token_here|xxx|<|\$\{|env\.|TODO|replace|REDACTED',v,re.I))
  literals.append({'line':t.count('\n',0,mt.start())+1,'value_sha256':hashlib.sha256(v.encode()).hexdigest(),'classification':'explicit_placeholder_or_expression' if placeholder else 'empty' if not v else 'unknown_literal','length':len(v)})
 r['sensitive_assignment_literals']=literals
 r['review_status']='manual_check_private_content' if c=='private_memory_narrative' else 'manual_check_literal' if any(x['classification']=='unknown_literal' for x in literals) else 'structurally_classified_no_detected_credential'
 rows.append(r)
summary={'schema':'paishu-g13-sensitive-name-review-v1','mutation_authority':False,'exact_name_hit_count':len(hits),'coverage':len(rows),'regular_files':sum(r['type']=='file' for r in rows),'directories':sum(r['type']=='directory' for r in rows),'categories':dict(collections.Counter(r['classification'] for r in rows)),'legacy_content_pattern_hits_in_scope':sum(r.get('legacy_content_pattern_hits',0) for r in rows),'private_key_blocks':sum(r.get('private_key_block',False) for r in rows),'statuses':dict(collections.Counter(r.get('review_status','directory_metadata') for r in rows)),'rows':rows}
(OUT/'REVIEW-EVIDENCE.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k!='rows'},indent=2))
for r in rows:
 print(json.dumps({'id':r['path_sha256'][:12],'category':r['classification'],'structure':r.get('structure'),'domains':r.get('public_reference_domains'),'literal_candidates':r.get('sensitive_assignment_literals')}))
