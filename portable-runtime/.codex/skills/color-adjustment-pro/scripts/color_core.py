"""Deterministic CPU color operations on 8-bit sRGB RGBA working baselines.

No model, GPU, network or third-party editor is used. Alpha is immutable.
All public render calls validate recipes. Float operations are quantized once.
"""
from __future__ import annotations
import math
import numpy as np
from scipy.ndimage import gaussian_filter, uniform_filter, map_coordinates
from recipe import validate

MAX_PIXELS=8_000_000
MAX_SPATIAL_WORK=100_000_000
EPS=1e-8

def srgb_to_linear(x):
    x=np.clip(x,0,1)
    return np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4)

def linear_to_srgb(x):
    x=np.clip(x,0,1)
    return np.where(x<=.0031308,12.92*x,1.055*x**(1/2.4)-.055)

def to_hsx(x,space):
    mx=x.max(axis=-1);mn=x.min(axis=-1);d=mx-mn
    h=np.zeros_like(mx);nz=d>EPS
    den=np.where(nz,d,1)
    r,g,b=x[...,0],x[...,1],x[...,2]
    h=np.where(nz&(mx==r),((g-b)/den)%6,h)
    h=np.where(nz&(mx!=r)&(mx==g),(b-r)/den+2,h)
    h=np.where(nz&(mx!=r)&(mx!=g),(r-g)/den+4,h)/6
    h%=1
    if space=='hsv':
        v=mx;s=np.divide(d,mx,out=np.zeros_like(d),where=mx>EPS)
    elif space=='hsl':
        v=(mx+mn)/2;div=1-np.abs(2*v-1)
        s=np.divide(d,div,out=np.zeros_like(d),where=div>EPS)
    else:raise ValueError('Unsupported HSL/HSV space')
    return np.stack([h,np.clip(s,0,1),v],axis=-1)

def from_hsx(v,space):
    h,s,l=v[...,0]%1,np.clip(v[...,1],0,1),np.clip(v[...,2],0,1)
    c=(1-np.abs(2*l-1))*s if space=='hsl' else l*s
    hh=h*6;x=c*(1-np.abs(hh%2-1));z=np.zeros_like(h)
    sector=np.floor(hh).astype(np.int32)%6
    r=np.select([sector==0,sector==1,sector==2,sector==3,sector==4],[c,x,z,z,x],default=c)
    g=np.select([sector==0,sector==1,sector==2,sector==3,sector==4],[x,c,c,x,z],default=z)
    b=np.select([sector==0,sector==1,sector==2,sector==3,sector==4],[z,z,x,c,c],default=x)
    m=l-c/2 if space=='hsl' else l-c
    return np.clip(np.stack([r,g,b],axis=-1)+m[...,None],0,1)

def _luma(x):return x[...,0]*.2126+x[...,1]*.7152+x[...,2]*.0722

def _filter(x,weight,radius,kind='gaussian'):
    if radius==0:return x.copy()
    if kind=='gaussian':
        den=gaussian_filter(weight,radius,mode='nearest')
        num=gaussian_filter(x*weight[...,None],(radius,radius,0),mode='nearest')
    else:
        k=2*int(math.floor(radius+.5))+1
        den=uniform_filter(weight,k,mode='nearest')
        num=uniform_filter(x*weight[...,None],(k,k,1),mode='nearest')
    return np.divide(num,den[...,None],out=x.copy(),where=den[...,None]>EPS)

def _sample(x,weight,yy,xx):
    den=map_coordinates(weight,[yy,xx],order=1,mode='nearest',prefilter=False)
    out=x.copy()
    for c in range(3):
        num=map_coordinates(x[...,c]*weight,[yy,xx],order=1,mode='nearest',prefilter=False)
        np.divide(num,den,out=out[...,c],where=den>EPS)
    return out

def _neighbor(a,dy,dx):
    # Clamped boundaries, no wraparound between opposite edges.
    h,w=a.shape[:2]
    yi=np.clip(np.arange(h)+dy,0,h-1);xi=np.clip(np.arange(w)+dx,0,w-1)
    return a[yi[:,None],xi[None,:]]

