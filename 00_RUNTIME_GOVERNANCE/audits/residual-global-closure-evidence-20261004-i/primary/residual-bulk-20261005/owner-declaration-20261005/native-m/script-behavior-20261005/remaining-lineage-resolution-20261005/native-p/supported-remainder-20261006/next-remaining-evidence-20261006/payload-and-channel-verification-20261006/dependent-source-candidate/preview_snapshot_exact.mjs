// Execute the exact Source writer, redirecting only its one approved snapshot IO to a draft.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import {pathToFileURL} from 'node:url';
const project='/Users/hinchamtsang/GPT Codex PAISHU HONE ';
const root=project+'/portable-runtime/.codex';
const writer=root+'/skills/yonghu-preferences/scripts/audit-skill-lifecycle.mjs';
const originalTarget=root+'/skills/yonghu-preferences/references/skill-inventory-snapshot.json';
const output="/Users/hinchamtsang/GPT Codex PAISHU HONE /00_RUNTIME_GOVERNANCE/audits/residual-global-closure-evidence-20261004-i/primary/residual-bulk-20261005/owner-declaration-20261005/native-m/script-behavior-20261005/remaining-lineage-resolution-20261005/native-p/supported-remainder-20261006/next-remaining-evidence-20261006/payload-and-channel-verification-20261006/dependent-source-candidate/SKILL-INVENTORY-SNAPSHOT-CANDIDATE.json";
const digest=x=>crypto.createHash('sha256').update(x).digest('hex');
if(digest(fs.readFileSync(writer))!=='94cb3276f3a24531bb236d8fe859237db60acfe0cb803f546bbb5bcecac50830')throw Error('writer byte drift');
if(fs.existsSync(output))throw Error('draft already exists');
const before=digest(fs.readFileSync(originalTarget));
const write=fs.writeFileSync.bind(fs);let redirected=0;
fs.writeFileSync=(destination,...args)=>{
 if(path.resolve(String(destination))!==originalTarget)throw Error('unexpected writer destination');
 redirected++;if(redirected!==1)throw Error('more than one write');
 return write(output,...args);
};
process.argv=[process.execPath,writer,'--codex-home',root,'--write-snapshot'];
await import(pathToFileURL(writer).href);
fs.writeFileSync=write;
if(digest(fs.readFileSync(originalTarget))!==before)throw Error('Source snapshot changed');
write(output+'.PREVIEW-IO-RECEIPT.json',JSON.stringify({canonical_writer_sha256:digest(fs.readFileSync(writer)),redirected_single_snapshot_write:redirected,Source_write:false,actual_Source_snapshot_before:before,actual_Source_snapshot_after:digest(fs.readFileSync(originalTarget)),draft_sha256:fs.existsSync(output)?digest(fs.readFileSync(output)):null},null,2)+'\n');
