"""Create original synthesized dance tracks, no third-party samples. Requires numpy and ffmpeg."""
import numpy as np, subprocess, wave, tempfile, sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]/'practice'; P.mkdir(exist_ok=True)
SR=32000
for slug,bpm,root,seed in [('lime-signal',124,45,19),('violet-circuit',128,45,37),('afterglow',132,43,63),('neon-current',126,48,81),('peak-pressure',142,40,97)]:
 if len(sys.argv)>1 and slug not in sys.argv[1:]: continue
 rng=np.random.default_rng(seed); beat=60/bpm; bars=48; length=int(bars*4*beat*SR); out=np.zeros((length,2),np.float32)
 def add(sound,sec,amp=1,pan=0):
  start=round(sec*SR); end=min(length,start+len(sound)); n=end-start
  if n>0: out[start:end,0]+=sound[:n]*amp*np.sqrt((1-pan)/2);out[start:end,1]+=sound[:n]*amp*np.sqrt((1+pan)/2)
 def time(s): return np.arange(int(s*SR))/SR
 def hz(n): return 440*2**((n-69)/12)
 t=time(.38);kick=np.sin(2*np.pi*(49*t+45*.025*(1-np.exp(-t/.025))))*np.exp(-t*14);kick+=.1*np.sin(2*np.pi*190*t)*np.exp(-t*80)
 t=time(.19);n=rng.normal(0,1,len(t));clap=(n-np.r_[0,n[:-1]])*np.exp(-t*24)*(.5+.5*np.sin(2*np.pi*47*t)**2);clap*=.35
 t=time(.09);n=rng.normal(0,1,len(t));hat=(n-np.r_[0,n[:-1]])*np.exp(-t*55)*.24
 def synth(note,sec,kind):
  t=time(sec);f=hz(note);env=np.minimum(t/.012,1)*np.minimum((sec-t)/.045,1)
  if kind=='bass': return (np.sin(2*np.pi*f*t)+.25*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t))*env*np.exp(-t*2.4)
  return (np.sin(2*np.pi*f*t)+.25*np.sin(2*np.pi*f*1.004*t)+.12*np.sin(4*np.pi*f*t))*env*np.exp(-t*3)
 for bar in range(bars):
  pos=bar*4*beat; chord=[0,0,3,7,0,0,-2,3][bar//2%8]; full=8<=bar<40; breakdown=24<=bar<28
  for j in range(4):
   s=pos+j*beat
   if not breakdown:add(kick,s,.83)
   if bar>=4 and j%2==1 and not breakdown:add(clap,s,.32, .08)
   if bar>=4 and bar<44:
    add(hat,s+beat*.5,.55,(-1)**j*.55)
    if full and not breakdown:add(hat,s+beat*.75,.21,-.5)
   if full and not breakdown:
    note=root+chord+(12 if (j==3 and bar%2) else 0)
    add(synth(note,beat*.39,'bass'),s+beat*.5,.37)
  if 12<=bar<40:
   notes=[root+24+chord,root+27+chord,root+31+chord,root+36+chord]
   for j in range(8):
    if (j+bar+seed)%3==0: continue
    note=notes[(j+bar+seed)%4];sound=synth(note,beat*.41,'lead');s=pos+j*beat*.5
    add(sound,s,.14 if not breakdown else .22,(-1)**j*.36);add(sound,s+beat*.75,.035,(-1)**(j+1)*.5)
  if 16<=bar<40 and bar%2==0:
   for note in [root+12+chord,root+15+chord,root+19+chord]:add(synth(note,beat*1.8,'lead'),pos,.09,(note%3-1)*.5)
 out*=np.minimum(1,np.arange(length)/max(1,int(.008*SR)))[:,None];out[-int(.04*SR):]*=np.linspace(1,0,int(.04*SR))[:,None]
 out=np.tanh(out*1.15)*.85
 with tempfile.NamedTemporaryFile(suffix='.wav') as f:
  with wave.open(f.name,'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype('<i2').tobytes())
  subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f.name,'-codec:a','libmp3lame','-b:a','96k',str(P/(slug+'.mp3'))],check=True)
 print(slug,bpm,round(length/SR,2))
