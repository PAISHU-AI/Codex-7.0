#!/usr/bin/env python3
"""Compose exact, explicitly line-broken text into a new PNG; no truncation or implicit font substitution."""
from __future__ import annotations
import argparse
from pathlib import Path
import unicodedata
from _common import AppError, cli_error, emit, integer, load_json, nonempty, object_fields, read_image, require, safe_path, valid_id

MAX_BLOCKS=100

def compose(layout: dict, root: Path, image: str, output: str, font_path: Path, font_index: int=0) -> dict:
    try:
        from PIL import Image, ImageColor, ImageDraw, ImageFont
        from fontTools.ttLib import TTFont
    except ImportError as exc:
        raise AppError('E_DEPENDENCY: Pillow and fontTools are required for exact text composition',2) from exc
    object_fields(layout, {'schema_version','allow_overlap','blocks'}, set(), 'layout')
    require(layout['schema_version']=='1.0','E_VERSION: layout version must be 1.0')
    require(type(layout['allow_overlap']) is bool,'E_OVERLAP_FLAG: boolean required')
    require(isinstance(layout['blocks'],list) and 0<len(layout['blocks'])<=MAX_BLOCKS,'E_BLOCKS: 1-100 blocks required')
    src=safe_path(root,image);dest=safe_path(root,output,must_exist=False)
    require(dest.suffix.lower()=='.png','E_OUTPUT_FORMAT: this compositor writes PNG only')
    require(font_path.is_file(),'E_FONT: explicit font file not found',2)
    require(integer(font_index,0),'E_FONT_INDEX: nonnegative integer required')
    # Font is explicitly supplied by the caller; it is not copied or redistributed.
    try:
        tf=TTFont(str(font_path),fontNumber=font_index,lazy=True)
        cmap=tf.getBestCmap() or {}
        tf.close()
    except Exception as exc:
        raise AppError(f'E_FONT_READ: {exc}',2) from exc
    im,meta=read_image(src)
    try:
        placed=[];ids=set();rects=[]
        for block in layout['blocks']:
            object_fields(block, {'id','text','box','font_size','min_font_size','shrink_to_fit','line_spacing','align','color'}, set(), 'text block')
            require(valid_id(block['id']) and block['id'] not in ids,'E_BLOCK_ID: invalid or duplicate id');ids.add(block['id'])
            text=block['text']
            require(nonempty(text) and len(text)<=5000,'E_TEXT: 1-5000 nonblank characters required')
            require(all(c=='\n' or unicodedata.category(c) not in {'Cc','Cf','Cs'} for c in text),'E_TEXT_CONTROL: unsupported control/directional character')
            require(not any(unicodedata.bidirectional(c) in {'R','AL','AN'} for c in text),'E_SCRIPT: use a shaping-aware layout tool for right-to-left scripts')
            require(not any(0xFE00<=ord(c)<=0xFE0F or ord(c)>0xFFFF for c in text),'E_SCRIPT: variation selectors and non-BMP/emoji require a suitable layout engine')
            # Deliberately bounded script repertoire: advanced shaping belongs to another adapter.
            ranges=((0x20,0x7E),(0xA0,0x24F),(0x300,0x36F),(0x1E00,0x1EFF),
                    (0x2000,0x22FF),(0x3000,0x303F),(0x3400,0x4DBF),(0x4E00,0x9FFF),
                    (0xF900,0xFAFF),(0xFF00,0xFFEF))
            require(all(c=='\n' or any(lo<=ord(c)<=hi for lo,hi in ranges) for c in text),
                    'E_SCRIPT: this compositor supports common CJK/Latin horizontal text; use an appropriate shaping tool for other scripts')
            missing=sorted({f'U+{ord(c):04X}' for c in text if c!='\n' and ord(c) not in cmap})
            require(not missing,f'E_GLYPH: font lacks characters {missing[:12]}')
            box=block['box']
            require(isinstance(box,list) and len(box)==4 and all(integer(v,0) for v in box),'E_BOX: x,y,w,h must be nonnegative integers')
            x,y,w,h=box
            require(w>0 and h>0 and x+w<=im.width and y+h<=im.height,'E_BOX_BOUNDS: text box is outside canvas')
            if not layout['allow_overlap']:
                require(not any(x<a+c and x+w>a and y<b+d and y+h>b for a,b,c,d in rects),'E_BOX_OVERLAP: text boxes overlap')
            rects.append(tuple(box))
            size=block['font_size'];minimum=block['min_font_size']
            require(integer(size,1,512) and integer(minimum,1,size),'E_FONT_SIZE: sizes must satisfy 1 <= min <= size <= 512')
            require(type(block['shrink_to_fit']) is bool,'E_SHRINK: boolean required')
            require(integer(block['line_spacing'],0,256),'E_SPACING: integer 0-256 required')
            require(block['align'] in {'left','center','right'},'E_ALIGN: left/center/right required')
            try:
                color=ImageColor.getcolor(block['color'],'RGBA')
            except (ValueError,TypeError,AttributeError) as exc:
                raise AppError(f'E_COLOR: invalid explicit color: {exc}') from exc
            require(color[3]>0,'E_INVISIBLE_TEXT: fully transparent text rejected')
            lines=text.split('\n')
            stop=minimum if block['shrink_to_fit'] else size
            selected=None
            for candidate in range(size,stop-1,-1):
                font=ImageFont.truetype(str(font_path),candidate,index=font_index)
                metrics=[font.getbbox(line) if line else (0,0,0,0) for line in lines]
                widths=[b[2]-b[0] for b in metrics]
                ascent,descent=font.getmetrics()
                line_h=max(ascent+descent,max((b[3]-b[1] for b in metrics),default=0))
                total_h=line_h*len(lines)+block['line_spacing']*(len(lines)-1)
                if max(widths,default=0)<=w and total_h<=h:
                    selected=(candidate,font,metrics,widths,line_h,total_h);break
            require(selected is not None,f'E_TEXT_OVERFLOW: {block["id"]}; increase box, choose allowed explicit breaks or reduce approved minimum font size')
            candidate,font,metrics,widths,line_h,total_h=selected
            placed.append({'id':block['id'],'text':text,'box':box,'font_size':candidate,'font':font,'metrics':metrics,
                           'widths':widths,'line_height':line_h,'text_height':total_h,'spacing':block['line_spacing'],
                           'align':block['align'],'color':color})
        # Validate every block before writing or touching the destination.
        overlay=Image.new('RGBA',im.size,(0,0,0,0));draw=ImageDraw.Draw(overlay)
        for b in placed:
            x,y,w,h=b['box']
            for n,line in enumerate(b['text'].split('\n')):
                if not line: continue
                bbox=b['metrics'][n];width=b['widths'][n]
                dx=0 if b['align']=='left' else (w-width)/2 if b['align']=='center' else w-width
                draw.text((x+dx-bbox[0],y+n*(b['line_height']+b['spacing'])-bbox[1]),line,font=b['font'],fill=b['color'])
        final=Image.alpha_composite(im,overlay)
        # Exclusive creation; no default overwrite and no replacement of the source.
        created=False
        try:
            with dest.open('xb') as fp:
                created=True
                final.save(fp,format='PNG')
        except Exception:
            if created:
                dest.unlink(missing_ok=True)
            raise
        finally:
            final.close();overlay.close()
        return {'status':'composed','path':output,'width':im.width,'height':im.height,
                'blocks':[{k:b[k] for k in ['id','text','box','font_size','text_height']} for b in placed],
                'semantic_review':'not_run',
                'limits':['Explicit line breaks only; no automatic rewriting, truncation, hyphenation or font substitution.',
                          'Glyph availability and box fit do not establish contrast, aesthetics or exact final visual appearance.',
                          'Single supplied font, horizontal layout, PNG output; advanced shaping/effects belong to an appropriate layout tool.']}
    finally:
        im.close()

def main() -> int:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('layout',type=Path);p.add_argument('--root',type=Path,default=Path.cwd())
    p.add_argument('--image',required=True,help='Input image relative to --root')
    p.add_argument('--output',required=True,help='New PNG path relative to --root')
    p.add_argument('--font',type=Path,required=True,help='Explicit authorized TTF/OTF/TTC path; never redistributed')
    p.add_argument('--font-index',type=int,default=0,help='Font face index in a collection')
    args=p.parse_args()
    try:
        emit(compose(load_json(args.layout),args.root,args.image,args.output,args.font,args.font_index));return 0
    except (AppError,OSError,ValueError,TypeError) as exc:
        return cli_error(exc)
if __name__=='__main__':
    raise SystemExit(main())