def preflight(task,height,width):
    if height<1 or width<1 or height*width>MAX_PIXELS or max(height,width)>16384:
        raise ValueError('Image exceeds CPU reference limit: 8,000,000 pixels, maximum side 16,384')
    cost=0
    for step in task['steps']:
        p=step['parameters'];op=step['operation']
        if op=='edge_preserving_blur' and p['radius_px']:
            r=p['radius_px'];d=p['step'];n=len(set(range(-r,r+1,d))|{0})
            cost+=height*width*n*n
        if op=='blur' and p['mode']=='rotational' and p['angle_degrees']:
            cost+=height*width*p['samples']
    if cost>MAX_SPATIAL_WORK:raise ValueError('Spatial work budget exceeded; explicitly request a smaller preview or smaller radius, never silently resize')

def _operate(x,op,p,weight):
    if op=='brightness_contrast':
        if p['exposure_ev']:x=linear_to_srgb(srgb_to_linear(x)*2**p['exposure_ev'])
        return (x-p['pivot'])*p['contrast']+p['pivot']+p['brightness']
    if op=='color_adjustment':
        x=x+np.array([.1*p['temperature']+.05*p['tint'],-.1*p['tint'],-.1*p['temperature']+.05*p['tint']],dtype=np.float32)
        x=np.clip(x,0,1);l=_luma(x)[...,None]
        s=to_hsx(x,'hsv')[...,1,None]
        factor=p['saturation']*(1+p['vibrance']*(1-s))
        return l+(x-l)*factor
    if op=='hue_saturation':
        hs=to_hsx(x,p['color_space']);out=hs.copy();mode=p['mode'];w=np.ones(x.shape[:2],np.float32)
        if mode=='colorize':
            out[...,0]=(p['hue_degrees']/360)%1;out[...,1]=p['colorize_saturation']
        else:
            out[...,0]=(hs[...,0]+p['hue_degrees']/360)%1
            out[...,1]=np.clip(hs[...,1]*p['saturation'],0,1)
            if mode!='master':
                centers={'reds':0,'yellows':60,'greens':120,'cyans':180,'blues':240,'magentas':300}
                dist=np.abs((hs[...,0]*360-centers[mode]+180)%360-180)
                w=np.clip((30+p['overlap_degrees']-dist)/p['overlap_degrees'],0,1)
                w=w*w*(3-2*w);w*=hs[...,1]>EPS
        v=out[...,2];a=p['lightness'];out[...,2]=v+(1-v)*a if a>=0 else v*(1+a)
        adj=from_hsx(out,p['color_space'])
        return x+(adj-x)*w[...,None]
    if op=='color_balance':
        light=to_hsx(x,'hsl')[...,2]
        s=np.clip(1-2*light,0,1);hi=np.clip(2*light-1,0,1);mid=1-s-hi
        y=x+.25*(s[...,None]*np.asarray(p['shadows'])+mid[...,None]*np.asarray(p['midtones'])+hi[...,None]*np.asarray(p['highlights']))
        y=np.clip(y,0,1)
        if p['preserve_lightness']:
            hs=to_hsx(y,'hsl');hs[...,2]=light;y=from_hsx(hs,'hsl')
        return y
    if op=='levels':
        y=((np.clip((x-p['input_black'])/(p['input_white']-p['input_black']),0,1))**(1/p['gamma']))
        y=p['output_black']+y*(p['output_white']-p['output_black'])
        if p['channel']!='rgb':
            out=x.copy();k={'r':0,'g':1,'b':2}[p['channel']];out[...,k]=y[...,k];return out
        return y
    if op=='curves':
        y=x.copy()
        for c,key in enumerate(['red','green','blue']):
            pts=np.asarray(p[key]);y[...,c]=np.interp(x[...,c],pts[:,0],pts[:,1])
        pts=np.asarray(p['master']);return np.interp(y,pts[:,0],pts[:,1])
    if op=='sharpen':
        if not p['amount']:return x
        lap=np.zeros_like(x)
        for dy,dx in [(-1,0),(1,0),(0,-1),(0,1)]:
            n=_neighbor(x,dy,dx);nw=_neighbor(weight,dy,dx)
            lap+=(x-n)*nw[...,None]
        return x+p['amount']*lap
    if op=='unsharp_mask':
        if not p['amount'] or not p['radius_px']:return x
        d=x-_filter(x,weight,p['radius_px'])
        sel=np.max(np.abs(d),axis=-1)>=p['threshold']
        return x+p['amount']*d*sel[...,None]
    if op=='blur':
        if p['mode']!='rotational':
            return linear_to_srgb(_filter(srgb_to_linear(x),weight,p['radius_px'],p['mode']))
        if not p['angle_degrees']:return x
        h,w=x.shape[:2];yy,xx=np.mgrid[:h,:w].astype(np.float32)
        cx=p['center'][0]*(w-1);cy=p['center'][1]*(h-1);dx=xx-cx;dy=yy-cy
        lin=srgb_to_linear(x);acc=np.zeros_like(lin)
        for angle in np.linspace(-p['angle_degrees']/2,p['angle_degrees']/2,p['samples']):
            a=np.deg2rad(angle);sx=cx+np.cos(a)*dx-np.sin(a)*dy;sy=cy+np.sin(a)*dx+np.cos(a)*dy
            acc+=_sample(lin,weight,sy,sx)
        return linear_to_srgb(acc/p['samples'])
    if op=='edge_preserving_blur':
        r=p['radius_px']
        if not r:return x
        acc=np.zeros_like(x);den=np.zeros(x.shape[:2],np.float32)
        offsets=sorted(set(range(-r,r+1,p['step']))|{0})
        for dy in offsets:
            for dx in offsets:
                n=_neighbor(x,dy,dx);nw=_neighbor(weight,dy,dx)
                spatial=math.exp(-(dx*dx+dy*dy)/(2*p['sigma_space_px']**2))
                color=np.exp(-np.sum((n-x)**2,axis=-1)/(2*p['sigma_color']**2))
                w=spatial*color*nw;acc+=n*w[...,None];den+=w
        return np.divide(acc,den[...,None],out=x.copy(),where=den[...,None]>EPS)
    if op=='glow':
        if not p['intensity']:return x
        lin=srgb_to_linear(x);lum=_luma(lin);th=p['threshold']
        select=np.clip((lum-th)/max(1-th,EPS),0,1) if th<1 else np.zeros_like(lum)
        tint=np.array([int(p['tint'][i:i+2],16)/255 for i in (1,3,5)],dtype=np.float32)
        g=_filter(lin*select[...,None],weight,p['radius_px'])*srgb_to_linear(tint)
        g=np.clip(g*p['intensity'],0,1);mode=p['mode']
        if mode=='add':y=lin+g
        elif mode=='screen':y=1-(1-lin)*(1-g)
        elif mode=='lighten':y=np.maximum(lin,g)
        else:
            # Neutral blend color is 0.5; an absent glow must be identity.
            blend=.5+.5*g
            if mode=='overlay':y=np.where(lin<=.5,2*lin*blend,1-2*(1-lin)*(1-blend))
            else:
                d=np.where(lin<=.25,((16*lin-12)*lin+4)*lin,np.sqrt(lin))
                y=lin+(2*blend-1)*(d-lin)
        return linear_to_srgb(y)
    if op=='film_grain':
        if not p['amount']:return x
        h,w=x.shape[:2];rng=np.random.Generator(np.random.PCG64(p['seed']))
        noise=rng.standard_normal((h,w,4),dtype=np.float32)
        size=p['size_px']
        if p['mode']=='smooth':noise=gaussian_filter(noise,(max(.25,size/2),max(.25,size/2),0),mode='reflect')
        elif size>1:
            yi=np.minimum((np.arange(h)/size).astype(int),h-1);xi=np.minimum((np.arange(w)/size).astype(int),w-1)
            noise=noise[yi[:,None],xi[None,:]]
        std=noise.std(axis=(0,1),keepdims=True);mean=noise.mean(axis=(0,1),keepdims=True)
        noise=np.where(std>1e-6,(noise-mean)/np.maximum(std,1e-6),noise)
        col=p['color_amount'];grain=(1-col)*noise[...,:1]+col*noise[...,1:]
        weight_l=1-p['shadow_bias']*_luma(x)
        return x+p['amount']*grain*weight_l[...,None]
    if op=='chromatic_aberration':
        amount=p['amount_px']
        if not amount:return x
        h,w=x.shape[:2];yy,xx=np.mgrid[:h,:w].astype(np.float32)
        cx=p['center'][0]*(w-1);cy=p['center'][1]*(h-1);dx=xx-cx;dy=yy-cy
        radius=np.hypot(dx,dy);norm=max(float(radius.max()),1);nx=dx/norm;ny=dy/norm;mode=p['mode']
        if mode=='linear':ox=np.full_like(xx,amount);oy=np.zeros_like(yy)
        elif mode=='diagonal':ox=np.full_like(xx,amount/math.sqrt(2));oy=ox
        elif mode=='swirl':ox=-ny*amount;oy=nx*amount
        else:
            scale=(radius/norm)**2 if mode=='barrel' else 1
            ox=nx*amount*scale;oy=ny*amount*scale
        a=_sample(x,weight,yy+oy,xx+ox);b=_sample(x,weight,yy-oy,xx-ox)
        y=x.copy();y[...,0]=a[...,0];y[...,2]=b[...,2];return y
    if op=='channels':return x
    raise ValueError(f'Unsupported operation: {op}')

