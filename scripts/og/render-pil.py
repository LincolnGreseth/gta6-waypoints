# Re-render OG cards with PIL (no headless browser here). Same layout as scripts/og/*.html.
# Usage: python3 scripts/og/render-pil.py '[["src/assets/og/guides.png","src/assets/og/guides.png","kicker","line 1","line 2",132,216,333]]'
# Args per card: template PNG (wordmark and footer are copied from it), output, kicker, line 1, line 2, font size, top of line 1, top of line 2 (default card: 150,216,348).
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
import os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')+'/'
F=R+'src/assets/fonts/'
def bg():
    y,x=np.mgrid[0:630,0:1200].astype(float)
    d=np.sqrt(((x-1140)/700)**2+((y+63)/600)**2)
    a=np.clip(.35*(1-d/.7),0,None)[...,None]
    base=np.array([13,8,18.]); col=np.array([155,92,240.])
    return Image.fromarray(np.round(base+a*(col-base)).astype('uint8'))
def spaced(dr,x,y,s,font,fill,sp):
    for ch in s:
        dr.text((x,y),ch,font=font,fill=fill,anchor='ls'); x+=font.getlength(ch)+sp
def render(template_png,out,k,l1,l2,size,lh_top1,lh_top2):
    src=Image.open(template_png).convert('RGB'); im=bg()
    im.paste(src.crop((0,0,420,140)),(0,0)); im.paste(src.crop((0,530,1200,630)),(0,530))
    dr=ImageDraw.Draw(im)
    kf=ImageFont.truetype(F+'barlow-600.woff2',18)
    capk=-kf.getbbox('H',anchor='ls')[1]
    spaced(dr,72,172+capk,k.upper(),kf,(0xEE,0x4B,0x83),4.5)
    hf=ImageFont.truetype(F+'oswald-600.woff2',size)
    cap=-hf.getbbox('H',anchor='ls')[1]
    spaced(dr,72,lh_top1+cap,l1.upper(),hf,(0xF4,0xF1,0xF7),.5)
    spaced(dr,72,lh_top2+cap,l2.upper(),hf,(0xEE,0x4B,0x83),.5)
    im.save(out)
if __name__=='__main__':
    import json; [render(*a) for a in json.loads(sys.argv[1])]
