# Todo Minecraft se configura desde Minecraft.exe

**Pedido de Fran, 2026-12-24, textual:** «quiero que este todo en esa app, de forma tal que configure todo lo del minecraft ahi»; y
antes, el mismo día: «Integra la pagina de mods al .exe asi todo se maneja desde ahi. despeus lo actualizamos a los demas
dispositivos».

**Ampliado por Fran el mismo día, textual** (llegó por la sesión que coordina):

> «quiero que tenga deslizadores combinaciones de mods, varias pestanias todo organizado, principalmente funcional, que deje elegir
> agregar shaders pack de texturas, etc. Mods nuevos o saca mods facil mente, algun sistema que vos elijas claude para que las apps se
> actualicen solas al entrar en cualquier maquinca asi si yo cmabio algo de mundo conejtio, y desarrollamos la app, male cuando abra su
> app vieja se le actualice sola, tanto la app como los cambios del cliente necesarios si agregue o saque mdos etc. delega
> inteligentemente»

> «decime como va quedar todo al final en pocas palbras, ademas quiero que lo mejores esteticamente, y busques nuevos mods de distintos
> tipos, busca conejitos para el mundo conejito, y un sistema que te diga ojo con este mod, aumenta mucho la dificultad, y indicadores en
> barras que te digan que tan dificil es el mundo, que tan cute, que tan diverso, y asi, con una breve descricpicon disponible para leer,
> pensa como organizar todo mejroa el estilo, y decime al final de todo cuando este todo hecho, preparalo para recibir nuevos pedidos,
> quiero una arquitectura modular que me sirva integrar facil, que necesitamos de los otros dispositivos para poner todo al dia»

Y al ver la foto de la primera pantalla de «Ajustes» (14:38), en el chat de la sesión que la hizo:

> «si me gusta, si podes agregale animaciones y cosas personalizaas de cada sever y tipo de mod,s desplegables de info para que no tenga
> que buscar nada en internet, configuraciones optimas de shaders prehechas y mods de rendimiento, pensalos para balancear graficos y
> rendimiento para los dispositivos que ya conoces y mediste. agrega imagenes senciallas representativas, pensa la idea y dame algo como
> vos quieras. Hace todo lo que sea necesario con la pc»

Lo que sale de ahí para fabricar: (a) cada mundo con su cara —color, dibujo, animación corta— y cada tipo de mod con su ícono; (b) un
desplegable por mod que alcance sin salir a internet: qué suma, dónde se encuentra, cómo se empieza, qué barras mueve, con qué choca;
(c) perfiles de gráficos armados por máquina, con el recomendado marcado solo por la placa: la note (RTX 4060 Laptop, 24 GB), la PC
(RTX 3090, 15 GB), la de Male (Iris Xe, 16 GB) y la de Agus (Iris Xe, 16 GB; su perfil liviano ya está medido hasta el menú,
`ESTADO_ACTUAL.md` 2026-12-15); (d) mods de rendimiento del cliente como parte del perfil (BadOptimizations y ScalableLux ya
probados en 1.21.4). Los cuadros por segundo de cada perfil se miden antes de llamarlos «óptimos».

**Orden acordado:** primero que todo se actualice solo (es lo que le hace llegar lo demás a Male); después las pestañas, con foto a
Fran antes de seguir. A Fran se le avisa al final de todo.

### Coherencia de las opciones, y lo que Fran eligió (24/12, 16:20)

Fran: «asegurate de que las opciones de la app sean coherentes chequea todo y asegurate de que este bien planteado y sea intutiva y tenga
muchas opciones de configuracion, proponeme ideas tambien ahora».

**Lo incoherente, mirado en el código y en la ventana. Se arregla sin preguntar:**

