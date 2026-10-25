"""Strict local JSON recipe validation; no network, code execution or app assumptions."""
from __future__ import annotations
import copy
import json
import math
import pathlib
import re
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAX_JSON_BYTES = 1_048_576

class RecipeError(ValueError):
    """Invalid, unsupported or ambiguous recipe."""

def _pairs(pairs):
    result = {}
    for key,value in pairs:
        if key in result:
            raise RecipeError(f'Duplicate JSON key: {key}')
        result[key] = value
    return result

def read_json(path: str | pathlib.Path) -> Any:
    p=pathlib.Path(path)
    if p.is_symlink() or not p.is_file():
        raise RecipeError(f'Expected a regular local JSON file: {p.name}')
    if p.stat().st_size>MAX_JSON_BYTES:
        raise RecipeError('JSON exceeds 1 MiB limit')
    try:
        return json.loads(p.read_text(encoding='utf-8'), object_pairs_hook=_pairs,
                          parse_constant=lambda x: (_ for _ in ()).throw(RecipeError(f'Nonfinite JSON number: {x}')))
    except (UnicodeError,json.JSONDecodeError,RecursionError) as exc:
        raise RecipeError(f'Invalid UTF-8 JSON: {exc}') from exc

def registry() -> dict:
    return read_json(ROOT/'assets/operation_registry.json')['operations']

def _object(value,allowed,required,label):
    if not isinstance(value,dict):raise RecipeError(f'{label}: expected object')
    if set(value)-set(allowed):raise RecipeError(f'{label}: unknown fields {sorted(set(value)-set(allowed))}')
    if set(required)-set(value):raise RecipeError(f'{label}: missing {sorted(set(required)-set(value))}')

def _value(v,s,label):
    t=s['type']
    if t=='boolean':
        if type(v) is not bool:raise RecipeError(f'{label}: expected boolean')
    elif t in ('number','integer'):
        if type(v) not in (int,float):raise RecipeError(f'{label}: expected finite number, not boolean/string')
        try: finite=math.isfinite(v)
        except OverflowError: finite=False
        if not finite:raise RecipeError(f'{label}: number is nonfinite or too large')
        if t=='integer' and type(v) is not int:raise RecipeError(f'{label}: expected integer')
        if not s['minimum']<=v<=s['maximum']:raise RecipeError(f'{label}: outside [{s["minimum"]}, {s["maximum"]}]')
    elif t=='string':
        if not isinstance(v,str):raise RecipeError(f'{label}: expected string')
        if 'enum' in s and v not in s['enum']:raise RecipeError(f'{label}: unsupported value {v!r}')
        if 'pattern' in s and not re.fullmatch(s['pattern'],v):raise RecipeError(f'{label}: invalid string format')
    elif t=='array':
        if not isinstance(v,list) or not s['minItems']<=len(v)<=s['maxItems']:raise RecipeError(f'{label}: invalid array length/type')
        for i,a in enumerate(v):_value(a,s['items'],f'{label}[{i}]')
    else:raise RecipeError(f'Internal unsupported schema type {t}')

def validate(value: Any) -> dict:
    _object(value,{'schema_version','name','scope','steps','checks'},{'schema_version','name','scope','steps'},'recipe')
    if value['schema_version']!='2.0':raise RecipeError('Only universal schema_version=2.0 is supported; do not copy legacy slider values')
    if not isinstance(value['name'],str) or not 1<=len(value['name'].strip())<=120:raise RecipeError('name must be 1–120 nonblank characters')
    if value['scope'] not in ('global','mask'):raise RecipeError('scope must be global or mask')
    if not isinstance(value['steps'],list) or not 1<=len(value['steps'])<=32:raise RecipeError('steps must contain 1–32 operations')
    reg=registry();out=copy.deepcopy(value);out['steps']=[]
    for index,step in enumerate(value['steps']):
        _object(step,{'operation','parameters'},{'operation','parameters'},f'step {index+1}')
        op=step['operation']
        if not isinstance(op,str) or op not in reg:raise RecipeError(f'Unknown operation at step {index+1}')
        specs=reg[op]['parameters'];p=step['parameters'];_object(p,specs,(),op)
        params={k:copy.deepcopy(p.get(k,s['default'])) for k,s in specs.items()}
        for k,v in params.items():_value(v,specs[k],f'{op}.{k}')
        if op=='levels' and not (params['input_black']<params['input_white'] and params['output_black']<params['output_white']):raise RecipeError('levels: black must be strictly less than white')
        if op=='curves':
            for key in ('master','red','green','blue'):
                pts=params[key];xs=[p[0] for p in pts];ys=[p[1] for p in pts]
                if xs[0]!=0 or xs[-1]!=1 or any(b<=a for a,b in zip(xs,xs[1:])):raise RecipeError(f'curves.{key}: endpoints x=0,1 and strictly increasing x required')
                if not params['allow_nonmonotonic'] and any(b<a for a,b in zip(ys,ys[1:])):raise RecipeError(f'curves.{key}: nonmonotonic y requires explicit permission')
        if op=='blur' and params['samples']%2!=1:raise RecipeError('blur.samples must be odd')
        if op=='channels' and index!=len(value['steps'])-1:raise RecipeError('channels must be the terminal diagnostic step')
        out['steps'].append({'operation':op,'parameters':params})
    c=value.get('checks',{});_object(c,{'max_new_clipped_fraction','require_change'},(), 'checks')
    out['checks']={'max_new_clipped_fraction':c.get('max_new_clipped_fraction',.01),'require_change':c.get('require_change',False)}
    _value(out['checks']['max_new_clipped_fraction'],{'type':'number','minimum':0,'maximum':1},'checks.max_new_clipped_fraction')
    _value(out['checks']['require_change'],{'type':'boolean'},'checks.require_change')
    return out

def load(path: str | pathlib.Path) -> dict:
    return validate(read_json(path))
