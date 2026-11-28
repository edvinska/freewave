"""Quantum assisted transition and measured practice report."""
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
 page.get_by_role('button',name='Play or pause deck A').click();page.get_by_role('button',name='Play or pause deck B').click();page.get_by_role('button',name='Sync deck B').click()
 page.locator('#lessons .lesson').nth(19).get_by_role('button',name='Start exercise').click();page.locator('#assist-bars').select_option('1');page.locator('#assist-start').click();page.wait_for_function('assist!==null');page.wait_for_function('Number($("xfade").value)>10');page.locator('#assist-cancel').click();assert page.evaluate('assist===null');old=page.locator('#xfade').input_value();page.wait_for_timeout(300);assert old==page.locator('#xfade').input_value()
 page.locator('[data-fade="0"]').click();page.locator('#assist-start').click();page.wait_for_function('assist!==null');page.locator('[data-fade="50"]').click();assert page.evaluate('assist===null && Number($("xfade").value)===50');page.locator('[data-fade="0"]').click()
 page.locator('#assist-start').click();page.wait_for_function('assist!==null');page.wait_for_function('assist===null && Number($("xfade").value)===100 && events.has("assistDone")',timeout=5000);page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='1 / 30'
 page.locator('#lessons .lesson').nth(20).get_by_role('button',name='Start exercise').click();page.locator('#report-start').click();page.locator('[data-fade="50"]').click();page.wait_for_function('report && report.seconds>=3 && report.peak>0 && report.overlap>0',timeout=9000);page.locator('#report-stop').click();assert page.evaluate('savedReport.seconds>=3 && savedReport.tempoTime>0 && savedReport.tempoSum/savedReport.tempoTime<.5 && get("practiceReport",null).seconds>=3');page.locator('#report-export').click();page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='2 / 30';page.locator('#stopall').click();assert page.evaluate('!assist && Object.values(decks).every(d=>!d.playing)');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
 print('PASS real two-deck blend, cancel, manual takeover, report measurement, export, lessons and mobile layout');b.close()
