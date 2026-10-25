#!/usr/bin/env python3
"""Universal recipe CLI with a CPU PNG/JPEG renderer and independent output audit."""
from __future__ import annotations
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import tempfile
import warnings
try:
    import numpy as np
    import scipy
    import PIL
    from PIL import Image, ImageOps, ImageCms
    import color_core as core
    import recipe
except ImportError as exc:
    print(f'Dependency unavailable: {exc}. Install the declared requirements with authorization; no image has been processed.',file=sys.stderr)
    raise SystemExit(2)

ROOT=Path(__file__).resolve().parents[1]
Image.MAX_IMAGE_PIXELS=core.MAX_PIXELS
MAX_FILE_BYTES=50*1024*1024

def _no_symlink(p):
    if any(x.is_symlink() for x in [p,*p.parents]):raise ValueError('Symbolic links are not accepted for image jobs')

def regular_file(path):
    p=Path(path);_no_symlink(p)
    if not p.is_file() or p.stat().st_size>MAX_FILE_BYTES:raise ValueError('Expected a regular local file up to 50 MiB')
    return p

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

def dump(path,obj):
    Path(path).write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def _open_image(path):
    p=regular_file(path)
    with warnings.catch_warnings():
        warnings.simplefilter('error',Image.DecompressionBombWarning)
        im=Image.open(p)
        if im.format not in ('PNG','JPEG'):raise ValueError('CPU reference supports only PNG/JPEG still images')
        if getattr(im,'n_frames',1)!=1:raise ValueError('Animated/multiframe inputs are unsupported')
        w,h=im.size
        if w*h>core.MAX_PIXELS or max(w,h)>16384:raise ValueError('Input exceeds CPU pixel limit')
        if im.format=='PNG':
            with p.open('rb') as f:header=f.read(25)
            if len(header)<25 or header[24]!=8:raise ValueError('Only 8-bit PNG is supported; never silently reduce 16-bit/HDR input')
        if im.mode not in ('RGB','RGBA','L','LA'):raise ValueError(f'Unsupported image mode {im.mode}; explicit conversion is required')
        im.load()
        return im

def inspect_input(path):
    im=_open_image(path)
    return {'file':Path(path).name,'sha256':sha(path),'format':im.format,'mode':im.mode,'stored_size':list(im.size),
            'exif_orientation':im.getexif().get(274,1),'has_icc':bool(im.info.get('icc_profile')),
            'has_alpha':im.mode in ('RGBA','LA') or 'transparency' in im.info,
            'color_inference':'Unknown without explicit profile/conversion policy; RGB mode is not proof of sRGB.'}

def load_baseline(path,input_color):
    im=_open_image(path);metadata=inspect_input(path);info=im.info.copy()
    im=ImageOps.exif_transpose(im);rgba=im.convert('RGBA')
    icc=info.get('icc_profile')
    if input_color=='untagged-srgb':
        if icc:raise ValueError('Embedded ICC cannot be ignored. Use icc-to-srgb after authorizing color conversion.')
        if 'cicp' in info:raise ValueError('CICP metadata requires a separately verified color pipeline')
        if 'gamma' in info and abs(info['gamma']-.45455)>.0002:raise ValueError('PNG gamma conflicts with explicit sRGB assumption')
        standard=(.3127,.329,.64,.33,.3,.6,.15,.06)
        if 'chromaticity' in info and not np.allclose(info['chromaticity'],standard,atol=.0002,rtol=0):raise ValueError('PNG chromaticities are not sRGB')
        metadata['color_action']='User explicitly treats untagged input as sRGB; source color accuracy is not inferred.'
    elif input_color=='icc-to-srgb':
        if not icc:raise ValueError('icc-to-srgb requires an actual embedded RGB ICC profile')
        try:
            profile=ImageCms.ImageCmsProfile(io.BytesIO(icc))
            if profile.profile.xcolor_space.strip()!='RGB':raise ValueError('Only RGB input ICC profiles are supported')
            converted=ImageCms.profileToProfile(rgba.convert('RGB'),profile,ImageCms.createProfile('sRGB'),
                         renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC,outputMode='RGB')
            converted.putalpha(rgba.getchannel('A'));rgba=converted
            metadata['source_icc_sha256']=hashlib.sha256(icc).hexdigest()
            metadata['color_action']='Embedded RGB ICC converted to sRGB with relative-colorimetric intent; original file values may differ.'
        except (ImageCms.PyCMSError,TypeError,ValueError,OSError) as exc:raise ValueError(f'ICC conversion failed: {exc}') from exc
    else:raise ValueError('Explicit input-color policy required')
    metadata['working_size']=list(rgba.size)
    metadata['protection_reference']='baseline.png after authorized orientation/ICC normalization, not original encoded file bytes'
    return np.array(rgba,dtype=np.uint8),metadata

