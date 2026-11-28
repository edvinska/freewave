"""Genesis scratch grains and independent FX scenes."""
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
 page.locator('#lessons .lesson').nth(24).get_by_role('button',name='Start exercise').click()
 page.evaluate('seek(decks.A,8)');page.get_by_role('button',name='Play or pause deck A').click();page.locator('#deckA .genesis-tools summary').click()
 assert page.evaluate('scratchStart(decks.A) && scratchStroke(decks.A,-1,1.2)');assert page.evaluate('decks.A.node.buffer!==decks.A.buffer && decks.A.phantom.kind==="scratch"');page.wait_for_function('level(decks.A.meter)>.0001');page.wait_for_timeout(90)
 assert page.evaluate('scratchStroke(decks.A,1,1.5) && decks.A.node.buffer===decks.A.buffer');page.evaluate('window.scratchOrigin={...decks.A.phantom};finishPhantom(decks.A,true)');assert page.evaluate('!decks.A.phantom && decks.A.playing && Math.abs(pos(decks.A)-(scratchOrigin.original+(ctx.currentTime-scratchOrigin.started)*scratchOrigin.rate))<.05');page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='1 / 30'
 page.locator('#lessons .lesson').nth(25).get_by_role('button',name='Start exercise').click();page.get_by_role('button',name='Deck A save scene 1').click();page.evaluate('fxChange(decks.A,"reverb",80);fxChange(decks.A,"echo",30)');page.get_by_role('button',name='Deck A save scene 2').click();page.get_by_role('button',name='Deck A recall scene 1').click();assert page.evaluate('decks.A.fx.reverb===0');page.get_by_label('Deck A scene morph').evaluate('(e)=>{e.value=50;e.dispatchEvent(new Event("input"))}');assert page.evaluate('decks.A.fx.reverb===40 && decks.A.fx.echo===15 && decks.B.fx.reverb===0 && get("fxScenes:A",[])[1].reverb===80');page.wait_for_function('Math.abs(decks.A.fxGraph.reverbWet.gain.value-.22)<.01');page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='2 / 30'
 pad=page.get_by_role('button',name='Deck A scratch surface');pad.scroll_into_view_if_needed();r=pad.bounding_box();x=r['x']+r['width']/2;y=r['y']+r['height']/2;page.mouse.move(x,y);page.mouse.down();page.mouse.move(x-30,y);page.wait_for_timeout(80);page.mouse.move(x+30,y);page.mouse.up();assert page.evaluate('!decks.A.phantom && decks.A.playing');
 page.evaluate('scratchStart(decks.A);scratchStroke(decks.A,-1)');page.locator('#stopall').click();assert page.evaluate('!decks.A.phantom && !decks.A.node && !decks.A.playing');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
 print('PASS scratch PCM output and timeline, scene recall/morph, independent FX, stop, Academy, mobile layout');b.close()
