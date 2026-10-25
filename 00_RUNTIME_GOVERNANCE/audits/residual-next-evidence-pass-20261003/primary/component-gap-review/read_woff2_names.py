import struct,subprocess,json
from pathlib import Path
KNOWN='cmap head hhea hmtx maxp name OS/2 post cvt fpgm glyf loca prep CFF VORG EBDT EBLC gasp hdmx kern LTSH PCLT VDMX vhea vmtx BASE GDEF GPOS GSUB EBSC JSTF MATH CBDT CBLC COLR CPAL SVG sbix acnt avar bdat bloc bsln cvar fdsc feat fmtx fvar gvar hsty just lcar mort morx opbd prop trak Zapf Silf Glat Gloc Feat Sill'.split()
NODE='/Users/hinchamtsang/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
def read(p):
 b=p.read_bytes(); assert b[:4]==b'wOF2'; n=struct.unpack_from('>H',b,12)[0]; size=struct.unpack_from('>I',b,20)[0];pos=48;tables=[]
 def base128():
  nonlocal pos
  v=0
  for _ in range(5):
   x=b[pos];pos+=1;v=(v<<7)|(x&127)
   if not x&128:return v
  raise ValueError('bad UIntBase128')
 for _ in range(n):
  flags=b[pos];pos+=1;index=flags&63
  if index==63:tag=b[pos:pos+4].decode();pos+=4
  else:tag=KNOWN[index]
  orig=base128();tv=flags>>6;transformed=(tv!=3 if tag in ['glyf','loca'] else tv!=0);length=base128() if transformed else orig
  tables.append((tag,length,orig,transformed))
 z=subprocess.run([NODE,'-e',"process.stdin.on('data',x=>a.push(x));let a=[];process.stdin.on('end',()=>process.stdout.write(require('zlib').brotliDecompressSync(Buffer.concat(a))))"],input=b[pos:pos+size],capture_output=True,check=True).stdout
 offset=0;names=[]
 for tag,length,orig,t in tables:
  chunk=z[offset:offset+length];offset+=length
  if tag!='name':continue
  assert not t
  fmt,count,start=struct.unpack_from('>HHH',chunk)
  for i in range(count):
   platform,encoding,language,nid,l,o=struct.unpack_from('>6H',chunk,6+12*i);raw=chunk[start+o:start+o+l]
   if nid in [0,1,2,3,5,6,13,14,16,17]:
    names.append(dict(name_id=nid,platform=platform,language=language,value=raw.decode('utf-16-be' if platform in [0,3] else 'latin1')))
 assert offset==len(z)
 return dict(path=str(p),tables=tables,names=names)
if __name__=='__main__':
 out=Path(__file__).parent;data=[read(p) for p in sorted(out.glob('embedded-font-*.woff2'))];(out/'embedded-font-names.json').write_text(json.dumps(data,indent=2)+'\n');print(json.dumps(data,ensure_ascii=False,indent=2))
