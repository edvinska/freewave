"""Touch XY mapping, momentary/hold, independent decks, real sequenced sample output."""
import os, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-software-rasterizer','--no-zygote','--single-process'],timeout=5000)
 page=b.new_page(viewport={'width':393,'height':852},is_mobile=True,has_touch=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((p/'mixer.html').read_text().replace('<script type="module" src="./mixer.js"></script>','').replace('<link rel="stylesheet" href="./mixer.css">','<style>'+(p/'mixer.css').read_text()+'</style>'))
 audio={f'./practice/{f.name}':base64.b64encode(f.read_bytes()).decode() for f in (p/'practice').glob('*.mp3')}
 page.evaluate('''audio=>{let d=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>d.get(k)||null,setItem:(k,v)=>d.set(k,v)}});window.fetch=async url=>{let bytes=audio[url];return {ok:!!bytes,arrayBuffer:async()=>Uint8Array.from(atob(bytes),c=>c.charCodeAt(0)).buffer}}}''',audio)
 page.add_script_tag(content=(p/'mixer.js').read_text())
 def change(id,v): page.locator('#'+id).evaluate('(e,v)=>{e.value=v;e.dispatchEvent(new Event("input"))}',v)
 page.locator('#starter').click();page.wait_for_function("document.querySelector('#titleB').textContent==='Violet Circuit'",timeout=15000)
 page.get_by_role('button',name='Play or pause deck A').click()
 page.locator('#lessons .lesson').nth(11).get_by_role('button',name='Start exercise').click()
 page.locator('#xy-jump').click();change('xy-x',60);change('xy-y',40)
 page.wait_for_function('decks.A.wet.gain.value>.29 && decks.A.fxGraph.reverbWet.gain.value>.19')
 assert page.evaluate('decks.B.fx.echo===0 && decks.B.fx.reverb===0')
 page.locator('#xy-reset').click();page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='1 / 30'
 page.locator('#xy-jump').click();pad=page.locator('#xy-pad');pad.scroll_into_view_if_needed();r=pad.bounding_box();x=r['x']+r['width']*.75;y=r['y']+r['height']*.25
 page.mouse.move(x,y);page.mouse.down();assert page.evaluate('decks.A.fx.echo>30 && decks.A.fx.reverb>60');page.mouse.up();assert page.evaluate('decks.A.fx.echo===0 && decks.A.fx.reverb===0')
 page.locator('#xy-hold').click();pad.scroll_into_view_if_needed();r=pad.bounding_box();page.mouse.click(r['x']+r['width']*.75,r['y']+r['height']*.25);assert page.evaluate('decks.A.fx.echo>30 && decks.A.fx.reverb>60')
 page.locator('[data-xy-deck=B]').click();assert page.evaluate('Number(document.querySelector("#xy-x").value)===0');page.locator('#xy-mode').select_option('wide');change('xy-x',75);assert page.evaluate('decks.B.fx.pan===50 && decks.A.fx.pan===0')
 page.locator('#stopall').click();page.locator('#lessons .lesson').nth(12).get_by_role('button',name='Start exercise').click();page.locator('#seq-jump').click();page.locator('[data-pattern=empty]').click();page.get_by_role('button',name='Kick step 1',exact=True).click();assert page.evaluate('seqPattern[0][0] && JSON.parse(localStorage.getItem("fw:mixer:sequence")).pattern[0][0]')
 page.locator('[data-pattern=techno]').click();change('seq-swing',24);page.locator('#seq-play').click();page.wait_for_function('seqRunning && seqVoices.size>0 && Number(document.querySelector("#meterM").value)>.001',timeout=6000);assert page.evaluate('seqTempo===124')
 page.locator('#seq-stop').click();assert page.evaluate('!seqRunning && seqVoices.size===0');page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='2 / 30'
 page.get_by_role('button',name='Play or pause deck A').click();page.locator('#seq-clock').select_option('A');page.locator('#seq-play').click();page.wait_for_function('seqRunning && seqVoices.size>0');assert page.evaluate('seqTempo===decks.A.bpm*decks.A.rate');page.locator('#stopall').click();assert page.evaluate('!seqRunning && seqVoices.size===0 && !decks.A.playing');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
 print('PASS XY real FX, momentary restore, hold, independent deck, sequencer pattern storage, real sample audio, deck clock, stop, 2 academy exercises');b.close()
