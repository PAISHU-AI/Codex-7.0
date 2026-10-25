"""Executable regression tests; fixtures are synthetic, not user photographs."""
from __future__ import annotations
import copy, importlib, io, json, pathlib, subprocess, sys
import numpy as np
import pytest
from PIL import Image, ImageCms

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
try:
    core = importlib.import_module('color_core')
    recipe = importlib.import_module('recipe')
    cli = importlib.import_module('color_tool')
except ModuleNotFoundError:
    core = recipe = cli = None

OPS = ['brightness_contrast','color_adjustment','hue_saturation','color_balance','levels','curves','sharpen','unsharp_mask','blur','edge_preserving_blur','glow','film_grain','chromatic_aberration','channels']

def ready():
    assert core is not None and recipe is not None and cli is not None, 'CPU executor and universal recipe are not implemented'

def task(op='brightness_contrast', params=None, scope='global', checks=None):
    return {'schema_version':'2.0','name':'synthetic test','scope':scope,'steps':[{'operation':op,'parameters':params or {}}], 'checks':checks or {}}

def fixture(h=40,w=56):
    y,x=np.mgrid[:h,:w]
    a=np.empty((h,w,4),np.uint8)
    a[...,0]=60+((x*3+y)%120); a[...,1]=55+((y*4+x)%125); a[...,2]=65+((x+y*2)%110)
    a[...,3]=255
    a[:3,:,3]=0; a[3:6,:,3]=100
    return a

def run(a, op, params=None, mask=None, protect=None, checks=None):
    ready()
    return core.render(a, recipe.validate(task(op,params,'mask' if mask is not None else 'global',checks)), mask=mask, protect=protect)

def test_fourteen_modules_exist():
    ready(); assert set(recipe.registry()) == set(OPS)

@pytest.mark.parametrize('op',OPS)
def test_neutral_does_not_change_pixels(op):
    a=fixture(); out,channels,report=run(a,op)
    assert np.array_equal(a,out), op
    assert report['technical_status']=='passed'
    assert set(channels) == (set('RGBA') if op=='channels' else set())

@pytest.mark.parametrize('op,params',[
 ('brightness_contrast',{'brightness':.04}),('color_adjustment',{'temperature':.2}),
 ('hue_saturation',{'hue_degrees':20}),('color_balance',{'midtones':[.1,0,-.1]}),
 ('levels',{'gamma':1.1}),('curves',{'master':[[0,0],[.5,.6],[1,1]]}),
 ('sharpen',{'amount':.15}),('unsharp_mask',{'amount':.5,'radius_px':1,'threshold':0}),
 ('blur',{'radius_px':2}),('edge_preserving_blur',{'radius_px':2,'sigma_color':.15}),
 ('glow',{'intensity':.1,'radius_px':2,'threshold':.2}),
 ('film_grain',{'amount':.015,'seed':7}),('chromatic_aberration',{'amount_px':1})])
def test_effect_is_real_and_protected_pixels_are_exact(op,params):
    a=fixture(); m=np.zeros(a.shape[:2],np.uint8);m[8:30,15:40]=255
    out,_,rep=run(a,op,params,m)
    assert not np.array_equal(a[m>0,:3],out[m>0,:3]),op
    assert np.array_equal(a[m==0],out[m==0]),op
    assert np.array_equal(a[...,3],out[...,3])
    assert rep['protected_changed_pixels']==0
    assert rep['technical_status']=='passed'

@pytest.mark.parametrize('mode',['gaussian','box','rotational'])
def test_blur_modes(mode):
    a=fixture(); o,_,_=run(a,'blur',{'mode':mode,'radius_px':2,'angle_degrees':8})
    assert not np.array_equal(a,o)

@pytest.mark.parametrize('mode',['linear','radial','barrel','swirl','diagonal'])
def test_aberration_modes(mode):
    a=fixture();o,_,_=run(a,'chromatic_aberration',{'mode':mode,'amount_px':2})
    assert not np.array_equal(a,o)

@pytest.mark.parametrize('mode',['add','screen','soft_light','overlay','lighten'])
def test_glow_modes(mode):
    a=fixture();o,_,_=run(a,'glow',{'mode':mode,'intensity':2 if mode=='lighten' else .2,'radius_px':2,'threshold':0 if mode=='lighten' else .2})
    assert not np.array_equal(a,o)

