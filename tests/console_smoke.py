"""Isolated mobile UI, queue and actual generated local WAV playback; no external audio."""
import os, base64, io, wave, math, struct
from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1]
with io.BytesIO() as stream:
    with wave.open(stream,'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(8000)
        f.writeframes(b''.join(struct.pack('<h',int(1800*math.sin(2*math.pi*220*i/8000))) for i in range(8000*36)))
    wav=base64.b64encode(stream.getvalue()).decode()
with sync_playwright() as w:
    b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-software-rasterizer','--no-zygote','--single-process'],timeout=5000)
    page=b.new_page(viewport={'width':393,'height':852},is_mobile=True,has_touch=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((p/'index.html').read_text().replace('<script type="module" src="./app.js"></script>','').replace('<link rel="stylesheet" href="./style.css">','<style>'+ (p/'style.css').read_text()+'</style>'))
    page.evaluate('''()=>{let d=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>d.get(k)||null,setItem:(k,v)=>d.set(k,v)}});window.fetch=async()=>({ok:true,json:async()=>({data:[{id:'one',title:'One',user:{name:'Artist A'},genre:'House',duration:100},{id:'two',title:'Two',user:{name:'Artist B'},genre:'House',duration:120},{id:'three',title:'Three',user:{name:'Artist C'},genre:'House',duration:180}]})});}''')
    page.add_script_tag(content=(p/'app.js').read_text())
    page.get_by_text('One',exact=True).first.wait_for(timeout=3000)
    # Add local test track using the same object-URL path as imports; no IndexedDB in this opaque origin.
    page.evaluate('''wav=>{let t={id:'local:test',title:'Control test',artist:'Local test',genre:'House',source:'Local',duration:36};let bytes=Uint8Array.from(atob(wav),c=>c.charCodeAt(0));attachLocal({...t,blob:new Blob([bytes],{type:'audio/wav'})});queue=catalog.slice(1);let b=document.createElement('button');b.id='start-test';b.textContent='Start local test';b.onclick=()=>{playTrack(t);$('player').showModal()};document.body.prepend(b)}''',wav)
    page.locator('#start-test').click();page.wait_for_function('audio===localAudio && audio.duration===36 && audio.currentTime>0.15',timeout=5000)
    page.locator('#play').click()
    page.locator('#jumpforward').click();assert page.evaluate('audio.currentTime')>=10
    page.locator('#loop').click();page.locator('#jumpforward').click();page.locator('#loop').click();assert page.evaluate('loopB-loopA')>=9
    page.locator('#loop').click();assert page.evaluate('loopA===null&&loopB===null')
    page.locator('#speed').click();page.get_by_role('button',name='1.25×',exact=True).click();assert page.evaluate('audio.playbackRate')==1.25
    page.locator('#queuebtn').click();page.get_by_role('button',name='Move down Two').click();assert page.evaluate('queue.map(t=>t.id)')==['three','two'];page.get_by_role('button',name='Undo',exact=True).click();assert page.evaluate('queue.map(t=>t.id)')==['two','three'];page.get_by_role('button',name='Close',exact=True).click()
    page.locator('#lab').click();page.get_by_role('button',name='Enable Sound Lab').click();page.get_by_role('button',name='Bass',exact=True).click();assert page.evaluate("read('eq',[])")==[6,3,0,-1,-1];assert page.evaluate('fx!==null');page.get_by_role('button',name='Close',exact=True).click();page.locator('#play').click();page.wait_for_function('fx.ctx.state==="running" && (()=>{let a=new Uint8Array(fx.analyser.frequencyBinCount);fx.analyser.getByteFrequencyData(a);return a.some(x=>x>0)})()',timeout=5000)
    page.evaluate('playTrack(catalog[0],0)');assert page.evaluate('audio===streamAudio');assert page.evaluate('localAudio.paused');assert page.evaluate('loopA===null&&loopB===null')
    assert not errors,errors
    print('PASS local WAV playback, seek, A–B markers, speed, queue reorder/undo, EQ controls and isolated stream routing');b.close()
