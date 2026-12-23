"""Se abre una vez, se corta la red (y se apaga el servidor) y se juega."""
import asyncio, pathlib, functools, http.server, threading
from playwright.async_api import async_playwright
ROOT=pathlib.Path(__file__).resolve().parent.parent; OUT=ROOT/'test'/'capturas'; OUT.mkdir(exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
async def main():
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',8772),functools.partial(Q,directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    errors=[]
    async with async_playwright() as p:
        br=await p.chromium.launch()
        c=await br.new_context(viewport={'width':393,'height':695},is_mobile=True,has_touch=True)
        pg=await c.new_page(); pg.on('pageerror',lambda e:errors.append(str(e)))
        await pg.add_init_script('window.__MQTT=["ws://127.0.0.1:1"]')
        await pg.goto('http://127.0.0.1:8772/')
        await pg.locator('.off').wait_for(timeout=20000)
        srv.shutdown(); srv.server_close(); await c.set_offline(True)
        await pg.reload(); await pg.locator('.menu').wait_for(timeout=15000)
        assert 'Sin conexión' in await pg.locator('.join').inner_text()
        await pg.screenshot(path=OUT/'23-sin-red-menu.png')
        n=await pg.evaluate('Promise.all(Object.values(window.__SFX).map(u=>fetch(u).then(r=>r.ok))).then(a=>a.filter(Boolean).length===a.length&&a.length)')
        assert n, 'sonidos'
        await pg.locator('[data-a="local"]').tap(); await pg.locator('[data-a="bot"][data-v="dificil"]').tap()
        await pg.locator('[data-a="start"]').tap(); await pg.locator('[data-a="go"]').tap()
        for k in range(3):
            b=pg.locator('#local [data-p="draw"]:not([disabled])'); await b.wait_for(timeout=40000)
            t=await pg.evaluate('__test.state().turnNo'); await b.tap(); await asyncio.sleep(.4)
            yes=pg.locator('#local .ask button').first
            if await yes.count(): await yes.tap()
            await pg.wait_for_function(f'__test.state().turnNo>{t}',timeout=20000)
        await pg.screenshot(path=OUT/'24-sin-red-partida.png')
        await br.close()
    print('sonidos guardados:',n,'errores:',errors[:5]); assert not errors
    print('SIN RED OK')
asyncio.run(main())
