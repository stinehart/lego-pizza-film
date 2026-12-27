"""Credit roll: slow, small type on black. Streams frames straight to ffmpeg."""
from PIL import Image, ImageDraw, ImageFont
import numpy as np, subprocess, os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W,H,FPS,D=1920,1080,24,84.0
MO=ROOT+'/assets/Montserrat%5Bwght%5D.ttf'
def F(s,w): f=ImageFont.truetype(MO,s); f.set_variation_by_axes([w]); return f
role=F(21,400);name=F(33,600);head=F(25,700);item=F(20,500);sub=F(17,400)
R=[]   # (kind, text, text2)
def c(r,n): R.extend([('role',r),('name',n),('gap',74)])
def h(t): R.extend([('gap',50),('head',t),('gap',22)])
def i(a,b): R.append(('pair',a,b))
c('Written and Created by','Stephen T. Stinehart'); c('Art Director and Director','Brian Stinehart'); R.extend([('gap',10),('role','A 721 Studios Short Film'),('gap',50)])
h('CAST'); i('Bob','the pizza guy, 18, war veteran'); i('Amy','not from around here'); i('Martin','209, no welcome mat'); i('Hula dancer','a slice of pepperoni')
h('CHARACTER REFERENCE'); i('Minifigures, motorcycle and baseplates','from Stephen’s own photos'); i('Script','six handwritten notebook pages')
h('3D, ANIMATION AND RENDERING'); 
i('Blender 5.3.1','Blender Foundation and contributors'); i('Cycles render engine','Blender Foundation and contributors'); i('Open Image Denoise','Intel'); i('AgX view transform','Troy Sobotka, Eary Chow and contributors')
h('PICTURE, TITLES AND EDIT'); i('Pillow 13.0','Jeffrey “Alex” Clark and contributors'); i('FFmpeg 6.1.1','the FFmpeg developers'); i('x264','the x264 project, VideoLAN')
h('VOICES'); i('Kokoro-82M speech model','hexgrad'); i('kokoro-onnx 0.7','thewh1teagle'); i('ONNX Runtime 1.32','Microsoft'); i('phonemizer 3.6','Hadrien Titeux and contributors'); i('eSpeak NG','the eSpeak NG contributors'); R.append(('note','All voices are original computer-made characters.'))
h('MUSIC AND SOUND EFFECTS'); i('Original score, “I Love Pizza Pizza” and all effects','synthesized from scratch in code'); i('NumPy 2.5','Travis E. Oliphant and contributors'); i('SciPy 1.18','the SciPy developers'); i('SoundFile 0.14','Bastian Bechtold and contributors')
h('TYPEFACES'); i('Montserrat','Julieta Ulanovsky'); i('Bungee','David Jonathan Ross'); i('Lilita One','Juan Montoreano'); i('Orbitron','Matt McInerney'); i('Anton','Vernon Adams'); i('Pacifico','Vernon Adams')
h('PROGRAMMING AND PRODUCTION'); i('Claude Opus 5.6 and Claude Code','Anthropic'); i('Python 3.13','Python Software Foundation'); i('Ubuntu 24.04 LTS','Canonical'); i('Bash','the GNU Project'); i('Speech model and font downloads','GitHub'); i('Python packages','the Python Package Index')
h('HARDWARE'); i('Render machine','cloud computer, Intel Xeon processor, 2.60 GHz'); i('Processor cores','4'); i('Memory','16 GB'); i('Graphics cards','none'); i('Script hardware','one spiral notebook')
h('SPECIAL THANKS'); R.extend([('name','LEGO'),('gap',6),('note','for the inspiration'),('gap',60)])
HT=dict(role=36,name=48,head=38,pair=33,note=30)
tot=sum(r[1] if r[0]=='gap' else HT[r[0]] for r in R); im=Image.new('RGB',(W,tot+20)); d=ImageDraw.Draw(im); y=0
for r in R:
    k=r[0]
    if k=='gap': y+=r[1]; continue
    if k=='pair': d.text((W/2-22,y),r[1],font=item,fill='#C9C6BD',anchor='ra'); d.text((W/2+22,y),r[2],font=item,fill='#FFFFFF',anchor='la')
    else: d.text((W/2,y),r[1],font=dict(role=role,name=name,head=head,note=sub)[k],fill=dict(role='#C9C6BD',name='#FFFFFF',head='#F5B91E',note='#A9A69E')[k],anchor='ma')
    y+=HT[k]
if len(sys.argv)>2: im.save(sys.argv[2])
roll=np.asarray(im); LOGO=73.4       # the brick logo lands on the final chords
speed=(tot+H*.62)/ (LOGO-1.2)/FPS; print('credit height',tot,'px/s',speed*FPS)
logo=Image.open(ROOT+'/frames/00_logo/0065.jpg').convert('RGB').resize((W,H),Image.LANCZOS) if os.path.exists(ROOT+'/frames/00_logo/0065.jpg') else Image.new('RGB',(W,H))
L=np.asarray(logo)
if __name__=='__main__' and len(sys.argv)<3:
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','15','-preset','medium','-pix_fmt','yuv420p',sys.argv[1]],stdin=subprocess.PIPE)
    fade=np.clip(np.minimum(np.arange(H),np.arange(H)[::-1])/110,0,1)
    for f in range(int(D*FPS)):
        t=f/FPS; fr=np.zeros((H,W,3),np.uint8)
        off=int(round(f*speed))-int(H*.62); a=max(0,off); b=min(tot+20,off+H)       # first card opens low in the frame
        if b>a and t<LOGO:
            fr[a-off:b-off]=roll[a:b]
            for ys in(slice(0,110),slice(H-110,H)): fr[ys]=(fr[ys]*fade[ys][:,None,None]).astype(np.uint8)
            if t<1.5: fr=(fr*(t/1.5)).astype(np.uint8)
        elif t>=LOGO:
            g=min(1,(t-LOGO)/.25)*(1 if t<81.5 else max(0,(83.6-t)/2.1)); z=int((t-LOGO)*7); 
            fr=np.asarray(Image.fromarray(L[z*9//16:H-z*9//16 or H,z:W-z or W]).resize((W,H),Image.BILINEAR)) if z else L
            fr=(fr*g).astype(np.uint8)
        p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
