# Rumi

Juego de fichas y combinaciones para jugar en grupo: la tele es la mesa y cada móvil es un atril privado.

Web: https://fnha.github.io/Rumi/

- `src/` código · `python3 build.py` compila la web (`index.html`, `a/`, `version.json`) y el artefacto (`dist/`)
- `npm test` reglas y partidas completas · `python3 test/e2e.py` tele y móviles con MQTT local
- Sonidos: SFX Kit de Wyzowl (CC0). QR: qrcode-generator de Kazuhiko Arase (MIT).

## Sin conexión
Abre la web una vez con internet y queda guardada (service worker). Sin red se puede jugar contra bots o en la misma pantalla. Para que entren otros móviles hace falta internet.
En iPhone: Safari, Compartir, "Añadir a pantalla de inicio", y abrir ese icono una vez con internet.

## Ideas de los jugadores
Al salir de la pantalla final, la tele pregunta si alguien tiene una idea para mejorar el juego; se puede saltar. Los móviles la mandan escrita. Se guardan en el navegador de la tele, con las de los demás juegos, y se leen en la página de inicio (botón 💡). El archivo `ideas.js` es el mismo en todos.