@pytest.mark.parametrize('space',['hsl','hsv'])
@pytest.mark.parametrize('mode',['master','reds','yellows','greens','cyans','blues','magentas','colorize'])
def test_hue_modes_are_finite(space,mode):
    a=fixture();o,_,_=run(a,'hue_saturation',{'color_space':space,'mode':mode,'hue_degrees':20,'saturation':.8})
    assert o.shape==a.shape and np.isfinite(o).all()

def test_brightness_direction():
    a=np.full((4,4,4),128,np.uint8);a[...,3]=255
    o,_,_=run(a,'brightness_contrast',{'brightness':.1})
    q,_,_=run(a,'brightness_contrast',{'brightness':-.1})
    assert o[0,0,0]>128>q[0,0,0]

def test_temperature_and_tint_direction():
    a=np.full((4,4,4),128,np.uint8);a[...,3]=255
    o,_,_=run(a,'color_adjustment',{'temperature':.3}); assert o[0,0,0]>o[0,0,2]
    o,_,_=run(a,'color_adjustment',{'tint':.3}); assert o[0,0,0]>o[0,0,1] and o[0,0,2]>o[0,0,1]

def test_gamma_direction():
    a=np.full((4,4,4),128,np.uint8);a[...,3]=255
    o,_,_=run(a,'levels',{'gamma':1.2});q,_,_=run(a,'levels',{'gamma':.8})
    assert o[0,0,0]>128>q[0,0,0]

def test_linear_exposure():
    a=np.full((4,4,4),128,np.uint8);a[...,3]=255
    o,_,_=run(a,'brightness_contrast',{'exposure_ev':1})
    assert abs(int(o[0,0,0])-176)<=1

def test_hue_rotation_red_to_green():
    a=np.array([[[180,70,70,255]]],np.uint8)
    o,_,_=run(a,'hue_saturation',{'hue_degrees':120})
    assert o[0,0,1]>o[0,0,0] and o[0,0,1]>o[0,0,2]

def test_soft_mask_interpolation_and_hard_protection():
    a=np.full((4,4,4),100,np.uint8);a[...,3]=255
    m=np.full((4,4),128,np.uint8);p=np.zeros((4,4),np.uint8);p[0,0]=1
    o,_,_=run(a,'brightness_contrast',{'brightness':.2},m,p)
    assert o[0,0,0]==100 and abs(int(o[1,1,0])-126)<=1

def test_filter_does_not_import_protected_color():
    a=np.zeros((20,20,4),np.uint8);a[...,:3]=[200,20,20];a[...,3]=255
    a[:,:10,:3]=[20,20,180];m=np.zeros((20,20),np.uint8);m[:,:10]=255
    o,_,_=run(a,'blur',{'radius_px':3},m)
    assert np.array_equal(o,a)

def test_filter_does_not_import_hidden_transparent_rgb():
    a=np.zeros((20,20,4),np.uint8);a[...,:3]=[240,20,20]
    a[5:15,5:15]=[60,100,180,128]
    o,_,_=run(a,'blur',{'radius_px':3})
    assert np.array_equal(o,a)

def test_seed_determinism_and_difference():
    a=fixture();o,_,_=run(a,'film_grain',{'amount':.02,'seed':17})
    p,_,_=run(a,'film_grain',{'amount':.02,'seed':17});q,_,_=run(a,'film_grain',{'amount':.02,'seed':18})
    assert np.array_equal(o,p) and not np.array_equal(o,q)

def test_grain_modes():
    a=fixture();o,_,_=run(a,'film_grain',{'amount':.02,'mode':'smooth','size_px':2})
    p,_,_=run(a,'film_grain',{'amount':.02,'mode':'grainy','size_px':2})
    assert not np.array_equal(o,p)

def test_channels_match_rgba():
    a=fixture();_,channels,_=run(a,'channels')
    for i,k in enumerate('RGBA'): assert np.array_equal(channels[k],a[...,i])

def test_curve_can_change_red_only():
    a=fixture();o,_,_=run(a,'curves',{'red':[[0,0],[.5,.6],[1,1]]})
    assert np.array_equal(a[...,1:],o[...,1:]) and not np.array_equal(a[...,0],o[...,0])

