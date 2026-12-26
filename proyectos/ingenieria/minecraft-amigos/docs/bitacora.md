# Bitácora — minecraft-amigos

Lo que decía `ESTADO_ACTUAL.md` hasta el 24/12/2026, sin tocar una letra (mudado el 24 y el 26/12). Se busca acá cómo se llegó a
algo o qué ya se probó y falló; no se lee al abrir. Lo de hoy está en `ESTADO_ACTUAL.md`.

**2026-12-24 22:15 — La app nueva: cuatro pestañas de cinco hechas y probadas en juguete, sin publicar a esa hora (L0-23, L1-75, L1-76, L1-77, L1-61, L1-58).** Lo que usan todos sigue siendo `FFE7B0E932`.
- **Máquinas, confirmado en la ventana de prueba** (`probar_maquinas.py`, 11 de 11): cada chequeo con su botón, dónde se abre el mundo, qué le falta a cada compu, y el paquete para una compu nueva (117 MB, se baja de una dirección que vence al día; antes 593 MB).
- **La ventana nueva contra la Casa vieja de la PC, confirmado:** el mundo, su estado y JUGAR andan; donde iría la página dice por qué no está. Es el caso de Male con la note apagada.
- **«Difícil» se partió en «Peligroso» y «Te ayuda»:** conejito ya no dice «casi nada» con tres mods de jefes. **Navidad** (nieve, gorritos): hecha.
- **Sin medir:** los botones «Que esta PC también abra los mundos» y «Conectar Drive» en la PC (ya los tiene puestos), y el paquete instalado en una compu de verdad.
- **Sin correr entera desde que cambió `mundos.py`:** `probar_relevo.py`. Sin eso no se publica.

**2026-12-24 18:05 — Que la PC no se apague sola mientras hostea conejito (pedido de Fran; L1-16, L1-58): a medias.**
- **Medido en la PC:** el plan activo (Alto rendimiento) ya tiene suspender e hibernar en «nunca». Los otros dos planes suspenden a los 15 min.
- **Sin aplicar:** `herramientas/pc-siempre-prendida.ps1 -Aplicar` (los tres planes en «nunca», y Windows Update sin reiniciar con la sesión abierta).
  La ventana de administrador se canceló o venció. Hay 10 actualizaciones pendientes, entre ellas Windows 26H2, y el horario activo es de 11 a 5: hoy
  puede reiniciarse entre las 5 y las 11. El script sin argumentos da ROJO (6 cosas): visto. El VERDE, sin ver.
- **Lo que ningún ajuste tapa:** 18 cortes en seco en 30 días (evento 41; 17 sin código de pantalla azul), el último hoy 14:23. Causa por corte sin separar
  (luz, zapatilla, fuente de 600 W: `juegos-casa/docs/pc-ficha.md` §3). La Casa vuelve sola con la máquina; el server no: lo prende JUGAR.
- **El cuidador** apaga el server guardando a los 20 min sin nadie (`operar.py`, `CASA_APAGAR_VACIO_MIN`). No se tocó: cambiarlo pide reiniciar `mc-casa-pc`.

**2026-12-24 17:55 — Entrar desde la note a conejito prendido en la PC, con el juego de verdad: anda (L1-59, L1-55, L1-57).**
- **Confirmado:** JUGAR en el programa de Fran (el viejo, `3BA9DDD315`, abierto desde las 15:50) lo metió en 106 s; la PC ve `fran` adentro y el juego está conectado a 10.147.20.3:25570.
- **Confirmado:** con él adentro, a la Casa de la note se le pidió prenderlo ahí: contestó «ya estaba prendido en la PC» y no abrió nada. Turno 8 en la PC, 7 en la note.
- **Sin medir:** la notebook de Male, y entrar con la note apagada.

**2026-12-24 17:15 — El programa nuevo está PUBLICADO, y conejito y Apretundo quedaron sin lo que ayudaba gratis (L1-36, L1-03, L1-49, L0-03).**
- **Programa** `FFE7B0E932` (versión 202612241954; antes `3BA9DDD315`, guardado en `MinecraftServer\lanzador\publicados`). La PC ya lo tiene para servirlo con la note
  apagada. **Confirmado en juguete:** el programa viejo de Male se cambia solo y queda con los mods de hoy (`probar_actualizar.py` 6 de 6). **Sin medir:** en su
  notebook de verdad.
- **Salieron de los dos mundos** FallingTree, Carry On y RightClickHarvest (Fran: «no quiero mas cosas que ayuden o hagan facil la experiencia»). Pruebas de server y de
  juego en verde (123 s y 238 s), los dos mundos abrieron y se apagaron guardando; conejito 111 mods, Apretundo 237. Respaldos `conejito\20261224-170221` y
  `apretundo\20261224-170739`. **Vein Mining se queda:** «te lo tenes que ganar». Antes de sacar nada se buscó en los dos mundos enteros (823 archivos de mapa y los
  jugadores): de los tres no había nada guardado.
- **Lo que facilita está clasificado** mod por mod en `datos/ayudas.json` (regalado o ganado, y cómo); baja la barra Difícil, más si es regalado. Cada ayuda tiene su carta.
- **Shaders y texturas, los mismos en todas las compus** (L1-66, L1-67): salen de `MinecraftServer\tienda\estilos` (6 y 6), llegan solos y ninguno viene prendido. El botón
  «Compartir» ya no existe. Quedaron afuera los que no son para 1.21.1 y Dramatic Skys, que sin un mod de cielos no hace nada.
- **Hueco de Drive, encontrado y arreglado (L1-58, L1-55):** si el mundo cambiaba de manos sin internet y después una subida se cortaba, la limpieza borraba la versión que Drive
  todavía marcaba como válida, segundos antes de anotar la nueva. No se perdía el mundo (lo tenía la máquina), pero Drive quedaba señalando algo incompleto. Lo encontró el
  azar con semilla 3; `probar_relevo.limpieza` lo repite siempre, con su rotura en rojo.
- **Fichas, guía y línea de progreso:** hechas (4f4aa848). **La app nueva:** en fabricación (`docs/28` y `docs/29`), en la sesión «la app nueva, linda y clara».

**2026-12-24 16:25 — conejito se abrió en la PC DE VERDAD con la Casa de la note apagada (L1-58, L1-56, L1-61), con la llave propia de Google.**
- **Confirmado:** note apagada 16:08:53 → la PC lo tomó de Drive y lo prendió en 33 s (20 de server); desde la note contestó el saludo de
  Minecraft 1.21.1 por ZeroTier; al apagarlo quedó en Drive en 32 s. Después, **PC, Drive y note iguales por SHA-1: 1513 de 1513**.
- **Llave propia** (`tienda/llave.py`): proyecto «Minecraft Casa» de Fran, app en producción, permiso `drive.file`. La carpeta nueva es «Mundos (llave
  propia)», adentro de `Minecraft/Mundos compartidos`, medida sólo de Fran antes y después de subir (1178 objetos). La copia vieja se borró con su
  sí, después de lo de arriba: `casa.json.antes-nube` y `casa.json.antes-llave-propia` ya no sirven para volver atrás.
- **Medido:** crear una carpeta adentro de otra que la llave no ve, anda. La subida entera (2,4 GB) tardó 4 min 20 s.
- `probar_jugar.py` 3 de 3.

**2026-12-24 15:35 — Drive como tercero ANDA con conejito de verdad (L1-58, L1-61), la PC tiene su Casa (L1-16) y la app se actualiza sola
(L1-03, L1-36). El programa nuevo, sin publicar.** Lo que sigue, en orden: `HANDOFF.md`.
- **Confirmado con conejito real:** 1171 archivos en Drive iguales por SHA-1; con la Casa de la note apagada lo abrió una PC de juguete (bajó
  162 MB, 101 s) y, con ésa apagada, lo abrió la note. El programa dijo «ya podés apagar la notebook». Un corte de red en el medio se retomó solo.
- **Confirmado contra el Drive real:** dos reclamos a la vez, 10 carreras, un solo ganador. Antes ganaban las dos: Drive hace dos carpetas con
  el mismo nombre.
- **Confirmado en juguete:** `probar_relevo.py` todo bien (2029 s) y las siete roturas en rojo; `probar_reglas.py` 12, `probar_ajustes.py` 10,
  `probar_actualizar.py` 6. Después se tocó `relevo.py` (pedido justo durante el guardado): repetir.
- **Confirmado en la PC real:** la Casa se ve desde la note, vuelve sola y arranca con la máquina sin que nadie entre.
- **Error, corregido (L1-62):** se subió a la carpeta `Minecraft`, que Fran tenía compartida con tres personas, sin medir el permiso
  antes. Se les sacó el acceso a las 15:27 y se midió: los 1197 objetos quedaron sólo de Fran.
- **Sin medir:** conejito prendido en la PC real, la PC entrando a Drive, y la app nueva en la notebook de Male.

**2026-12-24 13:20 — Prender y apagar desde Minecraft.exe, la página de mods adentro y el testigo note ↔ PC (L1-53 a L1-60;
requisitos v0.5).** Diseño e investigación: `docs/25-un-mundo-dos-casas.md`.
- **Server desde el programa, confirmado en la note:** «Prender server» en la vista principal prendió conejito en :25570 sin
  abrir el juego (13:04:36); lo puede tocar cualquiera desde su máquina y queda prendido al cerrar el programa.
- **Pestaña «Mods», confirmado:** la tienda corre adentro de la ventana (WebView2, embebido en el exe). Suma: cartas que
  chocan trabadas con el motivo, ícono del mundo nuevo, avance que sigue aunque se cierre. «Mundo nuevo» va ahí.
- **Un mundo, dos máquinas:** conejito tiene **un testigo**; sólo la máquina que lo tiene prende el server, y pasarlo es pasar
  el mundo verificado por SHA-1. `probar_relevo.py`: 21 casos bien (cortes de luz, respuestas perdidas, las dos a la vez) y 180
  pasos al azar con una sola historia; `--sabotaje`: las 3 roturas en rojo por su motivo. **Con el conejito real** y una «PC» de
  juguete instalada en la note con el instalador de verdad: ida 2,4 GB en 41 s con el server prendido incluido; vuelta 12 MB en 4 s.
- **Sin medir:** la PC de verdad y la notebook de Male (las dos apagadas hoy). El programa se actualiza solo al abrirlo; la
  PC además necesita un clic: Avanzado → «Que esta PC tambien abra los mundos» (Windows pide permiso una vez).
- **Sin cumplir, L1-58:** abrir en una con la otra **apagada** sin haber pasado el mundo antes. Pide guardar el testigo y la
  copia en el Drive privado de Fran: espera su sí. Hoy, sin eso, el programa se niega y dice cuál lo tiene.
- **JUGAR:** entra al server esté donde esté y pone el mundo visible en Multijugador. `probar_jugar.py` 3 de 3 con un Prism de
  mentira; con el juego de verdad, sin medir (Fran pidió no abrirlo).
- «Compartir mis shaders y texturas» (note): Photon de conejito ya viaja a las demás máquinas, sin prenderlo.
- **Defecto arreglado:** correr una copia de prueba del exe dejaba el comando previo de las instancias apuntando a esa copia.
- Respaldo en frío: `respaldos\conejito\diario-20261224-125952`. Exe publicado `3BA9DDD315…` (antes `D8B5E58CE7…`). La «PC» de
  juguete quedó en `tienda\apartados\prueba-casa-pc-20261224` (2,4 GB: se puede borrar).

**2026-12-23 16:35 — A Male se le cortó conejito: el wifi de la note, probable (L0-01, L1-12, L1-13).** 16:05:33, `male lost connection: Timed out`
tras 2 h. La PC va por cable. La note saltó de antena a las 16:05:10 y 16:05:20, y **38 veces entre las 14:35 y las 16:32** (evento 7003 de la placa
Intel AX201), con «Agresividad de itinerancia» en **5, Máximo**. Sin intervenir todavía: bajarla a 1 pide permiso de administrador y reinicia la placa
(corta la partida). Un cable de red en la note evita el problema entero. Encaja con el pico de ~1 s cada ~15 s medido desde la de Male.
- **Lista de Multijugador, hecho en la note y la PC:** «Mundo conejito» visible y primero (`herramientas/lista_servers.py`, copia en
  `servers.dat.antes-lista`). El juego lo tenía guardado como oculto porque se entra directo con `--server`. Pasa con todo mundo que abre el programa:
  falta que `Minecraft.exe` lo haga solo.
