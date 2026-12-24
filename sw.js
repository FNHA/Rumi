/* Guarda el juego en el dispositivo para poder jugar sin conexión. */
const CACHE='rumi-2b94d145-1855',FILES=["./", "iconos/app.webmanifest", "iconos/icono-180.png", "iconos/icono-192.png", "iconos/icono-512.png", "a/0c962c157705.mp3", "a/1e70ea80bbe9.mp3", "a/2008fed1e1aa.mp3", "a/2ad2934d3d17.mp3", "a/5273dec8e110.mp3", "a/596843b544bb.mp3", "a/8506fb4db512.mp3", "a/9004b330b06d.mp3", "a/b8893c21416d.mp3", "a/c3f419cb0850.mp3", "a/f9f0d36c5ae7.mp3"];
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
