import os
from playwright.sync_api import sync_playwright
from pathlib import Path
p=Path(__file__).resolve().parents[1]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--disable-software-rasterizer','--no-zygote','--single-process'],timeout=5000)
 page=b.new_page(viewport={'width':393,'height':852},is_mobile=True,has_touch=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content((p/'index.html').read_text().replace('<script type="module" src="./app.js"></script>','').replace('<link rel="stylesheet" href="./style.css">','<style>'+ (p/'style.css').read_text()+'</style>'))
 page.evaluate('''()=>{let d=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>d.get(k)||null,setItem:(k,v)=>d.set(k,v)}});window.fetch=async()=>({ok:true,json:async()=>({data:[{id:'test',title:'Test track',user:{name:'Test artist'},genre:'House',duration:100,play_count:10,bpm:128}]})});}''')
 page.add_script_tag(content=(p/'app.js').read_text())
 page.get_by_text('Test track').first.wait_for(timeout=3000)
 page.locator('.quick').first.click();page.locator('#sheetbody').get_by_role('button',name='Toggle favorite The Trip').click();page.get_by_role('button',name='Close',exact=True).click()
 page.locator('[data-tab=library]').click();page.get_by_text('Favorite stations').wait_for(timeout=3000);page.get_by_role('button',name='Listening insights').click();page.get_by_text('Minutes listened').wait_for(timeout=3000);page.get_by_role('button',name='Close',exact=True).click()
 page.locator('[data-tab=search]').click();page.get_by_role('searchbox').fill('test');page.get_by_text('Dance results').wait_for(timeout=3000)
 page.locator('[data-tab=discover]').click();page.get_by_role('button',name='Club pace').click();page.get_by_text('Tempo matches').wait_for(timeout=3000);page.locator('#sheetbody').get_by_text('Test track',exact=True).wait_for(timeout=3000);page.get_by_role('button',name='Close',exact=True).click()
 assert not errors,errors
 print('PASS browser UI with simulated Audius metadata'); b.close()
