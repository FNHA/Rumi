#!/usr/bin/env python3
"""Compila: docs de la web (recursos pesados con nombre por hash + version.json) y el artefacto de un solo archivo."""
import base64, hashlib, json, pathlib, shutil
R = pathlib.Path(__file__).parent
WEB = 'https://fnha.github.io/Rumi/'
read = lambda p: (R / p).read_text(encoding='utf-8')
safe = lambda s: s.replace('</script', '<\\/script')
css = read('src/style.css')
js = [('src-engine', 'src/engine.js'), ('src-bots', 'src/bots.js'), ('', 'node_modules/qrcode-generator/qrcode.js'), ('', 'src/net.js'),
      ('', 'src/audio.js'), ('', 'src/ideas.js'), ('', 'src/common.js'), ('', 'src/tv.js'), ('', 'src/pad.js'), ('', 'src/main.js')]
code = ''.join('<script%s>\n%s\n</script>\n' % (' id="%s"' % i if i else '', safe(read(p))) for i, p in js)
sounds = sorted((R / 'assets').glob('*.mp3'))
def page(flags, extra=''):
    head = '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,viewport-fit=cover"><meta name="theme-color" content="#0a332f"><title>Rumi</title>' + extra
    return '<!DOCTYPE html>\n<html lang="es"><head>%s<style>\n%s</style></head><body>\n<script>%s</script>\n%s</body></html>\n' % (head, css, flags, code)
version = hashlib.sha256((css + code + ''.join(hashlib.sha256(s.read_bytes()).hexdigest() for s in sounds)).encode()).hexdigest()[:8]
APP = ('<link rel="manifest" href="iconos/app.webmanifest"><link rel="apple-touch-icon" href="iconos/icono-180.png">'
       '<link rel="icon" href="iconos/icono-192.png"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Rumi">')
# web
(R / 'a').mkdir(exist_ok=True)
for old in (R / 'a').glob('*'): old.unlink()
urls = {}
for s in sounds:
    name = hashlib.sha256(s.read_bytes()).hexdigest()[:12] + '.mp3'
    shutil.copy(s, R / 'a' / name); urls[s.stem] = 'a/' + name
(R / 'index.html').write_text(page('window.__BUILD=%s;window.__SFX=%s;' % (json.dumps(version), json.dumps(urls)), APP), encoding='utf-8')
(R / 'version.json').write_text(json.dumps({'v': version}))
files = ['./', 'iconos/app.webmanifest', 'iconos/icono-180.png', 'iconos/icono-192.png', 'iconos/icono-512.png'] + sorted(urls.values())
(R / 'sw.js').write_text(read('src/sw.js').replace('__VERSION__', version + '-' + hashlib.sha256(read('src/sw.js').encode()).hexdigest()[:4]).replace('__FILES__', json.dumps(files)), encoding='utf-8')
(R / '.nojekyll').write_text('')
# artefacto
data = {s.stem: 'data:audio/mpeg;base64,' + base64.b64encode(s.read_bytes()).decode() for s in sounds}
(R / 'dist').mkdir(exist_ok=True)
(R / 'dist/rumi-artefacto.html').write_text(page('window.__ARTIFACT=1;window.__WEB=%s;window.__SFX=%s;' % (json.dumps(WEB), json.dumps(data))), encoding='utf-8')
print(version, (R / 'index.html').stat().st_size, (R / 'dist/rumi-artefacto.html').stat().st_size)
