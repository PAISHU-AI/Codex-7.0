import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';

const buildDir = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(buildDir, '..');
const outDir = path.join(root, 'Kimi视觉提升');
fs.mkdirSync(outDir, { recursive: true });

const contentText = fs.readFileSync(path.join(root, '内容源', 'master-content.json'), 'utf8');
const contractText = fs.readFileSync(path.join(root, '视觉与内容设计合同.json'), 'utf8');
const hash = crypto.createHash('sha256').update(contentText).digest('hex');
const contractHash = crypto.createHash('sha256').update(contractText).digest('hex');

const prompt = `# Kimi K3｜视觉提升任务（完整内容外发已获用户授权）

你是资深中文演示视觉总监。请对下方三份 HTML Web Deck 方案做**视觉风格美化与排版优化**，但绝对不能改动内容。

这是一次纯文本的视觉评审问答：不要读取、写入、创建或修改任何本地文件；不要调用任何工具；不要提出本地落地步骤。请直接在最终回复中输出所需 JSON，供外部调用方保存和实施。

## 任务边界（不可违背）
1. 输入中所有 A、B、C 的标题、主张、正文、表格、数字、来源说明、页序、免责声明，必须逐字保留；不得删减、改写、合并、补写、纠错、重排或新造任何内容。
2. 此任务只输出视觉系统、CSS、版式与每页视觉编排建议，供本地 HTML 生成器实施；不要返回改写后的方案正文。
3. 画布固定 1920×1080（16:9）。最终用于会议演示，文字远读、信息层级和单页焦点优先。
4. A/B/C 共享同一母 IP 的视觉 DNA，但必须分别适配：A=内部股东决策，B=文化中心联合共建，C=战略出资与长期合作。
5. 湛江文化中心必须使用实际照片的潮流化处理，不得替换为其他建筑。不得暗示未确认客流、品牌、收入、政策、官方背书或落地结果。
6. 若你的运行环境实际发现可调用的 \`guizang-ppt\` skill，请优先使用；若未发现，请在 \`execution_note\` 如实写 \`guizang-ppt:not_callable\`，不可虚称已调用。

## 你需要输出的唯一格式
只输出一个无 Markdown 围栏的 JSON 对象，schema 必须为 \`kimi-k3-visual-upgrade/v1\`，字段如下：
\`execution_note\`、\`shared_visual_system\`、\`decks\`（A/B/C）、\`css_patch\`、\`component_specs\`、\`slide_layout_plan\`、\`accessibility_and_motion\`、\`content_lock_acknowledgement\`。

- \`css_patch\` 必须是可直接嵌入现有 HTML 的完整 CSS 文本，且仅影响视觉，不以伪元素替换正文。
- \`slide_layout_plan\` 必须覆盖下面的全部 slide id；每页只给 \`slide_id\`、\`layout_family\`、\`visual_focus\`、\`density\`、\`text_placement\`、\`data_visual\`，不得复述或改动页面文字。
- \`content_lock_acknowledgement\` 必须写明：\`content_changed:false\`。

## 视觉与内容合同（必须遵守，SHA-256: ${contractHash}）
<VISUAL_CONTENT_CONTRACT>
${contractText}
</VISUAL_CONTENT_CONTRACT>

## 锁定内容（完整外发，SHA-256: ${hash}）
<LOCKED_CONTENT_JSON>
${contentText}
</LOCKED_CONTENT_JSON>
`;

const promptPath = path.join(outDir, 'kimi-v7-full-content-visual-only.prompt.md');
fs.writeFileSync(promptPath, prompt, 'utf8');
fs.writeFileSync(path.join(outDir, 'kimi-external-send-manifest.json'), JSON.stringify({
  schema: 'kimi-external-send-manifest/v1',
  provider: 'kimi-code/k3-256k',
  formal_carrier: 'html',
  content_source: '内容源/master-content.json',
  content_sha256: hash,
  visual_contract: '视觉与内容设计合同.json',
  visual_contract_sha256: contractHash,
  full_content_authorized_by_user: true,
  content_lock: 'visual-only; no textual changes',
}, null, 2));
console.log(JSON.stringify({ promptPath, content_sha256: hash, visual_contract_sha256: contractHash }, null, 2));
