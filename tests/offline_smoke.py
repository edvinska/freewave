"""Real local-file playback and IndexedDB persistence; Audius is stubbed."""
import functools, http.server, os, threading, tempfile, wave
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=root))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
    with tempfile.TemporaryDirectory() as td, sync_playwright() as w:
        path=Path(td)/'test-dance.wav'
        with wave.open(str(path),'wb') as f:
            f.setnchannels(1);f.setsampwidth(2);f.setframerate(8000);f.writeframes(b'\0\0'*80000)
        browser=w.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote','--single-process'],timeout=5000)
        page=browser.new_page(viewport={'width':393,'height':852},is_mobile=True,has_touch=True)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://api.audius.co/**',lambda r:r.fulfill(json={'data':[]},headers={'access-control-allow-origin':'*'}))
        page.goto(f'http://127.0.0.1:{server.server_port}/',timeout=8000)
        page.locator('[data-tab=library]').click()
        with page.expect_file_chooser() as chooser:
            page.get_by_role('button',name='Import dance music').click()
        chooser.value.set_files(str(path))
        page.get_by_text('1 imported file',exact=False).wait_for(timeout=5000)
        page.get_by_role('button',name='Play test-dance',exact=True).click()
        page.wait_for_function('document.querySelector("#local-audio").currentTime > 0.2',timeout=5000)
        page.reload();page.locator('[data-tab=library]').click()
        page.get_by_role('button',name='Play test-dance',exact=True).wait_for(timeout=5000)
        page.get_by_role('button',name='Play test-dance',exact=True).click()
        page.wait_for_function('document.querySelector("#local-audio").currentTime > 0.2',timeout=5000)
        assert not errors,errors
        print('PASS real local WAV playback and IndexedDB persistence across reload')
        browser.close()
finally:
    server.shutdown()
