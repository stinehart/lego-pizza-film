"""Paints every printed decoration (faces, shirts, signs) used on the bricks."""
from PIL import Image, ImageDraw, ImageFont
import math, os, random
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T=ROOT+'/tex/'; A=ROOT+'/assets/'
Y='#F5B91E'; K='#17130F'
def F(n,s): return ImageFont.truetype(A+n,s)
LIL='LilitaOne-Regular.ttf';BUN='Bungee-Regular.ttf';PAC='Pacifico-Regular.ttf';ANT='Anton-Regular.ttf'
def save(im,n): im.convert('RGB').save(T+n+'.png')
def ctext(d,xy,t,f,fill,**k): d.text(xy,t,font=f,fill=fill,anchor='mm',**k)
# ---- faces: 2048x560 wraps the head, centre of the face at x=1024 (510 px per stud)
class Face:
    def __init__(s,skin=Y): s.S=2; s.im=Image.new('RGB',(4096,1120),skin); s.d=ImageDraw.Draw(s.im)
    def p(s,pts): return [((1024+x)*2,(280+y)*2) for x,y in pts]
    def line(s,pts,w,c=K):
        q=s.p(pts); s.d.line(q,fill=c,width=int(w*2),joint='curve')
        for x,y in (q[0],q[-1]): s.d.ellipse([x-w,y-w,x+w,y+w],fill=c)
    def ell(s,x,y,rx,ry,c=K): s.d.ellipse([(1024+x-rx)*2,(280+y-ry)*2,(1024+x+rx)*2,(280+y+ry)*2],fill=c)
    def poly(s,pts,c): s.d.polygon(s.p(pts),fill=c)
    def arc(s,x0,x1,y,sag,w,c=K,tilt=0):
        s.line([(x0+(x1-x0)*t/20,y+sag*4*(t/20)*(1-t/20)+tilt*(t/20-.5)) for t in range(21)],w,c)
    def eye(s,x,y=0,r=36,look=(0,0),lid=0):
        s.ell(x+look[0],y+look[1],r,r*1.12); s.ell(x+look[0]-r*.32,y+look[1]-r*.4,r*.32,r*.32,'#FFFFFF')
    def big(s,x,y,r=62,look=(0,0),pup=24):
        s.ell(x,y,r+7,r*1.12+7); s.ell(x,y,r,r*1.12,'#FFFFFF'); s.ell(x+look[0],y+look[1],pup,pup*1.1)
    def mouth(s,x,y,w,h,teeth=True,tongue=True,c='#5B1010'):
        s.ell(x,y,w+7,h+7); s.ell(x,y,w,h,c)
        if tongue: s.ell(x,y+h*.55,w*.6,h*.38,'#D8474B')
        if teeth and h>18: s.d.chord([(1024+x-w)*2,(280+y-h)*2,(1024+x+w)*2,(280+y+h)*2],205,335,fill='#FFFFFF')
    def grin(s,x,y,w,h,tilt=0):
        top=[(x-w+2*w*t/20,y+tilt*(t/20-.5)+10*math.sin(math.pi*t/20)) for t in range(21)]
        bot=[(x-w+2*w*t/20,y+tilt*(t/20-.5)+h*math.sin(math.pi*t/20)) for t in range(21)]
        s.poly(top+bot[::-1],'#FFFFFF'); s.line(top,10); s.line(bot,10)
    def done(s,n): s.im.resize((2048,560),Image.LANCZOS).save(T+n+'.png')
def bob(n,f):
    g=Face(); f(g)
    for x,y in((-150,60),(-168,84),(-140,92),(150,62),(170,86),(142,94)): g.ell(x,y,6,6,'#C9861A')   # freckles
    g.done('bob_'+n)
