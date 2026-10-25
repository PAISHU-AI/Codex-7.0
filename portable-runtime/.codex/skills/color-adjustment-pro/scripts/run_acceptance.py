#!/usr/bin/env python3
"""Render external synthetic fixtures, reopen outputs, and record objective checks.

This is a CPU program acceptance runner, NOT a model or host-import evaluation.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import platform
import sys
import numpy as np
from PIL import Image, ImageCms
import color_tool
import recipe

ROOT=Path(__file__).resolve().parents[1]
SAMPLES={
 'brightness_contrast':{'brightness':.025,'contrast':1.02},
 'color_adjustment':{'temperature':.15,'vibrance':.08},
 'hue_saturation':{'hue_degrees':12,'saturation':.95},
 'color_balance':{'midtones':[.12,0,-.12]},
 'levels':{'gamma':1.08},
 'curves':{'master':[[0,0],[.25,.23],[.5,.55],[.75,.79],[1,1]]},
 'sharpen':{'amount':.12},
 'unsharp_mask':{'amount':.35,'radius_px':1.2,'threshold':.005},
 'blur':{'radius_px':2},
 'edge_preserving_blur':{'radius_px':2,'sigma_color':.1},
 'glow':{'intensity':.1,'radius_px':5,'threshold':.25},
 'film_grain':{'amount':.012,'size_px':1.5,'seed':7},
 'chromatic_aberration':{'amount_px':1.5,'mode':'radial'},
 'channels':{}
}

def make_recipe(op,parameters,scope='global'):
    return {'schema_version':'2.0','name':'Synthetic acceptance: '+op,'scope':scope,
        'steps':[{'operation':op,'parameters':parameters}],
        'checks':{'max_new_clipped_fraction':.01,'require_change':op!='channels'}}

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixtures',required=True,help='External directory with test-card.png and the two fixture masks; not bundled in the installation')
    parser.add_argument('--out',required=True,help='Fresh directory outside the Skill and fixture directory')
    parser.add_argument('--only-operation',choices=list(SAMPLES),help='Single-case smoke test, not full acceptance')
    args=parser.parse_args(argv)
    try:
        # Validate read-only external inputs before creating any acceptance output.
        fixtures=Path(args.fixtures)
        color_tool._no_symlink(fixtures)
        if not fixtures.is_dir():
            raise ValueError('Fixture directory missing; use the separate evidence package or a reviewed fixture set')
        fixture_root=fixtures.resolve()
        if fixture_root==ROOT or ROOT in fixture_root.parents:
            raise ValueError('Fixture directory must be outside the Skill source directory')
        main_image=fixtures/'test-card.png'
        base,_=color_tool.load_baseline(main_image,'untagged-srgb')
        if not args.only_operation:
            size=(base.shape[1],base.shape[0])
            color_tool.load_mask(fixtures/'background-mask.png',size)
            color_tool.load_mask(fixtures/'protect-mask.png',size)
        dest=color_tool._destination(args.out)
        if dest.resolve()==fixture_root or fixture_root in dest.resolve().parents:
            raise ValueError('Write acceptance outputs outside the fixture directory')
        dest.mkdir()
        inputs=dest/'inputs';inputs.mkdir();jobs=dest/'jobs';jobs.mkdir();cases=[]
        selected=[args.only_operation] if args.only_operation else list(SAMPLES)
        plans=[{'id':'operation-'+op,'operation':op,'recipe':make_recipe(op,SAMPLES[op]),'image':main_image} for op in selected]
        if not args.only_operation:
            for path in sorted((ROOT/'assets/recipes').glob('*.json')):
                value=recipe.load(path)
                plans.append({'id':'recipe-'+path.stem,'operation':'recipe','recipe':value,'image':main_image,
                    'mask':fixtures/'background-mask.png' if value['scope']=='mask' else None})
            tagged=inputs/'tagged-srgb.png'
            Image.open(main_image).save(tagged,icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())
            jpeg=inputs/'synthetic.jpg';Image.open(main_image).convert('RGB').save(jpeg,quality=95)
            hires=inputs/'synthetic-1536x1024.png';Image.open(main_image).resize((1536,1024),Image.Resampling.NEAREST).save(hires)
            plans += [
              {'id':'strict-protection','operation':'brightness_contrast','recipe':make_recipe('brightness_contrast',{'brightness':.03}),'image':main_image,'protect':fixtures/'protect-mask.png'},
              {'id':'masked-spatial-filter','operation':'blur','recipe':make_recipe('blur',{'radius_px':3},'mask'),'image':main_image,'mask':fixtures/'background-mask.png'},
              {'id':'icc-roundtrip','operation':'levels','recipe':make_recipe('levels',{'gamma':1.03}),'image':tagged,'color':'icc-to-srgb'},
              {'id':'jpeg-real-decode','operation':'levels','recipe':make_recipe('levels',{'gamma':1.03}),'image':jpeg},
              {'id':'high-resolution-pipeline','operation':'multi-step','recipe':{'schema_version':'2.0','name':'1536x1024 synthetic chain','scope':'global',
                'steps':[{'operation':'color_adjustment','parameters':{'temperature':.1}},{'operation':'levels','parameters':{'gamma':1.02}},
                         {'operation':'unsharp_mask','parameters':{'amount':.15,'radius_px':1,'threshold':.01}}],
                'checks':{'max_new_clipped_fraction':.01,'require_change':True}},'image':hires}
            ]
        for plan in plans:
            case={'id':plan['id'],'operation':plan['operation'],'status':'failed'}
            try:
                rp=inputs/(plan['id']+'.json');color_tool.dump(rp,plan['recipe'])
                report=color_tool.apply_job(plan['image'],rp,jobs/plan['id'],plan.get('color','untagged-srgb'),plan.get('mask'),plan.get('protect'))
                verified=color_tool.verify_run(jobs/plan['id'])
                actual=np.array(Image.open(jobs/plan['id']/'result.png'))
                baseline=np.array(Image.open(jobs/plan['id']/'baseline.png'))
                mask=np.array(Image.open(jobs/plan['id']/'effective-mask.png'))
                # Independently remeasure the hard invariants on actual serialized files.
                if actual.shape!=baseline.shape:raise ValueError('Output dimensions changed')
                if not np.array_equal(actual[...,3],baseline[...,3]):raise ValueError('Output Alpha changed')
                if not np.array_equal(actual[mask==0],baseline[mask==0]):raise ValueError('Protected serialized pixels changed')
                if report['technical_status']!='passed':raise ValueError('; '.join(report['failures']))
                case.update(status='passed',rendered=True,saved_files_reverified=verified['saved_files_reverified'],
                    width=actual.shape[1],height=actual.shape[0],changed_pixels=report['changed_pixels'],
                    protected_changed_pixels=report['protected_changed_pixels'],alpha_changed_pixels=report['alpha_changed_pixels'],
                    new_clipped_fraction=report['new_clipped_fraction'],result_sha256=report['files']['result.png'],
                    report_path='jobs/'+plan['id']+'/report.json',result_path='jobs/'+plan['id']+'/result.png')
            except (ValueError,OSError,RuntimeError) as exc:case['error']=str(exc)
            cases.append(case)
        failed=sum(c['status']!='passed' for c in cases)
        summary={'status':'failed' if failed else 'passed','scope':'CPU program acceptance on synthetic images, not model/host/photographic quality certification',
            'full_suite':args.only_operation is None,'case_count':len(cases),'passed':len(cases)-failed,'failed':failed,
            'executed_at_utc':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'cases':cases,
            'model_behavior':'not_run','host_import':'not_run','real_user_photographs':'not_run'}
        color_tool.dump(dest/'acceptance-results.json',summary)
        print(json.dumps({'status':summary['status'],'case_count':len(cases),'passed':summary['passed'],'failed':failed,'report':str(dest/'acceptance-results.json')},ensure_ascii=False))
        return 1 if failed else 0
    except (ValueError,OSError) as exc:
        print('ERROR: '+str(exc),file=sys.stderr);return 2

if __name__=='__main__':raise SystemExit(main())