- **22:05, la notebook de Male al día con todo lo de hoy (L1-03, L1-04, L1-13):** 100 mods (faltaba Quick Skin), 115 skins y Photon v1.4, iguales por SHA-1 a
  la note, y conejito visible en su lista de Multijugador por la dirección de ZeroTier (anda fuera de casa). Semáforo suyo todo verde, la Casa por
  ZeroTier. Sin medir: entrar desde otra casa. Photon en su Iris Xe (sin placa de video) va a ir pesado: queda en la lista, sin activar.
  **22:06:50, `male joined the game` desde su notebook** por ZeroTier, abierto por la sesión, con fran adentro. **Después, 5 shaders más** en la suya, a
  mano y con el juego abierto (pedido de Fran): MakeUp UltraFast 9.6b, BSL 10.1.8, Complementary Reimagined y Unbound r5.10, Bliss 2.1.2, iguales por
  SHA-1. La note y la PC siguen sólo con Photon. Sin medir: cómo rinde cada uno en la Iris Xe.
- **18:18, 57 skins de creadoras más** (pedido de Fran), 115 en total, iguales por SHA-1 en la note y la PC, copiadas con los dos jugando y sin cortar
  la partida (los dos conectados desde las 16:28 y 16:32). 18 cuentas las dan las wikis de QSMP, TortillaLand y Hermitcraft; el resto, nombre y aspecto.
  El menú de Quick Skin 5.0.3 relee la carpeta solo mientras está abierto (leído en el jar: `pollLocalAssetFolder` en `tick`; el efecto, sin ver).
- **58 skins de youtubers** en la biblioteca de Quick Skin de las dos (`herramientas/skins_youtubers.py`; 17 cuentas según la wiki de QSMP, el resto por
  nombre y aspecto). El juego no registró errores al leerlas; verlas en el menú, sin medir.
- **Relanzados:** `fran joined the game` 16:28:46 (note) y `male joined the game` 16:32:42 (PC).

**2026-12-23 14:05 — Elegir la skin en conejito: carta `skins` (Quick Skin 5.0.3), publicada (L1-05, L1-06, L1-49).** Pedido de Fran. Server y
cliente de prueba en verde, 193 s en total, respaldo `respaldos\conejito\20261223-140039`. Se eligió contra Skin Restorer (sólo server, por
comandos y con la imagen subida a internet): Quick Skin tiene menú, toma un archivo local y no toca el nombre. Versión 5.0.3 y no la 5.1.0,
que tenía dos días y mueve objetos a un guardarropa. Al día en la note y la PC; la notebook de Male, al tocar JUGAR. **Sin medir:** que uno vea
la skin del otro. La PC tenía sólo la IP vieja de la note en `casa-red.txt`: puesta la de hoy; llega por ZeroTier y por el wifi.
**14:06, los dos adentro, confirmado:** `fran joined the game` (note, 14:06:26) y `male joined the game` (PC, 14:06:38), lanzados por la sesión con
`operar.py abrir` (no cuenta como el doble clic de cada uno que cierra la fase 3).
**Photon v1.4 en conejito** (pedido de Fran): copiado a `shaderpacks` de la note y de la PC, mismo SHA-1 que el catálogo. A mano: no está en el
pack del mundo (la carta `shaders` trae todos), así que otra máquina no lo recibe; la puesta al día no lo saca.

**2026-12-23 13:45 — La notebook de Male: se maneja por SSH y tiene conejito listo (L0-16, L1-04, L1-26, L1-36).** HP con i7-1255U, 16 GB,
Iris Xe. Usuario, direcciones y dispositivo de ZeroTier: fuera del repo (memoria `notebook-de-male`).
- **Hecho y medido:** Prism 9.4, Java 21, Minecraft 1.21.1 ya bajado (copiado de la note: 4652 archivos de 4652, 1,4 GB en 7 min), 99 de 99 mods
  por SHA-1 en 19,5 s, 6 GB, opciones livianas (visión 10, gráficos rápidos, 60 cuadros, castellano). Desde su máquina contestan la Casa y
  conejito (:25570, prendido por la Casa en 46 s, prioridad normal). ZeroTier 1.16.2 instalado y unido.
- **ZeroTier, confirmado 13:40** (la autorizó Fran): entra el SSH por ahí, y desde su máquina la Casa y :25570 contestan; su semáforo, todo verde
  salvo la cuenta, que creó Fran a las 13:47 (R-01).
- **Entró, confirmado: `male joined the game`, 13:51:00**, a los 77 s de abrirse el juego (primera vez en esa máquina). Mods al día sin bajar
  nada, 4,7 GB de juego, 4,6 GB libres en la suya, sin «Can't keep up» en el server. **Sin medir:** los FPS y los dos jugando a la vez.
- **Defecto del programa, arreglado y publicado (`D8B5E58CE7…`, antes `39F8637BFF…`):** buscaba la Casa por el nombre `MSI`; con IPv6 en el wifi,
  el nombre da primero dos IPv6 en las que la Casa no atiende y .NET espera 21 s por cada una (42,1 s contra 0,2 s por IP). Ahora un nombre se
  usa por sus IPv4. Confirmado en su máquina, viejo contra nuevo: «el mundo conejito ya no está» contra «el server de Mundo conejito contesta».
- **Defecto de `conectar-remoto.ps1`, arreglado:** el MSI de OpenSSH crea su propia regla de firewall (perfil Privado, desde cualquiera) y el
  script sólo apagaba la de Windows por nombre. Ahora las apaga por puerto. En la de Male quedó cerrada; **en la de Agus, sin revisar** (se instaló
  el 15/12 con el script viejo; igual pide llave, sin contraseñas).
- **Su wifi:** mediana 4 ms contra la note, con un pico suelto de 0,7 a 1,5 s cada ~15 s (también contra el router). El ahorro de energía de la
  placa ya estaba apagado: no es eso. Si se nota jugando, es lo próximo a mirar.
- Kit para otra máquina con un mundo vivo: `paquete/armar-kit-conejito.py` (en la note) y `paquete/instalar-conejito.ps1` (en la invitada).

**2026-12-17 10:21 — Conejito sin trabas, medido con los dos juegos reales (L1-14, L1-37, L1-26).** Dos causas, las dos confirmadas
(se intervino y se vio el efecto). Conejito quedó prendido en :25570.
- **1. La Casa le pasaba prioridad baja a TODO server que prendía (desde el 5/12).** La tarea `mc-casa` corría con la prioridad de
  fábrica del Programador (7): CPU, disco y memoria por debajo de lo normal, y eso se hereda. Con el juego abierto en la note, el
  server esperaba. Conejito real: prendía en 75-82 s y se trababa **7,7 y 10,4 s** al entrar el primer jugador; con prioridad normal,
  **44 s y 0 trabas** en la misma secuencia. Arreglo: tarea con `-Priority 4` (`casa-al-iniciar.ps1`, cuyo `-Probar` ahora da ROJO con la baja:
  visto) y `NORMAL_PRIORITY_CLASS` en `mundos.prender`. La Casa viva se corrigió sin reiniciarla (`diagnostico/prioridad.ps1 8765 -Normal`);
  el código nuevo lo carga al próximo inicio de sesión. **Vegeta y Apretundo se jugaban con esto:** es sospechoso (hipótesis, sin
  medir) de la congelada de 36,6 s de Vegeta del 16/12 al abrir los clientes.
- **2. Volar por mapa sin generar.** Copia, fran (note) y APRETIN1 (PC) explorando a la vez en direcciones opuestas:

  | Tramo | Como estaba | Con C2ME | Con el mapa generado antes |
  |---|---|---|---|
  | quietos / a caballo (12 bloques/s) | 20 TPS, 0 trabas | 20 TPS, 0 | 20 TPS, 0 |
  | salto a terreno lejano | traba de 5,2 s | 3,2 s | 0,12 s |
  | élitros (30 bloques/s) | **2,8 TPS, 15 trabas, peor 9,5 s** | 20 TPS, 0 | 20 TPS, peor 1,4 s |

  Elegido: **mapa generado de antemano**, sin C2ME (en NeoForge 1.21.1 es alfa y hay bloqueos reportados con otros mods; se usó sólo para
  generar, 26 → 75-147 pedazos por segundo). Instalado en el mundo real: superficie ±3000 bloques del inicio, Nether y End ±1000, Luna, Marte, Venus,
  Mercurio, Glacio y cinturón de asteroides ±500, órbita ±250. 201 mil pedazos, 13 MB → 1,9 GB. Respaldo `respaldos\conejito\20261217-092241`.
- **Verificación larga en la copia con ese mapa** (~20 min, dos corridas): superficie, Nether, End, Luna, Marte y los dos en dimensiones
  distintas, 20 TPS, respuesta mediana 16-38 ms, ningún aviso «Can't keep up».
- **Lo que queda:** un tirón suelto de ~1 s, la primera vez por encendido que se carga cierto pueblo o dungeon de un mod (el server convierte
  planos guardados en una versión vieja del juego; visto en la pila). `mixin.perf.dynamic_dfu=false` no lo mejora (1,12 contra 1,24 s): no se dejó.
- `allow-flight=true` en conejito y en `armar.py` para todo mundo vivo (a Agus lo echó de Vegeta por «floating too long»).
- **Límite:** fuera de esos radios, volando con élitros los dos, vuelve la traba. Se agranda con `pregenerar_todo.py` + `instalar_mapa.py`.

**2026-12-16 01:08 — Vegeta vuelto a como estaba antes de jugar esta noche, por decisión de Fran (L1-38).** Se puso
`tienda/respaldos/vegeta/20261215-antes-c2me/mundo`: copiado el 15/12 a las 19:36, su último guardado es del 6/12 a las 15:03 (nadie
entró en el medio). 11339 de 11339 archivos. fran: vivo, 32 objetos, en -4681 229 -508, con la vida llevada de 4,7 a 20 a mano. Se deshizo lo
de esta noche: ~35 min de deadshot1234 y el personaje de SScarecrow (0,7 h). **El mundo de esta noche quedó entero** en
`tienda/respaldos/vegeta/20261216-0106-antes-de-volver`. Siguen puestos los arreglos (Glares, True Ending, `allow-flight`, comandos, JFR).

**2026-12-16 01:00 — Vegeta reiniciado con los arreglos; una congelada de 36,6 s al volver a entrar (L1-14, L1-37).** Reinicio por la Casa
de 00:50 a 00:51:51, respaldo `tienda\respaldos\vegeta\20261216-0050-antes-glare`. Confirmado en disco y en el proceso: Glares apagados, `allow-flight=true`,
`ops.json` conservado, JFR «caja» corriendo. Sin medir: Glares en 0, los comandos en el juego y cuánto alivia. Abrí los tres clientes casi juntos (el de
la note comparte máquina con el server): de 00:55:36 a 00:56:13 el server se congeló y salieron deadshot1234 y SScarecrow. En la grabación
(`diagnostico\vegeta-20261216-0057.jfr`) el hilo espera pedazos del mapa, parte pedidos por `StructureStatusUpdater` de FrozenLib (sólo 8 muestras):
**probable** FrozenLib más la carga de abrir los clientes. Después, trabas de 7,2, 2,1 y 2,2 s con fran solo.
**La muerte de fran fue antes del reinicio:** 00:40:20, flecha de esqueleto; tumba en -4722 257 -468 con 31 objetos y 1740 de experiencia, no vence.

**2026-12-16 00:40 — Vegeta con los tres adentro, medido en vivo; el reinicio quedó armado y SIN correr (L1-14, L1-37).** Entraron
fran, SScarecrow (PC) y deadshot1234 a las 00:07. Trabas reales: 12,8 s a las 00:17 y cinco de 2,0 a 2,6 s entre 00:27 y 00:29. La de
13,4 s de las 00:31 coincide con el arranque de la grabación JFR: probable efecto de medir, no se cuenta. En régimen (3 min): sin trabas,
pausas de memoria de 76 ms como mucho, procesador de la note al 18 %. Hilo del server: bichos ~41 %, aparición de bichos 18 %, funciones
de datapack 14 %, Glares 6 % (30 salvajes, 15 al lado de la base). **deadshot1234 salió expulsado a las 00:35:34 por «floating too long».**
**Armado y probado en copia:** `herramientas/vegeta-reinicio-2026-12-16.ps1` (Glares apagados, True Ending sólo con alguien en el End,
`allow-flight=true`, JFR desde el arranque; `ops.json` ya escrito). No saca mods. Las trabas reales no quedaron grabadas: su causa de
hoy está sin medir.

