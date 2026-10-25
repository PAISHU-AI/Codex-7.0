import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const dir = path.dirname(fileURLToPath(import.meta.url));
const sourcePath = '/Users/hinchamtsang/Downloads/Codex-Agent/GUANGHE-PAISHU-Output/内容成品/2026-08-05_90天陪跑暗场短剧工作台版_v2/从诊断到资产化_90天陪跑_暗场短剧工作台版_v2.html';
const templatePath = path.join(dir, '广告策划行业数据资产化升级方案.template.html');
const outputPath = path.join(dir, '广告策划行业数据资产化升级方案.html');

const source = fs.readFileSync(sourcePath, 'utf8');
const styleMatch = source.match(/<style>([\s\S]*?)<\/style>/);
if (!styleMatch) throw new Error('Source style block not found');

function imageData(filename) {
  const buffer = fs.readFileSync(path.join(dir, 'assets', filename));
  const mime = filename.toLowerCase().endsWith('.jpg') ? 'image/jpeg' : 'image/png';
  return 'data:' + mime + ';base64,' + buffer.toString('base64');
}

let html = fs.readFileSync(templatePath, 'utf8');
html = html
  .replace('__SOURCE_STYLE__', styleMatch[1])
  .replaceAll('__IMG_COVER_TOP__', imageData('09-封面顶部广告策划工作台.png'))
  .replaceAll('__IMG_AGENCY_BRAND__', imageData('05-广告公司品牌与专业形象视觉资产.jpg'))
  .replaceAll('__IMG_AGENCY_FACTORY__', imageData('06-广告公司创意生产视觉母资产.jpg'))
  .replaceAll('__IMG_CLIENT_BRAND__', imageData('07-客户品牌视觉母资产.jpg'))
  .replaceAll('__IMG_CLIENT_CAMPAIGN__', imageData('08-客户Campaign传播视觉资产.jpg'));

for (const token of ['__SOURCE_STYLE__', '__IMG_COVER_TOP__', '__IMG_AGENCY_BRAND__', '__IMG_AGENCY_FACTORY__', '__IMG_CLIENT_BRAND__', '__IMG_CLIENT_CAMPAIGN__']) {
  if (html.includes(token)) throw new Error('Unresolved token: ' + token);
}

fs.writeFileSync(outputPath, html, 'utf8');
console.log(outputPath);
