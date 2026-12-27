"""Original character voices (Kokoro text-to-speech, blended so nobody real is imitated)."""
import sys, numpy as np, soundfile as sf, os
from kokoro_onnx import Kokoro
M=sys.argv[1]; O=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/audio/'; os.makedirs(O,exist_ok=True)
k=Kokoro(M+'/kokoro-v1.0.onnx',M+'/voices-v1.0.bin'); v=k.get_voice_style
bob=v('am_puck')*.6+v('am_echo')*.4; mar=v('am_onyx')*.5+v('bm_george')*.5; amy=v('af_bella'); rad=v('bf_emma'); sing=v('af_heart')*.5+v('am_puck')*.5
L=[('bob_hey',bob,'Heyyy... baby.',.72),('bob_uh',bob,'Uh.... hello?',.85),('bob_ah',bob,'Aaaaah!',1.0),('bob_wow',bob,'Whoaaa.',.7),('bob_oh',bob,'Oh no.',.9),
('mar_c1',mar,'Eleven...',.9),('mar_c2',mar,'twelve...',.9),('mar_c3',mar,'thirteen...',.9),('mar_c4',mar,'fourteen...',.9),('mar_tip',mar,'No tip.',.9),('mar_hm',mar,'Hmm.',.8),('mar_whoa',mar,'Whoa?!',.85),('mar_ah',mar,'Aaaah! Aaah!',1.1),('mar_nope',mar,'Nope, nope, nope, nope!',1.3),('mar_pizza',mar,'Ooh. Pizza.',.9),('mar_keep',mar,'Keep the change!',1.15),('amy_oops',amy,'Excuse me.',.9),
('news',rad,'And police are still baffled by the strange lights over the',1.1),('s1',sing,'I love pizza pizza!',1.15),('s2',sing,'Pizza! Pizza!',1.15),('s3',sing,'Hot and cheesy!',1.15),('s4',sing,'Zee-ohs! Pizza!',1.1)]
for n,vo,t,sp in L:
    a,sr=k.create(t,voice=vo,speed=sp,lang='en-us'); sf.write(O+n+'.wav',a,sr); print(n,round(len(a)/sr,2))
