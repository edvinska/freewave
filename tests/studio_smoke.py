"""Studio Pro: real audio jog/bend, zoom, recording archive, and persistence."""
import os, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-software-rasterizer','--no-zygote','--single-process'],timeout=5000)
 page=b.new_page(viewport={'width':393,'height':852},is_mobile=True,has_touch=True); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 def route(r):
  path=r.request.url.split('freewave.test/',1)[-1].split('?',1)[0];f=p/path
  if f.is_file(): r.fulfill(path=str(f))
  else:r.fulfill(status=404,body='Not found')
 page.route('https://freewave.test/**',route)
 # Run as a classic script to inspect internal state; origin/IndexedDB remain real.
 page.route('https://freewave.test/mixer.html',lambda r:r.fulfill(content_type='text/html',body=(p/'mixer.html').read_text().replace('<script type="module"','<script')))
 page.add_init_script("Object.defineProperty(navigator,'serviceWorker',{value:undefined});")
 inline=os.environ.get('FW_INLINE')=='1'
 if inline:
  html=(p/'mixer.html').read_text().replace('<script type="module" src="./mixer.js"></script>','').replace('<link rel="stylesheet" href="./mixer.css">','<style>'+(p/'mixer.css').read_text()+'</style>')
  page.set_content(html)
  audio={f'./practice/{f.name}':base64.b64encode(f.read_bytes()).decode() for f in (p/'practice').glob('*.mp3')}
  page.evaluate("""audio=>{let d=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>d.get(k)||null,setItem:(k,v)=>d.set(k,v)}});window.fetch=async url=>{let bytes=audio[url];return {ok:!!bytes,arrayBuffer:async()=>Uint8Array.from(atob(bytes),c=>c.charCodeAt(0)).buffer}}}""",audio)
  page.add_script_tag(content=(p/'mixer.js').read_text())
 else:page.goto('https://freewave.test/mixer.html')
 page.locator('#starter').click();page.wait_for_function("decks.A.buffer && decks.B.buffer",timeout=15000)
 page.locator('#lessons .lesson').nth(15).get_by_role('button',name='Start exercise').click()
 page.get_by_role('button',name='Deck A jog + 250 ms').click();assert page.evaluate('Math.abs(decks.A.offset-.25)<.01')
 page.locator('#deckA [data-zoom="4"]').click();assert page.evaluate('Math.abs(decks.A.precision.range[1]-decks.A.precision.range[0]-240/124)<.01')
 page.get_by_role('button',name='Play or pause deck A').click();page.wait_for_function('decks.A.playing && Number(document.querySelector("#meterM").value)>.001')
 bend=page.get_by_role('button',name='Deck A BEND +');bend.scroll_into_view_if_needed();r=bend.bounding_box();page.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);page.mouse.down();assert page.evaluate('Math.abs(decks.A.rate-1.025)<.001');page.mouse.up();assert page.evaluate('decks.A.rate===1 && decks.A.precision.bend===null')
 page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='1 / 30'
 page.locator('#lessons .lesson').nth(16).get_by_role('button',name='Start exercise').click();page.locator('#mix-name').fill('Test practice mix');page.locator('#record').click();page.wait_for_function('recorder?.state==="recording"');page.wait_for_timeout(1100);page.locator('#record').click();page.wait_for_function('archiveEntries.size===1 && /Mix saved|Storage unavailable/.test(document.querySelector("#archive-status").textContent)',timeout=10000)
 assert page.evaluate('[...archiveEntries.values()][0].blob.size>1000')
 page.locator('#archive-list input').fill('Renamed mix');page.locator('#archive-list').get_by_role('button',name='Rename').click();page.wait_for_function('document.querySelector("#archive-list input").value==="Renamed mix" && [...archiveEntries.values()][0].name==="Renamed mix"')
 page.locator('#archive-list').get_by_role('button',name='Listen').click();page.wait_for_function('events.has("archivePlay") && archivePreview && !archivePreview.paused',timeout=5000);assert page.evaluate('!decks.A.playing && !decks.B.playing');page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='2 / 30'
 if inline:
  assert not errors,errors;print('PASS real jog/bend/zoom, recording, rename, audio preview, academy (session only; persistence not tested)');b.close();raise SystemExit(0)
 page.reload();page.wait_for_function('archiveEntries.size===1 && [...archiveEntries.values()][0].name==="Renamed mix"',timeout=10000);assert page.locator('#archive-list a').get_attribute('download').startswith('freewave-Renamed-mix');page.locator('#archive-list').get_by_role('button',name='Listen').click();page.wait_for_function('archivePreview && !archivePreview.paused');page.locator('#archive-list').get_by_role('button',name='Stop').click();assert page.evaluate('archivePreview===null');page.on('dialog',lambda d:d.accept());page.locator('#archive-list').get_by_role('button',name='Delete').click();page.wait_for_function('archiveEntries.size===0');page.reload();page.wait_for_function('document.querySelector("#archive-status").textContent.includes("Local archive ready")');assert page.evaluate('archiveEntries.size===0');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
 print('PASS real jog/bend/zoom, recording, rename, audio preview, IndexedDB reload and delete, academy, mobile layout');b.close()
