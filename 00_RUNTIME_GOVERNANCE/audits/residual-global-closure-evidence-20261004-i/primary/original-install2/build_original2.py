from pathlib import Path
import json,hashlib,difflib,urllib.request,datetime
ROOT=Path.cwd();OUT=Path(__file__).resolve().parent;I=ROOT/'00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/license-next';STAMP=datetime.datetime.now(datetime.timezone.utc).isoformat();sha=lambda b:hashlib.sha256(b).hexdigest()
def write(p,b):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
def js(p,d):write(p,(json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode())
old_blocks={
'render-deploy':b'If not installed, do not pipe a remote script into a shell. Ask the user to install the\nofficial Render CLI through an approved package manager or a signed release, verify its\nchecksum when one is published, and then rerun the version check.',
'sentry':b'If the CLI is not installed, do not pipe a remote installer into a shell. Ask the user\nto install the official Sentry CLI through an approved package manager or signed release,\nthen authenticate locally with `sentry auth login` and confirm with `sentry auth status`.'}
# Newly composed text for this authorized 2026 task; public docs support method names only.
new_blocks={
'render-deploy':b'Treat a missing Render executable as a prerequisite that the user must resolve. Point the user to https://render.com/docs/cli and offer a package-manager route only when it is approved for the target machine. A direct-download route requires an official release with a verified signature; check any publisher-provided checksum as well. An unsigned download does not satisfy that route. Do not execute a downloaded installation script or stream remote content into a shell. Once the user reports that installation is complete, repeat the existing version check before proceeding.',
'sentry':b'When the Sentry executable is unavailable, pause CLI queries and direct the user to https://cli.sentry.dev/getting-started/. Let the user choose an approved package manager or an official release whose signature can be verified; validate published checksums when available. Do not assume that a release is signed. Exclude downloaded-script execution and remote shell pipelines from the installation path. After installation, have the user complete authentication locally with `sentry auth login` and check the result with `sentry auth status`. Keep tokens on the user\'s machine and outside the conversation.'}
MIT='''MIT License

Copyright (c) 2026 PAISHU

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
'''
network=[]
for n,url in [('render-deploy','https://render.com/docs/cli'),('sentry','https://cli.sentry.dev/getting-started/')]:
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'PAISHU-bounded-document-review'}),timeout=25) as r:b=r.read();resolved=r.url
 write(OUT/'official-cli-docs'/(n+'.html'),b);network.append({'asset':n,'url':url,'resolved_url':resolved,'observed_at':STAMP,'sha256':sha(b),'size':len(b),'scope':'Public installation documentation; fetched as evidence, no commands executed.'})
