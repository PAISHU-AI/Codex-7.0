exec((__import__('pathlib').Path(__file__).parent/'fetch_public_fixed.py').read_text().split('with concurrent.futures')[0]);events=json.loads((out/'PUBLIC-FETCH-READSET.json').read_text());commit=json.loads((public/'anthropic-current-commit.json').read_text())['sha'];tasks=[('anthropic-root-contents.json','https://api.github.com/repos/anthropics/claude-plugins-official/contents?ref='+commit),('anthropic-plugin-agents-contents.json','https://api.github.com/repos/anthropics/claude-plugins-official/contents/plugins/code-simplifier/agents?ref='+commit),('anthropic-plugin-metadata-contents.json','https://api.github.com/repos/anthropics/claude-plugins-official/contents/plugins/code-simplifier/.claude-plugin?ref='+commit),('motion-11.11.17-jsdelivr-esm.js','https://cdn.jsdelivr.net/npm/motion@11.11.17/+esm')]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda x:fetch(*x),tasks))
for n in ['anthropic-root-contents.json','anthropic-plugin-agents-contents.json','anthropic-plugin-metadata-contents.json']:
 q=public/n
 if q.exists():print(n,[r['name'] for r in json.loads(q.read_text())])
q=public/'motion-11.11.17-jsdelivr-esm.js';local=Path('portable-runtime/.codex/skills/paishu-ppt-skill-main/assets/motion.min.js')
if q.exists():print('MOTION CDN SHA',hashlib.sha256(q.read_bytes()).hexdigest(),'local identical',q.read_bytes()==local.read_bytes())
(out/'PUBLIC-FETCH-READSET.json').write_text(json.dumps(events,ensure_ascii=False,indent=2)+'\n')
