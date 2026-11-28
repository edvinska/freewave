"""Bundled originals, offline discovery, actual audio and validated mixer handoff."""
import os, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-software-rasterizer','--no-zygote','--single-process'],timeout=5000)
 page=b.new_page(viewport={'width':393,'height':852},is_mobile=True,has_touch=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_default_timeout(6000)
 def html(name,script,style):
  return (p/name).read_text().replace(f'<script type="module" src="./{script}"></script>','').replace(f'<link rel="stylesheet" href="./{style}">','<style>'+(p/style).read_text()+'</style>')
 page.set_content(html('index.html','app.js','style.css'))
 encoded=base64.b64encode((p/'practice/lime-signal.mp3').read_bytes()).decode()
 page.evaluate('''()=>{let d=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>d.get(k)||null,setItem:(k,v)=>d.set(k,v)}});window.fetch=async()=>{throw Error('Offline test');};}''')
 # Substitute the actual bundled file as a data URL solely for this isolated browser harness.
 source=(p/'app.js').read_text().replace("originalFor(t)?.path:t.source==='Local'",f"'data:audio/mpeg;base64,{encoded}':t.source==='Local'")
 page.add_script_tag(content=source)
 page.get_by_text('Your sound. Your stage.').wait_for();page.wait_for_function('document.querySelector("#connection").textContent==="ORIGINALS"')
 page.get_by_role('button',name='Play originals',exact=False).click();page.wait_for_function('audio.currentTime>.1 && !audio.paused');assert page.evaluate('current.id==="practice:lime" && queue.length===4')
 page.evaluate('like(current)');assert page.evaluate('liked.some(t=>t.id==="practice:lime") && validTrack({id:"practice:lime",source:"Original",path:"https://invalid.example/evil"}).path==="./practice/lime-signal.mp3"');page.evaluate('audio.pause()')
 page.locator('[data-tab=search]').click();page.get_by_role('searchbox').fill('violet');page.get_by_role('button',name='Play Violet Circuit',exact=True).wait_for();assert page.evaluate('searchTracks.some(t=>t.id==="practice:violet")');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
 print('PASS actual bundled MP3 playback, queue, likes, canonical import, offline search and mobile layout');b.close()