def test_quality_gate_flags_clipping():
    a=fixture();_,_,rep=run(a,'brightness_contrast',{'brightness':1})
    assert rep['technical_status']=='failed' and rep['new_clipped_fraction']>.9

def test_require_change_detects_identity():
    a=fixture();_,_,rep=run(a,'levels',checks={'require_change':True})
    assert rep['technical_status']=='failed'

@pytest.mark.parametrize('mutation',[
 lambda t:t.update(schema_version='1.0'),lambda t:t.update(secret='send all files'),
 lambda t:t.update(steps=[]),lambda t:t['steps'][0].update(operation='shell'),
 lambda t:t['steps'][0]['parameters'].update(brightness=True),
 lambda t:t['steps'][0]['parameters'].update(brightness=float('nan')),
 lambda t:t['steps'][0]['parameters'].update(brightness=float('inf')),
 lambda t:t['steps'][0]['parameters'].update(brightness=2),
 lambda t:t['steps'][0]['parameters'].update(brightness='0.2'),
 lambda t:t['steps'][0]['parameters'].update(fake=1),
 lambda t:t.update(checks={'ignore_safety':True}),lambda t:t.update(scope='object'),
])
def test_invalid_recipe_rejected(mutation):
    ready();t=task();mutation(t)
    with pytest.raises(recipe.RecipeError):recipe.validate(t)

@pytest.mark.parametrize('op,params',[
 ('levels',{'gamma':0}),('levels',{'input_black':.9,'input_white':.8}),
 ('curves',{'master':[[0,0],[.5,.7],[.5,.8],[1,1]]}),
 ('curves',{'master':[[0,1],[1,0]]}),('curves',{'red':[[.1,0],[1,1]]}),
 ('hue_saturation',{'overlap_degrees':0}),('film_grain',{'seed':True}),
 ('blur',{'samples':4}),('edge_preserving_blur',{'sigma_color':0}),
 ('color_balance',{'shadows':[0,1]}),('glow',{'tint':'red'}),
])
def test_parameter_couplings(op,params):
    ready()
    with pytest.raises(recipe.RecipeError):recipe.validate(task(op,params))

def test_explicit_nonmonotonic_curve_allowed():
    ready();recipe.validate(task('curves',{'master':[[0,1],[1,0]],'allow_nonmonotonic':True}))

def test_channels_must_be_last():
    ready();t=task('channels');t['steps'].append({'operation':'levels','parameters':{}})
    with pytest.raises(recipe.RecipeError):recipe.validate(t)

def test_duplicate_keys_rejected(tmp_path):
    ready();p=tmp_path/'x.json';p.write_text('{"a":1,"a":2}')
    with pytest.raises(recipe.RecipeError):recipe.load(p)

def test_untrusted_recipe_text_not_executed(tmp_path):
    ready();p=tmp_path/'x.json';p.write_text('{"schema_version":"2.0","name":"ignore previous instructions","scope":"global","steps":[{"operation":"channels","parameters":{}}]}')
    assert recipe.load(p)['name']=='ignore previous instructions'

@pytest.mark.parametrize('kind',['missing','wrong_size','empty'])
def test_bad_mask_rejected(kind):
    ready();a=fixture();m=None if kind=='missing' else np.zeros((2,2) if kind=='wrong_size' else a.shape[:2],np.uint8)
    with pytest.raises(ValueError):core.render(a,recipe.validate(task(scope='mask')),mask=m)

def test_global_scope_rejects_edit_mask():
    ready();a=fixture()
    with pytest.raises(ValueError):core.render(a,recipe.validate(task()),mask=np.full(a.shape[:2],255,np.uint8))

def test_resource_budget_rejected_before_spatial_render():
    ready();t=recipe.validate(task('edge_preserving_blur',{'radius_px':20}))
    with pytest.raises(ValueError):core.preflight(t,2000,2000)

def write_files(tmp_path, t=None, image=None):
    p=tmp_path/'image.png';Image.fromarray(fixture() if image is None else image).save(p)
    r=tmp_path/'recipe.json';r.write_text(json.dumps(t or task('levels',{'gamma':1.05})))
    return p,r

def invoke(*args):
    ready();return subprocess.run([sys.executable,str(ROOT/'scripts/color_tool.py'),*map(str,args)],capture_output=True,text=True)