def brows(g,l,r,w=17,c=K): g.line(l,w,c); g.line(r,w,c)
def f_smirk(g): g.eye(-100,-10);g.eye(100,-10);brows(g,[(-150,-85),(-60,-78)],[(55,-92),(145,-104)]);g.arc(-60,95,95,28,11,tilt=-28);g.line([(95,72),(108,84)],9)
def f_blink(g): g.arc(-138,-62,-6,16,11);g.arc(62,138,-6,16,11);brows(g,[(-150,-78),(-60,-72)],[(55,-80),(145,-90)]);g.arc(-60,95,95,28,11,tilt=-28)
def f_shock(g): g.big(-108,-22,70,(12,0),20);g.big(108,-22,70,(-12,0),20);brows(g,[(-165,-140),(-62,-150)],[(62,-150),(165,-140)]);g.mouth(0,135,74,84)
def f_love(g):
    g.big(-108,-22,66,(8,4),34);g.big(108,-22,66,(-8,4),34);brows(g,[(-165,-126),(-62,-142)],[(62,-142),(165,-126)]);g.mouth(0,130,54,46)
def f_flirt(g):
    g.arc(-138,-62,-4,-14,11);g.eye(100,-10);brows(g,[(-150,-58),(-60,-64)],[(50,-100),(100,-128),(150,-104)]);g.grin(18,90,92,58,-24)
def f_flirto(g):
    g.arc(-138,-62,-4,-14,11);g.eye(100,-10);brows(g,[(-150,-58),(-60,-64)],[(50,-100),(100,-128),(150,-104)]);g.mouth(16,120,58,36)
def f_falter(g): g.eye(-100,-6,30);g.eye(100,-6,30);brows(g,[(-155,-70),(-60,-96)],[(60,-96),(155,-70)]);g.line([(-70,110),(-35,98),(0,112),(35,98),(70,110)],11)
def f_terror(g): g.big(-108,-22,74,(0,0),13);g.big(108,-22,74,(0,0),13);brows(g,[(-170,-116),(-62,-158)],[(62,-158),(170,-116)]);g.mouth(0,142,96,74)
for n,f in dict(smirk=f_smirk,blink=f_blink,shock=f_shock,love=f_love,flirt=f_flirt,flirto=f_flirto,falter=f_falter,terror=f_terror).items(): bob(n,f)
def martin(n,eyes,mouth):
    g=Face(); random.seed(4)
    for i in range(260):   # grey stubble
        a=random.uniform(-1,1); x=a*250; y=random.uniform(40+130*(1-abs(a))*.3,236)
        if abs(x)<120 and y<70: continue
        g.ell(x,y,3.2,3.2,'#A98A4A')
    eyes(g)
    for sx in(-1,1):    # round wire glasses, as on Stephen's figure
        c=(sx*104,-10); 
        for r,col in((84,'#3A3F45'),): 
            pts=[(c[0]+r*math.cos(t/24*2*math.pi),c[1]+r*.92*math.sin(t/24*2*math.pi)) for t in range(25)]; g.line(pts,10,col)
        g.line([(sx*188,-20),(sx*330,-34)],10,'#3A3F45')
    g.arc(-22,22,-14,-9,10,'#3A3F45')
    mouth(g); 
    g.arc(-15,15,72,7,8,'#C98A12')  # just a small nose line
    g.arc(-70,70,236,18,7,'#B5801C'); g.done('martin_'+n)
def me(look=(0,0),r=30,brow=0,big=False):
    def f(g):
        if big: g.big(-104,-10,66,look,14);g.big(104,-10,66,look,14)
        else: g.eye(-104,-6,r,look);g.eye(104,-6,r,look)
        b='#5B4A43'; g.line([(-168,-128+brow),(-60,-124-brow)],22,b);g.line([(60,-124-brow),(168,-128+brow)],22,b)
    return f