def metrics(baseline,result,effective_mask,checks):
    if baseline.shape!=result.shape:raise ValueError('QA dimensions differ')
    changes=np.any(baseline!=result,axis=-1);eligible=effective_mask>0
    protected=~eligible
    before=baseline[...,:3];after=result[...,:3]
    new=((after==0)&(before!=0))|((after==255)&(before!=255))
    new_n=int(np.count_nonzero(np.any(new,axis=-1)&eligible));n=int(np.count_nonzero(eligible))
    rep={'changed_pixels':int(changes.sum()),'editable_pixels':n,
         'protected_pixels':int(protected.sum()),'protected_changed_pixels':int(np.count_nonzero(changes&protected)),
         'alpha_changed_pixels':int(np.count_nonzero(baseline[...,3]!=result[...,3])),
         'new_clipped_pixels':new_n,'new_clipped_fraction':new_n/n if n else 0,
         'max_abs_rgb_difference':int(np.max(np.abs(before.astype(np.int16)-after.astype(np.int16)))),
         'visual_status':'not_run','visual_note':'Pixel checks do not evaluate semantic mask accuracy, beauty, skin tone or product color truth.'}
    failures=[]
    if rep['protected_changed_pixels']:failures.append('Protected pixels changed')
    if rep['alpha_changed_pixels']:failures.append('Alpha changed')
    if rep['new_clipped_fraction']>checks['max_new_clipped_fraction']:failures.append('New clipping exceeds predeclared threshold')
    if checks['require_change'] and not rep['changed_pixels']:failures.append('Requested measurable change did not occur')
    rep.update(technical_status='failed' if failures else 'passed',failures=failures)
    return rep

