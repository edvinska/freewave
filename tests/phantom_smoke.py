"""Phantom slip timeline and reversed real audio."""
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
 assert page.evaluate("""()=>{let a=ctx.createBuffer(1,100,8000);let x=a.getChannelData(0);for(let i=0;i<100;i++)x[i]=i/100;let y=reverseFragment(a,0,100/8000).getChannelData(0);return Math.abs(y[0]-.99)<.0001 && y[99]===0}""")
 page.locator('#lessons .lesson').nth(22).get_by_role('button',name='Start exercise').click()
 page.evaluate('seek(decks.A,8)');page.get_by_role('button',name='Play or pause deck A').click();page.locator('#deckA .phantom-tools summary').click();page.get_by_role('button',name='Deck A ¼ ROLL',exact=True).click()
 page.wait_for_function('decks.A.phantom?.kind==="roll" && level(decks.A.meter)>.0001')
 assert page.evaluate('decks.A.node.loop && Math.abs(decks.A.node.loopEnd-decks.A.node.loopStart-60/decks.A.bpm/4)<.001')
 page.wait_for_timeout(250);assert page.evaluate('phantomTimeline(decks.A)>pos(decks.A)+.1');page.evaluate('window.origin={...decks.A.phantom,button:null}');page.get_by_role('button',name='Deck A release slip').click();assert page.evaluate('!decks.A.phantom && decks.A.playing && Math.abs(pos(decks.A)-(origin.original+(ctx.currentTime-origin.started)*origin.rate))<.03');page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='1 / 30'
 page.locator('#lessons .lesson').nth(23).get_by_role('button',name='Start exercise').click();page.evaluate('seek(decks.A,12)');page.get_by_role('button',name='Deck A 2 REVERSE',exact=True).click();page.wait_for_function('decks.A.phantom?.kind==="reverse" && level(decks.A.meter)>.0001');assert page.evaluate('decks.A.node.buffer!==decks.A.buffer && decks.A.node.buffer.duration<1.1');page.wait_for_function('!decks.A.phantom && decks.A.playing && pos(decks.A)>12.8');page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='2 / 30'
 page.get_by_role('button',name='Deck A ½ ROLL',exact=True).click();page.locator('#stopall').click();assert page.evaluate('!decks.A.phantom && !decks.A.playing && !decks.A.node && !decks.A.phantomGain');page.get_by_role('button',name='Play or pause deck A').click();page.get_by_role('button',name='Deck A 1 ROLL',exact=True).click();page.evaluate('seek(decks.A,20)');assert page.evaluate('!decks.A.phantom && Math.abs(pos(decks.A)-20)<.3');page.locator('#stopall').click();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
 print('PASS reverse PCM, audible roll/reverse, slip return, stop/seek cancellation, Academy and mobile layout');b.close()
