/* Guarda el juego en el dispositivo para poder jugar sin conexión. */
const CACHE='rumi-__VERSION__',FILES=__FILES__;
self.addEventListener('install',e=>e.waitUntil(caches.open(CACHE).then(c=>c.addAll(FILES.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('rumi-')&&x!==CACHE).map(x=>caches.delete(x)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
  const q=e.request,u=new URL(q.url);
  if(q.method!=='GET'||u.origin!==location.origin||u.pathname.endsWith('/version.json'))return;
  if(q.mode==='navigate'){
    /* primero la red (para tener lo último); si no llega en 3 s, lo guardado */
    const saved=()=>caches.match('./',{cacheName:CACHE});
    const net=fetch(q.url,{cache:'no-cache'}).then(r=>{if(!r.ok)throw 0;return r;});
    e.respondWith(Promise.race([net,new Promise((_,no)=>setTimeout(no,3000))]).catch(()=>saved().then(r=>r||net)));
    return;
  }
  e.respondWith(caches.match(q,{ignoreSearch:true}).then(r=>r||fetch(q)));
});
