# La app nueva: quién fabrica qué, y las ideas que se hacen sin preguntar

**2026-12-24, 22:00.** Lo escribe la sesión que diseñó y programó Jugar, Mundo y Estilo, para la que coordina de acá en más. La especificación sigue siendo
[`28-especificacion-app.md`](28-especificacion-app.md); acá está el orden, los dueños de cada archivo y el diseño de lo que falta.

**Fran, hoy, textual:**
- «segui con lo de minecraft delega sesiones inteligentemente pensando profundamente desde el alto al bajo nivel consultando con tus sesiones madre»
- «se ingenioso en proponer muchas ideas y hacerme encuestas, investiga sobre todo lo que tengas dudas en internet y foros»
- **y después, que manda:** «no me consultes solo hace e informame asi no andamos frenando, despues vemos si sacamos o agregamos algo o cambiamos»

**Entonces:** se decide, se hace y se le informa en un renglón con foto. Nada de `AskUserQuestion`. Todo lo que se agrega **se tiene que poder sacar** en un paso, y el
informe dice cómo. Lo único que sigue esperándolo está en §8.

## 1. De arriba hacia abajo

- **Para qué es todo esto:** que Fran, Male, Kevin, Agus y el hermano jueguen juntos y sigan jugando. La app es el medio. La fase la cierra que él, solo, cree un mundo,
  le sume un mod y entren los dos con un doble clic.
