"""Cuts the rendered shots together: slow pushes, glow, grade, 24 fps 1080p. usage: assemble.py out.mp4 [preview shot prefixes]"""
import sys, os, re, subprocess, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W,H=1920,1080
src=open(ROOT+'/src/film.py').read(); SH=[]
for n,d,rest in re.findall(r"@shot\('([^']+)',([\d.]+)(.*)\)\n",src):
    z=re.search(r'zoom=\(([^)]*)\)',rest); SH.append((n,int(round(float(d)*12)),tuple(float(v) for v in z[1].split(',')) if z else (1,1,.5,.5)))
def vign():
    y,x=np.mgrid[0:H,0:W]; r=((x/W-.5)**2*1.1+(y/H-.5)**2*1.3); return Image.fromarray((255*np.clip(1.04-.62*r,0,1)).astype(np.uint8)).convert('RGB')
V=vign(); LUT=[min(255,max(0,int(255*(lambda v:v+.055*math.sin(2*math.pi*(v-.5))*1.0)((i/255)**.9)+.5))) for i in range(256)]*3
THR=[max(0,int((i-196)*2.1)) for i in range(256)]*3
def look(im,black=False):
    s=im.resize((480,270),Image.BILINEAR).point(THR).filter(ImageFilter.GaussianBlur(9)); im=ImageChops.screen(im,s.resize((W,H),Image.BILINEAR)).point(LUT)
    return im if black else ImageChops.multiply(im,V)
def redeyes(im,low=1.0):
    """tone mapping washes the glowing eyes to pink: pull them back to pure red"""
    a=np.asarray(im).astype(np.int16); r,g,b=a[...,0],a[...,1],a[...,2]
    m=((r>205)&(g<138)&(np.abs(g-b)<34)&(r-g>70)).astype(np.uint8)*255; m[int(len(m)*low):]=0      # leave the orange blouse alone
    m=Image.fromarray(m).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2))
    red=Image.fromarray(np.stack([np.clip(r+20,0,255),g*22//100,b*14//100],-1).astype(np.uint8)); return Image.composite(red,im,m)
def star(im,x,y,s,a):
    if a<=0: return
    q=int(s); lay=Image.new('L',(2*q+1,2*q+1)); d=ImageDraw.Draw(lay); w=s*.09
    d.polygon([(q,0),(q+w,q-w),(2*q,q),(q+w,q+w),(q,2*q),(q-w,q+w),(0,q),(q-w,q-w)],fill=int(255*a)); lay=lay.filter(ImageFilter.GaussianBlur(1.2)); im.paste((255,250,225),(int(x)-q,int(y)-q),lay)
def comet(im,t):
    """Bob's cigarette: a bright orange ball of light that zooms off over the rooftops"""
    q=lambda k:((1-k)**2*.345+2*k*(1-k)*.45+k*k*.607,(1-k)**2*.36+2*k*(1-k)*-.10+k*k*.335)
    g=Image.new('RGB',(W,H)); d=ImageDraw.Draw(g); k=((t-.08)/1.42); 
    def ball(x,y,r,c): d.ellipse([x-r,y-r,x+r,y+r],fill=c)
    if 0<=k<=1:
        k=k*k*(3-2*k)
        for j in range(26,-1,-1):
            kk=k-j*.011
            if kk<0: continue
            x,y=q(kk); r=(40*(1-kk)**1.3+5)*(1-j/28); f=1-j/27; ball(x*W,y*H,r,(int(255*f),int(105*f*f),int(12*f)))
        x,y=q(k); r=40*(1-k)**1.3+5; core=(x*W,y*H,r*.55)
    elif 1<k<1.4:
        a=1-(k-1)/.4; x,y=q(1); ball(x*W,y*H,10+120*(1-a)**.6*1.0,(int(255*a),int(110*a*a),int(20*a))); core=(x*W,y*H,34*a)
    else: return im
    s=g.resize((480,270)); gl=ImageChops.add(s.filter(ImageFilter.GaussianBlur(4)),s.filter(ImageFilter.GaussianBlur(16))).resize((W,H),Image.BILINEAR)
    g=g.filter(ImageFilter.GaussianBlur(3)); d=ImageDraw.Draw(g); x,y,r=core; d.ellipse([x-r,y-r,x+r,y+r],fill=(255,225,150))
    return ImageChops.screen(ImageChops.screen(im,gl),g.filter(ImageFilter.GaussianBlur(1.5)))
STARS={'12_behind':[(.51,.25,.5),(.60,.34,1.3),(.47,.50,2.0),(.585,.2,2.8),(.53,.62,3.5),(.62,.46,4.2),(.49,.3,4.8)]}
def frames(n,cnt,z):
    last=None
    for k in range(cnt*2):
        i=k//2
        if n[:2]=='06' and i<24: i=0      # Bob holds still while the comet is drawn over him
        f=f'{ROOT}/frames/{n}/{i:04d}.jpg'
        if last!=i:
            im=Image.open(f).convert('RGB'); last=i
            if n[:2]=='24' or n[:2]=='22' and i>61 or n[:2]=='25' and i<14: im=redeyes(im,1.0 if n[:2]=='24' else .6)
        t=k/(cnt*2-1); e=t*t*(3-2*t)*.5+t*.5; q=z[0]+(z[1]-z[0])*e; w,h=im.width/q,im.height/q; x=min(max(z[2]*im.width-w/2,0),im.width-w); y=min(max(z[3]*im.height-h/2,0),im.height-h)
        if z[0]==z[1] and k%2: yield o; continue
        o=im.transform((W,H),Image.AFFINE,(w/W,0,x,0,h/H,y),Image.BICUBIC) if q>1 else im.resize((W,H),Image.LANCZOS)
        o=look(o.filter(ImageFilter.UnsharpMask(1.6,70,2)),n[:2]=='00')
        if n[:2]=='06': o=comet(o,(k//2)/12)
        for sx,sy,st in STARS.get(n,[]):
            a=(k/24-st)/.6
            if 0<a<1: star(o,sx*W,sy*H,70*math.sin(math.pi*a),math.sin(math.pi*a))
        yield o
def enc(out): return subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-crf','17','-preset','medium','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
if __name__=='__main__':
    p=enc(sys.argv[1]); pre=sys.argv[2].split(',') if len(sys.argv)>2 else None
    for n,c,z in SH:
        if pre and not any(n.startswith(q) for q in pre): continue
        for o in frames(n,c,z): p.stdin.write(o.tobytes())
    if not pre: p.stdin.write(bytes(W*H*3)*48)
    p.stdin.close(); p.wait()