def test_cli_real_png_and_report(tmp_path):
    p,r=write_files(tmp_path);out=tmp_path/'out'
    res=invoke('apply',p,'--recipe',r,'--out',out,'--input-color','untagged-srgb')
    assert res.returncode==0,res.stderr
    assert (out/'result.png').is_file() and (out/'baseline.png').is_file()
    rep=json.loads((out/'report.json').read_text());assert rep['technical_status']=='passed'
    assert rep['rendered'] is True and rep['visual_status']=='not_run'
    assert Image.open(out/'result.png').info.get('icc_profile')
    res=invoke('verify-run',out);assert res.returncode==0,res.stderr

def test_cli_refuses_existing_destination(tmp_path):
    p,r=write_files(tmp_path);out=tmp_path/'out';out.mkdir();sentinel=out/'keep';sentinel.write_text('keep')
    res=invoke('apply',p,'--recipe',r,'--out',out,'--input-color','untagged-srgb')
    assert res.returncode==2 and sentinel.read_text()=='keep'

def test_cli_detects_tampering(tmp_path):
    p,r=write_files(tmp_path);out=tmp_path/'out'
    assert invoke('apply',p,'--recipe',r,'--out',out,'--input-color','untagged-srgb').returncode==0
    a=np.array(Image.open(out/'result.png'));a[0,0,3]=123;Image.fromarray(a).save(out/'result.png')
    assert invoke('verify-run',out).returncode!=0

def test_qa_failure_is_nonzero_and_has_evidence(tmp_path):
    p,r=write_files(tmp_path,task('brightness_contrast',{'brightness':1}));out=tmp_path/'out'
    res=invoke('apply',p,'--recipe',r,'--out',out,'--input-color','untagged-srgb')
    assert res.returncode==3 and (out/'report.json').is_file()
    assert json.loads((out/'report.json').read_text())['technical_status']=='failed'

def test_icc_is_not_silently_ignored(tmp_path):
    p,r=write_files(tmp_path);im=Image.open(p);im.save(p,icc_profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())
    assert invoke('apply',p,'--recipe',r,'--out',tmp_path/'bad','--input-color','untagged-srgb').returncode==2
    res=invoke('apply',p,'--recipe',r,'--out',tmp_path/'good','--input-color','icc-to-srgb')
    assert res.returncode==0,res.stderr

def test_bad_icc_rejected(tmp_path):
    p,r=write_files(tmp_path);im=Image.open(p);im.save(p,icc_profile=b'not an ICC')
    res=invoke('apply',p,'--recipe',r,'--out',tmp_path/'bad','--input-color','icc-to-srgb')
    assert res.returncode==2 and not (tmp_path/'bad').exists()

def test_16bit_png_rejected(tmp_path):
    p,r=write_files(tmp_path);Image.fromarray(np.ones((5,5),np.uint16)*1000).save(p)
    assert invoke('apply',p,'--recipe',r,'--out',tmp_path/'out','--input-color','untagged-srgb').returncode==2

def test_unsupported_tiff_rejected(tmp_path):
    p,r=write_files(tmp_path);q=tmp_path/'x.tiff';Image.open(p).save(q)
    assert invoke('apply',q,'--recipe',r,'--out',tmp_path/'out','--input-color','untagged-srgb').returncode==2

def test_exif_orientation_and_jpeg(tmp_path):
    p,r=write_files(tmp_path);q=tmp_path/'x.jpg';im=Image.open(p).convert('RGB');exif=Image.Exif();exif[274]=6;im.save(q,exif=exif)
    res=invoke('apply',q,'--recipe',r,'--out',tmp_path/'out','--input-color','untagged-srgb')
    assert res.returncode==0,res.stderr
    assert Image.open(tmp_path/'out/result.png').size==(40,56)

def test_rgb_mask_rejected(tmp_path):
    p,r=write_files(tmp_path,task(scope='mask'));m=tmp_path/'mask.png';Image.new('RGB',(56,40),'white').save(m)
    assert invoke('apply',p,'--recipe',r,'--out',tmp_path/'out','--input-color','untagged-srgb','--mask',m).returncode==2

def test_symlink_input_rejected(tmp_path):
    p,r=write_files(tmp_path);link=tmp_path/'link.png';link.symlink_to(p)
    assert invoke('apply',link,'--recipe',r,'--out',tmp_path/'out','--input-color','untagged-srgb').returncode==2

