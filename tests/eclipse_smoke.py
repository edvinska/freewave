"""Real MP3 Grid Sync, fallback plans and manual takeover."""
import os, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-software-rasterizer','--no-zygote','--single-process'],timeout=5000)
 page=b.new_page(viewport={'width':393,'height':852},is_mobile=True,has_touch=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_default_timeout(7000)
 page.set_content((p/'mixer.html').read_text().replace('<script type="module" src="./mixer.js"></script>','').replace('<link rel="stylesheet" href="./mixer.css">','<style>'+(p/'mixer.css').read_text()+'</style>'))
 audio={f'./practice/{f.name}':base64.b64encode(f.read_bytes()).decode() for f in (p/'practice').glob('*.mp3')}
 page.evaluate('''audio=>{let d=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>d.get(k)||null,setItem:(k,v)=>d.set(k,v)}});window.delayFetch=false;window.fetch=async url=>{if(window.delayFetch)await new Promise(r=>setTimeout(r,900));let bytes=audio[url];return {ok:!!bytes,arrayBuffer:async()=>Uint8Array.from(atob(bytes),c=>c.charCodeAt(0)).buffer}}}''',audio)
 page.add_script_tag(content=(p/'mixer.js').read_text())
 page.locator('#apex-duration').select_option('2');page.locator('#apex-mode').select_option('grid');page.locator('#apex-start').click()
 page.wait_for_function('apex?.ready && decks.A.playing && level(decks.A.meter)>.001');assert page.locator('#eclipse-plan').inner_text()=='Grid Sync'
 # Check fallback on absent/unsupported grids without affecting the playing decks.
 assert page.evaluate('''()=>{const a=apex.deck,b=apex.other;const missing=eclipsePlan(a,{...b,bpm:0},'grid');const far=eclipsePlan(a,{...b,bpm:220},'grid');const classic=eclipsePlan(a,b,'fade');return [missing.kind,far.kind,classic.rate].join(',')==='fade,fade,1'}''')
 page.locator('#apex-next').click();page.wait_for_function('apex?.phase==="blend" && decks.B.playing && level(decks.B.meter)>.001');assert page.evaluate('Math.abs(decks.B.bpm*decks.B.rate-124)<.001')
 assert page.evaluate('''()=>{let d=Math.abs(gridPhase(decks.A)-gridPhase(decks.B));return Math.min(d,1-d)<.08}''')
 assert page.evaluate('apex.plan.kind==="grid" && apex.plan.offset>=0 && apex.plan.offset<60/decks.B.bpm');page.wait_for_function('Number($("eclipse-fade").value)>0');page.wait_for_function('apex?.index===1 && apex.ready && decks.B.playing && !decks.A.playing');assert page.locator('#eclipse-tempo').inner_text()=='124.0 BPM';page.locator('#apex-take').click();assert page.evaluate('!apex && decks.B.playing && Math.abs(decks.B.rate-124/128)<.0001');page.locator('#stopall').click()
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
 print('PASS real MP3 Grid Sync, BPM match, estimated phase alignment, fallback plans, crossfade progress, manual takeover, iPhone viewport');b.close()