| Hoy | Queda |
|---|---|
| «Volver al de ayer» vuelve a antes del último cambio de mods, no a ayer | la lista de respaldos con fecha y motivo, y «volver a éste» |
| tres selectores de mundo (Jugar, Mods, Ajustes) que pueden quedar distintos | uno solo, para todas las pestañas |
| dos distancias que se pisan: Fran tiene 26 y el server manda 10, así que 26 no se nota | juntas, y la página dice «el server manda 10: más no se nota» |
| «Avanzado» junta cosas de cinco temas | cada botón va a su pestaña; en Jugar queda lo de jugar |
| «Memoria» no dice de quién es, y la del server no se puede cambiar | «Memoria de tu juego»; la del server, en Mundo |
| palabras de adentro («la Casa», «Prism», «confirmar y publicar») y textos sin acentos | criollo y con acentos |
| faltan las reglas que más se tocan | no perder las cosas al morir, creepers que no rompen, dormir con uno solo, siempre de día, sin incendios |

**Lo que eligió:**
- **Quién cambia mods y reglas: «Sólo yo».** Los demás ven una app más simple: jugar, prender el server y su propio estilo.
- **Sí:** Novedades (tarjeta por mod sumado) · Diario del mundo (horas, muertes, logros) · Álbum de fotos · Aviso de que entraron, con invitar ·
  Perfiles de un toque · Guardar ahora (respaldo con nombre). **No eligió:** probar en una copia, apagado solo opcional.
- **Suyo, textual:** «descripciones de como entrar a una dimensión de algun mod, comparaciones simples de que material le sigue ahora  los que ya
  estaban, para saber que línea de progreso seguir, pequeñas descripciones que no queden obsoletas, imagínate algun sistema».
- **Suyo, textual:** «Asegurar compatibilidad y una descripción extensa disponible del mod con la idea de que sirva para darme cuenta si va a joder
  o no el mundo y en que impacta principalmente».

**El sistema para que no queden viejas: la ficha sale del mod, no de la memoria de nadie.** `tienda/fichas.py` lee el archivo de cada mod y saca
hechos: dimensiones, biomas, estructuras, bichos y dónde aparecen, cuántos bloques e ítems, recetas (la del portal, la de la mejora de cada
material), y de ahí **en qué impacta** (terreno nuevo, bichos sueltos, sólo muebles, sólo se ve), **si toca lo ya explorado** y **si se puede sacar
después sin dejar agujeros**. Va guardada con el SHA-1 del mod: si el mod cambia de versión, la ficha se rehace sola. El texto escrito a mano
(cómo se entra, cómo se empieza) lleva el SHA-1 con el que se revisó; si ya no coincide, la página muestra sólo los hechos y avisa que hay que
revisarlo. La línea de progreso se arma igual: qué material sale de cuál, según las recetas de los mods que **ese mundo** tiene.

### Cómo se actualiza solo: qué hay y qué falta

| Al abrir la app | Hoy | Falta |
|---|---|---|
| el programa | se iguala al publicado por la note (L1-36) | con la note apagada, la Casa de la PC no lo sirve: un número de versión que sólo suba, y que la PC también lo tenga |
| los mods | recién al tocar JUGAR (L1-03) | que empiece solo al abrir, con el avance a la vista |
| shaders y texturas que Fran sacó | quedan para siempre | apartar los que puso la app y ya no están en la lista; los que puso el jugador no se tocan |
| la app abierta mientras Fran publica | no se entera | enterarse en la vuelta de cada 5 segundos que ya hace |

**Se da por hecho cuando** el programa viejo de Male (`D8B5E58CE7`) abierto sobre una carpeta de juguete, sin tocar nada más, queda
siendo el nuevo y con los mods, shaders y texturas de conejito de hoy; y después de sumar y sacar un mod, al reabrir queda igual a lo
publicado por SHA-1.

### Cómo se organiza

Jugar · Mundo (barras, dificultad, respaldos, reglas) · Mods (combinaciones, buscar, sumar, sacar, «ojo con este mod») · Estilo
(shaders, texturas, gráficos, skin: de cada jugador) · Máquinas (cuál está al día, dónde corre, Drive). Una página por pestaña, que
sirve la Casa: cambiarle la cara no pide recompilar. Los candidatos de otra sesión están en `27-mods-candidatos.md` y
`tienda/datos/candidatos.json`: se muestran «Para probar», y al conejito de verdad no entra ninguno sin que Fran lo elija.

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

Los combos con concepto (`13-concepto-sistema.md` §7) y la perilla de peligro: hechos el 2026-12-26.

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
