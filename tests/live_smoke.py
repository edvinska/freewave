"""Custom one-shot audio, pattern slots, real arrangement scheduling and academy."""
import os, io, math, wave, struct
from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1]
buf=io.BytesIO()
with wave.open(buf,'wb') as f:
 f.setparams((1,2,16000,0,'NONE','not compressed'))
 f.writeframes(b''.join(struct.pack('<h',int(12000*math.sin(2*math.pi*440*i/16000))) for i in range(4000)))
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-software-rasterizer','--no-zygote','--single-process'],timeout=5000)
 page=b.new_page(viewport={'width':393,'height':852},is_mobile=True,has_touch=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 html=(p/'mixer.html').read_text().replace('<script type="module" src="./mixer.js"></script>','').replace('<link rel="stylesheet" href="./mixer.css">','<style>'+(p/'mixer.css').read_text()+'</style>')
 page.set_content(html)
 page.evaluate('''()=>{let d=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>d.get(k)||null,setItem:(k,v)=>d.set(k,v)}})}''')
 page.add_script_tag(content=(p/'mixer.js').read_text())
 page.locator('#lessons .lesson').nth(13).get_by_role('button',name='Start exercise').click()
 page.locator('#sample-kit summary').click();page.locator('#custom-file').set_input_files({'name':'Test tone.wav','mimeType':'audio/wav','buffer':buf.getvalue()})
 page.wait_for_function('customBuffers.has(0) && events.has("customImport")',timeout=6000)
 assert page.evaluate('Math.abs(makeSample(0).duration-.25)<.01')
 page.locator('#custom-preview').click();page.wait_for_function('events.has("customPreview")');page.wait_for_function('Number(document.querySelector("#meterM").value)>.001',timeout=3000)
 page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='1 / 30'
 page.locator('#custom-reset').click();assert page.evaluate('!customBuffers.has(0) && makeSample(0).duration>.3')
 page.locator('#lessons .lesson').nth(14).get_by_role('button',name='Start exercise').click()
 page.locator('#pattern-studio summary').click();page.locator('[data-pattern=empty]').click();page.get_by_role('button',name='Kick step 1',exact=True).click();page.locator('#bank-name').fill('Kick only');page.locator('#bank-save').click()
 page.locator('#bank-slot').select_option('1');page.locator('[data-pattern=empty]').click();page.get_by_role('button',name='Clap step 1',exact=True).click();page.locator('#bank-name').fill('Clap only');page.locator('#bank-save').click()
 page.locator('#bank-slot').select_option('0');page.locator('#bank-load').click();assert page.evaluate('seqPattern[0][0] && !seqPattern[1][0]')
 page.locator('#chain-order').fill('1,2,1');page.locator('#chain-save').click();page.locator('#chain-toggle').click();page.locator('#seq-bpm').fill('220');page.locator('#seq-bpm').dispatch_event('change')
 page.locator('#seq-play').click();page.wait_for_function('seqRunning && activeChain.length===3 && Number(document.querySelector("#meterM").value)>.001',timeout=6000)
 page.wait_for_function('document.querySelector("#chain-status").textContent.includes("Slot 2")',timeout=6000)
 assert page.evaluate('activeChain[1].pattern[1][0] && !activeChain[1].pattern[0][0]')
 page.locator('#seq-stop').click();assert page.evaluate('!seqRunning && !activeChain.length && !seqVoices.size');page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='2 / 30'
 assert page.evaluate('JSON.parse(localStorage.getItem("fw:mixer:patternBank"))[0].name==="Kick only"');assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
 print('PASS actual imported sample, preview output, original restore, saved patterns, 3-bar chain, stop, academy, mobile layout');b.close()
