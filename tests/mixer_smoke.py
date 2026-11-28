"""Real bundled audio + two independent Web Audio decks, mixing and DJ Academy."""
import os, base64
from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parents[1]
with sync_playwright() as w:
    b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-software-rasterizer','--no-zygote','--single-process'],timeout=5000)
    page=b.new_page(viewport={'width':393,'height':852},is_mobile=True,has_touch=True); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((p/'mixer.html').read_text().replace('<script type="module" src="./mixer.js"></script>','').replace('<link rel="stylesheet" href="./mixer.css">','<style>'+(p/'mixer.css').read_text()+'</style>'))
    audio={f'./practice/{f.name}':base64.b64encode(f.read_bytes()).decode() for f in (p/'practice').glob('*.mp3')}
    page.evaluate("""audio=>{let d=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>d.get(k)||null,setItem:(k,v)=>d.set(k,v)}});window.fetch=async url=>{let bytes=audio[url];return {ok:!!bytes,arrayBuffer:async()=>Uint8Array.from(atob(bytes),c=>c.charCodeAt(0)).buffer}}}""",audio)
    page.add_script_tag(content=(p/'mixer.js').read_text())
    page.get_by_role('button',name='Start exercise',exact=True).first.click()
    page.locator('#starter').click(); page.wait_for_function("document.querySelector('#titleB').textContent==='Violet Circuit'",timeout=15000)
    page.get_by_role('button',name='Play or pause deck A').click();page.wait_for_function("Number(document.querySelector('#meterM').value)>.01",timeout=6000)
    page.get_by_role('button',name='Play or pause deck A').click();page.get_by_role('button',name='Cue deck A').click()
    page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='1 / 30'
    page.get_by_role('button',name='Play or pause deck A').click();page.get_by_role('button',name='Play or pause deck B').click()
    page.get_by_role('button',name='Sync deck B').click();assert abs(float(page.locator('#bpmB').inner_text())-124)<.11
    page.locator('[data-fade="50"]').click();page.wait_for_function("Number(document.querySelector('#meterA').value)>.001 && Number(document.querySelector('#meterB').value)>.001",timeout=5000)
    page.get_by_role('button',name='Deck A 4 beat loop').click();assert page.get_by_role('button',name='Deck A 4 beat loop').get_attribute('aria-pressed')=='true'
    page.get_by_role('button',name='Deck A hot cue 1').click();assert page.get_by_role('button',name='Deck A hot cue 1').get_attribute('data-saved')=='true'
    page.get_by_role('button',name='Deck A exit loop').click();assert page.get_by_role('button',name='Deck A 4 beat loop').get_attribute('aria-pressed')=='false'
    page.locator('#deckB details:not(.fx-rack):not(.routing-tools) summary').click();page.locator('#Blow').evaluate("e=>{e.value=-18;e.dispatchEvent(new Event('input'))}")
    page.locator('#Bfilter').evaluate("e=>{e.value=-40;e.dispatchEvent(new Event('input'))}")
    page.locator('#record').click();page.wait_for_function("document.querySelector('#rec-status').textContent==='RECORDING'",timeout=5000)
    page.wait_for_timeout(900);page.locator('#record').click();page.locator('#recordings a').wait_for(timeout=5000)
    page.locator('[data-fade="100"]').click();page.locator('#stopall').click();assert 'PLAY' in page.locator('#deckA .play').inner_text()
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), 'Horizontal overflow'
    assert not errors,errors
    print('PASS real MP3 decode, dual-deck audio meters, sync, cue, loop, EQ, crossfader, recording, academy completion, mobile layout')
    b.close()