martin('neutral',me(),lambda g:g.arc(-46,46,128,-10,10))
martin('left',me((-34,4)),lambda g:g.arc(-46,46,128,-10,10))
martin('right',me((34,4)),lambda g:g.arc(-46,46,128,-10,10))
martin('count',me((0,30)),lambda g:g.mouth(0,136,32,20,False,False))
martin('count2',me((0,30)),lambda g:g.arc(-36,36,130,6,10))
martin('puzzled',me((0,0),30,-14),lambda g:g.line([(-50,140),(-10,124),(50,134)],11))
martin('whoa',me((0,0),30,10,True),lambda g:g.mouth(0,150,42,50,False))
martin('terror',me((0,0),30,16,True),lambda g:g.mouth(0,154,92,58))
martin('pant',me((0,6),30,12),lambda g:g.mouth(0,150,60,38,True))
# ---- Amy: completely blank; the glow mask is only for the malfunction
Image.new('RGB',(64,64),Y).save(T+'amy_blank.png')
g=Face()
for sx in(-1,1): g.ell(sx*108,-14,58,46,'#1c0000')
g.done('amy_eyes')
g=Face('#000000')
for sx in(-1,1):
    g.ell(sx*108,-14,58,46,'#300000'); g.ell(sx*108,-14,46,36,'#ff0400'); g.ell(sx*108,-14,20,18,'#ff2a10')
g.done('amy_glow')
# ---- shirts 1024x860
def shirt(bg): im=Image.new('RGB',(1024,860),bg); return im,ImageDraw.Draw(im)
def palm(d,x,y,s,c,l):
    d.line([(x,y),(x+s*.08,y-s*.5),(x+s*.22,y-s)],fill=c,width=int(s*.09),joint='curve')
    for a in(-160,-125,-60,-20,15,195):
        r=math.radians(a); pts=[(x+s*.22+math.cos(r)*s*.55*t,y-s+math.sin(r)*s*.4*t+s*.42*t*t) for t in(0,.25,.5,.75,1)]; d.line(pts,fill=l,width=int(s*.11),joint='curve')
im,d=shirt('#0E9A93')
d.polygon([(400,0),(624,0),(512,150)],fill=Y); d.line([(400,0),(512,150),(624,0)],fill='#0A6F6A',width=16,joint='curve')
d.polygon([(330,0),(400,0),(512,150),(440,190)],fill='#12B3AB');d.polygon([(694,0),(624,0),(512,150),(584,190)],fill='#12B3AB')
d.line([(512,170),(512,860)],fill='#0A6F6A',width=8)
for y in(300,460,620,780): d.ellipse([500,y-12,524,y+12],fill='#EFEFEA')
palm(d,190,790,250,'#7A4A20','#0B5B3A');palm(d,800,800,230,'#7A4A20','#0B5B3A');palm(d,330,830,140,'#7A4A20','#0B5B3A')
d.ellipse([205,240,455,390],fill='#EFEFEA',outline='#C4120C',width=12); ctext(d,(330,313),"Zio's",F(PAC,84),'#C4120C')
d.rounded_rectangle([612,205,884,385],28,fill='#EFEFEA',outline='#13233F',width=14); ctext(d,(748,292),'BOB',F(LIL,132),'#13233F')
d.line([(430,20),(462,260),(512,440),(562,260),(594,20)],fill='#C6CBCE',width=12,joint='curve')
for x,y in((422,425),(508,470)): d.rounded_rectangle([x,y,x+104,y+178],36,fill='#D5DADD',outline='#4A4F53',width=10); d.ellipse([x+42,y+14,x+62,y+34],fill='#4A4F53'); [d.line([(x+22,y+q),(x+82,y+q)],fill='#4A4F53',width=9) for q in(66,96,126)]
save(im,'bob_front')
im,d=shirt('#0E9A93'); d.ellipse([262,190,762,500],fill='#EFEFEA',outline='#C4120C',width=20); ctext(d,(512,330),"Zio's",F(PAC,180),'#C4120C'); ctext(d,(512,590),'PIZZA PIZZA',F(LIL,96),'#EFEFEA'); palm(d,130,830,180,'#7A4A20','#0B5B3A');palm(d,830,830,180,'#7A4A20','#0B5B3A'); save(im,'bob_back')
im,d=shirt('#7FB6DC')      # Fair Isle jumper
d.arc([330,-130,694,110],0,180,fill='#3F78A5',width=26)
def row(y,f):
    for i in range(-1,22): f(i*52,y)