def load_mask(path,size):
    im=_open_image(path)
    if im.format!='PNG' or im.mode!='L':raise ValueError('Mask must be a nonanimated 8-bit L-mode PNG; white=edit, black=protect')
    if im.size!=size:raise ValueError('Mask size must match the orientation-normalized baseline exactly')
    if im.getexif().get(274,1)!=1 or im.info.get('icc_profile') or 'transparency' in im.info:raise ValueError('Masks must not carry ICC, transparency or orientation transforms')
    return np.array(im,dtype=np.uint8)

def save_rgba(path,a,profile):
    Image.fromarray(a).save(path,format='PNG',icc_profile=profile)

def _destination(path):
    p=Path(path);_no_symlink(p)
    if p.exists():raise ValueError('Output already exists; choose a new job directory')
    if not p.parent.is_dir():raise ValueError('Output parent directory must already exist')
    resolved=p.resolve()
    if resolved==ROOT or ROOT in resolved.parents:raise ValueError('Write job outputs outside the Skill source directory')
    return p

def apply_job(image_path,recipe_path,out,input_color,mask_path=None,protect_path=None):
    dest=_destination(out);regular_file(recipe_path);task=recipe.load(recipe_path)
    base,source=load_baseline(image_path,input_color)
    h,w=base.shape[:2]
    mask=load_mask(mask_path,(w,h)) if mask_path else None
    protect=load_mask(protect_path,(w,h)) if protect_path else None
    m=core.effective_mask_for(base,task,mask,protect)
    result,channels,report=core.render(base,task,mask=mask,protect=protect)
    profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    # Validation and rendering precede any output; reserve a fresh destination exclusively.
    # Only files created by this invocation may be removed on I/O failure.
    dest.mkdir(exist_ok=False)
    try:
        save_rgba(dest/'baseline.png',base,profile)
        save_rgba(dest/'result.png',result,profile)
        Image.fromarray(np.rint(m*255).astype(np.uint8)).save(dest/'effective-mask.png')
        diff=np.max(np.abs(result[...,:3].astype(np.int16)-base[...,:3].astype(np.int16)),axis=-1).astype(np.uint8)
        Image.fromarray(diff).save(dest/'difference.png')
        for key,value in channels.items():Image.fromarray(value).save(dest/f'channel-{key}.png')
        dump(dest/'recipe.json',task)
        report.update(schema_version='2.0',skill_version='2.0.1',rendered=True,backend='numpy-scipy-pillow-cpu',
            source=source,mask_source_sha256=sha(mask_path) if mask_path else None,
            protect_source_sha256=sha(protect_path) if protect_path else None,
            checks=task['checks'],environment={'python':platform.python_version(),'pillow':PIL.__version__,'numpy':np.__version__,'scipy':scipy.__version__},
            output_format='8-bit RGBA PNG, embedded sRGB ICC; private source metadata not copied',
            authenticity='Hashes detect accidental changes; no digital signature or proof of visual correctness.')
        report['files']={p.name:sha(p) for p in sorted(dest.iterdir()) if p.is_file()}
        dump(dest/'report.json',report)
        # Re-open actual saved PNG files and compare technical facts, not just memory buffers.
        verified=verify_run(dest)
        dump(dest/'report.json',verified)
        return verify_run(dest)
    except Exception:
        # Keep complete failed-QA jobs as evidence, but remove only this incomplete job on I/O errors.
        shutil.rmtree(dest)
        raise

