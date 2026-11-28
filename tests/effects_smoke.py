"""Real effects graph + original synthesized pads, lesson progress and mix meters."""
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
    page.locator('#starter').click();page.wait_for_function("document.querySelector('#titleB').textContent==='Violet Circuit'",timeout=15000)
    page.get_by_role('button',name='Play or pause deck A').click();page.wait_for_function("Number(document.querySelector('#meterM').value)>.01",timeout=6000)
    page.locator('#lessons .lesson').nth(8).get_by_role('button',name='Start exercise').click()
    page.locator('#fx-jump').click()
    def change(id,value): page.locator('#'+id).evaluate('(e,v)=>{e.value=v;e.dispatchEvent(new Event("input"))}',value)
    change('fx-A-reverb',60);change('fx-A-phaser',60);change('fx-A-drive',65);change('fx-A-crush',65);change('fx-A-flanger',60);change('fx-A-tremolo',55);change('fx-A-pan',30);change('fx-A-echo',35);change('fx-A-echoBeats',1);change('fx-A-feedback',45)
    page.wait_for_function("decks.A.fxGraph.reverbWet.gain.value>.3 && decks.A.fxGraph.phaseWet.gain.value>.2 && decks.A.fxGraph.driveWet.gain.value>.2 && decks.A.fxGraph.crushWet.gain.value>.2 && decks.A.fxGraph.flangeWet.gain.value>.2 && decks.A.fxGraph.tremDepth.gain.value>.2 && decks.A.fxGraph.pan.pan.value>.2 && decks.A.wet.gain.value>.3",timeout=4000)
    assert page.evaluate("decks.B.fxGraph.reverbWet.gain.value===0 && decks.B.fxGraph.driveWet.gain.value===0")
    assert abs(page.evaluate('decks.A.delay.delayTime.value')-60/124)<.03
    assert page.locator('#deckA .fx-rack summary').inner_text()=='FX RACK · 8 ACTIVE'
    page.locator('#fx-bypass-A').click();page.wait_for_function("decks.A.fxGraph.reverbWet.gain.value<.001 && decks.A.fxGraph.phaseWet.gain.value<.001 && decks.A.fxGraph.flangeWet.gain.value<.001 && decks.A.fxGraph.crushWet.gain.value<.001 && decks.A.fxGraph.tremDepth.gain.value<.001 && decks.A.wet.gain.value<.001 && decks.A.fxGraph.dry.gain.value>.99",timeout=4000)
    page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='1 / 30'
    page.get_by_role('button',name='Deck A FX preset Dub space').click();page.wait_for_function('decks.A.wet.gain.value>.25 && decks.A.fxGraph.reverbWet.gain.value>.14',timeout=4000)
    # Prove the FX output is not merely parameter updates: stop source while reverb and echo feed the channel, observe tail.
    page.wait_for_timeout(900);page.get_by_role('button',name='Play or pause deck A').click();page.wait_for_function("Number(document.querySelector('#meterA').value)>.0005",timeout=1000)
    page.get_by_role('button',name='Deck A FX preset Clean').click();page.wait_for_function('decks.A.wet.gain.value<.001 && decks.A.fxGraph.reverbWet.gain.value<.001',timeout=4000)
    page.locator('#lessons .lesson').nth(9).get_by_role('button',name='Start exercise').click();page.locator('#sampler-jump').click();change('sample-level',50)
    page.get_by_role('button',name='Trigger Riser').click();page.wait_for_function("Number(document.querySelector('#sample-meter').value)>.002 && Number(document.querySelector('#meterM').value)>.001",timeout=4000)
    page.get_by_role('button',name='Trigger Impact').click();page.wait_for_function('samplerVoices.size>0',timeout=2000)
    page.locator('#sample-stop').click();page.wait_for_function('samplerVoices.size===0',timeout=2000);page.locator('#lesson-complete').click();assert page.locator('#progress').inner_text()=='2 / 30'
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert page.locator('#peak-db').inner_text()!='—';assert page.locator('#tempo-gap').inner_text()=='4.00 BPM'
    page.get_by_role('button',name='Play or pause deck A').click();page.get_by_role('button',name='Play or pause deck B').click();page.locator('[data-fade="0"]').click();page.locator('[data-fade="50"]').click();page.wait_for_timeout(350);page.locator('[data-fade="100"]').click();assert page.locator('#transition-time').inner_text().endswith(' s')
    page.locator('[data-view=B]').click();assert page.locator('#deckA').is_hidden() and page.locator('#deckB').is_visible();page.locator('#jumpA').click();assert page.locator('#deckA').is_visible();page.locator('[data-view=both]').click();page.locator('#master-mute').click();page.wait_for_function('master.gain.value<.001');change('master',60);assert page.evaluate('master.gain.value<.001');page.locator('#master-mute').click();page.wait_for_function('master.gain.value>.59');page.locator('#stopall').click();assert not errors,errors
    print('PASS 8 independent effects, tempo delay, bypass, reverb/echo tail, preset, actual sampler audio, feedback, 2 academy exercises, mobile layout')
    b.close()