targets=[];packets=[]
for n in ['render-deploy','sentry']:
 q=I/'assets'/n;m=json.loads((q/'I-REVIEW-PACKET.json').read_text());local=ROOT/m['source_row']['path'];current=(local/'SKILL.md').read_bytes();intermediate=(I/'candidate'/m['source_row']['path']/'SKILL.md').read_bytes();official=(q/'official/SKILL.md').read_bytes()
 assert current.count(old_blocks[n])==1;assert intermediate.count(old_blocks[n])==1
 # Exact non-format historical difference coverage: replacing old unknown block with official block must restore every original byte.
 ga=(q/'g-evidence/adaptation.diff').read_text();assert ga.count('@@')==2 # one pair delimiter in a single hunk
 if n=='render-deploy':official_block=b'If not installed, offer to install:\n- macOS: `brew install render`\n- Linux/macOS: `curl -fsSL https://raw.githubusercontent.com/render-oss/cli/main/bin/install.sh | sh`'
 else:official_block=b'If the CLI is not installed, give the user these steps:\n1. Install the Sentry CLI: `curl https://cli.sentry.dev/install -fsS | bash`\n2. Authenticate: `sentry auth login`\n3. Confirm authentication: `sentry auth status`'
 assert current.replace(old_blocks[n],official_block)==official,(n,'unknown outside installation block')
 notice_start=intermediate.index(b'> Modified file notice:');notice_end=intermediate.index(b'\n',notice_start)
 old_notice=intermediate[notice_start:notice_end]
 new_notice=('> Modified file notice: The installation guidance paragraph is new PAISHU material, Copyright (c) 2026 PAISHU, licensed only as specified in LICENSE-PAISHU-CONTRIBUTIONS.txt. It replaces the upstream installation paragraph from OpenAI Skills commit '+m['commit']+'. All other upstream material retains its original Apache-2.0 terms; see LICENSE.txt.').encode()
 final=intermediate.replace(old_blocks[n],new_blocks[n]).replace(old_notice,new_notice)
 # No hidden residual from old notice remains: recover official exactly by undoing only known insertions/replacement.
 final_back=final.replace(new_blocks[n],official_block).replace(new_notice,old_notice)
 assert final_back==intermediate.replace(old_blocks[n],official_block)
 assert final.split(b'\n---',1)[0]==official.split(b'\n---',1)[0]
 unknown=old_blocks[n] in final or old_notice in final;assert not unknown
 target=m['source_row']['path']+'/SKILL.md';payload=OUT/'candidate'/target;write(payload,final)
 changes=[]
 for old,new in [(old_blocks[n],new_blocks[n]),(old_notice,new_notice)]:
  s=intermediate.index(old);changes.append({'prestate':'notice177_expected','start_byte_inclusive':s,'end_byte_exclusive':s+len(old),'line_start':intermediate[:s].count(b'\n')+1,'line_end':intermediate[:s+len(old)].count(b'\n')+1,'old_sha256':sha(old),'replacement_sha256':sha(new),'replacement_text':new.decode()})
 for label,pre in [('current-to-final',current),('notice177-to-final',intermediate),('official-to-final',official)]:
  diff=''.join(difflib.unified_diff(pre.decode().splitlines(True),final.decode().splitlines(True),fromfile=label+'/before/SKILL.md',tofile=label+'/after/SKILL.md'));write(OUT/'diffs'/n/(label+'.diff'),diff.encode())
 license_text=('Scope of this contribution license\n\nThe Software covered by the MIT License below consists solely of the newly authored 2026 PAISHU installation-guidance paragraph and modified-file notice in the adjacent SKILL.md, identified by these UTF-8 byte hashes:\n\nInstallation paragraph SHA-256: '+sha(new_blocks[n])+'\nModified-file notice SHA-256: '+sha(new_notice)+'\n\nThis license does not cover any upstream OpenAI/Microsoft/provider material, earlier local contribution, external executable, service, account, trademark or logo. The original LICENSE.txt and any original NOTICE remain applicable to upstream portions. No historical copyright transfer or retrospective authorization is asserted.\n\n'+MIT).encode()
 lt=m['source_row']['path']+'/LICENSE-PAISHU-CONTRIBUTIONS.txt';assert not (ROOT/lt).exists();write(OUT/'candidate'/lt,license_text)
 targets.extend([{'target':target,'actual_current_pre_sha256':sha(current),'expected_notice177_pre_sha256':sha(intermediate),'post_sha256':sha(final),'candidate_path':str(payload.relative_to(ROOT)),'operation':'replace_two_exact_ranges_in_notice177_poststate','dependency':'license-next177 SKILL notice payload or combined current-to-final frozen transaction'}, {'target':lt,'actual_current_pre_sha256':None,'expected_notice177_pre_sha256':None,'post_sha256':sha(license_text),'candidate_path':str((OUT/'candidate'/lt).relative_to(ROOT)),'operation':'create_only_scoped_mit_license'}])
 for f in ['LICENSE.txt','NOTICE.txt']:
  lp=local/f
  if lp.exists():assert lp.read_bytes()==(q/'official'/f).read_bytes();write(OUT/'preserved-legal'/n/f,lp.read_bytes())
 inventories=[]
 for e in m['pre_inventory']:
  b=(local/e['path']).read_bytes();assert sha(b)==e['sha256'];inventories.append(e)
 packet={'name':n,'status':'original_contribution_candidate_pending_independent_review','official_commit':m['commit'],'source_row_preclassification':m['source_row']['redistribution_status'],'actual_current_pre_sha256':sha(current),'notice177_expected_pre_sha256':sha(intermediate),'post_sha256':sha(final),'ranges':changes,'current_unknown_substantive_delta_is_exhaustively_one_installation_block':True,'unknown_original_block_removed':True,'official_to_final_differences':'New installation paragraph and explicitly authored modification notice only; existing insertion whitespace from notice177 is accounted for.','unresolved_other_substantive_local_contributions':0,'original_license_and_notice_preserved':True,'local_tree_inventory':inventories,'paragraph_sha256':sha(new_blocks[n]),'notice_sha256':sha(new_notice),'formal_mit_scope':'Only exact newly authored paragraph and notice hashes; no historical grant.','trace_guard':{'B0':'current source + exact notice177 expected overlay','B1':'new installation paragraph + fresh notice + scoped MIT sidecar','B2':'same as B1; no cleanup needed','semantic_check':'self_review_only; Astra independent review pending','invariants':['approved package manager or verified signed official release','no remote installer execution','checksum when published','Sentry local auth guidance and token protection','all other official bytes and upstream legal unchanged']},'mutation_authority':False}
 js(OUT/'assets'/n/'REVIEW-PACKET.json',packet);packets.append(packet)
