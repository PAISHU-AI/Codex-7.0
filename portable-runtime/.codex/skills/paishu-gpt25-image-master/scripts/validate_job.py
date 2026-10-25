#!/usr/bin/env python3
"""Validate an internal image job. Never calls an image model or verifies image semantics."""
from __future__ import annotations
import argparse
from pathlib import Path
import re
from _common import AppError, cli_error, emit, integer, load_json, nonempty, object_fields, require, safe_path, string_list, valid_id

RECIPES = {'brand_poster','product_creative','ecommerce_main','product_details','portrait','interaction',
           'concept_art','illustration','environment','social_cover','infographic','asset_views','sticker','edit'}
ROLES = {'subject','product','scene','style','composition','pose','copy','logo','negative','target','clothing'}

def validate_job(j: dict, root: Path) -> dict:
    warnings = []
    object_fields(j, {'schema_version','job_id','mode','goal','creative_mode','recipe','inputs','target_ref',
                     'constraints','facts','text','output','execution'}, {'creative_plan','assumptions','edit_scope'}, 'job')
    require(j['schema_version'] == '1.0', 'E_VERSION: schema_version must be 1.0')
    require(valid_id(j['job_id']), 'E_ID: invalid job_id')
    require(j['mode'] in {'generate','edit','plan_only','prompt_only','analysis_only'}, 'E_MODE: unsupported mode')
    require(nonempty(j['goal']), 'E_GOAL: goal required')
    require(j['creative_mode'] in {'goal','expression'}, 'E_CREATIVE_MODE: use goal or expression')
    require(isinstance(j['recipe'],str) and j['recipe'] in RECIPES, 'E_RECIPE: unsupported recipe')
    con = object_fields(j['constraints'], {'keep','change','exclude'}, set(), 'constraints')
    for key in con:
        require(string_list(con[key]), f'E_CONSTRAINT: {key} must be a string array')
    require(not set(con['keep']).intersection(con['change']), 'E_CONFLICT: identical keep and change constraint')
    if 'assumptions' in j:
        require(string_list(j['assumptions']), 'E_ASSUMPTIONS: string array required')
    if 'creative_plan' in j:
        cp = object_fields(j['creative_plan'], {'premise','composition','style','light','palette','text_relation'}, set(), 'creative_plan')
        require(all(nonempty(v) for v in cp.values()), 'E_CREATIVE_PLAN: nonempty strings required')
    if 'edit_scope' in j:
        require(nonempty(j['edit_scope']), 'E_EDIT_SCOPE: nonempty scope required')
    refs = {}
    require(isinstance(j['inputs'],list), 'E_INPUTS: array required')
    for r in j['inputs']:
        object_fields(r, {'id','kind','source_type','locator','roles','subject_key','status'}, set(), 'input')
        require(valid_id(r['id']) and r['id'] not in refs, 'E_REF_ID: invalid or duplicate reference id')
        require(r['kind'] in {'image','text'}, 'E_REF_KIND: use image or text')
        require(r['source_type'] in {'local','host'}, 'E_REF_SOURCE: use local or host')
        require(nonempty(r['locator']), 'E_REF_LOCATOR: real reference or relative path required')
        require(string_list(r['roles']) and bool(r['roles']) and set(r['roles']) <= ROLES, 'E_REF_ROLE: invalid roles')
        require(isinstance(r['subject_key'], str), 'E_SUBJECT_KEY: string required')
        require(r['status'] in {'available','missing','unreadable'}, 'E_REF_STATUS: unsupported status')
        refs[r['id']] = r
        if r['source_type'] == 'local':
            # Unavailable references remain visible to the caller; they never silently become available.
            if r['status'] == 'available':
                safe_path(root, r['locator'])
            else:
                require(not Path(r['locator']).is_absolute() and '..' not in Path(r['locator']).parts, 'E_PATH: unsafe unavailable reference')
        else:
            warnings.append(f'W_HOST_REF: {r["id"]} availability is caller-declared; script cannot inspect the host reference')
        require(r['status'] == 'available' or j['mode'] in {'plan_only','prompt_only','analysis_only'},
                f'E_REFERENCE_UNAVAILABLE: {r["id"]}; resolve, explicitly remove, or re-scope before generating')
    facts = {}
    require(isinstance(j['facts'],list), 'E_FACTS: array required')
    for f in j['facts']:
        object_fields(f, {'id','statement','source','status'}, set(), 'fact')
        require(valid_id(f['id']) and f['id'] not in facts, 'E_FACT_ID: invalid or duplicate id')
        require(nonempty(f['statement']) and nonempty(f['source']), 'E_FACT: statement and source required')
        require(f['status'] in {'user_provided','verified','hypothesis'}, 'E_FACT_STATUS: invalid')
        facts[f['id']] = f
    t = object_fields(j['text'], {'mode','verbatim','blocks'}, set(), 'text')
    require(t['mode'] in {'no_added','text_free','headline','information'}, 'E_TEXT_MODE: unsupported mode')
    require(type(t['verbatim']) is bool and isinstance(t['blocks'],list), 'E_TEXT_TYPE: invalid verbatim or blocks')
    require(t['mode'] not in {'no_added','text_free'} or not t['blocks'], 'E_TEXT_CONFLICT: no-added/text-free mode cannot add text blocks')
    text_ids=set()
    for b in t['blocks']:
        object_fields(b, {'id','content','role','language','fact_ids'}, set(), 'text block')
        require(valid_id(b['id']) and b['id'] not in text_ids, 'E_TEXT_ID: invalid or duplicate id'); text_ids.add(b['id'])
        require(nonempty(b['content']) and nonempty(b['language']), 'E_TEXT_CONTENT: text and language required')
        require(b['role'] in {'headline','subheadline','body','label','brand','required'}, 'E_TEXT_ROLE: unsupported role')
        require(string_list(b['fact_ids']), 'E_FACT_REFS: array required')
        for fid in b['fact_ids']:
            require(fid in facts, f'E_FACT_REFERENCE: unknown fact {fid}')
            require(facts[fid]['status'] != 'hypothesis', f'E_UNSUPPORTED_CLAIM: {fid} is a hypothesis')
        if b['role'] == 'headline' and b['language'].startswith('zh') and len(b['content']) > 15:
            warnings.append(f'W_TITLE_BUDGET: {b["id"]} exceeds the soft 15-character budget; do not truncate verbatim or necessary information')
    out = object_fields(j['output'], {'count','ratio','format','transparent','width','height','independent'}, set(), 'output')
    require(integer(out['count'],1), 'E_COUNT: positive integer required; booleans not allowed')
    require(isinstance(out['ratio'],str) and re.fullmatch(r'[1-9][0-9]*:[1-9][0-9]*',out['ratio']) is not None, 'E_RATIO: positive a:b required')
    require(out['format'] in {'PNG','JPEG','WEBP'}, 'E_FORMAT: supported formats PNG/JPEG/WEBP')
    require(type(out['transparent']) is bool and type(out['independent']) is bool, 'E_OUTPUT_TYPE: booleans required')
    require(not out['transparent'] or out['format'] in {'PNG','WEBP'}, 'E_ALPHA_FORMAT: transparent JPEG unsupported')
    require((out['width'] is None) == (out['height'] is None), 'E_DIMENSIONS: width and height must both be null or both positive')
    if out['width'] is not None:
        require(integer(out['width'],1) and integer(out['height'],1), 'E_DIMENSIONS: positive integers required')
        a,b=map(int,out['ratio'].split(':'))
        require(out['width']*b == out['height']*a, 'E_RATIO_DIMENSIONS: dimensions conflict with exact aspect ratio')
    exe = object_fields(j['execution'], {'can_generate','can_edit','can_readback','can_compose','terminal_after_image','repair_limit'}, set(), 'execution')
    for key in {'can_generate','can_edit','can_readback','can_compose','terminal_after_image'}:
        require(type(exe[key]) is bool, f'E_CAPABILITY: {key} must be boolean')
    require(integer(exe['repair_limit'],0), 'E_REPAIR_LIMIT: nonnegative integer required')
    if exe['repair_limit'] > 2:
        warnings.append('W_REPAIR_BUDGET: above default two rounds; confirm actual authorization and quota')
    if out['count'] > 1:
        warnings.append('W_BATCH: caller must track actual independent artifacts and real tool limits; count is not an unlimited quota')
    if j['target_ref'] is not None:
        require(isinstance(j['target_ref'],str) and j['target_ref'] in refs, 'E_TARGET_REF: target must name an input reference')
    if j['mode'] == 'edit':
        require(j['target_ref'] in refs, 'E_TARGET_MISSING: an available real editing target is required')
        target=refs[j['target_ref']]
        require(target['kind']=='image' and target['status']=='available' and 'target' in target['roles'], 'E_TARGET: image with available status and target role required')
        require(exe['can_edit'], 'E_CAPABILITY: image edit capability unavailable')
    if j['mode'] == 'generate':
        require(exe['can_generate'], 'E_CAPABILITY: image generation capability unavailable')
    post_review='pending' if exe['can_readback'] and not exe['terminal_after_image'] else 'not_run'
    if post_review=='not_run':
        warnings.append('W_POST_REVIEW: readback unavailable or host terminal; no post-generation quality claim permitted')
    warnings.append('W_SEMANTICS: script checks structure and declared evidence links, not factual truth, visual quality, hidden text or semantic contradictions')
    return {'status':'valid','job_id':j['job_id'],'can_invoke_image':j['mode'] in {'generate','edit'},
            'post_generation_review':post_review,'errors':[],'warnings':warnings}

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('job',type=Path);p.add_argument('--root',type=Path,default=Path.cwd(),help='Authorized local input workspace')
    args=p.parse_args()
    try:
        emit(validate_job(load_json(args.job),args.root));return 0
    except (AppError,OSError,TypeError,ValueError) as exc:
        return cli_error(exc)
if __name__=='__main__':
    raise SystemExit(main())