row(170,lambda x,y:d.rectangle([x,y,x+26,y+60],fill='#1D4B78'))
d.rectangle([0,250,1024,264],fill='#EFEFEA')
row(330,lambda x,y:d.polygon([(x,y),(x+26,y-44),(x+52,y),(x+26,y+44)],outline='#EFEFEA',width=10))
row(450,lambda x,y:d.line([(x,y),(x+26,y+34),(x+52,y)],fill='#1D4B78',width=14))
row(520,lambda x,y:d.ellipse([x+14,y,x+38,y+24],fill='#EFEFEA'))
d.rectangle([0,790,1024,860],fill='#6AA3CB')
for i in range(0,1024,28): d.line([(i,790),(i,860)],fill='#4F88B1',width=5)
save(im,'martin_front')
im,d=shirt('#F0700F')     # lower-cut blouse in the blonde figure's orange and brown, printed minifigure-style
nk=[(300,0),(330,120),(400,235),(512,300),(624,235),(694,120),(724,0)]
d.polygon(nk,fill=Y); d.line(nk,fill='#7A3413',width=20,joint='curve')
d.line([(512,205),(508,240),(512,284)],fill='#C98A12',width=9,joint='curve')
d.arc([470,20,554,70],20,160,fill='#C98A12',width=6)
for s in(0,1):
    X=(lambda x:x) if s==0 else (lambda x:1024-x)
    d.line([(X(150),860),(X(262),520),(X(215),150)],fill='#7A3413',width=30,joint='curve'); d.line([(X(188),860),(X(300),520),(X(255),150)],fill='#EFEFEA',width=9,joint='curve')
d.rectangle([0,800,1024,860],fill='#7A3413'); save(im,'amy_front')
im,d=shirt('#F0700F'); d.polygon([(200,0),(824,0),(600,330),(424,330)],fill=Y); d.line([(260,0),(512,420),(764,0)],fill='#7A3413',width=60,joint='curve'); d.line([(512,380),(512,860)],fill='#7A3413',width=60); d.rectangle([0,800,1024,860],fill='#7A3413'); save(im,'amy_back')
# legs 512x800 (top = hip)
def legs(bg): im=Image.new('RGB',(512,800),bg); return im,ImageDraw.Draw(im)
im,d=legs('#15161A')       # black trousers with worn highlights, as on Stephen's figure
for x in(150,190,330,365): d.line([(x,70),(x+6,190)],fill='#8A8D92',width=7)
d.line([(60,400),(430,392)],fill='#3A3D42',width=8); d.line([(90,440),(400,430)],fill='#2C2F33',width=8); d.rectangle([0,690,512,800],fill='#0B0B0D')
save(im,'martin_leg')
im,d=legs('#D2B478'); d.line([(60,90),(200,150)],fill='#93815A',width=12); d.line([(300,430),(440,410)],fill='#B79A62',width=10);d.line([(280,470),(420,455)],fill='#B79A62',width=10); d.rectangle([0,610,512,800],fill='#5A2E17'); d.rectangle([0,600,512,622],fill='#3A1C0D')
for y in(660,710): d.line([(180,y),(330,y)],fill='#EAD9A8',width=12)
save(im,'bob_leg')
im,d=legs('#F0609E'); d.rectangle([0,250,512,800],fill=Y); d.rectangle([0,232,512,254],fill='#EFEFEA'); d.rectangle([0,600,512,630],fill='#EFEFEA'); d.rectangle([0,630,512,800],fill='#F0609E')
for y in(670,715): d.line([(190,y),(320,y)],fill='#EFEFEA',width=12)
save(im,'amy_leg')
# ---- signs
im=Image.new('RGB',(1024,1024),'#EFEFEA');d=ImageDraw.Draw(im); d.rectangle([0,0,300,1024],fill='#1E8A3C');d.rectangle([724,0,1024,1024],fill='#C4120C')
ctext(d,(512,330),"Zio's",F(PAC,150),'#C4120C'); ctext(d,(512,560),'PIZZA',F(ANT,190),'#17130F'); d.polygon([(420,720),(604,720),(512,930)],fill='#FFC21F');d.rounded_rectangle([405,695,619,735],18,fill='#B8691E')
for x,y in((470,765),(545,775),(512,840)): d.ellipse([x-20,y-20,x+20,y+20],fill='#C4120C')
save(im,'pizzabox')
im=Image.new('RGB',(1024,1024),'#C4120C');d=ImageDraw.Draw(im); d.ellipse([70,70,954,954],fill='#EFEFEA'); d.ellipse([110,110,914,914],outline='#1E8A3C',width=22)
d.polygon([(300,330),(724,330),(512,800)],fill='#FFC21F');d.rounded_rectangle([270,280,754,370],44,fill='#B8691E')
for x,y in((430,440),(590,450),(512,570),(500,690)): d.ellipse([x-42,y-42,x+42,y+42],fill='#C4120C')
save(im,'pizzalogo')
im=Image.new('RGB',(512,256),'#2B4B8F');d=ImageDraw.Draw(im);ctext(d,(256,128),'209',F(LIL,200),'#EFEFEA');save(im,'n209')
for n,t,c in(('r0','88.1  ~~~~','#ff8a1c'),('r1','94.7  OPERA','#ff8a1c'),('r2','101.3 NEWS','#ff8a1c'),('r3','104.9 ~~~','#ff8a1c'),('r4','PIZZA FM !!','#ffcf2a')):
    im=Image.new('RGB',(1024,256),'#1a0a02');d=ImageDraw.Draw(im);ctext(d,(512,128),t,F('Orbitron%5Bwght%5D.ttf',124),c);save(im,'radio_'+n)
