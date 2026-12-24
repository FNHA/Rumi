"""Solo con un toque, pista, ficha robada, marcador y móvil conectado. Uso: nuevo.py [chromium|webkit]"""
import asyncio, pathlib, functools, http.server, threading, subprocess, sys
from playwright.async_api import async_playwright
ROOT=pathlib.Path(__file__).resolve().parent.parent; OUT=ROOT/'test'/'capturas'; OUT.mkdir(exist_ok=True)
MOTOR=sys.argv[1] if len(sys.argv)>1 else 'chromium'
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
FORCE='''([rack,opened])=>{const G=__test.state();G.turn=0;G.turnNo++;G.turnStart=Date.now();G.table=[];G.players[0].rack=rack.slice();G.players[0].opened=opened;
 G.draft={table:[],rack:rack.slice(),dirty:false};__test.render()}'''
async def main():
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',8773),functools.partial(Q,directory=str(ROOT)))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    broker=subprocess.Popen(['node',str(ROOT/'test'/'broker.js'),'9011','0'],stdout=subprocess.DEVNULL)
    errors=[]
    try:
        await asyncio.sleep(1)
        async with async_playwright() as p:
            br=await getattr(p,MOTOR).launch()
            async def page(**kw):
                c=await br.new_context(**kw); await c.add_init_script('window.__MQTT=["ws://127.0.0.1:9011"]')
                pg=await c.new_page(); pg.on('pageerror',lambda e:errors.append(str(e))); return pg
            phone=dict(viewport={'width':393,'height':695},is_mobile=True,has_touch=True)
            # --- móvil haciendo de mesa: solo contra un bot ---
            m=await page(**phone); await m.goto('http://127.0.0.1:8773/')
            await m.locator('[data-a="solo"]').tap(); await m.locator('[data-a="go"]').tap()
            await m.locator('#local .atril .t').first.wait_for(timeout=40000)
            await m.wait_for_function('__test.state().turn===0',timeout=60000)
            await m.evaluate(FORCE,[[9,10,11,0,14,30],False]); await asyncio.sleep(.5)
            await m.locator('[data-p="hint"]').tap(); await m.locator('.t.sel').nth(2).wait_for(timeout=15000)
            assert await m.locator('.atril .t.sel').count()==3
            await m.screenshot(path=OUT/f'30-{MOTOR}-pista.png')
            await m.locator('[data-p="hint"]').tap(); await asyncio.sleep(.5)
            assert await m.evaluate('__test.state().draft.table.length')==1,'la pista no coloca'
            await m.locator('[data-p="end"]').tap(); await m.wait_for_function('__test.state().players[0].opened'); print('pista ok')
            # robar: la ficha nueva queda marcada
            await m.wait_for_function('__test.state().turn===0',timeout=60000); await asyncio.sleep(.5)
            await m.locator('#local [data-p="draw"]:not([disabled])').tap(); await m.locator('.atril .t.fresh').wait_for(timeout=10000)
            await m.screenshot(path=OUT/f'31-{MOTOR}-robada.png'); print('ficha robada ok')
            # fin de partida y marcador
            await m.wait_for_function('__test.state().turn===0',timeout=60000); await asyncio.sleep(.5)
            await m.evaluate(FORCE,[[9,10,11],True]); await m.evaluate("()=>{const G=__test.state();G.draft={table:[{id:900,t:[9,10,11]}],rack:[],dirty:true};__test.finishTurn('play')}")
            await m.locator('#ov .night').wait_for(); assert 'Jugador 1 1' in await m.locator('#ov .night').inner_text()
            assert await m.evaluate('document.querySelector("#ov .card").scrollWidth<=innerWidth'),'final se sale de ancho'
            await asyncio.sleep(1); await m.screenshot(path=OUT/f'32-{MOTOR}-final.png')
            await m.locator('#ov [data-a="forget"]').tap(); assert await m.locator('#ov .night').count()==0; print('marcador ok')
            # --- tele + móvil por la red ---
            tv=await page(viewport={'width':1536,'height':864}); await tv.goto('http://127.0.0.1:8773/')
            await tv.evaluate('localStorage.clear()'); await tv.reload()
            await tv.wait_for_function('__test.net() && __test.net().links()[0]',timeout=20000)
            f=await page(**phone); await f.goto(await tv.evaluate('__test.join()'))
            await f.locator('.box input').fill('Ana'); await f.locator('[data-p="join"]').tap(); await f.locator('.box h2',has_text='Dentro').wait_for(timeout=20000)
            await tv.locator('[data-a="bot"][data-v="facil"]').click(); await tv.locator('[data-a="opt"][data-k="hints"][data-v="0"]').click()
            await tv.locator('[data-a="start"]').click(); await tv.locator('[data-a="go"]').click()
            await tv.wait_for_function('__test.state().turn===0',timeout=60000)
            await f.locator('[data-p="draw"]:not([disabled])').wait_for(timeout=20000)
            assert await f.locator('[data-p="hint"]').count()==0,'pista visible estando desactivada'
            # arrastrar en el atril con el ratón
            t=await f.locator('.atril .t').first.bounding_box(); s=await f.locator('.slot[data-slot="17"]').bounding_box(); tid=int(await f.locator('.atril .t').first.get_attribute('data-id'))
            await f.mouse.move(t['x']+t['width']/2,t['y']+t['height']/2); await f.mouse.down(); await f.mouse.move(s['x']+s['width']/2,s['y']+s['height']/2,steps=8); await f.mouse.up()
            await tv.wait_for_function(f'__test.state().draft.rack[17]==={tid}',timeout=10000)
            await f.locator('[data-p="draw"]').tap(); await f.locator('.atril .t.fresh').wait_for(timeout=15000)
            await f.screenshot(path=OUT/f'33-{MOTOR}-movil.png'); await tv.screenshot(path=OUT/f'34-{MOTOR}-tele.png'); print('móvil conectado ok')
            await br.close()
    finally: broker.kill(); srv.shutdown()
    print('errores:',errors[:5]); assert not errors
    print('NUEVO OK',MOTOR)
asyncio.run(main())