**2026-12-15 noche — Kit de máquina invitada rearmado con Prism 9.4 para la notebook nueva de Agus (L0-16, L1-04).** La note
estaba en otra red (no la de casa): el kit del 5/12 llevaba la IP vieja en `casa-red.txt`, así que **el kit se rearma cada vez que
la note cambia de red** (`paquete\armar-kit-casa.ps1 -Servir`, 593 MB). Ahora trae el zip oficial de Prism 9.4 (GitHub) y lo instala
sin permisos de administrador; winget queda de respaldo (instala la última, que es otra). Probado bajándolo por la IP de la red e
instalándolo en una carpeta de juguete: SHA-1 igual, Prism 9.4.0.0, Java, 149 mods, los dos accesos. Vegeta prendido por la Casa (80 s),
contesta por la red y por ZeroTier. **Confirmado en la máquina de Agus** (Vivobook, i5-1240P, Iris Xe, 16 GB; lo instaló Fran): kit, Prism 9.4, ZeroTier y `deadshot1234 joined the
game` a las 23:10:36. **Entrada por SSH** con su permiso (`paquete\conectar-remoto.ps1`, servido por `servir-remoto.ps1`): solo llave, solo
desde la note; se saca con `-Sacar`. `Add-WindowsCapability` no terminó en más de 10 min: ahora instala el MSI de OpenSSH firmado por Microsoft.
**Su Vegeta, liviana** (sin placa de video): shaders apagados, Faithful 32x con cielos, cultivos y animaciones, visión 10, hojas y clima
rápidos, 5 GB, más BadOptimizations 3.0.1 y ScalableLux 0.1.2 (solo cliente, solo ahí: van a mano, no están en `agregar.txt`). Lo de antes, en
`antes-liviano-20261215` de su instancia. Medido: menú sin errores ni excepciones. **Sin medir:** los FPS en el mundo. **Riesgo:** con
Rave, Discord, ChatGPT y Spotify abiertos le quedaba 1,1 GB libre y el menú tardó 191 s. Falta Kevin (PC, usuario de Windows Fran).

**2026-12-15 19:45 — Vegeta: la causa del atraso al explorar, CONFIRMADA y arreglada en el server (L1-14, L1-37).** Pedido
de Fran: que nadie quede 10 s atrás, que no se congelen los bichos ni los ítems. Medido sobre una copia del server
(`diagnostico\vegeta-copia`, :25572) con los dos clientes reales (fran en la note, APRETIN1 en la PC):
- **No es la red ni mods distintos.** Server, note y PC iguales por SHA-1 (127 / 150 / 150); ping de 2 a 4 ms; sin errores de
  desfase entre mods en los registros de las partidas. Quietos: 20 TPS y respuesta de 31 ms.
- **Es el mapa nuevo.** El server genera **6,7 pedazos por segundo** y con visión 16 un jugador corriendo pide ~11,5: lo
  alcanza. Ahí el hilo del server espera (9 de 15 pilas en `StructureStatusUpdater` de FrozenLib, que pregunta en cada
  tic en qué estructura está el jugador; 6 en la lectura del fluido en los ojos). Lo lento es el sorteo de estructuras
  (Lithostitched, Moog's, Repurposed Structures), que va en un solo hilo. Al saltar a terreno nuevo: **33,2 s congelado** y fran expulsado.
- **Arreglo:** C2ME 0.3.1.3.0 (versión estable para 1.21.4, SHA-1 `C9E97230…`) **sólo en el server** —los clientes no cambian— y
  `view-distance` 16 → 12. Generación: **35,5 pedazos por segundo (5,3 veces)**, 0 errores en 1681 pedazos.
- **Después, con los dos clientes:** salto de golpe a terreno virgen y 70 s a 12 bloques por segundo (caballo): trabas de **8,3 s y 5,1 s**
  en los primeros 30 s, peor respuesta 10,1 s (antes 33,2 s y expulsión), nadie expulsado, y **los 40 s siguientes sin trabas de más de 1,5 s** (16,2 TPS de media
  en la fase, respuesta mediana 26 ms, 4225 pedazos generados). Mejora confirmada; **no es cero**: el salto de golpe sigue trabando.
- **Corrige el 6/12:** «0 trabas» se midió quietos, sin explorar. El arreglo de ese día vale para quietos.
- Respaldo previo: `tienda\respaldos\vegeta\20261215-antes-c2me` (mundo entero y `server.properties`). Volver atrás: sacar el jar de
  `agus-1.21.4\mods` y poner `view-distance=16`. R-05 (lista congelada): entra por el pedido de Fran; no agrega contenido.
- Falta: que Fran y el amigo jueguen explorando; pregenerar los alrededores (Chunky ya está) si se quiere margen para elytra.

**2026-12-06 17:05 — Enemigos de otros tipos en Apretundo y Conejito (L0-03, L1-14, L1-37).** Pedido de Fran: «agrega
enemigos de otros tipos pero con el criterio que te pedi» (combate realista, jefes opcionales con botín, poder escapar,
nada de sustos ni del bicho que mata de un golpe a través de las paredes). Tres cartas nuevas en `tienda/datos/curado.json`
(familia jefes, cada una se apaga sola): **`bosses-rise`** (Bosses'Rise 2.1.2: cinco jefes Souls en su arena, botín propio;
se pelea si uno entra), **`born-in-chaos`** (Born in Chaos 1.7.6: enemigos de fantasía oscura con táctica propia, un jefe,
armas), **`mitologia`** (Mobs of Mythology 3.1.0, trae SmartBrainLib). Descartados: ArPhEx (terror de fobias, beta: el
riesgo de repetir los sustos), Champions (port no oficial «en pruebas limitadas»), Zombie Awareness (zombis que te rastrean
a través de todo). `verificar_cartas.py`: 104 cartas VERDE. Publicado por la tienda: **Apretundo 241 mods** (tick de prueba
mediana 4,4 ms, respaldo `respaldos\apretundo\20261206-161409`) y **Conejito 114 mods** (0,4 ms). **Medido con
`medir_mundo.py`, fran solo, creativo, 10 min: Conejito 0 trabas, Apretundo 0 trabas.** Confirmado. De paso: la sacada de
hámsters de Conejito que había lanzado la sesión anterior quedó publicada (17 cartas, 16:08). Al cerrar: servers, clientes y
Prism cerrados en la note; la PC sin nada de Minecraft abierto (no se abrió nada ahí: Joaqui estudiaba); la Casa prendida.

**2026-12-06 15:20 — Vegeta ARREGLADO, Conejito revisado (L1-14, L1-37).** Vegeta, con JFR leído con
`herramientas/diagnostico/jfr_inclusivo.py`: 20 % del server en la aparición natural de bichos, 12 % en funciones de
datapack (Deeper Dark recorre todas las entidades ~100 veces; además battle_towers, true_ending y carnivorous_plant
tienen funciones de tick), 35 % en entidades. Hecho: `simulation-distance` 8 → 6 y Deeper Dark con jugadores fuera de
su dimensión cada 40 ticks en vez de 10 (`world\datapacks\vegeta-optimizacion\...\tick.mcfunction`, respaldo
`.antes-2026-12-06`); la distancia de visión ya estaba en 16. **Medido con `medir_mundo.py` (creativo, nadie ajeno):**
1 jugador, 10 min, 0 trabas (309 entidades); **2 jugadores (fran y APRETIN1), 10 min, 0 trabas** (583 entidades).
Antes, con 2 jugadores: 7 trabas en 5 min, la peor de 15,8 s. Confirmado; qué pesó más, sin separar.
**Conejito** (nunca medido): 1 jugador, 10 min, 0 trabas (210 entidades); sin Glares, aparición del Glare apagada
igual (`server-conejito\config\friendsandfoes.json`, respaldo). Los tres servers quedaron apagados y guardados.

**2026-12-06 13:45 — El atraso: CAUSA REAL y Apretundo ARREGLADO (L1-14, L1-37). Corrige el bloque de abajo:**
generar terreno traba (el cuelgue de 60 s es real), pero Fran sufría el atraso **quieto**. Con JFR (`jcmd JFR.start`,
reparto por mod: script en el HANDOFF), 3 min con fran adentro: entidades 72 % del hilo del server; **Glare de Friends
and Foes 18 %**, Whispering Spirits 6 %, Wither Reincarnated 5 %, hámsters 3 %; la red del server 10 % (las
correcciones de posición: el «vuelvo a un punto cada 1-2 s»). Hecho: `operar.py publicar apretundo --sacar hamsters,
terror-ambiente,terror-criaturas,terror-zombis,terror-obsessed,terror-flores` (236 mods, pruebas en verde, respaldo
`respaldos\apretundo\20261206-131408`), `enableGlareSpawn: false` en `server\config\friendsandfoes.json` (respaldo
`.antes-2026-12-06`) y `kill @e[type=friendsandfoes:glare]`: **31 Glares** junto a los jugadores (no desaparecen
solos). **Medido después, 10 min con APRETIN1 y fran adentro: 0 «Can't keep up», 20 TPS, tick mediano 19,6 ms
(máx. 96).** Confirmado (intervine y vi el efecto); qué pesó más entre los Glares y el terror, sin separar.
**Vegeta, medido 13:35-13:40 con deadshot1234 y fran:** 7 trabas, la peor 15,8 s; JFR: 96 % «otro» (no entidades),
Galosphere 6 %, Wild Wilder 4,6 %, Friends and Foes 3 %. Sin arreglar: falta mirar qué es ese «otro». **Costo:** los
dos personajes quedaron parados en la aldea de Vegeta y los saqueadores mataron aldeanos y el caballo de Agus. Desde
ahora las pruebas con jugadores van en pacífico.

**2026-12-06 — El atraso de 10 s de Fran en Apretundo (L1-14, L1-37): causa CONFIRMADA, arreglo en curso.**
- **No es la red.** 60 pings PC→note: red de casa 3 ms de media (máx. 25), ZeroTier 6 ms (máx. 48), 0 perdidos. La
  note sirve por Wi-Fi 5 GHz (señal 99 %, 300 Mb/s); la PC por cable de 1 Gb/s.
- **No es la memoria.** Registro de GC en la prueba: 95 pausas, la mayor 84 ms.
- **Es generar terreno nuevo.** Anoche (01:29-01:46, Fran y Agus adentro): 19 «Can't keep up», el peor 20 927 ms, uno
  cada ~20 s mientras caminaban. Hoy, con APRETIN1 llevado a terreno sin generar, el hilo del server esperó más de
  60 s un solo pedazo y el vigilante lo mató (`crash-2026-12-06_12.30.34-server.txt`): de 16 hilos de generación,
  uno trabajaba y 15 estaban ociosos. Mientras el server espera, el cliente queda congelado como si fuera la red.
- **El mundo es chico:** todo lo jugado está a menos de 1000 bloques del inicio (11 regiones, 44 MB).
- **Arreglo:** `operar.py pregenerar apretundo --radio 2000` (Chunky, 62 500 pedazos a ~33 por segundo, ~30 min).
- **Vegeta:** distancia de visión del server 32 → 16 (respaldo `server.properties.antes-2026-12-06`): con 32 cada
  jugador pedía ~4200 pedazos generados y mandados por el Wi-Fi de la note. El mod que lo hacía reventar
  (`sihywtcamd`, jar para 1.21.3) sólo estaba en el server (ya en `mods_fuera`); los clientes, el kit de Agus y
  `agregar.txt` no lo tienen. CorgiLib 6.0.0.3 (estable) ya estaba en server, note, PC y kit.
- **La Casa reescribe `user_jvm_args.txt`** al prender un mundo vivo (`armar.py` `preparar_server`): cualquier ajuste
  de Java a mano se pierde. No hizo falta tocarlo (la memoria no es la causa).

**2026-12-05 23:10 — Kit de máquina invitada en casa (la notebook de Agus; L0-16, L1-04): armado y servido.**
`paquete\armar-kit-casa.ps1 -Servir` deja un zip de 581 MB (exe publicado, Java 21 de Prism, Vegeta con 149 de 149
mods, ZeroTier) en `http://192.168.1.2:8790/Minecraft-casa.zip`; en la invitada, `INSTALAR.bat`. El instalador se probó
sobre una carpeta de juguete; en la máquina de Agus y desde otra máquina, sin medir. El pedido de mods de Vegeta
(combate, jefes, terror bien hecho; sacar hámsters y el terror de Apretundo y Conejito) quedó en pausa por el límite de
Fran: textual y plan en `HANDOFF.md`.

**2026-12-05 22:12 — Abrir, cerrar y apagar: PROBADO en vivo (`97842da`).**
- Un mundo a la vez.
- El apagado da ok recién con el proceso cerrado y el mundo escrito.
- Si el stop no llega, Ctrl+C.
- Si se traba: respaldo, guardado forzado y cierre. Esta parte está sin probar.

Vegeta y Apretundo abrieron y cerraron guardando. Lo que sigue (shaders y texturas en el exe, CorgiLib, el lag, otra
casa) está en `HANDOFF.md`.

**2026-12-05 noche — LLUVIA DE IDEAS: el plan queda en pausa hasta que Fran elija camino.** Replanteo en
`docs/21-lluvia-de-ideas-2026-12-05.md` (por qué rindió poco, medido; el lag son picos al generar terreno, probable;
alternativas a/b/c; qué se deja de hacer; «terminado» de 3 líneas). No se fabrica nada de `16-producto-v2.md` ni de
`20-plan-hasta-terminar.md` (Mi estilo, Mundo nuevo, combos con concepto, `compat.py`) hasta su respuesta.

**2026-12-05 noche — el exe terminado, a medias (tope semanal).** Diseñado y la parte Python programada (operar.py, cuidador, respaldo diario, choques por carta): compila, sin probar en vivo; falta la página, el exe, los combos con concepto y la compatibilidad investigada. Detalle: `HANDOFF.md`. Apretundo y Vegeta listos para jugar.

**2026-12-05 — El exe es el único dueño de la puesta al día (plan, incremento 1).** Abrir Prism directo ya no deshace el mundo:
el comando previo de Prism llama a `Minecraft.exe --previo <mundo>` (la línea la arma sólo `--linea-previo`; la instancia la deja
`--preparar`; el semáforo cura una línea vieja con copia). `probar_previo.py` 8 de 8, Prism real corrió el comando en la note y en
la PC, la PC entró con la línea canónica (17:28). Detalle: `HANDOFF.md`; plan: `docs/20-plan-hasta-terminar.md`.

**2026-12-05 — Terror para Joaqui.** Apretundo publicado con 8 mods de terror (247 mods; pruebas en verde; respaldos
`20261205-151823` y `-152815`), la instancia de la PC al día (211 mods) y el server prendido en la note. Joaqui **entró**
(`APRETIN1 joined the game`, 16:30:33, a la 3.ª apertura): la 1.ª la rechazó el server (comando previo viejo en la
instancia, arreglado), la 2.ª se cerró sola al cargar (ventana cerrada, sin crash). Detalle y cómo entrar: `HANDOFF.md`; la búsqueda: `docs/19-terror-apretundo.md`. FPS: los midió Fran aparte (fuera del alcance de la sesión).
**Segunda tanda (bichos hostiles), publicada 17:03:** Rotten Creatures, Obsessed y Flower Mimics en cartas sueltas (se apagan
una por una); Apretundo 251 mods, server y cliente de prueba en verde, y la PC entró (`APRETIN1 joined the game`, 17:10:48).

**2026-12-05 — V2: el Doctor del cliente.** Si el juego revienta en los primeros 10 minutos, `Minecraft.exe` lo ve
(crash report nuevo, o una marca de falla en el debug.log de esa partida con el juego cerrado; el debug.log viejo no
cuenta), le manda el log a la Casa (`POST /api/doctor/<mundo>`, que busca el mod entre los jars del pack de ese mundo) y
muestra el mod en un cartel. `probar_doctor.py` 6 de 6 (D4-D6 por HTTP; 3 de 6 en rojo contra la Casa vieja),
`probar_vigia.py` 4 de 4 (con el mutante que lee el debug.log viejo, V2 y V4 en rojo), `probar_contrato.py` 4 de 4.
Programa publicado **9596B64536**. Con esto, todo V2 que no necesita a Fran está hecho; falta lo suyo y el banco final.

**2026-12-05 — V2, 16 §5.5: dos programas abiertos, juego abierto, ZeroTier caído.** (c) `Minecraft.exe` toma un Mutex
con nombre al abrir la ventana: un segundo doble clic trae al frente al primero y sale (al ponerse al día, el nuevo
espera hasta 10 s a que el viejo suelte). `python tienda/probar_unico.py` 3 de 3: U1 el segundo sale y el primero sigue,
U2 control (uno solo queda abierto), U3 el Mutex tomado por otro proceso hace salir al programa. Publicado
**2A19CF437E**. (d) juego abierto al poner al día: verificado **por inspección**: `Jugar()` pregunta y cierra javaw y
Prism antes de tocar la instancia. (e) ZeroTier caído en la PC: **sin medir** (pide bajar ZeroTier en la PC); el camino
está hecho (casa-red.txt) y se mide con el primer doble clic de Male.

**2026-12-05 — V2, tramo 2a: el rojo 2 de V1 (`options.txt` roto) arreglado y probado.** `tienda/sincronizar.ps1` arma
la línea `resourcePacks` con strings planos y aplana una línea que ya quedó rota. `python tienda/probar_opciones.py`
corre el `sincronizar.ps1` real (PowerShell 5.1, pack por `file://`) sobre una instancia de juguete: **3 de 3** — C1 y C2
verdes (`["vanilla","fabric","file/…"]`), S1 con el `sincronizar.ps1` de `940e17b` **rojo** «elemento no string:
{"value": [...], "Count": 2}», la misma forma que vio V1. Minecraft.exe no tenía el bug (C# serializa la lista bien):
el script lo usan la instancia del banco y el paquete de Kevin. Falta verlo en el banco de las dos máquinas (cierre de
V2). Los rojos 3, 4 y 5 siguen abiertos.

**2026-12-05 — V2, tramo 2b: el nombre de Male, «malita:3», anda (rojo 1 de V1, medido).** `python tienda/probar_nombre.py
malita:3` levanta un NeoForge 21.1.267 descartable (sin mods, 21 s) y entra con un cliente mínimo: **«malita:3 joined the
game»** (confirmado); `op malita:3` anda sin comillas; `tp malita:3 …` sin comillas da «Incorrect argument for command»
y `tp "malita:3" …` anda: **en los comandos que apuntan a un jugador, el nombre va entre comillas**. Controles: «Malita
:3» rechazado «Invalid characters in username» (lo de V1) y «malita_3» adentro. Prism ya aceptó y lanzó una cuenta con
«:» (la «Malita :3» de V1): el server la cortó por el espacio. La regla que vale para el Doctor: hasta 16 caracteres,
ninguno ≤ 32 ni ≥ 127 (no `[A-Za-z0-9_]`). **Falta, de Fran o Male (R-01):** en el Prism de la PC, cuenta sin conexión
«malita:3» en lugar de «Malita :3». Lo publicado de Fran igual (`A8870D8AF7…`).

**2026-12-05 — V2, tramo 2c: la Casa arranca sola con la note (rojo 3 de V1).** Tarea `mc-casa` del Programador de
tareas (al iniciar sesión de Fran, `pythonw` + `tienda/casa_sola.pyw`, sin ventana, también con batería, reintenta 3
veces); se saca con `tienda\casa-al-iniciar.ps1 -Desinstalar`. Medido: con la Casa apagada, `-Probar` corre la tarea
por el Programador y **:8765 contesta a los 3 s** (la sirve `pythonw.exe`); `-Sabotaje` (tarea aparte con el lanzador
roto) **rojo** «no contestó en 60 s», resultado 0x2, y se sacó. El disparador al iniciar sesión es por inspección: el
efecto real lo ve el banco de la noche. **La Casa quedó prendida.**

**2026-12-05 — V2, tramo 2d-e.** **d) la PC:** medido por SSH, `Minecraft.exe` de la PC `3EBEE38685…` contra publicado
`CE7D87AF41…`, cerrado, y la PC llega a la Casa (200). No es un defecto aparte: L1-36 iguala el programa **al abrirse**, y
quedaba atrás porque la Casa estaba apagada (eso lo arregla c). Se verifica con el primer doble clic de Male (después,
SHA-1 igual). No se abrió nada en la PC: había una sesión activa. **e) firewall:** las reglas de entrada de java (delta),
python y pythonw (3.11) son sólo del perfil Público. `tienda\firewall-privado.ps1` mide **ROJO** en los tres; su
`-Sabotaje` da rojo sin Privado y verde con Privado. La sesión no es administradora: **falta que Fran corra
`-Arreglar`** (pide el permiso de Windows) y que la medición quede verde.

