# Todo Minecraft se configura desde Minecraft.exe

**Pedido de Fran, 2026-12-24, textual:** «quiero que este todo en esa app, de forma tal que configure todo lo del minecraft ahi»; y
antes, el mismo día: «Integra la pagina de mods al .exe asi todo se maneja desde ahi. despeus lo actualizamos a los demas
dispositivos».

**Cómo se ve cumplido:** Fran no abre Prism, ni carpetas, ni archivos, ni una sesión para configurar nada de lo de abajo. Los
requisitos se escriben con IDs (v0.6 de `10-requisitos.md`) antes de fabricar.

## Lo que ya está en el programa (2026-12-24)

Elegir mundo, jugador y memoria; JUGAR; prender y apagar el server; en qué máquina corre; pasar el mundo; mods, mundo nuevo;
volver al de ayer; compartir shaders y texturas; preparar la PC.

## Lo que hoy obliga a salir (punto de partida, a completar mirando el sistema)

| Qué | Dónde se hace hoy |
|---|---|
| Elegir shader y texturas por mundo y jugador («Mi estilo», diseñado en `20-plan-hasta-terminar.md` E3) | adentro del juego |
| Distancia de visión, gráficos, idioma y demás opciones del juego | adentro del juego, `options.txt` |
| Skin | Quick Skin, adentro del juego |
| Reglas del server: dificultad, modo de juego, PvP, quién puede usar comandos, cuántos entran, distancia del server | `server.properties`, `ops.json`, consola |
| Mandar un aviso o un comando al server, sacar a alguien | consola del server |
| Ver los respaldos y volver a uno en particular | carpeta `respaldos` (hay «Volver al de ayer») |
| Renombrar, cambiar de ícono, apartar un mundo o compartirlo entre máquinas | `mundos.py`, `relevo.py activar` |
| Las cuentas sin conexión | Prism. **R-01: la crea cada uno; el programa puede llevar hasta ahí, no hacerlo** |
| El estado de todo (semáforo), por qué falló algo | `--semaforo`, el cartel del primer rojo |
| Preparar una máquina nueva | kits por separado en `paquete/` |

Los combos con concepto (`13-concepto-sistema.md` §7) también siguen pendientes.

## Lo medido en la note, 2026-12-24 (para no volver a mirarlo)

| Qué | Cómo está hoy | Lo que obliga |
|---|---|---|
| Reglas del server de conejito | fácil, supervivencia, PvP prendido, visión 10, simulación 6, hasta 8 jugadores, sin lista blanca | `armar.preparar_server` **pisa en cada prendido** `max-players`, `simulation-distance`, `allow-flight`, `motd` y `spawn-protection`: lo que se cambie a mano ahí se pierde. La perilla va en la entrada del mundo de `mundos.json` y `preparar_server` la lee. En la PC no corre `preparar_server` sino `relevo.preparar_local`: las reglas ya viajan escritas en `server.properties` |
| Quién puede usar comandos | `ops.json` vacío: nadie | se escribe con el server apagado; prendido, `op <nombre>` por la consola. Un nombre con «:» va entre comillas (Male es `malita:3`) |
| Opciones del juego de Fran en conejito | **en inglés** (`lang:en_us`), visión 26, 120 cuadros, música en 0 | `options.txt` de cada instancia, en cada máquina: lo cambia el programa, no la Casa, y con el juego cerrado (Minecraft lo pisa al salir) |
| Shader | Photon, prendido | `config\iris.properties` de la instancia (`enableShaders`, `shaderPack`), también local |
| Consola | la Casa la escribe (`mundos.consola`), y sólo ella: el server lee de un caño | un aviso, sacar a alguien, dar permisos: por HTTP a la Casa donde corre el mundo |
| Respaldos | 5 de conejito y 6 de Apretundo antes de cada cambio de mods, más los diarios y los `partido-` | `mundos.respaldos`, `diarios`; `volver` usa siempre el último: falta elegir cuál |

## Diseño propuesto (sin construir)

**Una tercera pestaña, «Ajustes», con una página de la Casa** (como «Mods», que ya anda en WebView2), partida en tres:

- **El mundo**: dificultad, modo, PvP, cuántos entran, distancia; quién puede usar comandos; aviso y sacar a alguien; respaldos con
  su fecha y «volver a éste»; nombre, ícono, apartar, compartir entre máquinas. Lo hace la Casa: vale para todos.
- **Mi juego**: idioma, distancia de visión, cuadros, gráficos, volumen, shader, texturas y skin. Es de esta máquina: la página se
  lo pide al programa por el mensaje de WebView2 que ya existe (`DeLaTienda`) y el programa escribe los archivos.
- **Esta máquina**: el semáforo entero con «por qué» y qué hacer, las cuentas (hasta la puerta de Prism, R-01), conectar Drive,
  preparar otra máquina.

**Cuidados que salen de lo construido hoy.** El testigo de un mundo compartido vive en Drive cuando nadie lo usa: **cambiar una
regla con el server apagado es traer el mundo, cambiar y soltarlo** (`with R.candado(mid): R.traer(mid)`, como «Compartir mis
shaders»). El nombre y el ícono viven en `mundos.json` y viajan en el manifiesto: cambiarlos también pide el testigo.
`tienda/capturar.py` saca la foto de la ventana para mostrarle a Fran sin publicar.

**Orden:** primero «Mi juego» y las reglas del mundo (lo que más lo obliga a salir); foto a Fran; después respaldos y consola;
después el resto.

## Reparto y límites

- Fran maneja shaders, rendimiento y lo visual: el programa le da la perilla, la sesión no elige por él.
- Simple a la vista: la pantalla principal no crece (L1-30, L1-31); lo nuevo va en su lugar propio.
- Un dueño por dato: una perilla del server la escribe la Casa, y viaja con el mundo (`relevo.py`).
- Nada que abra un cuadro de Windows ni el juego de Fran mientras no está; las pruebas, en `127.0.0.1`.
