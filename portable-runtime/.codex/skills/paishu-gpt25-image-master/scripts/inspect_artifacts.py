#!/usr/bin/env python3
"""Inspect declared local static images. File checks never certify visual or commercial quality."""
from __future__ import annotations
import argparse
import hashlib
from pathlib import Path
from _common import AppError, cli_error, emit, integer, load_json, object_fields, read_image, require, safe_path, valid_id

EXTENSIONS={'PNG':{'.png'},'JPEG':{'.jpg','.jpeg'},'WEBP':{'.webp'}}

def inspect(manifest: dict, root: Path) -> dict:
    object_fields(manifest, {'schema_version','job_id','expected_count','expect','allow_duplicates','artifacts'}, {'series_rules'}, 'manifest')
    require(manifest['schema_version']=='1.0' and valid_id(manifest['job_id']), 'E_MANIFEST: invalid version or job id')
    require(integer(manifest['expected_count'],1), 'E_COUNT: expected_count must be positive integer')
    require(type(manifest['allow_duplicates']) is bool and isinstance(manifest['artifacts'],list), 'E_MANIFEST_TYPE: invalid values')
    ex=object_fields(manifest['expect'], {'format','width','height','transparent'}, set(), 'expect')
    require(ex['format'] in EXTENSIONS, 'E_EXPECT_FORMAT: use PNG/JPEG/WEBP')
    require(type(ex['transparent']) is bool, 'E_EXPECT_ALPHA: boolean required')
    require((ex['width'] is None)==(ex['height'] is None), 'E_EXPECT_DIMENSIONS: both null or both positive')
    for d in ['width','height']:
        require(ex[d] is None or integer(ex[d],1), 'E_EXPECT_DIMENSIONS: invalid dimension')
    errors=[];items=[];ids=set();seen_paths=set();pixels={}
    if len(manifest['artifacts'])!=manifest['expected_count']:
        errors.append('E_COUNT_MISMATCH: declared artifact count does not match expected_count')
    for row in manifest['artifacts']:
        item={'id':row.get('id') if isinstance(row,dict) else None,'file_check':'failed','semantic_review':'not_run'}
        try:
            object_fields(row, {'id','path','status','semantic_review'}, {'concept','reference_ids','revision','request_id'}, 'artifact')
            require(valid_id(row['id']) and row['id'] not in ids,'E_ARTIFACT_ID: invalid or duplicate id');ids.add(row['id'])
            require(row['status'] in {'generated','delivered'},'E_INCOMPLETE: item is not generated')
            require(row['semantic_review'] in {'not_run','passed','failed','unverifiable'},'E_REVIEW: invalid semantic review status')
            path=safe_path(root,row['path'])
            require(path not in seen_paths,'E_DUPLICATE_PATH: same file used twice');seen_paths.add(path)
            im,meta=read_image(path)
            try:
                require(meta['format']==ex['format'],'E_FORMAT: actual image format differs from expectation')
                require(path.suffix.lower() in EXTENSIONS.get(meta['format'],set()),'E_EXTENSION: extension disagrees with decoded format')
                if ex['width'] is not None:
                    require(im.size==(ex['width'],ex['height']),'E_DIMENSION_MISMATCH: actual dimensions differ')
                hist=im.getchannel('A').histogram()
                total=im.width*im.height
                visible=total-hist[0]; transparent=total-hist[255]
                require(visible>0,'E_EMPTY: all pixels fully transparent')
                if ex['transparent']:
                    require(transparent>0,'E_NO_ALPHA: no actual transparent pixels; RGBA alone is insufficient')
                pixel_hash=hashlib.sha256(f'{im.width}x{im.height}:RGBA:'.encode()+im.tobytes()).hexdigest()
                if pixel_hash in pixels and not manifest['allow_duplicates']:
                    raise AppError(f'E_DUPLICATE_PIXELS: same decoded pixels as {pixels[pixel_hash]}')
                pixels[pixel_hash]=row['id']
                item.update(meta)
                item.update(path=row['path'],bytes=path.stat().st_size,
                            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),pixel_sha256=pixel_hash,
                            has_transparent_pixels=transparent>0,visible_pixel_fraction=visible/total,
                            transparent_pixel_fraction=transparent/total,file_check='passed',
                            declared_semantic_review=row['semantic_review'],semantic_review='not_run')
            finally:
                im.close()
        except (AppError,OSError,ValueError,TypeError) as exc:
            item['error']=str(exc);errors.append(f'{item["id"]}: {exc}')
        items.append(item)
    return {'status':'passed' if not errors else 'failed','check_scope':'file_properties_only',
            'job_id':manifest['job_id'],'expected_count':manifest['expected_count'],
            'file_passed_count':sum(i['file_check']=='passed' for i in items),'artifacts':items,
            'semantic_review':'not_run','errors':errors,
            'limits':['No identity, OCR, spelling, composition, factual-claim, edge-quality or commercial-effect check.',
                      'Some transparent pixels do not prove the entire background was removed.',
                      'Declared semantic_review is retained as a declaration, not independently verified.']}

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path);p.add_argument('--root',type=Path,default=Path.cwd())
    args=p.parse_args()
    try:
        result=inspect(load_json(args.manifest),args.root);emit(result)
        return 0 if result['status']=='passed' else 1
    except (AppError,OSError,ValueError,TypeError) as exc:
        return cli_error(exc)
if __name__=='__main__':
    raise SystemExit(main())