- **¿Qué haría que éste fuera el problema equivocado?** Tres cosas, y cada una decide algo:
  1. *Que la app quede hermosa y el mundo se enfríe.* Las guías y foros coinciden: los mundos chicos se apagan a las dos o tres semanas porque **se acaban las metas**, y lo
     que más los mata es avanzar demasiado rápido ([ggservers](https://ggservers.com/blog/how-to-keep-a-minecraft-vanilla-smp-alive/),
     [mineando](https://www.mineando.net/en/blog/prevent-minecraft-server-dying-fast/), [mc-node](https://mc-node.net/blog/en/start-an-smp-with-friends/),
     [Hypixel](https://hypixel.net/threads/why-do-smps-die-so-fast.5569456/page-2); son blogs de hosting y opiniones, de segunda mano). Le da la razón a Fran: «te lo tenes que
     ganar». → Las ideas que dan **un motivo para volver** (§5) van antes que más perillas.
  2. *Que publicar les rompa la partida.* conejito está prendido en la PC para Male. → Se publica por etapas, sin nadie adentro y con la vuelta atrás probada (§7).
  3. *Que se construya sobre un estilo que no le gusta.* → Las fotos de las tres pestañas ya le llegaron. Lo que diga se corrige; no se espera.
- **Lo que el usuario usa no se ata a lo que se construye** (lección del proyecto): **primera etapa** = Jugar, Mundo, Estilo y Máquinas nuevas, con la página de mods **de hoy**
  adentro de la pestaña Mods. **Segunda etapa** = Mods nueva. Así la tienen en horas y no cuando esté todo.

**Lo que dijo la sesión que habló primero con Fran** (consultada a las 21:50): mostrarle las tres pestañas antes de hacer las otras dos (hecho); no perder tres pedidos suyos
—sumar shaders y texturas nuevos (está en Estilo), que sea fácil agregarle cosas a la app (los contratos de §3) y qué le falta a cada compu (§4)—; el celular (§5); y no abrir
muchas sesiones a la vez, para no comerse el plan.

## 2. El reparto

| Pieza | Qué es | Archivos de los que es dueña | Motor |
|---|---|---|---|
| **C. Coordina, Máquinas y publica** | los contratos (§3), Máquinas (§4), las dos publicaciones (§7), `HANDOFF`, `ESTADO_ACTUAL`, lecciones | `lanzador/Lanzador.cs`, `web/maquinas.html`, `app_maquinas.py`, `app.py`, `tienda.py`, `casa.js`, `casa.css`, `paquete/`, `probar_semaforo.py`, `probar_previo.py` | Opus, alto |
| **V. Lo que le da vida** | las ideas de §5 | `web/jugar.html`, `web/caras.js`, `web/celu.html`, `app_vida.py`, `probar_vida.py`, `web/cosas-vida.json` | Opus, medio |
| **T. Textos con fuente** | §6 | `web/opciones.json`, `docs/31-textos-con-fuente.md` | Sonnet, medio: es un procedimiento cerrado |
| **M. Mods** | §9 | `web/mods.html`, `app_mods.py`, `probar_mods.py`, `datos/traidas.json`, `armar.py`, `operar.py`, `catalogar.py`, `web/cosas-mods.json` | Opus, medio |
| **R. Requisitos v0.7** | lo nuevo de `28` y de acá, con IDs | `docs/10-requisitos.md` | Opus, medio; al final, con M |

C, V y T arrancan juntas. **M arranca si las 5 horas del plan van por menos de 50 %**; si no, en la ventana siguiente. R, con M o después: mientras tanto los commits citan
los que ya existen (L0-23, L1-61 a L1-77).

## 3. Los contratos: C los deja hechos **antes** de abrir las otras

1. **Podar `ESTADO_ACTUAL.md`**: 79 KB que la puerta le cobra entero a cada sesión nueva (unos 25 mil tokens). Lo anterior al 24/12 pasa a `docs/bitacora.md`, sin tocar una
   letra; quedan el estado de hoy y un índice. Es lo que más plan ahorra de toda la noche.
2. **`app.py` reparte por tabla**: `PARTES = {"mods": "app_mods", "ficha": "app_mods", "buscar": "app_mods", "traer": "app_mods", "maquinas": "app_maquinas", "hoy": "app_vida", "notas":
   "app_vida", "semana": "app_vida"}`, con `importlib` y las mismas firmas: `get(m, que, q)`, `post(mid, que, p, log)` y `LIBRES` (lo que puede el que no es dueño). Así nadie más
   toca `app.py`.
3. **Textos de globitos nuevos, cada uno en su archivo** (`web/cosas-<parte>.json`): `casa.js` los suma a `App.op.cosas` y `opciones.py` los verifica igual. `opciones.json` queda sólo para T.
4. **`tienda/turno.py`**: `python tienda/turno.py <comando…>` toma un candado de archivo, espera si hay otra prueba y la nombra. Hoy dos sesiones se pisaron el puerto 8781 aunque
   las dos sabían la regla: la regla no alcanzó, hace falta el mecanismo. Probarlo con dos a la vez.
5. **`probar_app.py --servir --puerto N`** y `capturar.py --casa`: V con 8792, M con 8794, C con 8791; así cada una mira sus páginas sin esperar.
6. **Dos arreglos chicos que se vieron en las fotos** (22:00): con el server apagado, «al prender el server» se repite en cada renglón y ya lo dice el cartel de arriba: se esconde la
   columna; y «cuadros: sin medir» sale cuatro veces: va una sola vez, abajo.
7. **La barra «Difícil» miente**: conejito tiene tres mods de jefes y monstruos y dice «casi nada», porque lo que ayuda se le resta. Son dos cosas distintas: queda
   **«Peligroso»** (lo que suman los monstruos) y **«Te ayuda»** (lo que facilita). `aspectos.py`, `aspectos.json` y un renglón en `barras`. Cuidado con L1-45 y L1-46, que calibran los combos.

**Reglas para todas**, y van en cada encargo:
- `HANDOFF.md`, `ESTADO_ACTUAL.md`, `docs/10-requisitos.md` y las lecciones los escribe **sólo C** (y R los requisitos). La puerta obliga a releerlos a todas las demás cada vez que cambian,
  y niega la llamada en curso: hoy eso obligó a escribir de nuevo cuatro archivos. Por lo mismo, **antes de un `Write` grande, una llamada chica**.
- El que necesita algo de un archivo ajeno se lo pide a C por mensaje; no lo toca.
- `git commit -- <sus archivos>`, nunca `add -A`. Hay cambios sin commitear que no son nuestros.
- La Casa viva de la note lee esta carpeta cuando se reinicia: **ningún `.py` queda roto entre una llamada y la otra**.
- Una ventana de prueba se abre en la pantalla de Fran: avisar en un renglón antes.
- Cortar al 50 % del contexto con el retome, y `get_usage` en cada hito: pasado el 88 % de las 5 horas, guardar y parar.

## 4. Máquinas (L1-75, L1-76, L1-77, L1-61, L1-16)

**Del lado del programa** (`Atender` en `Lanzador.cs`, que ya corre fuera de la ventana):
- `Semaforo()` pasa a devolver una lista `{id, luz, texto, boton}`; `SemaforoATexto()` arma de ahí sus renglones `VERDE:` / `AVISO:` / `ROJO:`. **Los textos se reescriben con acentos y sin
  «la Casa» ni «Prism»** (salvo en Cuentas): hoy en Jugar se lee «falta el Java 21 de Prism: abri Prism una vez». `probar_semaforo.py` y `probar_previo.py` los buscan: cambian juntos.
- Pedidos nuevos: `maquina` (chequeos, placa, memoria y disco libres, avisos, dónde abrirlo, si a esta PC le falta su parte o Drive), `arreglar` con el `id`, `pasar`, `casa-pc`, `drive`. Los dos
  del medio existían: `git show 009cfef5:proyectos/ingenieria/minecraft-amigos/tienda/lanzador/Lanzador.cs`, funciones `Pasar` e `InstalarCasaPC`; Drive, `paquete/conectar-drive-pc.ps1`.
- **La ventana nueva contra una Casa vieja** (la de la PC hasta que se reinicie, con la note apagada): `/api/mundos` no trae `duenios`. La mitad de Jugar anda igual y las demás pestañas dicen por
  qué no están, en vez de un 404. Es el caso de Male esta noche: se prueba.
- Barra de título del color del mundo: `DwmSetWindowAttribute` 20 (oscura) y 35 (color, Windows 11). Hoy es blanca sobre una app oscura.

**Del lado de la Casa** (`app_maquinas.py`): dónde está el mundo y cómo va en Drive (ya vienen en `/api/mundos`), `app.compus()` (escrita, sin usar) sólo para el dueño, y el paquete para otra
compu. **Qué le falta a cada compu para estar al día**, dicho en un renglón por compu (Fran: «que necesitamos de los otros dispositivos para poner todo al dia»). Hoy hay dos armadores, `armar-kit-casa.ps1` (con Vegeta) y `armar-kit-conejito.py` (con los assets de 1.21.1): el de la app no necesita llevar mundos, porque el programa crea la
instancia y baja los mods al primer JUGAR. Lleva el id de ZeroTier: no va al repo ni a Drive (R-02).

**Hecho cuando** cada renglón de `28` §7 se hace desde la ventana (`capturar.Ventana`), con su efecto mirado, y el que no es dueño ve sólo lo suyo.

## 5. Lo que le da vida: ideas elegidas, en este orden

Se hacen sin preguntar porque son de la app, no tocan el mundo y se sacan borrando su archivo.

| Idea | Exactamente | De dónde sale el dato | Cómo se saca |
|---|---|---|---|
| **1. Navidad** | del 8/12 al 6/1 nieva en la cara del mundo y los animales llevan gorrito; fuegos artificiales el 31 y el 1. Queda armado para otras fechas (14/2, 31/10, un cumpleaños) | la fecha de la compu; dibujo propio en `caras.js` | una constante |
| **2. «¿Qué hacemos hoy?»** | tres propuestas en Jugar de cosas que **todavía no hicieron**, de los mods de ese mundo: un jefe, un lugar, una cría, una comida. Dice qué buscar, **nunca dónde**: eso se gana. Las mismas para los dos ese día; «Otra» cambia una | logros sin hacer de los mods (`advancements/` del mundo contra los de cada `.jar`), `fichas.de_mundo` y su «cómo se empieza» | su bloque en `jugar.html` |
| **3. Desde el celular** | una página simple, `celu.html`: quién está adentro, Prender y Apagar (con confirmación si echa a alguien). Es lo que hoy le hizo falta: se iba y tuvo que pedirle a una sesión que dejara conejito prendido para Male | lo mismo que usa la ventana: `/api/mundos` y `/api/server/<id>/prender` y `/apagar`. En el wifi de casa anda sin nada; de afuera, con la app de ZeroTier en el celu, que la instala y la autoriza Fran: se le dejan los pasos | borrar la página |
| **4. Notitas** | dejarle un mensaje a uno o a todos, hasta 280 letras, con fecha opcional («abrir el 14 de febrero»). Aparece al abrir la app; el que la dejó ve que la leyeron | nuevo. Hay dos Casas: cada nota y cada «leída» es un hecho con id que no se edita, y las Casas se pasan las que les faltan. Así nunca se pisan | borrar `notas/` |
| **5. Esta semana** | «Male caminó 14 km, Fran se murió 3 veces, los dos pisaron la Luna»: la diferencia contra hace siete días, en criollo y con humor | `stats/` del mundo. **Hay historia desde el 6/12**: está en los respaldos de conejito | su bloque |
| **6. Hace un mes** | una foto del álbum de otro día | el álbum | su bloque |
| **7. Mapa del mundo** (prueba corta primero) | el mapa en 3D adentro de la app, hecho **con el server apagado**, así no le pesa a nadie | BlueMap en modo suelto: lee la carpeta del mundo y la de mods, pide Java 21 ([wiki](https://bluemap.bluecolored.de/wiki/getting-started/Installation.html)). Medir antes: cuánto tarda, cuánto pesa y si los bloques de los mods se ven. Si no, se descarta y se anota | borrar su carpeta |

El que no es dueño ve y usa todas. Las frases, en criollo y con humor, sin cargar a nadie.

**Anotadas, sin hacer:** hablar por cercanía (Simple Voice Chat tiene versión para 1.21.1, pero abre un puerto y Windows pide permiso en cada compu); la cabeza con la skin de cada uno;
decir dónde quedó tu tumba (es una ayuda regalada).

## 6. Textos con fuente

Las 43 opciones y los 57 botones los escribí de memoria. **Cada afirmación se comprueba; se corrige sólo la que esté mal**, sin pasar de 150 letras, de vos, con `Edit` (el archivo está
formateado a mano: nada de volcarlo con `json.dump`).

1. Una tabla en `docs/31-textos-con-fuente.md`: id, qué afirma, fuente, `bien` / `mal` / `no se pudo`.
2. Fuente, en este orden: el texto oficial (`web/juego_es.json`); **el código del juego de esta versión**, que NeoForge trae con los nombres de verdad
   (`MinecraftServer\tienda\neoforge\libraries\net\minecraft\server\`, con `javap -c -p` del JDK 21: qué clases leen cada regla); la wiki, con el navegador del panel (a `curl` lo frena); foros.
3. Primero lo que dice que algo **se pierde** o **deja de andar**: `mobGriefing` y los aldeanos, dormir y las otras dimensiones, el fuego, la lluvia y los cultivos, saqueos, fantasmas.
4. Al final, `python tienda/opciones.py` en verde.

## 7. Publicar

**Antes, siempre:** nadie adentro en `127.0.0.1:8765/api/mundos` ni en `10.147.20.3:8765/api/mundos`. Compilar en `tienda/lanzador/` publica: el programa de cada compu se cambia solo.
Publicar no apaga ningún server; reiniciar una Casa con un server suyo prendido, sí lo deja sin consola: no se hace.

1. **Vuelta atrás, probada antes:** guardar el `.exe` publicado y su código. La versión sólo sube, así que volver es **compilar el código viejo de nuevo**, no copiar el archivo viejo.
2. Las pruebas de `28` §8 por `turno.py`, y **`probar_relevo.py` entera**: `mundos.py` cambió y nunca se terminó de correr. En segundo plano y sin nada pesado al lado.
   `datos/contrato.json` necesita los campos nuevos. `probar_jugar.py` espera a conejito prendido **en la note** (leído en su código): hoy está en la PC.
3. **Primera etapa:** `mods.html` es un puente a la página de hoy, y `ajustes.html` lleva a `mundo.html`. Pasarle `quien` a la página de hoy, y recién entonces que `/api/armar`,
   `/api/mundos/<id>/volver` y `/reglas` pidan dueño (con `operar.py` mandándolo): sin eso, el que no es dueño se saltea el freno.
4. Reiniciar la Casa de la note. La de la PC (`mc-casa-pc`), sólo con conejito apagado; si Male está jugando, queda anotado y no se fuerza.
5. Mirar el instalado: el SHA-1 del `.exe`, foto, y cómo lo ve uno que no es dueño. En la notebook de Male, si está prendida (alias en la memoria `notebook-de-male`).

**Lista de cierre** (sumada el 24/12 a la noche, con lo que Fran le había dicho a la sesión que habló primero con él):
- **`duenios` en el `casa.json` de la note y en el de la PC.** Hoy no está escrito en ninguno y la Casa usa «fran» por defecto (`app.duenios()`).
- **Un texto que miente, antes de publicar** (visto a las 22:00 por dos sesiones en la Casa de la PC): con el server prendido, `/api/mundos` dice «Guardando el mundo en Drive: no apagues la PC», y no
  está guardando nada: la subida arranca al apagar el server. Sale de `relevo.como_va` (fase «pendiente»). Con el mundo en uso tiene que decir «Se guarda en Drive cuando apagues el server», con su caso
  en `probar_relevo.py`. **No se toca `relevo.py` mientras corre esa prueba.** `maquinas.html` muestra ese texto; la mitad de Jugar, con el server prendido, no.
- **El mapa en 3D (idea 7), en la segunda etapa.** Probado el 24/12 con BlueMap 5.16 sobre una copia (la 5.17 pide Java 25); Fran aceptó los términos de Mojang. Leer los 111 mods, 46 a 69 s; 512 × 512 bloques, 63 s y 24 MB; el mundo
  entero, 3 a 5 horas calculadas; sólo lo pisado, unos 6 min y 105 MB **sin medir**. Va con tres condiciones: sólo lo que ya pisaron (`render-mask`; `min-inhabited-time` solo no alcanza), cuevas y minerales tapados **antes** de que se vea en la
  app (`remove-caves-below-y`), y dibujado con el server apagado. Con `metrics: false` y sin su servidor web, que atiende a toda la red. Se saca borrando su carpeta. El código está en `tienda/mapa.py` y no aparece hasta que exista `MinecraftServer/tienda/mapa/bluemap.jar`. Falta engancharlo en `do_GET` de `tienda.py`, antes de `return super().do_GET()`: si la ruta empieza con `/mapa/`, `import mapa` y `return mapa.servir(self)`. **Medido por `mc-vida` (e27add08):** 109 s la primera vez, 42 s si no cambió nada, 38 MB, 3489 pedazos pisados de 159 201; se ve cobre y carbón de barrancos a cielo abierto, ni diamante ni redstone. Fran le dijo a esa sesión «Sí, metelo». Para prenderlo: enganche, reiniciar la Casa de la note, y renombrar `bluemap.jar.apagado` a `bluemap.jar`; se apaga al revés. Falta mirar el botón «Ver» en la ventana.
- **Guía para agregarle cosas a la app**, una página en `tienda/LEEME.md`, en la segunda etapa: cómo se suma una opción, un botón con su explicación, una pestaña y un mod. Fran: «preparalo para
  recibir nuevos pedidos, quiero una arquitectura modular que me sirva integrar facil». La arquitectura son los contratos de §3; falta contarla.
- **Si algo aprieta, funcional antes que lindo.** Fran: «varias pestanias todo organizado, principalmente funcional».
- **El aviso final, claro y aparte.** Fran: «decime al final de todo cuando este todo hecho». Los informes del medio, de un renglón, sin que parezcan el final.

## 8. Lo que sigue siendo de Fran

- **La prueba que cierra la fase la hacen él y Male, no una sesión** (`PDP.md` §4), con todo publicado: Fran, solo, crea un mundo desde la app, le suma un mod y toca «Probar y poner en el mundo»;
  después entran los dos, cada uno desde su compu, con un doble clic. Si algo los frena, lo que dice la pantalla es lo que hay que arreglar.

- Ningún mod nuevo entra al **conejito de verdad** sin que él lo elija: sacarlo después borra lo que hayan hecho con él.
- En la PC, `herramientas/pc-siempre-prendida.ps1 -Aplicar` pide su clic de administrador: hasta entonces Windows la puede reiniciar solo.
- Borrar algo para siempre, y las cuentas de cada uno.

## 9. Mods (`28` §4 y §5)

- **De dónde sale:** `tienda.catalogo()` ya da cartas, fotos, peso, choques y combinaciones con su receta; `aspectos.de_carta()` da lo que aporta, los «ojo» y si facilita; `contarBarras()` de `casa.js`
  hace las barras en vivo con la marca de antes. Falta la prueba que compara esa cuenta con `aspectos.puntajes`.
- **La ficha se pide al abrirla**, no las 110 juntas: `fichas.de_mundo(las que tiene, candidatas=[esa], mundo=mid)`. Medir cuánto tarda; si las 110 entran en segundos, el veredicto va en cada carta.
- **«Traer»** baja el archivo exacto (`sha1` del candidato, o `modrinth.mejor_version`), con sus dependencias, y lo anota en `datos/traidas.json` (`proyectos`, `versiones`, `cartas`), que `armar.cargar()` suma al
  leer; `aspectos.cargar()` tiene que usar lo mismo. `curado.json` está escrito a mano y no se vuelca. Los candidatos de CurseForge piden la clave de `MinecraftServer\tienda\curseforge-clave.txt`.
- **Sacar** uno que otro necesita lo dice antes. **Probar y poner** es `/api/armar` más `/api/estado`, como hoy, con `quien`.
- **`?mundo=nuevo`**: `casa.js` cae en el primer mundo si no lo conoce; la página lo tiene que distinguir. Nombre, cara, combinación o de cero.
- El que no es dueño: sólo «En este mundo» y las fichas.

## 10. Plan y máquina, medidos

A las 21:55: 5 horas al 23 % (se renueva 02:20), semana al 15 % (01:00). Abrir una sesión cuesta entre 4 y 5 puntos antes de que haga nada. La note anda a batería y en otra casa: si se cierra la
tapa, las sesiones paran, así que se sube cada paso terminado. Hay otra sesión con los juegos de Friv en la misma carpeta y el mismo plan: no se toca nada de `juegos-casa`.