**2026-12-05 — V2, la red: el respaldo de la red de casa rediseñado y publicado.** Medido desde la PC: `MSI` se resuelve
**sólo a la IP de ZeroTier** (mDNS/LLMNR/NetBIOS por ZeroTier; el DNS del router no lo conoce), así que no respalda la
red de casa (`docs/18-red-v2.md` §5). Ahora `/api/programa` publica `red_casa` (las IPv4 de casa de la note; hoy una,
`192.168.1.x`). `Minecraft.exe` busca la Casa por ZeroTier → `MSI` → las IP de `casa-red.txt` (las guarda al
alcanzar la Casa; nada de IP fija en el código). Compilado y **publicado: `7F64A23E8C…`** (antes `CE7D87AF41…`); las dos
máquinas lo toman al abrir. **Sin medir:** que la PC aprenda la IP (aparece `casa-red.txt` al lado de su exe, al primer
doble clic de Male) y que con ZeroTier caído entre por ella. **Kit del invitado:** `paquete\invitado-red.ps1` instala
ZeroTier con winget, se une a la red (el id sale de `red-zerotier.txt` al lado, ignorado por git: R-02) y espera la
autorización de Fran; `-Medir` da rojo sin el id y verde con él (probado en la note); sin probar en una máquina invitada.

**2026-12-05 — V2, el semáforo: HECHO y publicado (`EB640E6ADF…`).** `Minecraft.exe --semaforo` corre sin ventana los
chequeos de 16 §5.4 y los deja en `semaforo.txt`:
- la Casa y por qué red;
- el programa al día;
- Prism y Java 21;
- la cuenta con la regla del server;
- la memoria libre;
- el puerto del mundo elegido.

Al abrir, el programa muestra el primer rojo. Y JUGAR no arranca con un nombre que el server rechaza: el caso «Malita
:3» se dice antes. `python tienda/probar_semaforo.py`: **4 de 4**:
- note control sin rojos, 1,6 s;
- «Malita :3» rojo «tiene un espacio»;
- con la Casa apagada, rojo (después la tarea la volvió a prender);
- **la PC por SSH**, sin ventanas: llega por ZeroTier y **aprendió `casa-red.txt` = `192.168.1.x`** (lo de la red,
  medido).

Arreglado en el camino: `/api/mundos` tardaba **5,1 s** porque en Windows un puerto local cerrado tarda 2,05 s en
rechazar y `mundos.escucha` esperaba 1 s por mundo apagado. Con 0,2 s para la misma máquina: **1,1 s**. Lo publicado de
Fran igual (`A8870D8AF7…`, `1645E500F1…`).

**2026-12-05 — V2, el Doctor v1: HECHO y publicado (programa `E656C7AE62…`).** `tienda/doctor.py` nombra el mod de un
log que falló:
- carga de NeoForge, dependencia que falta, mixin y los sospechosos del informe del cuelgue;
- si no, los marcos `modid@` del error y los jars que traen los paquetes que nombra.

Para no acusar por advertencias, en un log sano sólo mira desde una marca de falla real. La Casa lo sirve en
`GET /api/doctor/<mundo>` (conejito sano: «no encuentro un mod», 0,1 s; mundo que no existe: 404). Cuando un server no
prende, el programa muestra «El server no prendió: el mod X: motivo». `python tienda/probar_doctor.py`: **3 de 3**:
- Cataclysm sin LionfishAPI → `cataclysm`;
- la línea real del choque Cosmicore + Galosphere → sólo `cosmicore-1.0.0.jar` (15 s sobre los 544 jars del cache);
- un log sano → nada.

**Sin hacer:** que el programa llame al Doctor cuando revienta el **cliente**: hoy no vigila el juego después de
abrirlo. El Doctor ya lo nombra si se le pasa el `debug.log` (`python tienda/doctor.py <debug.log> --mods <mods>`).

**2026-12-05 — V2, casos de §5.5: la puesta al día (publicado `67C6CEF900…`).** `Minecraft.exe --al-dia <mundo>
<carpeta>` hace sin ventana la puesta al día de JUGAR sobre una carpeta dada, sin tocar instancias de Fran.
`python tienda/probar_aldia.py conejito`: **3 de 3**:
- **en frío** bajó 98 de 98 con SHA-1 igual, en 13 s;
- **un jar cortado a la mitad** se volvió a bajar con su SHA-1 (0,9 s);
- **en caliente**, al día en **0,3 s** (L1-26 pide ≤ 15 s: medido en la note).

`python tienda/probar_azar.py`: **200 selecciones al azar** por las barreras 1 y 2: 200 «ok», **0 excepciones**, 32 s.
Los dos controles de rechazo dan su motivo con nombre: Cosmicore + Galosphere da «choque conocido» y Tough As Nails «la
lista de castigos». Lo publicado de Fran quedó igual.

