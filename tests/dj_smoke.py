"""Generated 120 BPM pulses; verify actual PCM analysis and local two-deck transition."""
import os, base64, io, wave, math, struct
from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1]
with io.BytesIO() as stream:
    with wave.open(stream,'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(8000)
        f.writeframes(b''.join(struct.pack('<h',int(8000*math.sin(2*math.pi*110*i/8000)*max(0,1-(i%4000)/640))) for i in range(8000*24)))
    wav=base64.b64encode(stream.getvalue()).decode()
with sync_playwright() as w:
    b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-software-rasterizer','--no-zygote','--single-process'],timeout=5000)
    page=b.new_page(viewport={'width':393,'height':852},is_mobile=True,has_touch=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((p/'index.html').read_text().replace('<script type="module" src="./app.js"></script>','').replace('<link rel="stylesheet" href="./style.css">','<style>'+ (p/'style.css').read_text()+'</style>'))
    page.evaluate('''()=>{let d=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>d.get(k)||null,setItem:(k,v)=>d.set(k,v)}});let native=window.fetch.bind(window);window.fetch=async(url)=>String(url).startsWith('blob:')?native(url):({ok:true,json:async()=>({data:[]})});}''')
    page.add_script_tag(content=(p/'app.js').read_text())
    page.evaluate('''wav=>{let bytes=Uint8Array.from(atob(wav),c=>c.charCodeAt(0));for(let [id,title] of [['a','Deck A'],['b','Deck B']])attachLocal({id:'local:'+id,title,artist:'Test',genre:'House',source:'Local',duration:24,blob:new Blob([bytes],{type:'audio/wav'})});queue=[local[1]];let b=document.createElement('button');b.id='start-test';b.textContent='Start local test';b.onclick=()=>{playTrack(local[0]);$('player').showModal()};document.body.prepend(b)}''',wav)
    page.locator('#start-test').click();page.wait_for_function('audio.currentTime>0.1',timeout=5000)
    page.locator('#dj').click();page.get_by_role('button',name='Analyze track').click();page.wait_for_function("analysisCache['local:a']?.waveform.length===192",timeout=8000)
    assert 118<=page.evaluate("analysisCache['local:a'].bpm")<=122
    page.wait_for_selector('#djseek');page.locator('#djseek').evaluate("e=>{e.value='250';e.dispatchEvent(new Event('input'))}");assert 5.9<=page.evaluate('audio.currentTime')<=6.5
    page.get_by_role('slider',name='Crossfade duration').evaluate("e=>{e.value='2';e.dispatchEvent(new Event('input'))}");page.locator('#mixstart').click();page.wait_for_function('mix?.end>0',timeout=5000);page.locator('#mixcancel').click();assert page.evaluate("mix===null&&current.id==='local:a'&&queue.length===1")
    page.locator('#mixstart').click();page.wait_for_function("current.id==='local:b'",timeout=6000);assert page.evaluate("queue.length===0&&back.at(-1).id==='local:a'&&audio===localAudio&&!audio.paused&&audio.currentTime>1")
    # Synthetic metadata fixture isolates ordering from the audio analysis test.
    page.evaluate("analysisCache['local:b']={bpm:145}")
    assert page.evaluate("tempoOrder(local,'rise').map(t=>t.id)")==['local:a','local:b']
    assert page.evaluate("tempoOrder(local,'cool').map(t=>t.id)")==['local:b','local:a']
    assert not errors,errors
    print('PASS waveform, 120 BPM estimate, waveform seek, crossfade cancellation, real dual-deck promotion and queue state');b.close()