im=Image.new('RGB',(512,512),'#0c0d10');d=ImageDraw.Draw(im); d.ellipse([20,20,492,492],outline='#EFEFEA',width=14)
for i in range(11): a=math.radians(140+26*i); d.line([(256+190*math.cos(a),256+190*math.sin(a)),(256+225*math.cos(a),256+225*math.sin(a))],fill='#EFEFEA',width=10)
d.line([(256,256),(256+170*math.cos(2.9),256+170*math.sin(2.9))],fill='#ff3b1c',width=16); d.ellipse([230,230,282,282],fill='#ff3b1c'); save(im,'speedo')
im=Image.new('RGB',(1024,512),'#5FA463');d=ImageDraw.Draw(im); d.rectangle([24,24,1000,488],outline='#1D5A2A',width=14); d.ellipse([400,90,624,420],fill='#8CC48F',outline='#1D5A2A',width=10); ctext(d,(512,250),'1',F(LIL,230),'#1D5A2A')
for x,y in((110,100),(914,412)): ctext(d,(x,y),'1',F(LIL,120),'#1D5A2A')
save(im,'bill')
# pizza hula dancer: slice with a face
im=Image.new('RGB',(512,512),'#FFC21F');d=ImageDraw.Draw(im); d.rectangle([0,0,512,86],fill='#B8691E')
for x,y,r in((90,150,40),(420,170,44),(256,440,34),(330,120,24)): d.ellipse([x-r,y-r,x+r,y+r],fill='#C4120C')
for x in(190,322): d.ellipse([x-26,210,x+26,266],fill=K); d.ellipse([x-18,218,x-2,234],fill='#fff')
d.chord([180,250,332,370],0,180,fill='#5B1010'); d.chord([200,258,312,300],0,180,fill='#fff'); save(im,'hula')
im=Image.new('RGB',(1024,512),'#EFEFEA');save(im,'white')
print('ok')
