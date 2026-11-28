"""Spectrum energy analysis and cue workflow."""
import os, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-software-rasterizer','--no-zygote','--single-process'],timeout=5000)
 page=b.new_page(viewport={'width':393,'height':852},is_mobile=True,has_touch=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.set_default_timeout(6000)
 page.set_content((p/'mixer.html').read_text().replace('<script type="module" src="./mixer.js"></script>','').replace('<link rel="stylesheet" href="./mixer.css">','<style>'+(p/'mixer.css').read_text()+'</style>'))
 audio={f'./practice/{f.name}':base64.b64encode(f.read_bytes()).decode() for f in (p/'practice').glob('*.mp3')}
 page.evaluate('''audio=>{let d=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>d.get(k)||null,setItem:(k,v)=>d.set(k,v)}});window.fetch=async url=>{let bytes=audio[url];return {ok:!!bytes,arrayBuffer:async()=>Uint8Array.from(atob(bytes),c=>c.charCodeAt(0)).buffer}}}''',audio)
 page.add_script_tag(content=(p/'mixer.js').read_text());page.locator('#starter').click();page.wait_for_function('decks.A.buffer&&decks.B.buffer')
 assert page.evaluate("""()=>{let b=ctx.createBuffer(1,ctx.sampleRate*24,ctx.sampleRate),a=b.getChannelData(0);for(let i=0;i<a.length;i++){let t=i/ctx.sampleRate;a[i]=Math.sin(t*440*2*Math.PI)*(t<8?.1:t<16?.8:.15)}let r=analyzeEnergy(b,120,0);return r.markers.some(m=>m.kind==='Energy rise'&&Math.abs(m.t-8)<=2)&&r.markers.some(m=>m.kind==='Energy dip'&&Math.abs(m.t-16)<=2)&&r.points.every(p=>p.energy>=0&&p.energy<=1)}""")
 assert page.evaluate("""()=>{try{analyzeEnergy(ctx.createBuffer(1,ctx.sampleRate*12,ctx.sampleRate));return false}catch(e){return e.message.includes('signal')}}""")
 page.locator('#lessons .lesson').nth(21).get_by_role('button',name='Start exercise').click();page.locator('#spectrum-analyze').click();assert page.evaluate('spectrum.analysis.markers.length>0 && spectrum.analysis.validGrid');page.locator('#spectrum-seek').click();assert page.evaluate('Math.abs(pos(decks.A)-spectrum.analysis.markers[0].t)<.01');page.locator('#spectrum-save').click();assert page.evaluate('decks.A.cues[0]===spectrum.analysis.markers[0].t && get("cues:"+decks.A.track.id,[])[0]===decks.A.cues[0]');page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='1 / 30'
 page.get_by_role('button',name='Play or pause deck A').click();page.locator('#spectrum-seek').click();assert 'Pause' in page.locator('#spectrum-caption').inner_text();page.locator('#stopall').click()
 for title,bpm in [('Neon Current',126),('Peak Pressure',142)]:
  page.get_by_role('button',name=f'Load {title} to deck A').click();page.wait_for_function(f'decks.A.track.title==={title!r} && decks.A.bpm==={bpm} && !decks.A.loading');assert page.evaluate('spectrum===null');page.get_by_role('button',name='Play or pause deck A').click();page.wait_for_function('level(decks.A.meter)>.0001');page.locator('#stopall').click()
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
 print('PASS energy rise/dip, silence rejection, real MP3 analysis, cue storage, safe paused seek, new track playback and Academy');b.close()