def verify_run(directory):
    root=Path(directory);_no_symlink(root)
    if not root.is_dir():raise ValueError('Job directory missing')
    report=recipe.read_json(regular_file(root/'report.json'))
    files=report.get('files')
    if not isinstance(files,dict):raise ValueError('Missing output hash manifest')
    required={'baseline.png','result.png','effective-mask.png','difference.png','recipe.json'}
    allowed=required|{f'channel-{k}.png' for k in 'RGBA'}
    if not required<=set(files) or set(files)-allowed:raise ValueError('Unexpected or missing job member paths')
    for name,digest in files.items():
        if Path(name).name!=name or not isinstance(digest,str):raise ValueError('Unsafe output manifest')
        p=regular_file(root/name)
        if sha(p)!=digest:raise ValueError(f'Output hash mismatch: {name}')
    base=np.array(_open_image(root/'baseline.png').convert('RGBA'))
    out=np.array(_open_image(root/'result.png').convert('RGBA'))
    mask=load_mask(root/'effective-mask.png',(base.shape[1],base.shape[0]))
    task=recipe.load(root/'recipe.json')
    actual=core.metrics(base,out,mask.astype(np.float32)/255,task['checks'])
    for key in ('technical_status','changed_pixels','editable_pixels','protected_changed_pixels','alpha_changed_pixels','new_clipped_fraction'):
        if report.get(key)!=actual[key]:raise ValueError(f'Recomputed QA mismatch: {key}')
    diff=np.max(np.abs(out[...,:3].astype(np.int16)-base[...,:3].astype(np.int16)),axis=-1).astype(np.uint8)
    if not np.array_equal(diff,np.array(_open_image(root/'difference.png'))):raise ValueError('Difference image does not match saved output')
    diagnostic=task['steps'][-1]['operation']=='channels'
    expected_channels={f'channel-{k}.png' for k in 'RGBA'} if diagnostic else set()
    if (set(files)-required)!=expected_channels:raise ValueError('Channel output set does not match recipe')
    for i,key in enumerate('RGBA'):
        if diagnostic and not np.array_equal(np.array(_open_image(root/f'channel-{key}.png')),out[...,i]):raise ValueError('Channel diagnostic differs from actual result')
    report['saved_files_reverified']=True
    return report

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('list',help='List universal operations and canonical parameters')
    ins=sub.add_parser('inspect',help='Read input metadata without editing');ins.add_argument('input')
    val=sub.add_parser('validate',help='Validate a 2.0 recipe without rendering');val.add_argument('recipe')
    ap=sub.add_parser('apply',help='Actually render an image on CPU into a fresh directory')
    ap.add_argument('input');ap.add_argument('--recipe',required=True);ap.add_argument('--out',required=True)
    ap.add_argument('--input-color',choices=['untagged-srgb','icc-to-srgb'],required=True)
    ap.add_argument('--mask');ap.add_argument('--protect-mask')
    vr=sub.add_parser('verify-run',help='Re-open saved files, verify hashes, recompute technical QA');vr.add_argument('directory')
    args=parser.parse_args(argv)
    try:
        if args.command=='list':result=recipe.registry()
        elif args.command=='inspect':result=inspect_input(args.input)
        elif args.command=='validate':result={'status':'passed','rendered':False,'recipe':recipe.load(args.recipe)}
        elif args.command=='apply':result=apply_job(args.input,args.recipe,args.out,args.input_color,args.mask,args.protect_mask)
        else:result=verify_run(args.directory)
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
        return 3 if result.get('technical_status')=='failed' else 0
    except (ValueError,OSError,RuntimeError,MemoryError,Image.DecompressionBombError,Image.DecompressionBombWarning) as exc:
        print(f'ERROR: {exc}',file=sys.stderr);return 2

if __name__=='__main__':raise SystemExit(main())
