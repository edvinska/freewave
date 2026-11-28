"""Real spectral key analysis and foreground automatic local transition; synthetic PCM only."""
import os, base64, io, wave, math, struct
from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1]
with io.BytesIO() as stream:
    with wave.open(stream,'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(8000)
        freqs=[261.6256,329.6276,391.9954]
        f.writeframes(b''.join(struct.pack('<h',int(sum(amp*math.sin(2*math.pi*hz*i/8000) for amp,hz in zip([4000,2400,2800],freqs))*(.45+.55*max(0,1-(i%4000)/640)))) for i in range(8000*18)))
    wav=base64.b64encode(stream.getvalue()).decode()
with sync_playwright() as w:
    b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-software-rasterizer','--no-zygote','--single-process'],timeout=5000)
    page=b.new_page(viewport={'width':393,'height':852},is_mobile=True,has_touch=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((p/'index.html').read_text().replace('<script type="module" src="./app.js"></script>','').replace('<link rel="stylesheet" href="./style.css">','<style>'+ (p/'style.css').read_text()+'</style>'))
    page.evaluate('''()=>{let d=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>d.get(k)||null,setItem:(k,v)=>d.set(k,v)}});let native=window.fetch.bind(window);window.fetch=async(url)=>String(url).startsWith('blob:')?native(url):({ok:true,json:async()=>({data:[]})});}''')
    page.add_script_tag(content=(p/'app.js').read_text())
    page.evaluate('''wav=>{let bytes=Uint8Array.from(atob(wav),c=>c.charCodeAt(0));for(let [id,title] of [['a','Deck A'],['b','Deck B'],['c','Deck C']])attachLocal({id:'local:'+id,title,artist:'Test',genre:'House',source:'Local',duration:18,blob:new Blob([bytes],{type:'audio/wav'})});queue=[local[1]];let b=document.createElement('button');b.id='start-test';b.textContent='Start local test';b.onclick=()=>{playTrack(local[0]);$('player').showModal()};document.body.prepend(b)}''',wav)
    page.locator('#start-test').click();page.wait_for_function('audio.currentTime>0.1',timeout=5000)
    page.locator('#dj').click();page.get_by_role('button',name='Analyze track').click();page.wait_for_function("analysisCache['local:a']?.tonal!==undefined",timeout=10000)
    tonal=page.evaluate("analysisCache['local:a'].tonal");print('Detected:',tonal);assert tonal and tonal['camelot']=='8B',tonal
    assert page.evaluate('''()=>{let buf={sampleRate:11025,getChannelData:()=>Float32Array.from({length:22050},(_,i)=>.2*Math.sin(2*Math.PI*440*i/11025))};return estimateKey(buf)===null}''')
    page.get_by_role('button',name='Set musical key').click();page.get_by_role('combobox',name='Musical key').select_option('9:minor');page.get_by_role('button',name='Save key').click();assert page.evaluate("trackKey(local[0]).camelot==='8A'")
    page.evaluate("keyOverrides['local:b']={camelot:'9A',label:'E minor'};keyOverrides['local:c']={camelot:'2B',label:'F♯ major'};analysisCache['local:b']={...analysisCache['local:a'],bpm:122};analysisCache['local:c']={...analysisCache['local:a'],bpm:120}")
    assert page.evaluate("harmonicOrder(local,local[0]).map(t=>t.id)")==['local:a','local:b','local:c']
    page.get_by_role('button',name='Mix Intelligence').click();page.get_by_role('button',name='Save session as playlist').click();assert page.evaluate('playlists.at(-1).tracks.length===3')
    page.get_by_role('button',name='Close',exact=True).click();page.locator('#dj').click()
    page.get_by_role('slider',name='Crossfade duration').evaluate("e=>{e.value='2';e.dispatchEvent(new Event('input'))}")
    page.get_by_role('button',name='Toggle automatic crossfade').click();assert page.evaluate('autoMix===true')
    page.evaluate('audio.currentTime=14.3');page.wait_for_function("current.id==='local:b'",timeout=8000)
    assert page.evaluate("queue.length===0&&back.at(-1).id==='local:a'&&!audio.paused")
    assert not errors,errors
    print('PASS key estimate, monophonic abstention, manual override, harmonic order, playlist save and real auto-crossfade');b.close()