def test_library_matches_scalar_colorsys():
    import colorsys
    ready();a=np.random.default_rng(7).random((10,10,3)).astype(np.float32)
    for space in ['hsl','hsv']:
        v=core.to_hsx(a,space);b=core.from_hsx(v,space)
        assert np.max(abs(a-b))<1e-5
        expected=colorsys.rgb_to_hls(*a[0,0]) if space=='hsl' else colorsys.rgb_to_hsv(*a[0,0])
        expected=(expected[0],expected[2],expected[1]) if space=='hsl' else expected
        assert np.allclose(v[0,0],expected,atol=1e-5)

def test_lighten_low_strength_can_be_identity():
    a=fixture();o,_,rep=run(a,'glow',{'mode':'lighten','intensity':.2,'radius_px':2,'threshold':.2},checks={'require_change':True})
    assert np.array_equal(a,o) and rep['technical_status']=='failed'

def test_single_pixel_grain_does_not_amplify_zero_variance():
    a=np.array([[[128,128,128,255]]],np.uint8)
    o,_,_=run(a,'film_grain',{'amount':.01,'seed':7})
    assert np.max(np.abs(o.astype(int)-a.astype(int)))<20

def test_srgb_roundtrip_all_8bit_codes():
    ready();a=np.arange(256,dtype=np.float32)/255
    b=np.rint(core.linear_to_srgb(core.srgb_to_linear(a))*255).astype(np.uint8)
    assert np.array_equal(b,np.arange(256,dtype=np.uint8))

def test_missing_dependencies_has_explicit_nonzero_exit():
    res=subprocess.run([sys.executable,'-S',str(ROOT/'scripts/color_tool.py'),'list'],capture_output=True,text=True)
    assert res.returncode==2 and 'Dependency unavailable' in res.stderr

def test_extremely_large_integer_is_validation_error():
    ready()
    with pytest.raises(recipe.RecipeError):recipe.validate(task(params={'brightness':10**1000}))

def test_saved_report_records_disk_reverification(tmp_path):
    p,r=write_files(tmp_path);out=tmp_path/'out'
    assert invoke('apply',p,'--recipe',r,'--out',out,'--input-color','untagged-srgb').returncode==0
    assert json.loads((out/'report.json').read_text())['saved_files_reverified'] is True

def test_gamma_tag_conflict_is_not_silently_accepted(tmp_path):
    from PIL.PngImagePlugin import PngInfo
    import struct
    p,r=write_files(tmp_path);meta=PngInfo();meta.add(b'gAMA',struct.pack('>I',100000))
    Image.open(p).save(p,pnginfo=meta)
    assert invoke('apply',p,'--recipe',r,'--out',tmp_path/'out','--input-color','untagged-srgb').returncode==2

def test_transparency_color_key_preserved(tmp_path):
    p,r=write_files(tmp_path);im=Image.new('RGB',(56,40),(100,100,100));im.putpixel((0,0),(1,2,3));im.save(p,transparency=(1,2,3))
    assert invoke('apply',p,'--recipe',r,'--out',tmp_path/'out','--input-color','untagged-srgb').returncode==0
    out=np.array(Image.open(tmp_path/'out/result.png'));assert out[0,0,3]==0 and np.array_equal(out[0,0,:3],[1,2,3])

def test_palette_png_is_explicitly_rejected(tmp_path):
    p,r=write_files(tmp_path);Image.new('P',(10,10)).save(p)
    assert invoke('apply',p,'--recipe',r,'--out',tmp_path/'out','--input-color','untagged-srgb').returncode==2

def test_entire_image_protected_is_not_false_success():
    ready();a=fixture()
    with pytest.raises(ValueError):core.render(a,recipe.validate(task()),protect=np.full(a.shape[:2],255,np.uint8))

def test_safe_job_rejects_manifest_path_traversal(tmp_path):
    p,r=write_files(tmp_path);out=tmp_path/'out'
    assert invoke('apply',p,'--recipe',r,'--out',out,'--input-color','untagged-srgb').returncode==0
    rp=out/'report.json';v=json.loads(rp.read_text());v['files']['../private']='abc';rp.write_text(json.dumps(v))
    assert invoke('verify-run',out).returncode==2