**El contrato Casa ↔ programa** está en `tienda/datos/contrato.json`. `python tienda/probar_contrato.py`: **4 de 4**:
- K1: los 38 campos que lee el programa están en el contrato;
- K2: la Casa viva manda los campos de las 5 respuestas;
- S1: con «puerto» renombrado en `/api/mundos`, rojo nombrando el campo;
- S2: con el programa leyendo un campo nuevo, rojo nombrando el campo.

**2026-12-05 — V2, paso 1: la red se queda en ZeroTier** (`docs/18-red-v2.md`, con fuente por fila). Es la única que
cumple los tres mandatorios (server sin conexión no expuesto a internet, server dedicado, Kevin sin reinstalar);
medido en la note: la PC va directo por la red de casa, sin relevo. Cambia alrededor: la red de casa de respaldo por el
nombre `MSI` y no por IP (DHCP); kit de invitado de ZeroTier (id de la red fuera del repo); Tailscale sólo en la note
como plan B con disparador (relevo o 10 dispositivos). Descartadas: playit.gg (publica el server sin conexión), e4mc
(no sirve para servers dedicados), Radmin y NetBird (sin ventaja que pague reinstalar). **Sin fabricar todavía:** los
rojos 1-5 de V1 siguen abiertos.

**2026-12-05 — V1 HECHA: el banco de la noche mide en frío (no arregla).** `tienda/banco_noche.py` + `tienda/banco_pc.ps1`
(`docs/17-banco-v1.md`; informes en `C:\Users\frans\MinecraftServer\tienda\banco\`). Corrido con los clientes de la note
y de la PC a la vez (corrida de las 06:38); los cinco saboteadores (Casa, firewall, jar, shader, cuenta) **andan**:
control verde, sabotaje rojo por su motivo, estado devuelto. Lo publicado de Fran igual por SHA-1 en todas las corridas
(`mundo-apretundo.json` `A8870D8AF7…`, `mundo-conejito.json` `1645E500F1…`, `mundos.json`).

**Los rojos de V1 = la lista de V2:**

| # | Rojo | Medido | Requisito |
|---|---|---|---|
| 1 | **La cuenta de la PC no puede entrar** | el cliente de la PC cargó (92 s) y fue al server por ZeroTier; el server lo cortó: «Invalid characters in username» — «Malita :3» lleva espacio y «:». Confirmado | L1-13, R-01 |
| 2 | **`sincronizar.ps1` rompe `options.txt` en toda instancia nueva que reciba un pack de texturas** | escribe `resourcePacks:[{"value":["fabric"],"Count":1},…]` (PowerShell 5.1); el juego descarta el archivo entero («Failed to load options»): opciones de fábrica, pantalla de bienvenida que tapa el ingreso directo al mundo, se pierde lo del jugador. Pasó en note y PC (17 §3b). Confirmado | L1-03, L1-26 |
| 3 | La Casa apagada al empezar la noche | en las cinco corridas (01:47 a 06:38) | L1-36, L0-10 |
| 4 | El programa de la PC una versión atrás | PC `3EBEE38685…`, publicado `CE7D87AF41…` (se iguala solo con la Casa prendida) | L1-36 |
| 5 | Firewall de la note solo en perfil Público (aviso) | las reglas de `java.exe` (delta) y `python.exe` (3.11) son *Public*; hoy ZeroTier y la red de casa son Públicas y **entra todo** desde la PC, pero si Windows marca la red de casa como Privada, deja de entrar | L1-12 |

**Verde:** desde la PC entran la Casa y el mundo de prueba por ZeroTier y por la red de casa (control en un puerto sin
nadie: NO); instancias de note y PC iguales a la lista por SHA-1 (208 archivos); los 5 shaders piden Iris y la lista
lo trae; la note entra sola al mundo (110 s); sin «Caught exception» ni errores de Iris en el `debug.log` de las dos;
el server con un jugador: 18,1-20 TPS y tick mediano 1,9-21,2 ms según la corrida (tope 30).

**Línea de base de la red (para V2), note↔PC:** ZeroTier ping 2 ms, TCP al server 3,3 ms de mediana (máx. 9,9);
red de casa ping 2 ms, TCP 2,5 ms (máx. 3,4); 0 de 20 perdidos en las dos.

**Sin medir, con motivo (para V3):** FPS de la PC (PresentMon por SSH no vio cuadros de `javaw.exe` con el juego
abierto; el control con Isaac sí anduvo), FPS de la note (no es administradora: falta sumar la cuenta al grupo
*Usuarios del registro de rendimiento*, cosa de Fran), TPS con **dos** jugadores (el de la PC no puede entrar: rojo 1).

**2026-12-05 — plan v2, nada fabricado.** Pedido de Fran: que jugar no falle (conexión, IPs, mods, shaders,
rendimiento), personalizar el cliente de cada jugador, base amplia, asistente de mundos, todo verificado y en sesiones.
Plan: `docs/16-producto-v2.md` (orden nuevo: V1 banco de la noche → V2 anda siempre → V3 rendimiento y shaders → S4b →
S7 Mi estilo → S8 base amplia → S9 asistente → S5 → S6).

| Qué | Medido |
|---|---|
| La Casa (:8765) | apagada al abrir la sesión: la PC no podía jugar ni actualizarse |
| Minecraft.exe | note `CE7D87AF…` = publicado; PC `3EBEE386…` (una atrás; se iguala solo con la Casa prendida) |
| Modrinth (1.21.1 NeoForge / Iris) | 23 200 mods (2 739 sólo cliente), 1 048 shaders, 21 013 resource packs; Simple Voice Chat, Distant Horizons, Sophisticated Backpacks, Ars Nouveau, Small Ships, Epic Fight, EMI, AppleSkin con versión y fuera del catálogo; sin versión: Origins, Presence Footsteps, Zoomify; Twilight Forest no existe en Modrinth |

**Fase 3, sesión S4a — ventana sin cortes, mundo nuevo que entra solo y el motor de los indicadores: HECHA; la S4 sigue
(combos nuevos, página y calibración).** Cortada en un punto limpio por el tope semanal de Fran (80 %; quedó en 77 %).

| Qué | Resultado medido |
|---|---|
| Minecraft.exe: el texto de memoria del Avanzado se cortaba y quedaba un hueco bajo JUGAR (captura de Fran) | el alto de cada texto sigue al texto (`Acomodar()` en `Lanzador.cs`); captura con Avanzado abierto: memoria en dos renglones, nada pisado, sin hueco |
| Mundo nuevo que no entraba solo al server (pendiente de S3) | el programa escribe `options.txt` de una instancia nueva sin la pantalla de la primera vez; «Prueba S4» (liviana, 45 mods) creada por la API en 107 s y **fran joined a los 82 s de JUGAR** (confirmado); apartada después (`tienda\apartados\prueba-s4-…`, instancia en `instancias-fuera\`) |
| Autoactualización (L1-36) | el programa viejo quedaba abierto tras actualizarse y trababa la actualización siguiente (la primera prueba corrió con el exe sin el arreglo). Ahora sale con `Environment.Exit` y el `.viejo` lleva nombre único: instalado = compilado (`3EBEE386…`), un solo proceso |
| Motor de indicadores (L1-39, L1-41, L1-42, L1-44) | `tienda/datos/aspectos.json` (tabla por categoría de Modrinth + 40 cartas curadas con motivo) y `tienda/aspectos.py`: `--combos` da el perfil de los 7 combos (Granja 0 de dificultad, Liviana 9,0 de minecraftidad, Todo 9,2/10/0,6…); `--verificar` VERDE (96 cartas con aporte y motivo); `--sabotaje` ROJO «cataclysm: curada sin motivo» |
| Lo publicado de Fran | igual antes y después: `mundo-apretundo.json` `A8870D8AF7CE`, `mundo-conejito.json` `1645E500F1A1` |

**La tienda, por mundo y desde el programa (pedido de Fran: «incorporar al exe … aun nombra la instancia de prism»; «0
divergencias»):**

| Qué | Resultado medido |
|---|---|
| La página arma los mods de **un mundo** (o crea uno): selector arriba del carrito; el carrito arranca con lo que el mundo tiene (combo + cartas); nada de «instancia Tienda» ni de Prism; sin link a la tienda 1.21.4 (Vegeta congelado) | `/?mundo=conejito`: elige Mundo conejito, 18 cartas en el carrito, sin errores de consola |
| Minecraft.exe: «Mods de este mundo» (Avanzado) abre la tienda como **ventana propia** (Edge en modo app) con el mundo elegido | compila; `/api/programa` = el compilado (`CE7D87AF4185`). El instalado de la note no se pisó (había un Minecraft abierto): se actualiza solo al abrir |
| El canal único de antes cerrado: `POST /api/armar` sin mundo ni nuevo → **400** (nada escribe `lista.json`) | medido: 400 |
| Sacar una carta del combo de un mundo (`reemplazar`) | «Prueba S4b» (liviana, 4 cartas) creada en 100 s; quitada `yung` en 100 s → combo vacío, 3 cartas, sin yung; apartada. Publicado de Fran igual (`A8870D8AF7CE`, `1645E500F1A1`) |

Decisión de la sesión: el aporte se asigna **por carta** (las categorías de todos sus proyectos, una vez), no por mod:
por mod, una carta de cuatro jars contaba cuatro veces; el peso sí suma cada mod.

**Fase 3, sesión S3b — logos y carpeta ordenada: HECHA en las dos máquinas (2026-11-30); falta que Fran la mire.**

| Qué | Resultado medido |
|---|---|
| Tres logos dibujados con código (`tienda/iconos/dibujar.py`, .png y .ico de 16 a 256) | Vegeta, dos conejitos abrazados, gatito atigrado; mirados a 256 y a 32 px |
| Programa con el logo al lado de cada mundo; ícono del exe: el gatito | compila (exit 0), los 3 recursos adentro; mismo SHA-1 (`CAF5EBC8…`) en note y PC. **No se abrió** (pedido de Fran): la vista queda sin ver |
| Prism (`iconKey` mc-vegeta / mc-conejitos / mc-gatito) | las 3 instancias de cada máquina; copias de cada `instance.cfg` en la cuarentena. En la note quedan sin logo «Prueba cliente 1.21.1» y «Prueba S3» |
| Un acceso por cosa (L1-35) | `Escritorio\Minecraft.lnk` y `Escritorio\Juegos\Minecraft\Minecraft.lnk` (más «Cómo jugar de a dos.txt»): el destino existe en las dos; los de «Clasificados» abren la carpeta |
| Cuarentena, nada borrado | `C:\Games\_indice\accesos-fuera\minecraft-S3b-2026-11-30\` con su `lista-*.csv`: note Prism, Server de la tienda, SKlauncher, Tienda de mods; PC CurseForge y SKlauncher; tareas `mc-abrir-apretundo` y `mc-abrir-vegeta` desactivadas (XML guardado) |
| Índice de juegos-casa | `indice.py verificar --maquina ambas`: VERDE (note 409/409, PC 460/460) |

**Fase 3, sesión S3 — Minecraft.exe: FABRICADA, falta la captura de Fran** (Male entra desde la PC con un doble clic).
Lo publicado de Fran igual (SHA-1 antes y después: `mundo-apretundo.json`/`lista.json`/`combo-todo.json` `A8870D8AF7CE`,
`mundo-conejito.json`/`combo-granja-bichos.json` `1645E500F1A1`).

| Qué | Resultado medido |
|---|---|
| Vista principal (L1-30, L1-31) | UI Automation lee mundo, quién juega, memoria y JUGAR; Avanzado no aparece hasta abrirlo |
| JUGAR en la note con Mundo conejito (L1-26, L1-50) | al día en **0,7 s** (98 mods, contra `/pack/mundo-conejito.json`), server prendido por la Casa en 44 s, **fran entró** a los 2,5 min del clic; instancia con 8 GB y sin comando previo; server apagado por `POST /apagar` (3 s) |
| Autoactualización (L1-36) | una copia con un byte de más se bajó la publicada (SHA-1 igual) y se reabrió; el instalado de la note pasó solo a la versión nueva; también prende la Casa si estaba apagada |
| Instalado (L1-35) | note `MinecraftServer\lanzador\`, PC `C:\Games\_scripts\`, un `Escritorio\Minecraft.lnk` en cada una; lo de antes en `MinecraftServer\lanzador-antes-S3\` (nada borrado). Los accesos que arma el índice de juegos-casa quedan para S6 |
| Desde la PC | llega a la Casa por ZeroTier (`/api/programa` 200); por la red de casa no: la IP de la note es DHCP (hoy .7) → el programa prueba ZeroTier primero |
| `legado` vacío en `mundos.json` | `lista.json` y `combo-*.json` ya no se escriben al publicar un mundo |
| Mundo nuevo «Prueba S3» (L1-51, punto 5) | creado por `POST /api/armar` en 98 s (liviana, 57 mods); primer JUGAR: **0 de 45 mods bajados** — el .NET de Windows sin TLS 1.2 no llega a Modrinth (conejito no lo mostró: no tuvo que bajar nada). Arreglado (`Tls12`); segunda corrida **en frío: 45 de 45 bajados, al día en 3 s**, instancia «Prueba S3» creada (6 GB), juego abierto en 48 s, pero **no entró solo al server** en 3 min (sin «Connecting to» en el log; probable: la pantalla de la primera vez de una instancia nueva frena el `--server`). Pendiente: el programa escribe `options.txt` de una instancia nueva y se prueba de nuevo. «Prueba S3» apartada (`tienda\apartados\prueba-s3-…`, instancia en `MinecraftServer\instancias-fuera\`) |

Lo que **no** se midió: JUGAR desde la PC (lo cierra la captura de Fran con Male) y L1-27 (100 MB a la PC en ≤ 60 s).

**Fase 3, sesión S2 — mundos y servers: CERRADA EN VERDE.** Un server por mundo con su registro, crear un mundo por la
API y entrar, cambiar uno sin tocar los otros, respaldo y «volver al de ayer», aviso de memoria
(`python tienda/probar_tienda.py --mundos`: «12 de 12 casos bien»; log `MinecraftServer\tienda\probar-mundos-2026-11-30-b.log`;
lo publicado de Fran igual: `lista.json`/`combo-todo.json` `a8870d8a…`, `combo-granja-bichos.json` `1645e500…`, antes y
después; ningún java ni Prism quedó abierto):

| Caso | Resultado medido |
|---|---|
| S10 publicar un mundo pisando la lista de otro (L1-49) | rojo: el control nombra `mundo-conejito.json` |
| S11 prender con 1 GB libre (L1-52) | rojo: «no entra: … pide 8 GB y quedan 1.0 GB libres (hacen falta 10 GB)», no prende ni toca el server |
| S12 volver al de ayer con el server prendido (L1-38) | rojo: 409 «está prendido: apagarlo antes» |
| C5 crear «Prueba S2» (combo liviana) por `POST /api/armar` (L1-51) | publicado en 104 s, `:25571`, `server-prueba-s2`, una sola prueba de server, los otros intactos |
| C6m prenderlo por la API y entrar | escuchando en 24 s; la prueba de cliente abrió directo al server y **fran entró** a los 55 s; apagado en 3 s |
| C7 sumarle la carta Brújula (L1-49, L1-38) | 97 s, una sola prueba de server, otros mundos sin cambio, 1 respaldo |
| C8 volver al de ayer | la lista quedó con el SHA-1 de antes del cambio |
| C9 `/pack/mundo-conejito.json` contra la instancia Conejito (L1-50) | 98 esperados, 98 en la instancia, 0 diferencias |

Migración: `MinecraftServer\tienda\mundos.json` con Apretundo (:25568) y Mundo conejito (:25570) vivos; Vegeta (:25566),
Better MC 5 (:25567) y La juntada (:25565) congelados. `mundo-apretundo.json` y `mundo-conejito.json` nacieron con el
mismo SHA-1 que sus combos. **Hasta la S3**, publicar un mundo escribe también sus archivos `legado` (Apretundo:
`lista.json`, `combo-todo.json`; conejito: `combo-granja-bichos.json`): Minecraft.exe, los `.bat` y las instancias de
hoy siguen andando sin cambios. El primer C9 dio rojo con 0 diferencias: el verificador exige además que el comando
previo de la instancia apunte a ese pack, y Conejito apunta al legado (caso mal planteado, corregido para medir los
mods). Detalle de archivos, puertos y endpoints: `docs/14-mapa.md` §1-§3. Sigue S3: `HANDOFF.md`.

**Fase 3, sesión S1 — el motor: CERRADA EN VERDE.** Las cuatro barreras frenan cada una por su motivo y los dos
mundos de Fran se publican con las dos pruebas dentro del tope (`python tienda/probar_tienda.py --barreras`: «8 de 8
casos bien»; log en `MinecraftServer\tienda\probar-barreras-2026-11-30-b.log`; lo publicado volvió igual, SHA-1 de
`lista.json`, `combo-todo.json` y `combo-granja-bichos.json` comparados antes y después; ningún java ni Prism quedó abierto):

| Caso | Resultado medido |
|---|---|
| S5 Cosmicore+Galosphere (L1-22) | rojo por el choque conocido, sin arrancar nada |
| S6 dependencia que Modrinth no declara (L1-21) | rojo: «irons_spellbooks pide irons_lib [1.21.1-2,1.21.1-3)», sin arrancar nada; C6: con irons-lib en el catálogo la suma sola (y geckolib, playeranimator, curios) |
| S7 incompatible declarado (L1-23) | rojo: «reeses_sodium_options se declara incompatible con sodiumoptionsapi», sin arrancar nada |
| S8 cliente con Cosmicore+Galosphere (L1-24) | el server arranca (39 s) y el cliente da rojo: «Caught exception during event» con la `ClassCastException` del caballo traslúcido |
| S9 tick sin freno (L1-37) | rojo: mediana 60,7 ms por tick (tope 30 ms) |
| C3 **Apretundo** (todo) | **publicado en 227 s** con las dos pruebas (L1-02: ≤ 360 s): server 162 s, cliente cargó en 119 s, tick 2,1 ms |
| C4 **Mundo conejito** | publicado en 125 s: server 62 s, cliente 94 s, tick 0,4 ms |

Notas: los 227 s son con el cache lleno (los jars ya bajados); con cache frío falta cronometrar. La réplica de Deeper
Dark con 69 recorridas por tick daba 26,9 ms (debajo del tope: el real hacía más por entidad); con 200, 57-61 ms y
«Can't keep up» como en Vegeta. spark no da promedio: L1-37 se mide con la **mediana** del último minuto. La prueba de
cliente identifica el juego por los java nuevos desde el lanzamiento: Sodium reescribe la línea de comando y buscarlo
por la carpeta dejaba los clientes abiertos (medido y arreglado).

La suite entera (`probar_tienda.py`) dio además 13 de 15: C2a y C2b en rojo con 0 diferencias, heredado del
2026-11-29 (el verificador exige `instance.cfg` y el caso armaba una carpeta `mods` suelta). Arreglado el caso: con
`--tienda` (C1, S1-S4, C2) da **7 de 7** (`probar-tienda-2026-11-30-b.log`).

Hecho antes, en la misma sesión:

| Qué | Evidencia |
|---|---|
| **La lentitud de Modrinth era IPv6**: la red de casa no lo saca y urllib esperaba 1-42 s por pedido antes de caer a IPv4 (0,07 s). `tienda/red.py` pone IPv4 primero | 5 pedidos: `[42.35, 1.12, 3.12, 1.11, 1.09]` s contra `[0.07 … 0.09]` s (confirmado) |
| **L1-25: catálogo `--ultimas` en 12,5 s** (antes ~89 min), 336 de 376 en un solo `POST /version_files/update`, el resto en paralelo; 22 suben de versión | `catalogar.py --ultimas --salida`: «tiempo: 12.5 s, 50 pedidos»; muestra de 40 contra el camino de a uno: misma versión (la 40.ª, coroutil, sin versión nueva por los dos caminos) |
| Control del catálogo: sin `--ultimas`, **mismo SHA-1 en los 376**; sólo cambia el lado de lithostitched, biolith y Oh The Trees, que `lado_forzado` ya pedía y el catálogo no tenía | `comparar_cat.py` (scratchpad): «SHA-1 distinto: 0»; el catálogo de la tienda no se reescribió |
| `armar_pack.py` (Vegeta): en lote, 5,3 s; el manifiesto suma los 2 mods bajados a mano el 29 (Ender Zoology, SIHYWTCAMD) | corrida sobre una copia de la instancia, sin tocar Vegeta |
| **Barrera 1 (L1-21, L1-23)**: `tienda/jars.py` lee del jar dependencias obligatorias (con jarjar), incompatibles y el lado Fabric; suma sola lo que Modrinth no declara | Iron's Spells sin `deps_faltan`: suma irons-lib (y geckolib, playeranimator, curios); sin proveedor: **rojo** «pide irons_lib». Reese's + Sodium Options API: **rojo** «se declara incompatible» |
| **Barrera 2 (L1-22)**: `tienda/datos/choques.json` con Cosmicore+Galosphere, Reese's+API, CorgiLib SNAPSHOT+BWG (1.21.4), Celestria y los `fuera` del Todo (aviso) | Cosmicore+Galosphere: **rojo** por el choque, sin bajar ni arrancar nada |
| Controles positivos de las barreras 1-2: Todo (238 mods) y Mundo conejito (113) en verde en ≤ 1 s | `armar(..., hasta="jars")` |
| Descargas en paralelo al cache (`al_cache_todos`, 6 hilos, SHA-1 igual que antes) | sin cronometrar todavía con cache frío |

El rango de versión de las dependencias queda como **aviso**: con el Todo que anda daba 12 falsos (`[1.21,1.21.1)` de
`minecraft` y esquemas mezclados); NeoForge lo exige igual en el server de prueba. Sigue S2: `HANDOFF.md`.

**Lo nuevo del 2026-11-30 a la tarde: el sistema repensado (concepto, esperando el sí de Fran).** Fran pidió pensar
Minecraft como un sistema y ser independiente. Se reabre el concepto de la fase 2 (delta de requisitos): nada grande se
fabrica hasta su sí.

| Qué | Evidencia |
|---|---|
| Investigación con fuente: AutoModpack, packwiz, `.mrpack`, Prism por línea de comandos, API de Modrinth en lote, declaraciones de choque en los jars, packs de referencia por concepto | `docs/12-investigacion-sistema.md` |
| **Catálogo: de a uno 14,2 s por mod (~89 min los 376); en lote, los 376 en 2,0 s** (35 con versión más nueva) | medido con `POST /v2/version_files/update` (confirmado) |
| El «15-20 minutos esperando» es la suma en serie: Modrinth de a uno, server de prueba 44-198 s, cliente 183 s hasta el menú y prueba de cliente a mano | logs de `MinecraftServer\tienda\publicar-*.log` y del cliente |
| Concepto y arquitectura: la Casa (la note) como única fuente, un solo programa (Jugar · Armar · Al día), compatibilidad en cuatro barreras, un server por mundo, instalador para máquinas invitadas, combos de entrada con concepto, lo que se saca, siete ideas de la sesión | `docs/13-concepto-sistema.md` |
| Requisitos **v0.4** (borrador): N-10 a N-17, R-04, R-05, L0-10 a L0-19, L1-21 a L1-38; cambian N-09, L0-09 (Vegeta congelado), L1-02 (360 s con prueba de cliente), L1-04, L1-20 | `verificar-requisito.py`: 0 VIOLA, 47 REVISAR sobre los 32 enunciados nuevos o cambiados |
| Inventario: note 6 accesos, PC 7 accesos + 2 tareas `mc-abrir-*` + 6 scripts en `C:\Games\_scripts`; instancias Conejito 1.21.1, Nuevo 1.21.4, Tienda 1.21.1 en las dos | listado de las dos máquinas (PC por SSH) |

## Dónde estamos

| Fase | Estado |
|---|---|
| 1 — La juntada del 2026-10-02 (Fabric 1.21.4) | **cancelada** el 2026-11-24: la reemplaza la 2 (el server y los mundos 1.21.4 quedan) |
| 2 — El pack nuevo (1.21.1 NeoForge) y la tienda de mods | **en curso**: tienda construida y con sabotajes en verde, desde el 27 también para 1.21.4 Fabric; falta que Fran la use y juegue con Kevin |

**Qué cierra la fase en curso:** (a) Fran arma una combinación desde la tienda y las instancias de la
notebook y de la PC quedan iguales al pack (SHA-1) al abrir el juego; (b) los sabotajes de la tienda dan
rojo; (c) Fran y Kevin juegan en el server de la notebook (`PDP.md` §4).

**Lo nuevo del 2026-11-29 a la tarde (error de Apretundo en la PC, y «cielos, texturas y muchos mods» en Vegeta y Apretundo):**

| Qué | Evidencia |
|---|---|
| **Causa del error de la PC** («sincronizar no tiene extensión .ps1»): Prism lee `instance.cfg` con el INI de Qt, que se come las comillas crudas del comando previo y el espacio que sigue (`sincronizar.ps1-Pack`). Rota igual en la note. Arreglado en la herramienta (`crear-instancia.ps1` escribe `\"`), `comando-previo.ps1` repara, `verificar-instancia.ps1` lo mide | Prism 9.4 con dos instancias de prueba: cruda no corre y Prism la reescribe rota; escapada corre con `-Pack` y `-Mods` enteros. Verificador: rojo antes (203/203 mods, comando roto), verde después, en note y PC. `docs/comando-previo-prism.md` |
| Instancias de la PC: **Apretundo 1.21.1** (203/203, comando bien, Java 21.0.7, cuenta APRETIN1) y **Vegeta 1.21.4** (renombrada); Better MC 5, Tienda 1.21.4 y Vegeta 26.2 apartadas en `C:\Users\Fran\MinecraftServer\instancias-fuera` | `mc-medir-pc.ps1` (scratchpad) |
| Acceso roto del índice: el server 1.21.4 de la PC se había mudado a la note; la entrada del catálogo apunta al de la note y el acceso viejo quedó en `C:\Games\_indice\accesos-fuera` | `indice.py verificar`: rojo «sin lugar» → verde en las dos |
| **Vegeta: de 100 a 148 jars** (41 mods medidos de la tienda 1.21.4 + dependencias; Nuit para que se vean los cielos de resource pack; Lad's Skybox con nebulosas y New Glowing Ores prendidos). Afuera: BOP, Traverse, Amplified Nether, Cinderscapes (chocan), Veinminer (pide cargador nuevo), Rechiseled (Fusion). Espacio con cohetes en Fabric 1.21.4: sigue sin haber | `armar_pack.py`: «[ok] 148 jars»; server: 126 mods, `Done (1.552s)` y después `Done (3.072s)`; **APRETIN1 (PC) y fran (note) joined the game** 17:57-17:58. Respaldo: `MinecraftServer\respaldos\agus-world-2026-11-29-antes-mods.zip` |
| **Apretundo: la carga del juego se cuelga** en la pantalla de Mojang (barra llena, CPU quieta) en note y PC. El combo Todo nunca se había abierto del lado del cliente. Arreglado en el camino: 3 librerías que Modrinth marca de server y el cliente pide (lithostitched, biolith, Oh The Trees) y Reese's Sodium Options + Sodium Options API (chocan) — en `publicado/lista.json` en caliente y en `datos/curado.json` (`lado_forzado`, núcleo). Texturas sumadas: Better Leaves, Fancy Crops, New Glowing Ores, Low On Fire, Fresh Animations + extensiones | log del cliente: «Game took 183 s to start» y nada más; volcado de hilos: carga terminada, ventana esperando |

**22:30 — Vegeta: chunks que no cargan.** CorgiLib 6.0.0.5-SNAPSHOT renombró el método que BWG 3.2.5 llama al
generar lagos (javap, confirmado); el hilo de generación revienta y la zona queda sin cargar (probable). Arreglo:
fijar CorgiLib 6.0.0.3 (`agregar.txt`, `armar_pack.py` con `slug==version`); el jar espera en
`agus-1.21.4\pendiente-reinicio\` hasta reiniciar el server. Detalle en `HANDOFF.md`.

**23:30 — resuelto y cerrado.** Vegeta: CorgiLib 6.0.0.3 en server y en las dos instancias; Chunky generó 2601
chunks de la zona sin el error y el `stop` tarda 3 s. **Apretundo: la carga se colgaba por Cosmicore** (Galosphere
revienta contra su caballo traslúcido y el juego queda con `gameLoadFinished=false`); sin Cosmicore llega al menú
(confirmado), sacado de `curado.json` y republicado el Todo. **Minecraft.exe** en las dos máquinas: elegir mundo y
quién juega (en la PC, Agus = deadshot1234 por defecto). Detalle: `HANDOFF.md`; agentes: `herramientas/jvm/`.

**Lo nuevo del 2026-11-29 (pedido de Fran: «todo, sin conflictos», enemigos más difíciles pero justos, ambiente
minecraftero, shaders; instancias Apretundo / Vegeta / Bro):**

| Qué | Evidencia |
|---|---|
| Combinación **«Todo (Apretundo)»** publicada: 85 de 96 cartas, **242 mods** (1,2 GB), shader por defecto Complementary Reimagined. 11 cartas afuera por choques o por no ser minecrafteras, con el motivo en `fuera` del combo (`datos/curado.json`) | `probar_sin_publicar.py combo:todo`: «arranco en 146 s»; `armar.py --combo todo`: «listo en 128 s» (L1-02, L1-05, L1-06) |
| 10 cartas nuevas: BOMD, Wither/Dragón más bravos, Ender Zoology, Luminous, Undead Unleashed, barcos e islas, sonido (Sound Physics, AmbientSounds, Sounds), partículas, 5 shaders, Fresh Animations | `catalogar.py`: «376 proyectos; no resueltos: ninguno»; `verificar_cartas.py`: «cartas 96: VERDE» |
| La tienda instala shaders y packs de texturas (`tipo` en el pack; `sincronizar.ps1` los baja sin borrar los del jugador y los prende una vez) | instancia de la note y de la PC: «203 esperados, 203 en la instancia» y 5 shaders + Fresh Animations en las dos |
| Sabotajes 7/7 en verde con el código nuevo; lo publicado volvió al Todo | `probar_tienda.py` (log en `MinecraftServer\tienda\probar-tienda-2026-11-29.log`) |
| **La cuenta sin conexión «fran» se borraba al cerrar Prism**: `accounts.json` de la note estaba en solo lectura desde el 2026-06-26 (Prism dice «Saved» y no escribe). Arreglado; `preparar-prism.ps1` lo detecta y lo arregla | el archivo cambió a las 02:11 y tiene `Offline: fran` después de cerrar Prism |
| `preparar-prism.ps1` (lo corre Fran): mide tienda y server, pone al día la instancia, espera la cuenta y abre el juego | corrido por Fran: pasos 1-2 en verde, se frenó en la cuenta (por el solo lectura) |
| Instancias de la note: **Apretundo 1.21.1** (carpeta `Tienda 1.21.1`) y **Vegeta 1.21.4** (carpeta `Nuevo 1.21.4`, el mundo con Agus: es 1.21.4, no 1.21.1). Better MC 5, Hermano 1.21.4, Tienda 1.21.4 y Vegeta 26.2 apartadas en `C:\Users\frans\MinecraftServer\instancias-fuera\` (no borradas) | listado de `instances\` |
| `catalogar.py` ya no vuelve a pedir lo resuelto (tardaba minutos) | segunda corrida en segundos |

Falta: **Bro 1.21.1** (para Kevin y amigos) pide un segundo canal publicado y su server: no está hecho. En la PC sólo
se renombró Apretundo y se cargó el pack (Joaqui estaba jugando): falta renombrar «Nuevo 1.21.4» a Vegeta y apartar
las otras. `biblioteca.py` da 390/396: los 6 que faltan son los shaders y texturas (zip), que el copiado no lleva.
Hipótesis: el server de la tienda se paró solo a las 02:22 (durante los sabotajes), con el mundo guardado.

**Lo nuevo del 2026-11-24 (medido):** 1.21.1 es la versión más nueva con casi tantos mods como 1.20.1
(33 826 contra 35 652 en Modrinth); Better MC 5 (NeoForge 1.21.1) trae 271 jars sin temperatura ni sed;
Tough As Nails estaba en el pack 1.21.4 (`pack/manifiesto.json`) y es el «frío y calor» que a Fran no le
gustó. Detalle: `docs/fase-2-tienda.md`. Desde el 2026-11-15 hay además `JUNTADA-EN-CASA.md` (jugar con
el hermano: server `juntada`, mundo `hermanos-2026-11-15`).

**Hecho el 2026-11-24 a la noche (para jugar con Kevin):** Tough As Nails y GlitchCore movidos a
`mods_fuera_de_pack` en el server `juntada`, en las instancias `Juntada 1.21.4` y `Nuevo 1.21.4` de la
notebook y en `Nuevo 1.21.4` de la PC; el server arrancó sin ellos (Done en 36 s, apagado por RCON).
Instancia **«Better MC 5 (1.21.1)»** (sin Serene Seasons, 267 jars con SHA-1 verificado) en la notebook
y en la PC; su server en `C:\Users\frans\MinecraftServer\bmc5` (puerto 25567), reparándose de mods de
pantalla con `herramientas/server_sin_mods_de_cliente.py` (resultado en `bmc5-arreglo.log`). La tienda y
el combo espacial los construye la sesión «mc-tienda».

**La tienda, construida y probada (2026-11-25, sesión de juegos-casa; mc-tienda frenó a pedido de Fran):**
`tienda/` (índice en `tienda/LEEME.md`). Medido:

| Qué | Evidencia |
|---|---|
| 5 combinaciones (Aventura, Dimensiones y jefes, Con mecanismos, Espacial, Liviana) arrancan en el server de prueba y se publican en 32-101 s (L1-02, TBR 300 s: pasa) | `armar.py --combo <c>`: «server de prueba: arranco en 29-50 s», «listo en 32-101 s» |
| Sabotajes 7/7: Tough As Nails bloqueado sin llegar al server (L1-10); Cataclysm sin lionfish no se publica (L1-06); instancia con 1 de más, 1 de menos y 1 distinto da rojo nombrándolos y queda igual tras sincronizar (L1-03); verificador sin pack no da verde | `python tienda/probar_tienda.py` |
| Instancia «Tienda 1.21.1» en la notebook y en la PC, igual al pack (47/47 de la Liviana) | `verificar-instancia.ps1` exit 0 en las dos |
| La PC llega a la tienda por ZeroTier (`/pack/lista.json` 200) y el firewall de la notebook ya deja entrar a python | por SSH y `Get-NetFirewallApplicationFilter` |
| Publicada ahora: **Aventura minecraftera** (106 mods) | `publicado/lista.json` |

Decisiones: sin packwiz (no borra mods de más: L1-03), NeoForge propio 21.1.267 (los extras piden ≥ 21.1.195),
cada mod en su última versión 1.21.1 (con las de Better MC 5 Aquamirae y Mowzie's no arrancaban), filtro de
archivos mal etiquetados en Modrinth (Structory Towers de 26.2), **Better MC 5 entero fuera de la tienda** (con
versiones nuevas choca consigo mismo: curios duplicado; sigue como instancia y server 25567 propios).
Detalle: `docs/fase-2-tienda.md` §3b.

**Lo nuevo del 2026-11-25 al mediodía (revisión del diseño y pendientes):**

| Qué | Evidencia |
|---|---|
| **L1-11**: los 297 jars del catálogo (277 de Modrinth + 20 locales) en `C:\Games\Minecraft-mods\<familia>` de la PC | `biblioteca.py`: «SHA-1 presentes 297/297»; sabotaje: un jar renombrado en la PC da «FALTAN 1» nombrándolo, restaurado 297/297 |
| `biblioteca.py` esperaba sólo lo del cache: 2 mods del catálogo (crash-assistant, towns-and-towers) quedaban afuera sin aviso; y su `mkdir` era de cmd (el SSH de la PC abre PowerShell) | arreglado: espera el catálogo entero y baja lo que falta; todo comando a la PC va codificado |
| **L1-12 y L1-13**: el server de la tienda acepta a la PC por ZeroTier (10.147.20.2:25568) y por la red de casa (192.168.1.2:25568) | `tienda/probar_red.py`: «CONECTA» en las dos, el puerto de control 25599 «NO, como debe»; arrancó en 102 s y se apagó con `stop` |
| «Server de la tienda» prende también el pack (8765) si estaba apagado: un solo doble clic | prueba: antes apagado, después escuchando, la PC lo lee (200), una segunda vez no duplica |
| El server de prueba y el de BMC5 se trababan al apagar (nadie leía su salida después del Done) | `armar.py` y `server_sin_mods_de_cliente.py` siguen leyendo hasta que el server cierra |
| `probar_tienda.py` dejaba publicada la Liviana encima de lo de Fran | ahora guarda lo publicado y lo devuelve, y prende el pack si falta |
| Los accesos de Minecraft de las dos máquinas los arma el índice de juegos-casa (`Escritorio\Juegos\Minecraft`, con «Como jugar.txt») | `indice.py verificar` en verde en las dos |

**Lo nuevo del 2026-11-25 a la tarde (pedido de Fran: «muchos mods mas ... desplegables ... 2 o 3 imagenes ... sub
sectorizar ... mods de conejos»):**

| Qué | Evidencia |
|---|---|
| La tienda pasó de 34 a **86 cartas** (52 nuevas, con un subsector **Conejos** de 4 cartas) y de 5 a **6 combinaciones** («Granja, bichos y conejos», 103 mods, 5 GB) | `catalogar.py`: «catalogo: 353 proyectos; no resueltos: ninguno»; `/api/catalogo` sirve 86 cartas y 6 combos |
| Cada familia con 2-4 **subfamilias** (25 en total) y cada carta con un desplegable «Ver fotos» de 2-3 fotos (galería de Modrinth; si no alcanza, las imágenes de la página del mod) | `verificar_cartas.py`: «cartas 86: VERDE»; su sabotaje da rojo nombrando la carta; en el navegador: 9 sectores, 25 subsectores, fotos de 270 px |
| L1-18 y L1-19 nuevos en `docs/10-requisitos.md` (v0.2) | el documento |
| Twilight Forest quedó afuera: no está en Modrinth | `mc_verificar`: «NO EXISTE the-twilight-forest» |

**Lo nuevo del 2026-11-27 a la madrugada (pedido de Fran: seguir el mundo 1.21.4 con Agus, con mods de
estructuras, dimensiones y mundos, sin el frío y calor):**

| Qué | Evidencia |
|---|---|
| El server del mundo con Agus se **mudó a la notebook**: `C:\Users\frans\MinecraftServer\agus-1.21.4`, puerto 25566, `start.bat` con -Xms2G -Xmx8G, minimizado. En la PC quedó apagado, con `start.bat.movido-a-la-notebook` y un txt que avisa (no prenderlo: copia vieja) | `Done (1.389s)`; `fran` (127.0.0.1) y `deadshot1234` (10.147.20.3, ZeroTier) `joined the game` en su posición de siempre (-1870, 64, -151) |
| Tough As Nails y GlitchCore fuera del server (seguían en el de la PC: el 24 se sacaron de todos lados menos de ahí) | en `mods_fuera_de_pack/` del server |
| Pack 1.21.4: de 77 a **100 jars** (21 de estructuras, terreno, End y cielo, más EMF y ETF para Fresh Animations); en Fabric 1.21.4 **no hay mods de naves ni planetas** (búsqueda en Modrinth) | `armar_pack.py`: «[ok] 100 jars; sin version 1.21.4: ninguno»; `pack/agregar.txt` comentado |
| Instancia **«Nuevo 1.21.4»** igual al pack en la notebook y en la PC (la única 1.21.4 con mods nuevos; «Juntada 1.21.4» movida a `C:\Users\frans\MinecraftServer\instancias-fuera\`) | SHA-1: 98/98 en las dos antes de EMF/ETF; después, 100 y 100 jars |
| Resource packs en las dos: Fresh Animations, Better Leaves, Fancy Crops, New Glowing Ores, Low On Fire, Dramatic Skys | SHA-1 de Modrinth al bajar |
| Respaldo del mundo antes de los mods: `world-backup-2026-11-27.zip` (714,7 MB) en el Escritorio de la PC | el zip |

**Lo nuevo del 2026-11-27 a la madrugada, después de jugar: la tienda en dos versiones** (pedido de Fran: «Prepara la
tienda para ambas versiones y todo»; requisitos v0.3: N-09, L0-09, L1-20):

| Qué | Evidencia |
|---|---|
| Un solo código para 1.21.1 NeoForge (`:8765`, server `:25568`) y 1.21.4 Fabric (`:8766`, server `:25569`), elegido por `TIENDA_VERSION` (`tienda/perfil.py`); cada página pasa a la otra | `/api/catalogo`: 86 cartas y 6 combos en 8765, 69 cartas y 7 combos en 8766; en el navegador, el selector arriba y sin errores de consola |
| Catálogo 1.21.4: los 100 jars de «Nuevo 1.21.4» (por SHA-1) + 45 extras medidos en Modrinth (de ~170 candidatos, la mitad no tiene versión Fabric 1.21.4: Aether, Naturalist, Bumblezone, Create, Farmer's Delight…) = 158 proyectos | `catalogar.py`: «no resueltos: ninguno»; `verificar_cartas.py`: «cartas 69: VERDE», `--sabotaje` ROJO |
| Las 7 combinaciones 1.21.4 arrancan en el server de prueba: Liviana 27 s, El mundo con Agus 51 s, Exploradores 62 s, Bichos y jefes 32 s, Mundos nuevos 36 s, Casa 34 s, Minero 33 s (L1-05) | `probar_sin_publicar.py combo:<id>`: «ARRANCO; publicado igual» las 7 |
| Cargador de la tienda 1.21.4: **Fabric 0.20.1** (el último estable), no el 0.19.3 del mundo con Agus: con 0.19.3, Fabric Language Kotlin 1.14.2 no arrancaba («needs fabricloader >= 0.19.5») y Casa y Minero no se publicaban, como debe (L1-06). Rechiseled pide Fusion en el server y Modrinth lo marca de cliente: `lado_forzado` en `datos-1.21.4/curado.json` | los dos motivos, leídos del server de prueba; con el arreglo, las 7 arrancan |
| Sabotajes 1.21.4: 7/7 (Tough As Nails bloqueado; Mutant Monsters sin Puzzles Lib no se publica; instancia distinta da rojo; sin pack no da verde). Regresión 1.21.1: 7/7, lo publicado volvió igual | `probar_tienda.py` con y sin `TIENDA_VERSION=1.21.4` |
| Publicada en la 1.21.4: **El mundo con Agus** (100 mods, en 52 s: L1-02). La 1.21.1 sigue con Aventura minecraftera | `armar.py --combo agus`: «listo en 52 s» |
| Instancia «Tienda 1.21.4» (Fabric 0.20.1, entra a `:25569`) en la note y en la PC, igual al pack (L1-03, L1-04) | `verificar-instancia.ps1`: 74 esperados, 74 en la instancia, exit 0 en las dos |
| Biblioteca 1.21.4 en `C:\Games\Minecraft-mods\1.21.4\<familia>` de la PC (L1-11) | `biblioteca.py`: «SHA-1 presentes 158/158» |
| El server de la tienda 1.21.4 arranca con su `.bat` (175 mods, Done en 25 s) y se apaga con `stop` escrito en su consola por `herramientas/escribir-en-consola.ps1` (para servers sin RCON) | log: «All dimensions are saved», el java terminó a los 2 s; el script en un blanco inocuo recibió `stop`, y con un proceso sin consola sale 1 |

Cuentas sin conexión: Fran `fran` (notebook), Agus `deadshot1234` (PC). Se abre el juego directo al server con
`prismlauncher --launch "Nuevo 1.21.4" --server <ip>:25566 --profile <cuenta>` (en la PC, por tarea interactiva).

**Lo nuevo del 2026-11-26 (medido): los 86 mods de la tienda arrancan.**

| Qué | Evidencia |
|---|---|
| Los 52 nuevos juntos arrancan en el server de prueba (135 mods, 598 MB), sin publicar | `probar_sin_publicar.py nuevas`: «arranco en 193 s», «ARRANCO; publicado igual» |
| «Granja, bichos y conejos» arranca (106 mods, 179 MB); las otras 5 combinaciones no usan las cartas tocadas | `probar_sin_publicar.py combo:granja-bichos`: «arranco en 96 s», «publicado igual» |
| Causa: tres dependencias que el mod pide al arrancar y Modrinth no declara (irons_lib para Iron's Spells; patchouli y fzzy_config para los hámsters). Patchouli no era vieja: **no estaba** en el server | `prueba/mods` sin Patchouli; arreglo: `deps_faltan` en `tienda/datos/curado.json`, que leen `catalogar.py` y el resolver de `armar.py`; sabotaje: sin la lista, el resolver deja afuera a las dos (L1-06) |
| Biblioteca de la PC (L1-11) con lo nuevo | `biblioteca.py`: «SHA-1 presentes 374/374» |
| Cartas (L1-18, L1-19) | `verificar_cartas.py`: «cartas 86: VERDE»; `--sabotaje`: ROJO como debe |

Ojo con L1-02 (TBR 300 s): los 52 juntos tardan 193 s en arrancar el server de prueba; una selección más grande
puede pasarse del tope al sumar la publicación. Lo publicado sigue siendo **Aventura minecraftera**.

**Falta:** que Fran agregue las cuentas sin conexión en Prism (en la note no hay ninguna: sin eso Prism no abre
el juego; en la PC, «Kheven»), arme un combo y entre con Kevin al server de la tienda — eso cierra la fase; el
paquete de Kevin está en `C:\Users\frans\MinecraftServer\tienda\paquete-kevin.zip`; L1-14 (TPS con spark) y
L1-15 (cliente al menú con 8 GB) piden el juego abierto con una cuenta.

**Lo de abajo es de la fase 1 y vale como historia.**

## Lo confirmado

| Qué | Evidencia | Fecha |
|---|---|---|
| Server Fabric 1.21.4 (loader 0.19.3) arranca con los 62 mods de servidor | log: `Done (10.9s)`, escuchando en 25565 | 2026-10-02 |
| El pack resuelve: 79 jars, todos en Modrinth, sha1 verificado | `armar_pack.py`: "sin version: ninguno; no-Modrinth: ninguno" | 2026-10-02 |
| El instalador anda en una PC real (esta) | corrido en auto → ALTO (RTX 4060, 24 GB) y forzado a MEDIO: options.txt, iris.properties e instance.cfg cambian como se espera | 2026-10-02 |
| Firewall: java.exe del server tiene regla de entrada en perfil Público (ZeroTier y wifi son Público) | `Get-NetFirewallApplicationFilter` | 2026-10-02 |
| Pregeneración con Chunky, radio 1200, en curso | `rcon.py "chunky progress"` | 2026-10-02 |
| **La PC** (usuario `Fran`): instancia `Nuevo 1.21.4` con los 79 jars del pack | paso 4: `Compare-Object` contra `manifiesto-nuevo.json` sin salida, 79/79, con control negativo en rojo | 2026-10-03 |
| **El server de la PC** es `C:\Users\Fran\MinecraftServer_1.21.4` (`server-port=25566`), y el mundo de verdad vive ahí (1.0 GB) | `motd` no dice "Nuevo 1.21.4" pero el puerto 25566 lo identifica (ver `SETUP_OTRA_PC.md`); sus 25 mods previos eran todos subconjunto del pack | 2026-10-03 |
| Ese server arranca con los 62 mods de servidor | `sincronizar_server.py`: `[ok] server con 62 mods (esperados 62); +37 nuevos, 0 a mods_viejos/`; log: `Done (1.940s)`, `Loading 149 mods`, 0 `Incompatible mods`, 0 `requires`, escuchando en 25566 | 2026-10-03 |
| **Paso 5 cumplido**: la instancia actualizada carga y entra al server, sin pantalla de mods faltantes | log del server: `fran joined the game` + `Receiving client config`, 03:30:56 | 2026-10-03 |
| El `ERROR key missing: bei_ExtraDragonFight` era benigno: migración de primer arranque de YungsBetterEndIsland | segundo arranque (03:42): 0 ocurrencias, `Done (0.774s)` | 2026-10-03 |

## Lo que es hipótesis

| Hipótesis | Qué la confirmaría | Por qué todavía no se probó |
|---|---|---|
| Un amigo entra por ZeroTier | que entre | no hay ninguno conectado todavía |
| El perfil MEDIO alcanza ~60 fps en las notebooks i5/i7 12.ª sin placa | F3 en esas notebooks | no hay acceso a esas máquinas |
| `carnivorous-plant-1.2` no aporta contenido: su datapack pide un formato de una versión más nueva (`min_format 88`) y 1.21.4 no lo carga | ver si aparecen sus plantas | **probable**, no hipótesis: el log del server de la PC lo dice textual — `Couldn't load pack metadata: No key pack_format ... min_format:88`. Falta ver el efecto en el juego |

## Callejones sin salida

| Se intentó | Resultado | Conclusión |
|---|---|---|
| Naturalist, Creeper Overhaul, Bumblezone, Farmer's Delight, Supplementaries, Aether, YIGD, Handcrafted, Graveyard, Bountiful, Guard Villagers | sin versión Fabric 1.21.4 en Modrinth | se quedaron afuera; si se migra a otra versión, revisar de nuevo |

## Lo próximo

Que entren los amigos. Después: decidir si el server queda para más sesiones (backups del mundo).

En la PC el runbook `docs/actualizar-instancia-pc.md` quedó **completo** (pasos
1-6, el 5 incluido). Respaldos del 2026-10-03 en el Escritorio de la PC:
`Nuevo-saves-backup.zip` (112.9 MB) y `world-backup.zip` (704.4 MB, 726
entradas, verificado abriéndolo). El server de la PC se reabre con
`C:\Users\Fran\MinecraftServer_1.21.4\start.bat` y se apaga escribiendo `stop`
en su ventana (`enable-rcon=false`: `rcon.py` no sirve en este server).