def effective_mask_for(rgba,task,mask=None,protect=None):
    h,w=rgba.shape[:2]
    if task['scope']=='mask' and mask is None:raise ValueError('Local edit requires an actual L-mode mask')
    if task['scope']=='global' and mask is not None:raise ValueError('Edit mask supplied for global recipe; use scope=mask')
    for m in (mask,protect):
        if m is not None and (m.shape!=(h,w) or m.dtype!=np.uint8):raise ValueError('Mask must be uint8 with the exact working-baseline dimensions')
    m=np.ones((h,w),np.float32) if mask is None else mask.astype(np.float32)/255
    m[rgba[...,3]==0]=0
    if protect is not None:m[protect>0]=0
    if not np.any(m) and any(s['operation']!='channels' for s in task['steps']):raise ValueError('No editable pixels remain after masks and alpha protection')
    return m

def render(rgba,task,mask=None,protect=None):
    task=validate(task)
    if not isinstance(rgba,np.ndarray) or rgba.dtype!=np.uint8 or rgba.ndim!=3 or rgba.shape[2]!=4:raise ValueError('CPU render input must be uint8 HxWx4 RGBA baseline')
    h,w=rgba.shape[:2];preflight(task,h,w)
    m=effective_mask_for(rgba,task,mask,protect);a=rgba[...,3].astype(np.float32)/255
    weight=a*m
    original=rgba[...,:3].astype(np.float32)/255;x=original.copy();step_records=[];diagnostics=False
    for step in task['steps']:
        before=x
        y=_operate(x,step['operation'],step['parameters'],weight)
        if y.shape!=x.shape or not np.isfinite(y).all():raise ValueError('Operation produced nonfinite values or invalid shape')
        x=np.clip(y,0,1).astype(np.float32)
        x[m==0]=original[m==0]
        step_records.append({'operation':step['operation'],'max_float_change':float(np.max(np.abs(x-before)))})
        if step['operation']=='channels':diagnostics=True
    # Compose the adjusted branch once; repeated steps do not repeatedly feather.
    mixed=original+(x-original)*m[...,None]
    result=rgba.copy();result[...,:3]=np.rint(np.clip(mixed,0,1)*255).astype(np.uint8)
    result[m==0]=rgba[m==0]
    rep=metrics(rgba,result,m,task['checks']);rep['steps']=step_records
    channels={k:result[...,i].copy() for i,k in enumerate('RGBA')} if diagnostics else {}
    return result,channels,rep
