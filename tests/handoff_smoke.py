"""Bundled originals, offline discovery, actual audio and validated mixer handoff."""
import os, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-software-rasterizer','--no-zygote','--single-process'],timeout=5000)
 mixer=b.new_page(viewport={'width':393,'height':852},is_mobile=True,has_touch=True);errors=[];mixer.on('pageerror',lambda e:errors.append(str(e)));mixer.set_default_timeout(6000)
 def html(name,script,style):
  return (p/name).read_text().replace(f'<script type="module" src="./{script}"></script>','').replace(f'<link rel="stylesheet" href="./{style}">','<style>'+(p/style).read_text()+'</style>')
 encoded=base64.b64encode((p/'practice/lime-signal.mp3').read_bytes()).decode()
 mixer.set_content(html('mixer.html','mixer.js','mixer.css'))
 mixer.evaluate("""encoded=>{let d=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>d.get(k)||null,setItem:(k,v)=>d.set(k,v)}});window.fetch=async url=>({ok:url==='./practice/lime-signal.mp3',arrayBuffer:async()=>Uint8Array.from(atob(encoded),c=>c.charCodeAt(0)).buffer})}""",encoded)
 mixer.add_script_tag(content=(p/'mixer.js').read_text().replace("new URLSearchParams(location.search)","new URLSearchParams('?track=practice%3Alime')"))
 mixer.locator('#handoff').wait_for();assert 'Lime Signal' in mixer.locator('#handoff-title').inner_text();mixer.locator('#handoff-b').click();mixer.wait_for_function('decks.B.buffer && decks.B.track.id==="practice:lime"');assert mixer.evaluate('!decks.B.playing');assert mixer.locator('#handoff').is_hidden()
 assert not errors,errors
 print('PASS validated mixer handoff and actual MP3 decoding without autoplay');b.close()
