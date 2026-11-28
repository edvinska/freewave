"""Generated pulses; verify Pro Control cues, beat loop and matched transition."""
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
    page.locator('#pro').click();page.get_by_role('button',name='Analyze pulse grid').click();page.wait_for_function("analysisCache['local:a']?.beatPhase!==undefined",timeout=10000)
    assert page.evaluate("gridFor(local[0]).bpm") == 120
    print('Estimated grid',page.evaluate('gridFor(local[0])'))
    page.get_by_role('spinbutton',name='Grid BPM',exact=True).fill('120');page.get_by_role('spinbutton',name='Grid anchor in seconds').fill('0.25');page.get_by_role('button',name='Save beat grid').click()
    assert page.evaluate("gridFor(local[0]).anchor===0.25&&gridFor(local[0]).manual")
    page.evaluate('audio.currentTime=4.3');page.get_by_role('button',name='Hot cue 1',exact=True).click();assert abs(page.evaluate("cueBank['local:a'][0]")-4.25)<.001
    assert page.evaluate("JSON.parse(localStorage.getItem('fw:cueBank'))['local:a'][0]") == 4.25
    page.evaluate('audio.currentTime=8');page.get_by_role('button',name='Hot cue 1',exact=True).click();assert 4.25<=page.evaluate('audio.currentTime')<4.8
    page.get_by_role('button',name='Delete mode').click();page.get_by_role('button',name='Hot cue 1',exact=True).click();assert page.evaluate("cueBank['local:a'][0]===null")
    page.evaluate('audio.currentTime=6.4');page.get_by_role('button',name='4 beats',exact=True).click();assert page.evaluate('Math.abs(loopB-loopA-2)<1e-6')
    page.evaluate('audio.currentTime=loopB+.05');page.wait_for_function('audio.currentTime<loopA+.6',timeout=3000)
    page.get_by_role('button',name='Exit loop').click();assert page.evaluate('loopA===null&&loopB===null')
    page.evaluate("gridBank['local:b']={bpm:125,anchor:0,manual:true};save('mixSeconds',2)")
    assert page.evaluate('matchRate(local[0],local[1],1)')==.96
    assert page.evaluate("matchRate(local[0],{id:'missing'},1)===null")
    page.get_by_role('button',name='Toggle tempo match').click();page.get_by_role('button',name='Mix next local track').click();page.wait_for_function('mix?.end>0',timeout=5000)
    assert abs(page.evaluate('mix.deck.playbackRate')-.96)<.001
    page.wait_for_function("current.id==='local:b'",timeout=7000);assert page.evaluate("queue.length===0&&back.at(-1).id==='local:a'&&!audio.paused")
    assert abs(page.evaluate('audio.playbackRate')-.96)<.001
    page.evaluate('like(current)');assert abs(page.evaluate('audio.playbackRate')-.96)<.001
    assert not errors,errors
    print('PASS grid estimate/edit, quantized cue save/recall/delete, beat loop, matched crossfade and retained playback rate');b.close()