js(OUT/'NETWORK-READSET.json',network)
js(OUT/'EXACT-ORIGINAL2-PLAN.json',{'candidate_only':True,'mutation_authority':False,'created_at':STAMP,'source_review_pre_sha256':sha((ROOT/'00_RUNTIME_GOVERNANCE/manifests/skill-source-review.json').read_bytes()),'names':['render-deploy','sentry'],'source_target_count':4,'targets':targets,'prior_notice177_plan_sha256':sha((I/'EXACT-CANDIDATE-PLAN.json').read_bytes()),'new_contribution_rights_basis':'Bounded Root authorization communicated by Primary; canonical skill-install workflow PAISHU original contribution default; MIT selected expressly for new 2026 text only.','source_live_current_queue_memory_root_ui_writes':0,'no_installs_authentication_commands_or_accounts_used':True})
js(OUT/'VALIDATION.json',{'candidate_payloads':2,'scoped_mit_sidecars':2,'all_unknown_nonformat_old_deltas_exhaustively_removed':True,'other_official_subtree_bytes_preserved':True,'source_not_written':True,'license_next177_not_written':True,'independent_acceptance':'pending_Astra','final_plan_sha256':sha((OUT/'EXACT-ORIGINAL2-PLAN.json').read_bytes())})
write(OUT/'REPORT.md',('''# Render / Sentry 新原创安装指导候选\n\n状态：candidate_ready，等待 Astra 独立审查。未推广 Source。\n\n原两段已覆盖全部未知实质差异：将它们精确替回官方段落后，两份当前 SKILL.md 均与固定官方字节完全相等。其余本地文件与已冻结官方完整树一致。\n\n候选从 current Source + notice177 预期后态生成；将未知旧安装段落完全替换为本次重新撰写的安装指导，并将原保留 unknown 的声明更新为新原创修改声明。未追溯给历史段落授权。\n\n正式 MIT 仅涵盖两个新段落及两个新声明，按各段落 SHA-256 明确定位；原完整 Apache LICENSE/NOTICE 保持。每份旁文件包含 Copyright (c) 2026 PAISHU 和完整 MIT 文本。\n\n文档支持官方包管理器入口；签名路线是本候选的安全条件，不声称官方必然提供签名。未安装、执行下载脚本、登录或访问账号。\n\nEXACT-ORIGINAL2-PLAN.json 给出 2 SKILL + 2 scoped license 的精确目标与 current/notice177/post 三态哈希；assets/*/REVIEW-PACKET.json 给出精确替换字节区间；diffs/* 提供官方→final、current→final、notice177→final 完整差异。\n\n其余许可、商标/logo、整包公开、外部 runtime/account 及 Source/Live/Current 权限不扩张。\n''').encode())
print('candidate ready',sha((OUT/'EXACT-ORIGINAL2-PLAN.json').read_bytes()))
