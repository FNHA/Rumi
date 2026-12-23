# Un iPhone haciendo de mesa: menú alcanzable y partida sin solapes.
import asyncio, pathlib, functools, http.server, threading
from playwright.async_api import async_playwright
ROOT=pathlib.Path(__file__).resolve().parent.parent; OUT=ROOT/'test'/'capturas'; OUT.mkdir(exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
async def main():
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',8771),functools.partial(Q,directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    errors=[]
    async with async_playwright() as p:
        br=await p.chromium.launch()
        for nom,w,h in (('vertical',393,695),('apaisado',852,340)):
            c=await br.new_context(viewport={'width':w,'height':h},is_mobile=True,has_touch=True)
            pg=await c.new_page(); pg.on('pageerror',lambda e:errors.append(str(e)))
            await pg.add_init_script('window.__MQTT=["ws://127.0.0.1:1"]')
            await pg.goto('http://127.0.0.1:8771/?diag'); await asyncio.sleep(1)
            assert await pg.evaluate('document.querySelector(".menu").scrollWidth<=innerWidth'),'menú se sale de ancho'
            await pg.screenshot(path=OUT/f'20-{nom}-menu.png')
            await pg.locator('[data-a="local"]').tap()
            for lv in ('facil','medio'): await pg.locator(f'[data-a="bot"][data-v="{lv}"]').tap()
            await pg.locator('[data-a="start"]').tap(); await pg.locator('[data-a="go"]').tap()
            await pg.locator('#local .atril .t').first.wait_for(timeout=40000); await asyncio.sleep(1.5)
            bar=await pg.locator('#local .bar').bounding_box(); top=await pg.locator('#top').bounding_box()
            side=await pg.locator('#side').bounding_box(); loc=await pg.locator('#local').bounding_box()
            mesa=await pg.locator('#local .mesa').bounding_box()
            print(nom,'barra fin',bar['y']+bar['height'],'de',h,'mesa alto',mesa['height'])
            assert bar['y']+bar['height']<=h+1,'botones cortados'
            assert side['y']+side['height']<=loc['y']+1,'atril tapa jugadores'
            assert mesa['height']>=100,'mesa demasiado baja'
            assert await pg.evaluate('document.querySelector("#top").scrollWidth<=innerWidth'),'cabecera se sale'
            await pg.screenshot(path=OUT/f'21-{nom}-turno.png')
            await pg.locator('#local [data-p="draw"]').tap(); await asyncio.sleep(.4)
            yes=pg.locator('#local .ask button').first
            if await yes.count(): await yes.tap()
            await asyncio.sleep(1.2)
            assert await pg.locator('#local .atril .t').count()>=15,'el atril desaparece con los bots'
            await pg.screenshot(path=OUT/f'22-{nom}-bots.png')
            await c.close()
        await br.close()
    srv.shutdown()
    print('errores:',errors[:5]); assert not errors
    print('MOVIL OK')
asyncio.run(main())
