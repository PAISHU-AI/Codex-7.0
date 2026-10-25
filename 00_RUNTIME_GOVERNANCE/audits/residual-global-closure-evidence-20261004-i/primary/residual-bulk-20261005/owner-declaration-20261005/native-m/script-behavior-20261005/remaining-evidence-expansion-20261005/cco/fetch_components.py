exec((__import__('pathlib').Path(__file__).parent/'fetch_public_fixed.py').read_text().split('with concurrent.futures')[0])
events=json.loads((out/'PUBLIC-FETCH-READSET.json').read_text());commit=json.loads((public/'anthropic-current-commit.json').read_text())['sha'];ac='c1974de476a39cb002a3b8e51e6a7e8e57b808c6';tasks=[('addy-LICENSE','https://raw.githubusercontent.com/addyosmani/agent-skills/'+ac+'/LICENSE')]+[(n+'-upstream-SKILL.md','https://raw.githubusercontent.com/addyosmani/agent-skills/'+ac+'/skills/'+n+'/SKILL.md') for n in ['doubt-driven-development','idea-refine','interview-me']]+[('anthropic-plugin-contents.json','https://api.github.com/repos/anthropics/claude-plugins-official/contents/plugins/code-simplifier?ref='+commit),('anthropic-root-LICENSE','https://raw.githubusercontent.com/anthropics/claude-plugins-official/'+commit+'/LICENSE'),('anthropic-code-simplifier.md','https://raw.githubusercontent.com/anthropics/claude-plugins-official/'+commit+'/plugins/code-simplifier/agents/code-simplifier.md'),('motion-11.11.17.tgz','https://registry.npmjs.org/motion/-/motion-11.11.17.tgz')]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda x:fetch(*x),tasks))
cp=public/'anthropic-plugin-contents.json'
if cp.exists():
 for item in json.loads(cp.read_text()):
  print('ANTHROPIC PLUGIN PATH',item['name'],item['type'])
  if item['type']=='file' and any(s in item['name'].lower() for s in ['license','notice','readme']):fetch('anthropic-plugin-'+item['name'],item['download_url'])
import tarfile,io,base64
mp=public/'motion-11.11.17.tgz'
if mp.exists():
 raw=mp.read_bytes();md=json.loads((public/'motion-11.11.17.json').read_text());actual='sha512-'+base64.b64encode(hashlib.sha512(raw).digest()).decode();assert actual==md['dist']['integrity'];print('MOTION INTEGRITY PASS')
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as tf:
  members=[m.name for m in tf.getmembers()];print('MOTION LEGAL',[m for m in members if any(s in m.lower() for s in ['license','notice','package.json'])])
  for n in ['package/LICENSE.md','package/LICENSE','package/package.json']:
   if n in members:
    rb=tf.extractfile(n).read();(public/('motion-'+n.split('/')[-1])).write_bytes(rb)
    print(n,rb.decode()[:2000])
(out/'PUBLIC-FETCH-READSET.json').write_text(json.dumps(events,ensure_ascii=False,indent=2)+'\n')
print('ADDY FULL LICENSE', (public/'addy-LICENSE').read_text())
