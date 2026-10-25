"""Validate the exact keyword subset used by the four frozen FDE schemas; no writes."""
import json,sys

def validate(v,s,p='$'):
    if 'const' in s: assert v==s['const'],(p,'const')
    if 'enum' in s: assert v in s['enum'],(p,'enum')
    if 'type' in s:
        ts=s['type'] if isinstance(s['type'],list) else [s['type']]
        ok=any({'object':isinstance(v,dict),'array':isinstance(v,list),'string':isinstance(v,str),'boolean':isinstance(v,bool),'integer':isinstance(v,int) and not isinstance(v,bool),'null':v is None}.get(t,False) for t in ts)
        assert ok,(p,'type')
    if isinstance(v,dict):
        assert set(s.get('required',[]))<=set(v),(p,'required')
        props=s.get('properties',{})
        if s.get('additionalProperties') is False: assert set(v)<=set(props),(p,'additionalProperties')
        for k,x in v.items():
            if k in props:validate(x,props[k],p+'.'+k)
    if isinstance(v,list):
        assert len(v)>=s.get('minItems',0),(p,'minItems')
        if s.get('uniqueItems'):assert len({json.dumps(x,sort_keys=True) for x in v})==len(v),(p,'uniqueItems')
        for i,x in enumerate(v):
            if 'items' in s:validate(x,s['items'],p+f'[{i}]')
    if isinstance(v,str):assert len(v)>=s.get('minLength',0),(p,'minLength')
    if isinstance(v,int) and not isinstance(v,bool):
        if 'minimum' in s: assert v>=s['minimum'],(p,'minimum')
        if 'maximum' in s: assert v<=s['maximum'],(p,'maximum')
    for sub in s.get('allOf',[]):validate(v,sub,p)
    if 'if' in s:
        try:validate(v,s['if'],p)
        except AssertionError:matched=False
        else:matched=True
        if matched and 'then' in s:validate(v,s['then'],p)

if __name__=='__main__':
    validate(json.load(open(sys.argv[1])),json.load(open(sys.argv[2])))
    print('PASS exact FDE schema keyword constraints')
