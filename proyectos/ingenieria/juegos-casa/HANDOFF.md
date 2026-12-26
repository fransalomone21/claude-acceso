# Handoff — juegos-casa

**Escrito el:** 2026-11-29 (arriba) y 2026-11-25 (16:30) · **Fase al cerrar:** 0 (Concepto) abierta, falta el sí de Fran; la 1 (el
índice) con su criterio cumplido, se cierra junto con la MCR de la 0.

## 2026-12-26 - La PC ordenada: Escritorio, Juegos y Minecraft (hecho y medido)

- Qué quedó, por qué y cómo deshacerlo: `docs/orden-pc-2026-12-26.md`. Indice de la PC VERDE (51 juegos, 444/444).
- **Lo primero para la próxima:** `python scripts/indice.py generar --maquina note` (6 rojos ciertos: LEGO Star Wars de PS3 no está en
  el disco de la note; suma la puerta 10 y los íconos si antes se copian los `carpeta-*.ico` a `C:\Games\_indice\iconos`).
- **Espera a Fran:** vaciar la cuarentena de la PC (3,7 GB; la de 44 GB ya no está) y si se va el Isaac viejo (`TBOI`, 1,8 GB).
- Friv de la PC tiene su lista propia (`era-flash-pc.json`): regenerar la PC ya no la pisa. Si Fran la quiere igual a la note, se
  cambia `flashpoint_lista` en el catálogo y se corre `friv-pc.ps1`.
- Un juego nuevo en la PC: al catálogo y `generar --maquina pc`; después `en-pantalla-pc.ps1 -Script refrescar-iconos.ps1`.

## 2026-12-24 - Friv: Angry Birds, tirar la base del otro y Bad Piggies (sólo en la note, decisión de Fran)

- 56 juegos nuevos en `era-flash.json` (grupos `dos-base`, `angry`, `construir`), bajados, con icono y acceso; indice de
  la note VERDE. Sin abrir ninguno: los prueba Fran. Detalle y los dudosos: `docs/era-flash.md` §9.
- **Mas tarde:** los mas jugados de a dos van primero y numerados, y una carpeta «00 - LOS MAS JUGADOS» (28); +15 juegos;
  aparecieron los Fireboy 1 a 4, que en la note faltaban por un defecto del indice. `docs/era-flash.md` §10.
- **LO ULTIMO (22 h): los clasicos de Friv.** El bartender que queria Fran es *The Right Mix* (Plug-In Media), ya puesto. Contra los
  menus reales de Friv (2007-2019) la biblioteca tenia 24 de 1.330: se sumaron 183 y 20 enlaces a friv.com, carpeta «00 - CLASICOS
  DE FRIV». Fuentes, metodo y lo que quedo afuera: `docs/era-flash.md` §13. FALTA que Fran los pruebe.
- **Antes: limpieza pedida por Fran.** Quedan 447 (447 de 447 en disco), carpetas 01 a 14. Los 1.289 que salieron se
  borraron con su si («Borralos»; lo corrio el: el borrado recursivo esta vedado a la sesion). Medido: la carpeta no existe,
  C: con 107,4 GB libres, indice VERDE. No queda nada pendiente de Friv. Ojo: la PC comparte la lista (`docs/era-flash.md` §12).
- **A la noche:** +134 (64 stickman, 70 de a dos) cruzando rankings con Flashpoint; carpetas «Stickman - los famosos» y
  «01 - Stickman de a dos»; «00 - LOS MAS JUGADOS» pasa a 40. `docs/era-flash.md` §11.
- **La PC no lleva esto: Fran, 2026-12-24, «Dejalo en la note».** No es un pendiente. Si lo pide: `scripts/friv-pc.ps1` freno porque hay un `java` corriendo (el Minecraft). Ese server queda siempre
  prendido, asi que el freno va a saltar siempre: con el si de Fran, `friv-pc.ps1 -AunqueJueguen` con nadie jugando.

## Isaac de a dos, PC + notebook vieja (2026-12-21, 22:00, EN LA PC)

- Elegido: el juego corre **sólo en la PC** en coop local y la note vieja recibe la imagen por **Sunshine (PC) +
  Moonlight (note vieja)**. El online de Rep+ no anda con el repack. `docs/isaac-coop-dos-maquinas.md`.
- Hecho en la PC: respaldo de `My Games\Binding of Isaac Repentance+` (8 archivos, MD5 iguales) en
  `C:\Games\_deshacer\isaac-coop-2026-12-21`; `EnableMods=1` (EID, Planetarium, POG, la danza y MCM, ya estaban en
  `mods\`); `FoundHUD=1` ya estaba. El slot 1 venía guardando con mods apagados (9076 bytes al 16/12, log «ReadOnly to False»).
- Medido: la PC tiene un mando «Wireless Controller» y ViGEmBus ya instalado; la note vieja contesta ping por ZeroTier;
  la note principal no contestó SSH (apagada), así que la note vieja no se pudo tocar.
- **Sunshine instalado por Fran** (22:15; `winget ... --source winget`: sin `--source` falla por la tienda de Microsoft):
  servicio corriendo, escucha 47984/47989/47990/48010, firewall de entrada abierto, ZeroTier y Ethernet como Privada (medido).
  La note principal sigue sin contestar SSH: Moonlight en la note vieja lo instala Fran a mano.
- **22:40:** `todo-note-vieja.ps1` corrido por Fran en la note vieja: **la PC entra por SSH** (`ssh -i ~\.ssh\note-desde-pc
  Usuario@10.147.20.179`, medido; la primera conexión tardó en el saludo, ConnectTimeout 40). Desde la note vieja **no
  baja nada de github.com** (`InternetOpenUrl failed`, Invoke-RestMethod sin conexión); raw.githubusercontent sí. Moonlight
  6.2.0 se bajó en la PC (firma válida de Cameron Gutman, 55 920 336 bytes, `C:\Games\_instaladores\moonlight`), se pasó
  por scp e instaló en silencio (salida 3010 = pide reinicio; el exe está). Tarea `MoonlightEmparejar` en la note vieja
  (interactiva, `pair 10.147.20.3 --pin 4071`): Moonlight abierto esperando el PIN; **borrar la tarea después**.
- **isaac-ng.exe pedía administrador** por una marca `RUNASADMIN` en `HKCU\...\AppCompatFlags\Layers` (el manifiesto dice
  `asInvoker`). Sacada (deshacer en `C:\Games\_deshacer\isaac-coop-2026-12-21\runasadmin.txt`); Fran tiene la misma marca en
  otros 11 juegos, no se tocaron. **23:31: Isaac abierto en la pantalla de Fran** (proceso con ventana, sesión 5) con los 5
  mods cargados y EID v5.26 (log). Ojo: las tareas programadas siguen dando 0x800702E4 con Isaac aunque arranca bien con
  `Process.Start` sin shell (sin explicar).
- **23:37, ANDANDO:** la note vieja estaba en ahorro de energía (se cortaba la red): con cargador ya no se duerme ni
  hiberna (pantalla 30 min) y Wi-Fi/Ethernet sin ahorro. Fran creó el usuario de Sunshine y emparejó «note vieja»
  (`sunshine_state.json`, medido). La tarea `MoonlightEmparejar` se borró; queda **`MoonlightJugar`** en la note vieja
  (`Moonlight.exe stream 10.147.20.3 Desktop`, interactiva): desde la PC se relanza con
  `Start-ScheduledTask MoonlightJugar` por SSH. Sunshine transmitiendo (log: h264_nvenc, 60 fps, 2560x1440) con Isaac abierto.
- **Los dos con teclado (pedido de Fran, 23:45):** Isaac toma UN teclado (foros de Steam); el de Joaqui se convierte
  en mando virtual en la note vieja con **Keyboard2Xinput 1.2.1** (mirror RDCH106 en GitHub, .NET, Defender limpio) y
  Moonlight lo pasa a la PC. Instalados en la note vieja por la sesión: VC++ x86 (salida 0) y **ViGEmBus 1.22.0**
  (firma Nefarius, servicio Running). Copiado a `C:\Games\teclado-a-mando\Keyboard2Xinput`; el `mapping.ini` propio
  (WASD = stick, flechas = disparo, Espacio = RT, E = LT, Q = RB, Ctrl = LB, Esc = START, Tab = BACK, F12 apaga/prende)
  está en `C:\Games\_instaladores\teclado-a-mando` de la PC y **falta copiarlo**. Arrancarlo (tarea `TecladoAMando`, al
  iniciar sesión) lo frenó el modo automático: lo aprueba Fran. Orden: Moonlight primero, después el conversor.
  **23:44, con el sí de Fran:** mapping copiado, `TecladoAMando` registrada (al iniciar sesión) y corriendo con Moonlight;
  Sunshine: «Gamepad 0 will be Xbox 360 controller»; la PC ve «Controlador de Xbox 360 para Windows» (medido). Falta que
  Joaqui pruebe que su teclado mueve SU personaje y no el de Fran (sin medir).
  **00:05 (22/12):** anda, pero Fran: «al cambiar de dirección tarda» y «cargando el disparo a veces no se mueve». En
  `k2x.log`: con dos direcciones opuestas apretadas, soltar una deja el eje del stick en 0 (LRIGHT up 12,744 con LLEFT
  apretado) = la falla SOCD conocida (`probable` como causa de lo que ve Fran). Arreglo: WASD a la **cruceta**
  (UP/DOWN/LEFT/RIGHT) y el log del conversor apagado (`level OFF`; anotaba cada tecla en el SSD que se traba; respaldo
  `.config.antes`). Si sigue sin moverse al cargar: probar si el teclado del ASUS hace ghosting (foros de Steam lo
  señalan como causa típica) y, si sí, pasar el disparo a IJKL.
  **00:09:** teclas iguales a las de Fran (leídas de su `inputconfigs.dat`; copia en `scripts/teclado-a-mando/mapping.ini`).
  **00:21: Sunshine «CLIENT DISCONNECTED»** con la red arriba (ping 0-4 ms, Ethernet Up) y Moonlight vivo: causa sin medir.
  Relanzado por SSH (Moonlight y después el conversor): transmite otra vez a las 00:22 y el mando sigue en la PC. Si se
  repite: probar Moonlight contra la IP de la casa (PC 192.168.1.5, note vieja 192.168.1.2) en vez de ZeroTier.
- **2026-12-24: `TecladoAMando` deshabilitada** (Fran pidio el teclado normal en la note vieja). Para el coop hay que
  prenderla otra vez. Fran lo probo: «Anda bien». `docs/notebook-vieja.md`, «Teclado normal».
- **Falta (viejo):** crear el usuario de Sunshine en `https://localhost:47990`; Moonlight en la note vieja y emparejar con el PIN; jugar y mirar
  que el log de Isaac diga «ReadOnly to False» con mods. Si las stats del jugador 2 no salen, Stats+ sólo existe en
  el Workshop (sin releases en GitHub, medido): Fran baja el zip.

## Notebook vieja (2026-12-17): Isaac copiado y arreglo del SSD puesto

- Falta que Fran **reinicie** y abra el Isaac; despues medir trabas, FPS y guardado. Todo en `docs/notebook-vieja.md`.

## RETOME (2026-12-21 18:55, EN LA PC) - Overclock de RAM y procesador: Fran lo aplica en la BIOS

- **Leer primero** `docs/gta-vi-comunidad.md` §8 (lo medido de fábrica, el chip, los valores y qué hacer si hay problemas).
  Necesidad: `.\cascada.ps1 juegos-casa -Necesidad investigar` y `.\cascada.ps1 -Sistema juegos-pc ...`.
- **La RAM es Hynix 8 Gb AFR** (etiqueta ver5.30, 2017; `probable`). De fábrica: 3000 CL16-17-17-35 con el bus interno a 1700 (desparejo).
- **Fran decidió** (21/12 18:50): sin pruebas ni comparaciones; se deja permanente y se ajusta si hay problemas. Lo juzga él a ojo.
- **19:05: 3400 no arrancó** (la placa volvió sola a 2133 JEDEC, medido). **19:15, segundo intento** (sin verificar al escribir esto):
  DDR4-3200 CL16-19-19-38, 1,40 V, FCLK 1600, SoC 1,10 V, SoC/Uncore OC Mode prendido, Curve Optimizer −20 (ya estaba así antes de hoy).
  Perfil 1 de la BIOS = lo de antes (3000). Si vuelve a dar 2133: no reintentar más alto; volver al perfil 1 o probar 3200 CL18-20-20.
- **19:22: 3200 CL16 quedó** (medido: MCLK = FCLK = UCLK = 1600), TestMem5 9 min sin errores (cortado por Fran). **19:40, tercera visita**
  (sin verificar al escribir esto): perfil 2 = 3200 andando; tiempos chicos ajustados y PBO Limits Motherboard con tope de 90 °C (§8.4).
  Techo +200 MHz: no, hasta que haya un disipador mejor (Fran preguntó si conviene comprar uno: sí, si sale barato; §8.4).
- **19:56, medido** (§8.5): 3200 con tRC 58 (los tiempos chicos entraron), 7-Zip +13,7 % contra el 15/12; el tope de 90 °C entró, pero el
  PBO «Motherboard» no: EDC sigue en 95 A y en el tope con 6 y 16 hilos. **Cuarta visita** (sin verificar al escribir esto): PBO Limits
  Manual 142 W / 95 A / 140 A. Verificar con `medir-procesador.ps1`: en la tabla de CPU-Z, fila 010, la tercera columna tiene que dar 140.
  En la misma visita, segundo intento de **3400** (1,45 V, 18-21-21-42, tRC 64, tRFC 510, ProcODT 48; perfil 3 = 3200 afinado). Si
  Win32_PhysicalMemory da 2133: Fran carga el perfil 3 y vuelve a poner el PBO a mano; no se reintenta 3400.
- **20:14: 3400 falló otra vez** (volvió a 3200, perfil 3). **Último intento** (§8.6, sin verificar al escribir esto): 3333 CL16-20-20-40,
  1,45 V, VDDP 0,900, ProcODT Auto, y PBO a mano 142/95/140. Si falla, la memoria queda en 3200 afinado y no se prueba más.
  Falta medir si el PBO a mano sube el EDC (tabla de CPU-Z, fila 010, tercera columna = 140).
  Verificar al volver: Win32_PhysicalMemory 3200, ZenTimings con Trfc 480 y Trc 58, y `scripts\medir-procesador.ps1` (3 min, admin).
- **Primer paso al volver:** medir. `Win32_PhysicalMemory` tiene que dar 3400; ZenTimings (`C:\Games\_herramientas\oc\ZenTimings`,
  admin: Fran acepta, PawnIO ya instalado) con la cámara deja la captura en `ZenTimings\Screenshots`: MCLK = FCLK = UCLK = 1700.
  Después, sin pedirle nada a Fran: `WHEA-Logger` en el registro Sistema, y la próxima partida en `C:\Games\_registros\rendimiento-*.csv`
  y `logs\launcher.log` de VODKA contra los 33,7 FPS del 17/12.
- **Herramientas puestas:** ZenTimings 1.43 y TestMem5 0.13.1 en `C:\Games\_herramientas\oc` (oficiales, Defender limpio); manuales E18263
  y E17112 en `oc\manuales`. VIrage quedó pausado otra vez. `comparar-runners.ps1` corregido: `vodka081` = `GTA VI - VODKA`.
- **Pendiente de la sesión:** registrar la lección de la serie escrita en el repo público (el modo automático frenó el commit) y el
  defecto: la regla 5 de `verificar-estructura` busca mails y teléfonos, no seriales.

## RETOME (2026-12-21, 21:00, EN LA PC) - GTA VI en VODKA 0.9.0-rc.4, pedido de Fran; falta jugarla

- **Como quedo:** la 0.9.0-rc.4 es la principal (`C:\Games\GTA VI - VODKA`, mismo acceso); la 0.8.1 en `C:\Games\GTA VI - VODKA 0.8.1`
  y la 0.7.7 en `... 0.7.7 (anterior)`. Partida y ajustes copiados de la 0.8.1 (47 archivos, MD5 iguales); respaldo previo en
  `C:\Games\_respaldos\gta6-2026-12-21-pre09`. Volver = renombrar carpetas.
- **Interruptores** (`scripts/vodka-variables.txt`): `LARP_DSTORAGE_STORE_ZLIB=0` (congelones de la 0.9, #4993) y el perfil de 16 GB.
- **Ajustes:** los que eligio Fran en el lanzador de la 0.8.1 (reconstruccion de rayos, Reflex + Boost, calidad alta en casi todo,
  gente 75 %, trafico 65 %, distancia 80 %, tope 40). Sin medir: si la placa llega al 95-99 % y baja de 30, lo primero que se apaga es la
  reconstruccion de rayos (F10).
- **Lo primero de la proxima sesion:** `python scripts/leer-vodka.py --cambios` dice que toco Fran desde esta lectura, sin fotos.
- **La primera vez que abre la 0.9 puede tardar 10-15 min en la carga** (arma las tuberias de arranque; #5140 midio ~12 min). La segunda, menos de un minuto.

## RETOME (2026-12-21, EN LA PC) - GTA VI pasado a VODKA 0.8.1 en frio; falta jugarlo

- **Leer primero** `docs/gta-vi-comunidad.md` §7 (runners, driver, PC, lo medido con VIrage). Necesidad: `.\cascada.ps1 juegos-casa -Necesidad investigar`.
- **Como quedo:** VODKA **0.8.1** en `C:\Games\GTA VI - VODKA` (acceso «GTA VI (VODKA)», igual que antes), ajustes del 17/12, perfil de
  16 GB (`vodka-variables.txt`). La 0.7.7 entera en `C:\Games\GTA VI - VODKA 0.7.7 (anterior)`: volver = renombrar las dos carpetas.
  Respaldo de partidas y ajustes: `C:\Games\_respaldos\gta6-2026-12-21`. LMB 0.8.1 en `C:\Games\GTA VI - LMB` (alternativa, sin acceso).
- **Lo que falta:** que Fran juegue 10 minutos manejando por la ciudad **con su sesion cerrada** (ocupa 10,4 GB) y comparar con el 17/12:
  33,7 FPS y 13 tirones de mas de 100 ms. Si la 0.8.1 anda peor, volver a la 0.7.7.
- **Pendiente de un si de Fran:** borrar lo que sobra (lista en el cierre de la sesion del 21/12; ~36 GB: 0.7.7 anterior, 0.9, LarpCity,
  Gimzzy, Dagorhir, MiniXS, descargas) y la cache DXCache de su usuario (10,9 GB, se rehace sola).
- **VIrage pausado:** `C:\Games\_herramientas\virage\virage.exe.pausado` (renombrado para cortar la tanda). Volver a `.exe` para medir.
- **Driver 591.86: no tocar** (621.47 pierde en escenas de procesador; 617.42 da pantalla negra en una 3090).
- **Overclock, revisado el 21/12** (`docs/gta-vi-comunidad.md` §7): los núcleos solos no valen (+2-4 %); **la RAM sí puede** (+5-10 %
  estimado, de 3000 a 3600 con el bus interno 1:1). Sesión aparte, en la BIOS, si Fran la pide: primero identificar el chip Hynix,
  después subir de a un paso con prueba de estabilidad, y medir con la misma partida.

## (reemplazado por el RETOME del 2026-12-21) RETOME (2026-12-17, EN LA PC) - GTA VI con la 0.7.7: equilibrado, falta jugarlo

- **Leer primero** `docs/gta-vi-comunidad.md` §6 (lo medido, el criterio, la predicción y lo que queda sin usar). Necesidad:
  `.\cascada.ps1 juegos-casa -Necesidad investigar`.
- **Qué frena:** en la ciudad, el procesador (94 %, un núcleo al 100 %), con la placa al 72-78 %: ~28 FPS con la 0.7.5.
- **Como quedó:** VODKA 0.7.7, Series X, 1440p, DLSS Calidad, distancia 80 %, gente 75 %, tráfico 65 %, tope 40, sin cuadros
  generados. Interruptores: `LARP_PINGPONG_EXCHANGE=0` y `LARP_SECONDARY_MIP_BIAS=0`. Se abre con el acceso «GTA VI (VODKA)».
- **Respaldo de antes:** `C:\Games\_respaldos\vodka-config-2026-12-17-077` (ajustes, partidas y registro). Volver: copiar los archivos.
- **Sombreadores de la 0.7.7:** **hechos** como `Juegos` (17/12, 10:37-10:45, código 0): 25 758 de 25 985, 227 salteados, igual que las veces
  anteriores; registro `vodka-sombreadores-Juegos-2026-12-17-1037.log`. VODKA leyó los ajustes nuevos sin rechazar ninguno.
- **Lo que falta:** que Fran maneje 10 minutos por la ciudad. Se espera 32-37 FPS y 20-30 % menos de dibujos por cuadro, contra la
  mediana de 27,8 FPS y 8213 dibujos del 16/12. Si se congela manejando, tope en 30 con F10.
- **Archivo de paginación fijo en 32 GB** (17/12, 11:19, con el sí de Fran): escrito y releído; **rige recién al reiniciar**, y el
  reinicio lo hace Fran. Comprobar después: `Win32_PageFileUsage` con 32768 y límite de memoria comprometida ~47 GB (era 27,3).
  Volver atrás: `scripts/fijar-paginacion.ps1 -Deshacer` (admin).
- El GTA sigue sin requisito escrito en `docs/10-requisitos.md` (pendiente desde el 14/12).

## 2026-12-16 20:40, EN LA PC - Fireboy and Watergirl 4 abría en negro: ARREGLADO en la PC

- **Causa (confirmada):** el juego no dibuja nada hasta que le contesta `api.configar.org` (Spil Games), que ya no existe. Flashpoint
  guarda esas respuestas en el zip del juego; el 2026-12-03 se pasó a Ruffle sólo el `.swf`.
- **Arreglo:** `scripts/instalar-fireboy4.ps1` (`-Deshacer` vuelve atrás) compila `ruffle-con-respuestas.cs`, que le sirve al juego esas
  respuestas desde `C:\Games\Fireboy y Watergirl\respuestas-4` y abre Ruffle. El `.swf` no se tocó. Sirve para otro Flash con el mismo mal.
- **Medido** con el comando del acceso, en un escritorio invisible: portada, menú, mapa, nivel 29 con un clic, y los dos personajes se
  mueven (D y flecha). Sin medir: que el avance quede guardado al cerrar y volver.
- **Falta en las otras copias:** el paquete de Friv para Agus y el pendrive (`friv-pendrive\extra`, en la note) llevan el 4 sin las
  respuestas y va a abrir en negro. Antes de mandarlos, sumar `respuestas-4` y `ruffle-con-respuestas.exe` y el acceso nuevo.
- **Ojo al probar:** `--no-gui` de Ruffle estira la imagen 22 píxeles y los clics parecen fallar. Se prueba con las opciones de Fran.

## 2026-12-16 01:05, EN LA NOTE - Friv a la notebook de Agus por wifi: FRENADO por Fran para jugar

- **No se retoma solo: espera que Fran avise** que terminaron de jugar. No queda nada corriendo en la note ni en la de Agus.
- **Va por la red** (Fran: «No, seguí por wifi», el pendrive no está). Medido: 1,9 MB/s como mucho (las dos en 2,4 GHz); son ~12 GB, casi 2 h.
  El router tiene 5 GHz y las dos placas lo aceptan: sería más rápido, sin probar; cambiar de banda corta el wifi unos segundos.
- **Llegó:** 365 MB de `friv-juegos.7z.001`, en `C:\Games\_friv-paquete\datos` de Agus. Retoma desde ahí.
- **Retomar** (todo en `C:\Games\_descargas\friv-pendrive` de la note, fuera del repo): `armar.ps1` (los juegos ya están en partes de
  400 MB; falta el programa y los accesos) y, en paralelo, `python mandar_friv.py` (retoma, pausa con Agus en Vegeta, 1 MB/s con otros).
- **Después:** SHA-256 de las dos puntas, `instalar-friv.ps1` por SSH (`agus.sh <script.ps1>`), abrir un juego, y borrar `_friv-paquete` de Agus.
- **Ojo:** `friv-a-pendrive.ps1` dice que un `.7z` que ya está, está entero. Es falso: al cortarlo quedó `friv-programa.7z` de 1,66 GB
  ilegible, con su nombre final (borrado). Si se corta el armado, borrar el último `.7z` antes de seguir.

## (reemplazado por el RETOME del 2026-12-17) 2026-12-15, 16:10, EN LA PC - GTA VI: ver si las estelas se fueron

- **Leer primero** `docs/gta-vi-comunidad.md` (causas, arreglos, opciones: no reinvestigar) y la última sección de
  `docs/gta-vi-larpcity.md` (el antes medido). Necesidad: `.\cascada.ps1 juegos-casa -Necesidad investigar`.
- **Como quedó:** VODKA 0.7.5, Series X, 1440p, DLSS Calidad, sin generación ni MFG Unlocker, nitidez 0,2, sombra del sol alta, tope 60.
  Interruptores en `C:\Games\_herramientas\vodka-variables.txt`. Se abre **sólo** con el acceso «GTA VI (VODKA)».
- **Lo que falta: que Fran juegue 10 minutos manejando** y diga qué ve. En `logs\launcher.log` de VODKA tiene que decir
  `render=1712x960` y **no** tiene que aparecer `lighting split: installed`. FPS: línea «fps, ms/frame», contra 38-41 de antes.
- **Si queda una mancha oscura sólo detrás de los autos** (#2981): F10, escalador del juego (`upscaler = off`), y reiniciar.
- **Si la ropa o las rejas cambian de color** (#2396): sacar el `#` de `LARP_PROMOTE_BINDINGS=0` en `vodka-variables.txt`, crear
  `vodka-preparar.pedido` con `full` y `schtasks /run /tn VODKA-sombreadores-Juegos`, con el juego cerrado.
- **Versión nueva de VODKA:** mirar si trae #2835 y #2751 o #2784; si los trae, se borran esos interruptores.
- El GTA sigue sin requisito escrito en `docs/10-requisitos.md` (P7 en rojo, pendiente desde el 14/12).

## POR LAS DUDAS - GTA VI en la notebook (guardado el 2026-12-15; Fran: «dejalo en un apartado de por las dudas»)

**No es un pendiente: no se le ofrece ni se le recuerda.** Se retoma sólo si Fran lo pide («quiero el GTA en la note»).
Nada quedó abierto ni copiado. Dos caminos:

1. **Copiarlo** (para jugar afuera o con la PC ocupada). Armado y probado en la PC, nunca corrido en la note.
   - En la PC, con VODKA cerrado: `scripts/gta-a-la-note.ps1`. Rehace la lista, abre la ventana del servidor (puerto 8135) e
     **imprime la línea** para la note; usar esa, no una vieja (la dirección de la PC puede cambiar).
   - La note, por cable al router y enchufada. Son 209 GB y 20 más de aire: el 14/12 le faltaban ~100. Si no entra, la línea
     lista lo que más ocupa y no baja nada. **Los tres God of War están sólo en la note**: antes de sacarlos, copia a la PC.
   - Se esperan ~20 FPS reales (#2699). Detalle: `docs/gta-vi-larpcity.md`, «Pasarlo a la notebook»; ajustes:
     `docs/gta-vi-comunidad.md` §5. Si VODKA cambió de versión, correr antes `scripts/probar-gta-note.ps1` (espera la 0.7.5).
2. **Verlo por la red desde la PC** (Apollo en la PC, Moonlight en la note; sesión 7 del plan). Sin armar. Es lo recomendado
   para jugar en casa: se ve como en la PC y no copia nada, pero la PC queda ocupada.

## 2026-12-15 (mañana, EN LA NOTE) - Friv en un pendrive para Agustín

- **Listo en `D:\Friv 2010` (medido):** 11,9 GB, SHA-256 igual en todos los archivos. Agustín abre `INSTALAR-FRIV`:
  17 GB libres, sin internet ni admin. Probado en la note en una carpeta aparte, desde el disco: 7,5 min, 21 892
  archivos iguales en tamaño, 1530 accesos, 1512 iconos, Defender sin avisos, y un juego abierto desde la copia.
  **Sin probar:** en una compu que nunca tuvo Flashpoint.
- **Pendrive:** SanDisk Cruzer Blade 16 GB, USB 2.0, FAT32. Lee 26 MB/s y escribe 6,9 MB/s. No se formateó: el límite es
  el pendrive, y tiene fotos de la familia. Friv suelto son 15,5 GiB (no entraba) en ~25 000 archivos; va en 5 grandes.
- **Juegos de PS2 sacados del pendrive**, con MD5 igual a otra copia: `ps2-casa/RUTAS.md`.
- **Defender puso en cuarentena 3 `.php` de la note** al empaquetar (`Flashpoint\Legacy\cgi-bin\susisu.ktkr.net` y
  `www.avenidacartum.com.br`): tablas de puntajes de dos sitios viejos. No viajan. No se restauraron.
- Rehacerlo: `scripts/friv-a-pendrive.ps1 -Extra <..>\extra\raiz -ExtraAccesos <..>\extra\accesos` (17 min) y
  `-Copiar D:`; `extra` está en `C:\Games\_descargas\friv-pendrive` (Ruffle y Fireboy 1 a 4, que sólo tiene la PC).

## RETOME (2026-12-15, 02:00, EN LA PC) - El GTA VI: acelerar el procesador, y medir

**Necesidad:** `.\cascada.ps1 juegos-casa -Necesidad nueva` (y `-Sistema juegos-pc` antes de cambiar algo). Opus, esfuerzo
alto, **sin agentes** (pedido de Fran). Se entra en la fase 0; el GTA va aparte y no tiene requisito escrito (P7 rojo).

**Como quedo la maquina:** 3090 con vBIOS del 05/03/21 y **Resizable BAR prendido** (BAR1 32768 MiB); BIOS de la ASUS
B450-F II 5602 con Above 4G habilitada, Resize BAR automatica; RAM 2x8 a 3000; HAGS si, VBS no, plan alto rendimiento.
Cuatro runners en `C:\Games\GTA VI - *` con los mismos ajustes (Series X, 1440p, tope 30, DLSS calidad, generacion 2x
FSR, Reflex). Ventilador por curva y registro de rendimiento corriendo como SYSTEM. Memoria liberada
(`scripts/liberar-memoria.ps1 -Deshacer` la vuelve).

**Tarea 1, el Ryzen 7 5700G: investigado y medido el 15/12 (02:00-02:20); NO se toco nada.** Todo en
`docs/gta-vi-larpcity.md`, «Acelerar el procesador». Disipador de fabrica; 79 C a fondo y 4,25 GHz, frenado por el tope de
corriente (`probable`); ganancia posible 1-3 % (estimada). Conclusion: no conviene todavia. Si la tarea 2 muestra cuadros
perdidos con el procesador al maximo y sin lecturas de disco: Curve Optimizer -10 en todos los nucleos, con el si de Fran,
viendo antes si Ryzen Master lo deja (**sin confirmar**, no se abrio). El antes y el despues se miden igual (3 min, con
admin, sin el vidrio): `scripts/medir-procesador.ps1 -Etiqueta despues`, contra `2026-12-15-0207-antes3` de
`C:\Games\_registros\procesador`.

**VODKA 0.7.5 salio el 15/12 (SIN instalar; esta la 0.7.3):** primero la partida de la tarea 2 con la 0.7.3, despues respaldo,
0.7.5 y la misma vuelta. Canales oficiales y que trae: `docs/gta-vi-larpcity.md`, «Donde publica VODKA».

**Tarea 2, la que sigue: medir lo ya hecho.** Cuando Fran juegue 10 min por la ciudad con VODKA: FPS en
`C:\Games\GTA VI - VODKA\logs\launcher.log` (linea «fps, ms/frame») y `C:\Games\_registros\rendimiento-*.csv`. Contra el
14/12 16:31-17:39: 30,0 FPS (escena casi quieta), GPU 71 %, RAM libre 2,9 GB prom y 1,7 min. Despues Gimzzy y Dagorhir
(el log de Gimzzy vive en el perfil de Juegos: `scripts/admin-runners-2026-12-15.ps1` lo copia).

**Como trabajar con Fran:** las ventanas de admin las abre la sesion y el acepta; los programas bajados de internet los
abre el; pip y winget se los niega el permiso a la sesion. Un paso para la BIOS se comprueba contra SU placa antes de
darselo. Investigar primero, siempre. Para entrar a la BIOS: `shutdown /r /fw /t 180` con admin.

**Primer comando:** `.\cascada.ps1 juegos-casa -Necesidad nueva`
## 2026-12-14 (13:05, EN LA PC) - GTA VI con VODKA casi listo; Fran se fue («avanza sin pedirme permisos»)

Detalle: `docs/gta-vi-larpcity.md`, «Armado de VODKA, tercera parte». Estado:
- **Listo y probado:** ventilador inteligente (SYSTEM; reposo silencioso, juego o >=56 C al 100 %), Afterburner sin
  tocar el ventilador, scripts de SYSTEM en carpeta cerrada (probado: un usuario comun no puede escribir), accesos
  «GTA VI (VODKA)» y «GTA VI (LarpCity, respaldo)» en el Escritorio publico, MFG Unlocker apagado, VODKA lee el
  `settings.ini` (DLSS equilibrado, Reflex, sin blur, tope 30).
- **Hecho:** sombreadores Full como Juegos (13:01-13:18, codigo 0, 25 758 tuberias). Para repetirlos sin admin:
  `Set-Content C:\Games\_herramientas\vodka-preparar.pedido full` y `Start-ScheduledTask VODKA-sombreadores-Juegos`
  (con la sesion de Juegos abierta).
- **Auditoria (`.claude/auditorias/2026-12-14-2f335edc.md`): 7 ROJOS en P7**, todos iguales: los commits de diseno
  del GTA (7754dc4, 2ed66cb, c4c4b0d, d855570, ad23dcd, 39aee85, 604dc29) citan `R-01`/`R-02` (restricciones) o
  nada, y el auditor exige IDs de nivel (`L0-…`, `L1-…`). La causa de fondo: el GTA VI **no tiene requisito
  escrito** en `docs/10-requisitos.md` (la meta «30 FPS estables, sin estela, en la PC de Fran» nunca se escribio).
  Primer paso de diseno de la proxima sesion del GTA: escribirlo (la puerta exige GtWR, catedra y NASA abiertos) y
  citarlo desde ahi. Los commits pusheados no se reescriben.
- **Ventilador sin oscilar: INSTALADO (15:32, Fran acepto la ventana que abrio la sesion), VERDE** por efecto:
  forzado a 100 % con 2808 rpm, vuelve a Auto a los 61 s, reposo en Auto a 0 rpm. Detalle en el doc, «tercera
  parte». (La ventana de admin la abre la sesion con `Start-Process -Verb RunAs`; Fran solo dice «Si».)
- **Primera partida medida (16:00-17:39, series-x 1440p DLSS quality, VODKA 0.7.3, ventilador por curva):** 685
  filas jugando: GPU 70 % prom (max 90; antes ~45 %), 65 C prom (max 68), ventilador estable en 70 % (la curva
  anda; oscilo 55<->Auto solo al calentar), 250 W; CPU 56 % prom (un nucleo al 70-100 %); **RAM libre 2,9 GB prom,
  1,7 GB min** (el juego 6,4-8,2 GB): la memoria sigue siendo el limite; VRAM 9,4 GB. Fran: «anda mucho mejor».
  Sin FPS medidos: el panel de VODKA quedo prendido (`perfOverlay`), F9 lo muestra. Afterburner no se usa en Juegos
  (pelearia con el control del ventilador).
- **GIMZZY LARP, segunda vuelta (18:30) -- CORRIGE la primera** (que lo daba «cerrado por Discord» copiando a
  gamegpu sin medir): es GPL y publica codigo y versiones en Gitea, `git.gtahub.st/gimzzy/GimzzyLarp` (medido por
  su API: V4.8 del 14/12 00:02Z, 224,5 MB, 13 311 descargas; V4.7 24 451). Sin SHA-256 oficial de la 4.8 (XSEmu
  fija la 4.7: `088fe67c…2756`, otro nombre de zip). 4.7/4.8: ahorro de RAM por defecto y aviso de memoria (nuestro
  cuello), lanzador con ventana, DualSense, arreglos NVIDIA de sombras/piel oscura y de fugas en sesiones largas;
  4.5.2 admitia una caida grande de FPS a los minutos «no arreglada». Comunidad (elotrolado 07/12): varios lo
  prefieren a los otros forks; otros no les arranca. Ranking BuildWatch: Gimzzy #6 93 %; nadie midio Gimzzy contra
  VODKA 0.7.x. Partidas compatibles (7952987A), carpeta propia (%APPDATA%\GimzzyLarp). Veredicto: **vale probarlo
  en paralelo** (carpeta aparte, partida copiada), recompila sombreadores la primera vez; se decide midiendo la
  misma escena con F9 en los dos. Falta el si de Fran a la descarga.
- **Los cuatro runners con los mismos ajustes (15/12 00:20):** Series X, 1440p, 30, DLSS calidad, generacion 2x FSR,
  Reflex, sin blur. VODKA medido: 30,0 FPS (escena casi quieta). Registro con MiniXS y perfil NVIDIA instalados.
  Falta que Fran maneje 10 min por la ciudad en cada uno. Posible mejora: Resizable BAR en la BIOS. Doc: «Ajustes en
  frio de los cuatro runners».
- **Resizable BAR: Fran lo prende en la BIOS (15/12 00:35).** Condiciones medidas: arranque UEFI, disco GPT, sin
  BitLocker, BIOS 5602. Pasos: CSM apagado, Above 4G Decoding prendido, Re-Size BAR en Auto. Comprobar al volver:
  `nvidia-smi -q -d MEMORY`, BAR1 total (antes 256 MiB; prendido, ~32768). Si sigue en 256 con la BIOS bien, falta
  el vBIOS de Zotac: no se flashea sin hablarlo con Fran.
- **Resizable BAR, afinado (15/12 00:45):** Above 4G Decoding **ya esta prendido** (la 3090 tiene sus rangos en 0x7FE0000000,
  arriba de 4 GB), asi que en la BIOS falta una sola opcion: Re-Size BAR Support. No se puede prender desde Windows (las
  herramientas que escriben la BIOS desde Windows se descartan por riesgo). vBIOS: el hermano 94.02.42.80.1F de Zotac figura
  en TechPowerUp con Resizable BAR si, el nuestro es .9F: `probable`, no haria falta flashear. Entrar directo:
  `shutdown /r /fw /t 0` con admin. El PBO va por Ryzen Master 2.14 (instalado), sin BIOS si lo permite la placa.
- **RESIZABLE BAR PRENDIDO, confirmado por efecto (15/12 01:50):** BAR1 = **32768 MiB** (antes 256). 3090 sana (x16, 24 GB,
  0 errores), RAM a 3000, Secure Boot 1. Hecho con el vBIOS de Zotac y Resize BAR en Automatica. **Falta:** que el log de un
  runner diga «GPU upload heaps (ReBAR) yes» y comparar RAM libre y FPS contra la partida del 14/12 (30 FPS, RAM libre
  1,7-2,9 GB, GPU 71 %). Guardar la ROM nueva con GPU-Z cuando se pueda. Despues: PBO por Ryzen Master.
- **vBIOS actualizado sin perder imagen (15/12 01:40), `probable`:** el programa de Zotac cargo nvflash.sys 01:40:10 y pidio
  el reinicio 01:40:31; la 3090 arranco bien (24 GB, x16, 350/385 W). Falta la prueba por efecto: Resize BAR en Automatica
  (y SR-IOV Deshabilitada, como estaba) y BAR1 = 32768 MiB. Despues, guardar la ROM nueva con GPU-Z.
- **vBIOS EN CURSO (15/12 01:30).** Fran dio el si y dijo que apago Resize BAR en la BIOS y que tiene el cable (no se puede
  medir desde Windows). PC preparada, todo VERDE. Corre el `ZT-A30900J-10P_rebar.exe`. **Al volver, lo primero:** 1) fecha
  del vBIOS con GPU-Z o guardando la ROM (05/03/21 = quedo; el numero de version NO cambia); 2) con imagen y todo bien,
  Resize BAR en Automatica; 3) BAR1 = 32768 MiB; 4) `preparar-actualizacion-placa.ps1 -Restaurar`.
- **Actualizacion del vBIOS LISTA PARA HACER, NO HECHA (15/12 01:20).** Archivo de Zotac revisado, respaldos en verde. El
  procedimiento, el plan B y lo comprobado: `docs/actualizar-vbios-3090.md`. Cambio sobre el plan de abajo: **primero
  Resize BAR Deshabilitada en la BIOS, se actualiza, y recien con imagen se prende** (asi evitaron otros la pantalla
  negra). Espera el si de Fran y un cable del monitor a la placa madre.
- **vBIOS de la Zotac: CONFIRMADO edicion vieja (15/12 01:15).** Fran guardo la ROM con GPU-Z; su MD5 `f7f54e00…b8f5` es igual
  a TechPowerUp 229495 (94.02.42.80.9F, 06/01/21, Resizable BAR no). La nueva es la 231771 (05/03/21, si, MD5
  `0563d1c3…ef96`). Respaldo de solo lectura: `C:\Games\_respaldos\vbios-zotac-3090` (no va al repo).
  **Plan, con el si de Fran en cada paso:** 1) el baja de Zotac «RTX 3090 Trinity OC VBIOS Update … Resizable Bar» (la
  pagina pide captcha) SIN abrirlo; 2) la sesion mira firma y que traiga la 94.02.42.80.9F del 05/03/21; 3) cerrar
  Afterburner, RTSS, GPU-Z y juegos, sin riesgo de corte de luz; 4) lo corre Fran y reinicia; 5) medir BAR1 (32 GB) y la
  linea «GPU upload heaps (ReBAR)» del log de Gimzzy. Si falla, segun NVIDIA (por resumen: su pagina 5165 da 403): no
  reiniciar y volver a correrlo. Rescate `probable`: video del 5700G por la placa madre y reescribir el respaldo.
- **Resizable BAR SI les sirve a los runners (15/12 01:05, CORRIGE «puede no sumar nada»):** `play.log` de Gimzzy, linea 136:
  «this card lacks GPU upload heaps (Resizable BAR): scratch memory is in the PC's memory, read over the bus». O sea: sin
  el, usa RAM de la PC, que es el cuello. No depende de la lista de juegos de NVIDIA. Cuanto gana, sin medir.
  GPU-Z (captura de Fran): todo en si menos «Resizable BAR enabled in BIOS: No». Ese renglon **engana**: caso identico
  (B450, Ryzen 5500, Zotac 3060 Ti; Tom's Hardware 3892062, 01/2026) resuelto actualizando el vBIOS de la placa.
  Modelo: **Trinity OC** (boost 1710, +10 % de consumo). Falta: guardar el vBIOS actual con GPU-Z (respaldo; su fecha
  confirma la edicion). La pagina de Zotac pide captcha: la baja Fran. No se flashea sin ese respaldo y su si.
- **Resizable BAR: la placa madre esta bien, falta el vBIOS (15/12 00:55, CORRIGE lo de abajo).** Foto de Fran: Above 4G
  habilitada y Resize BAR en Auto **ya de antes**. CSM apagado (Secure Boot = 1 en el registro). BAR1 sigue en 256 MiB. La
  version 94.02.42.80.9F existe **dos veces** en TechPowerUp con el mismo numero: 2021-01-06 (Resizable BAR no, 256 MB) y
  2021-03-05 (si, 32 GB). Por descarte, la nuestra es la de enero: `probable`. Que CPU-Z muestre la capacidad no prueba
  soporte: las viejas tambien la traen, limitada a 256 MB. **Como se confirma:** fecha del BIOS en GPU-Z o la lista de tamanos
  admitidos (registro 0xBB4). GPU-Z lo corre Fran (la sesion no tiene permiso). Flashear el vBIOS: solo con el si de Fran,
  el archivo de Zotac de su modelo y respaldo del actual; ganancia estimada 0-10 %, y el driver de NVIDIA lo activa por
  juego, asi que puede no sumar nada en los runners. Fran prendio SR-IOV «por las dudas»: no suma ni molesta.
- **Camino confirmado con ASUS para ESTA placa (BIOS 5602):** la opcion existe desde la 4007 y la 4204 la mejoro para RTX 30
  (notas de version de la B450-F II). Boton «ReSize BAR» en la primera pantalla (guia ASUS 1046107, ejemplo en otra placa), o
  F7 > Advanced > PCI Subsystem Settings > Re-size BAR Support = Auto (guia ASUS). El manual E18263 no se pudo leer.
- **Memoria liberada (15/12 00:28, aprobado por Fran, VERDE):** `scripts/liberar-memoria.ps1` (`-Deshacer` vuelve todo; estado
  en `C:\Games\_respaldos\liberar-memoria`): Edge sin precarga, grabacion de fondo apagada en Fran y Juegos, tres servicios a
  Manual, uTorrent y Epic fuera del arranque (los otros cuatro ya estaban apagados). Falta medir el efecto jugando.
- **Despues del Resizable BAR, y por separado: PBO del 5700G** (Fran dijo si). Auditado sin nada que ganar: RAM ya a 3000,
  VBS apagado, HAGS prendido, plan de energia alto. La sesion de Fran abierta ocupa 8,3 GB: se juega con ella CERRADA.
- **Banco de prueba de runners armado (19:30, Fran: «descarga todos los que consideres oportunidades»):** cuatro
  carpetas en `C:\Games`, cada una con la partida copiada (12 archivos) y su acceso «GTA VI (…, prueba)» en el
  Escritorio publico (`scripts/accesos-pruebas-gta.ps1`, con admin):
  - **Gimzzy 4.8** (`GTA VI - Gimzzy`; Gitea oficial, sin SHA oficial: 34AD1EF2…94C4; `game-dir.txt` y `data\`
    que copia una vez a %APPDATA%\GimzzyLarp; tope 30 en `options.ini`).
  - **Dagorhir 0.3.3 Universal** (`GTA VI - Dagorhir`; GitHub dagorhir-larpiest, SHA = SHA256SUMS; creado el 09/12,
    10 descargas; su medicion propia: 0,1 % bajos 30,5 contra 17,5 de VODKA 0.7.0 con promedio parecido, en
    9800X3D+5090). `jugar.cmd` fija juego, datos, cache y 30; DLSS/D3D12/Streamline copiados de VODKA.
  - **MiniXS 2.2.1** (`GTA VI - MiniXS`; GitHub Androtim, SHA = el publicado; pensado para 4-16 GB). `jugar.cmd`:
    `play … --series-x --dlss quality --fps 30`. **El registro no lo anota**: Fran cancelo la ventana que sumaba
    `MiniXS` a la lista (el cambio esta en el repo, falta instalarlo).
  - La sesion no ejecuta ninguno (los abre Fran en Juegos). Facebook (con la sesion de Fran): VODKA es el mas
    recomendado en Steam Argentina («el mejor port para nvidia», 3070+16 GB «perfectamente bien»); Gimzzy tiene
    fans (75-90 FPS 4K con FG 4x, en placas grandes). Reddit bloqueado para la sesion; Discord sin probar.
  - Comparacion: misma escena, mismo ajuste (Series X 1440p DLSS calidad 30), panel de cada uno a la vista.
- **El mejor y el segundo (Fran: «probar ambos»; tablero gta6pcportstatus 14/12):** 1) **VODKA 0.7.3** (instalado;
  el de mas uso, absorbio en 0.7.1 el trabajo de Whiskey). 2) **Gimzzy 4.8**: otro linaje (CNF + Darner), ahorro de
  RAM por defecto. Descartados para esta PC: **Whiskey** (fork de VODKA 0.7.0, +5,1 % medido, ya credited en VODKA
  0.7.1; su repo da 404 en la API hoy), **Clancy** (fuerte en AMD/Linux), **MiniXS** (de reserva si la RAM no
  alcanza: 4-16 GB, 80 % sin crash), **Kelvaroq** (privado; hay un troyano con su nombre).
- **VODKA actualizado a 0.7.3** (15:45, sí de Fran): verificado por SHA-256, sin recompilar, config intacta;
  respaldos de la partida y de los archivos de 0.7.2 en `C:\Games\_respaldos\`. Doc: «VODKA 0.7.3».
- **Ajustes en frio (15:55, plan al 92 %):** el lanzador habia quedado en series-x 2560x1440; se volvio a
  **series-s** (16 GB de RAM, el cuello medido era memoria y CPU, la GPU al ~45 %), se mantuvo 1440p y se paso
  DLSS a **quality** (sobra GPU). XeSS, FSR, DLSS INT8 y NR-compat ya estaban bajados; **Neural Rendering no se
  prende**: pide driver 610.88+ (hay 591.86) y gasta GPU. Respaldo de config en
  `C:\Games\_respaldos\vodka-config-2026-12-14-1555`. El lanzador estaba abierto en Juegos: Fran lo cierra y lo
  reabre, y mira que diga Series S (si lo pisa al cerrar, se elige a mano).
- **Falta, y solo Fran:** jugar en Juegos con su sesion CERRADA desde «GTA VI (VODKA)»: ver que carga la partida
  de las 11:55, probar el DualShock 4 (SDL, esquema PlayStation) y dejar que el registro mida. Despues: leer
  `C:\Games\_registros\rendimiento-*.csv` y el log de VODKA, y decidir resolucion, DLSS y Series S/X con Fran.

## 2026-12-14 (madrugada, EN LA NOTE) - Ejecutando el pedido de abajo (Fran se fue a dormir: «no preguntes»)

- **Guardado de TLOU 2 respaldado (medido):** 28 archivos de 4 carpetas (Documentos 21 / 64 MB, Roaming\Naughty
  Dog 3, Local 1, Public\Steam\RUNE\2531310 3) en `C:\Games\_respaldos\tlou2-2026-12-13\`, `md5.csv` con 0 distintos.
- **PARA LA SESIÓN DE LA PC: «God of War en la note: 2106 archivos verificados, arranca».** Copia por
  `scripts/traer-carpetas.ps1` terminada: 2106/2106 por SHA-256, exit 0, en `C:\Games\PS3-ISOs\` (GoW 3 108
  archivos 40,2 GB; Collection 47 / 21,9 GB; Volume II 1951 / 16,8 GB; 0 `.parte`). Los tres PARAM.SFO dicen su
  serial. **God of War III arrancó** en el RPCS3 de la note (título de la ventana: «FPS: 51.40 | Vulkan | God of
  War® III [BCES00510]», medido a los 50 s; se cerró). Las dos Collection no se abrieron: probable, mismo camino.
  Ya se pueden sacar de la PC (Fran dijo «trae de la pc **move**»); eso lo hace la sesión de la PC.
- **Índice de la note VERDE** (57 juegos, 472/472 accesos, 0 sin catalogar): los tres en `04 - PS3`. Arreglo:
  el lanzador ps3 de respaldo (`si_no_hay`) en `indice.py`, y en el catálogo `^BCES00791\b` en vez de `$` (el
  regex se compara contra «id + nombre», el `$` no calzaba nunca y las Collection salían «sin_lanzador»).
- **Ojo, GoW III doble en la note:** el acceso del índice abre la copia VIEJA (18,9 GB, 109 archivos, de 2020) del
  RPCS3 0.0.37 de `Escritorio\Juegos\Emuladores` + `Juegos de emulador\BCES00510- GOD OF WAR 3`; la que se midió
  arrancando es la nueva de `C:\Games` (40,2 GB). Sin guardado de GoW en ninguno de los dos. Si Fran dice, se
  borra la vieja (libera ~19 GB) y el acceso pasa a la nueva.
- **RPCS3 de la note:** `games.yml` con BCES00510, BCES00791 y BCES01277 (respaldo `games.yml.antes-gow-2026-12-13`).
- **TLOU 2 BORRADO (medido):** la carpeta ya no existe y C: pasó de 22,1 a **111,8 GB libres**, con los GoW
  adentro. Índice de la note regenerado: VERDE, 56 juegos, 467/467 accesos, 0 accesos de TLOU 2. Queda una entrada
  de desinstalación huérfana en HKLM (`{42018136-...}_is1`) para limpiar con admin.
- El paso 0 (SSH de vuelta) **no se hizo**: pide la ventana de admin y Fran dormía.
- Detalle chico: `traer-carpetas.ps1` termina diciendo «Abrí la carpeta 'Friv 2010'» aunque traiga otra cosa.
- **2026-12-14, a la mañana (Fran: «Sí, borralo» y «necesita espacio para el gta»):** borrado el GoW III viejo de la
  note (109 archivos, 18,9 GB) y su acceso en `games\shortcuts` del RPCS3 0.0.37; el índice ahora lo abre con
  `C:\Games\RPCS3` (VERDE, 56 juegos, 467/467, medido). **En la PC, borrados los tres GoW de `Downloads`** (God of War
  3, 108 archivos; Collection, 47; Volume II, 1951): antes de cada borrado se contó igual que en la note. La PC pasó
  de 4,2 a **82,7 GB libres**. Ojo: la Collection tenía un archivo oculto (sin `-Force` daba 46). **La sesión de la PC
  ya no tiene que borrar nada de los GoW.**

## 2026-12-14 (despues de las 12:40, EN LA PC) - armado de VODKA, primera parte

Hecho: script de runtimes y README leidos (todo lo que se va a bajar es del fabricante), carpetas `data` y `cache`
creadas junto a `vodka.exe`, partida copiada (12 archivos, MD5 iguales). Espera a Fran: cerrar el GTA viejo (sigue
abierto en `Juegos`) y el si a las descargas. Detalle: `docs/gta-vi-larpcity.md`, «Armado de VODKA».

## 2026-12-14 (12:40, EN LA PC) - VODKA bajado e instalado; el armado sigue en una sesion nueva

Fran: «baja el mejor launcher», «apruebo todo lo que propongas», «manejalo vos» (la sesion nueva). Hecho: VODKA
v0.7.2 `vodka-win64.zip` (19 959 097 bytes) en `C:\Games\_descargas\vodka-0.7.2\`, SHA-256 `1409b689...e23760`
igual a `SHA256SUMS.txt` y al digest de GitHub; Defender sin hallazgos; extraido a `C:\Games\GTA VI - VODKA\` con
`vodka-portable.txt` (196 archivos, 53 MB; `vodka.exe` y `vodka-launcher.exe` sin firma). LarpCity sin tocar.
Partida: ultimo guardado 11:55:02 (respaldado); la sesion de Juegos quieta desde las 11:59 con `larp` abierto.
Falta todo el armado: runtimes, carpeta del juego, partidas, sombreadores, mando, medir, ventiladores.

## 2026-12-14 (12:30, EN LA PC) - GTA VI: ajustes fijos, registro de rendimiento, Vodka a decidir

Todo el detalle y las fuentes: `docs/gta-vi-larpcity.md`, sección «Segunda vuelta».

1. **Hecho:** `C:\Games\GTA VI - LarpCity\Larp\user.ps1` (DLSS Equilibrado, Reflex, sin motion blur, tope 30; rige al
   próximo arranque). Tarea `Registro-rendimiento-juegos` (SYSTEM) que graba en `C:\Games\_registros\` solo con el
   juego abierto. Partidas respaldadas en `C:\Games\_respaldos\gta6-partidas-2026-12-14-1216\` (MD5 iguales).
2. **Lo primero de la próxima sesión:** leer el CSV del día que Fran jugó **en Juegos con su sesión cerrada**
   (columna `en_pantalla` = `PCFRAN\Juegos`). GPU 95-100 % = placa (bajar DLSS a Rendimiento); un núcleo 90-100 % con
   GPU baja = CPU (Vodka, o PBO/RAM más rápida); RAM libre < 1 GB con páginas/s altas = memoria (más RAM).
3. **Si Fran dice sí a Vodka:** bajar `vodka-win64.zip` v0.7.2 de `github.com/skuza-oss/vodka` con `SHA256SUMS.txt`,
   comparar el hash, Defender, carpeta `C:\Games\GTA VI - VODKA` (modo portátil), copiar `saves`, perfil Series S,
   preparar sombreadores (30-60 min). LarpCity queda como estaba.
4. **Ventilador:** el Afterburner 4.6.5 no lo controla (pedido 60 %, quedó 78 %). Si Fran igual lo quiere al 100 %:
   FanControl (Rem0o) o la utilidad de Zotac (la placa es Zotac, subsistema 19DA); las dos son descargas a pedir.
5. **Mando:** Fran conectó un **DualShock 4** (PS4, USB, `VID_054C PID_09CC`) y quiere los controles «como en PS5».
   La PC tiene ViGEmBus (el de DS4Windows) y no hay DS4Windows ni Steam corriendo. Con Vodka: SDL3 en Runtimes y
   «PlayStation input» = SDL (README de Vodka); el plan B es DS4Windows (mando de Xbox virtual). Lo que pide Fran del
   runner, en orden: el mejor para su PC con menos fallas visuales, el más configurable y transparente para que la
   sesión intervenga; gráficos contra rendimiento lo maneja él después.
7. **Mensaje de retome** (el mismo que quedó en el chat):

   ```
   Retomar juegos-casa en la PC (PCFRAN, usuario Fran): GTA VI, pasar a VODKA y configurar el DualShock 4.
   0. Misma PC: el perfil carga solo. Si no: bash .claude/nube/traer-perfil.sh en claude-acceso.
   1. git pull en claude-acceso; .\cascada.ps1 juegos-casa -Necesidad ninguna y leer lo que pida la puerta;
      despues docs/gta-vi-larpcity.md (seccion "Segunda vuelta") y este bloque del HANDOFF. NO rehacer la
      investigacion de runners: esta en el doc con fuentes.
   2. Fase 0 (Pre-A) del proyecto; el GTA va aparte. Cierra este tramo: GTA en VODKA cargando la partida,
      el DualShock andando, y un CSV de C:\Games\_registros jugado en Juegos con la sesion de Fran cerrada.
   3. Sonnet, esfuerzo medio, sin fan-out: runbook decidido (bajar, hash, instalar, partidas, medir).
   4. Maquina: LarpCity 1.3.1 en C:\Games\GTA VI - LarpCity\Larp con user.ps1 (DLSS equilibrado, Reflex,
      sin blur, tope 30); juego en C:\Games\Grand Theft Auto VI\_game; tarea Registro-rendimiento-juegos
      (SYSTEM) -> C:\Games\_registros\rendimiento-AAAA-MM-DD.csv; partidas respaldadas en
      C:\Games\_respaldos\gta6-partidas-2026-12-14-1216; el Afterburner 4.6.5 no mueve el ventilador
      (originales en C:\Games\_respaldos\afterburner-2026-12-14); DualShock 4 USB (VID_054C PID_09CC),
      ViGEmBus instalado, sin DS4Windows.
   5. Resuelto: runner = VODKA 0.7.2 (skuza-oss/vodka), LarpCity de respaldo; estela = motion blur y TAA
      del juego; ventilador no limita (61 C, sin recortes); RAM: 1x8 o 2x4 = 24 GB, ideal otro kit 2x8.
   6. Primer comando (con el si de Fran): bajar vodka-win64.zip y SHA256SUMS.txt de la release v0.7.2 a
      una carpeta nueva y comparar Get-FileHash -Algorithm SHA256 contra la lista.
   7. Medir: en el CSV, en_pantalla = PCFRAN\Juegos; gpu_uso, cpu_nucleo_max y ram_libre_mb dicen el cuello.
   ```
8. **Arranque con 7 rojos** (triage de lecciones, Drive, fases, catálogo, nube, telescopio, retiro): sin tocar en esta
   sesión; la lección #6 repetida (actor por efecto) exige `aprender.py subir 6`.

## 2026-12-13 (23 h) - PARA LA SESION DE LA NOTEBOOK: TLOU 2 afuera, God of War adentro

Lo pidio Fran desde la sesion de la PC (sus palabras: «borra el tlou2 vos en la notebook y guarda su progreso
antes»; «pasa los god of war a la notebook para liberar espacio»). La PC no entra a la notebook (no hay SSH de la
PC a la note), por eso lo hace esta sesion. El sí de Fran para borrar TLOU 2 de la note ya esta dado, con la
condicion del respaldo de la partida.

0. **SSH de ida y vuelta** (Fran: «quiero que sea full duplex esa conexion por ssh»): correr UNA vez, en la
   note, `proyectos\ingenieria\pc-casa-control\scripts\preparar-ssh-note.ps1` (pide admin: Fran acepta la ventana).
   Instala el OpenSSH Server de Windows y deja entrar SOLO la llave de la PC y SOLO desde 10.147.20.3 (la IP de
   ZeroTier de la PC). Se deshace con `quitar-ssh-note.ps1`. Desde la PC se prueba con
   `pc-casa-control\scripts\en-note.ps1 -Comando hostname`: tiene que contestar el nombre de la note.
   Con eso, la sesion de la PC puede hacer los pasos 2 a 4 sola si la note no tiene sesion abierta.
1. `git pull` en claude-acceso y `.\cascada.ps1 juegos-casa -Necesidad ninguna`. Nada mientras juegan.
2. **TLOU Part II en la note:** medir donde esta instalado y donde guarda las partidas (buscar la carpeta de
   guardado por el juego, no suponerla). Copiar las partidas a `C:\Games\_respaldos\tlou2-2026-12-13\` con un
   listado MD5 de origen y copia, comparar los dos (iguales = recien ahi se sigue). Desinstalar o borrar la
   instalacion (si hay desinstalador, ese; si es una carpeta suelta, a la papelera no entra: borrar). Medir el
   espacio libre de C: antes y despues.
3. **Traer los tres God of War de la PC** (unos 79 GB, por ZeroTier, dentro de la casa): con 80 GB libres o mas,
   en PowerShell:
   `iwr http://10.147.20.3:8134/traer.ps1 -UseBasicParsing -OutFile $env:TEMP\traer-gow.ps1; powershell -NoProfile -ExecutionPolicy Bypass -File $env:TEMP\traer-gow.ps1`
   Quedan en `C:\Games\PS3-ISOs\` (God of War 3, la Collection y la Collection Volume II), cada archivo verificado
   por SHA-256. Si se corta, la misma linea retoma. La ventana del servidor en la PC tiene que estar abierta.
4. Sumarlos al RPCS3 de la note (`games.yml`: BCES00510, BCES00791, BCES01277 apuntando a esas carpetas),
   abrir uno para ver que arranca, y regenerar y verificar el indice (`indice.py generar/verificar --maquina note`).
5. Avisarle a Fran «God of War en la note: N archivos verificados, arranca»: con eso la sesion de la PC los saca
   de la PC (estan en Descargas y los corre el RPCS3 de Escritorio\Juegos\Juegos instalados) y libera ~79 GB.

## 2026-12-13 (noche, EN LA PC) - Blindaje hecho y Descargas ordenada de un clic

**Ojo con el retome de abajo:** decía «sesión LOCAL en la notebook, SSH a la PC», y la sesión corrió **en la PC**
(PCFRAN, usuario Fran): todo fue local, sin SSH (lección 543: la máquina se mide con `$env:COMPUTERNAME`).

**Blindaje (cerrado, medido por el informe del script con admin):** firmas al día (13/12, 1.465.81.0), MAPS 2,
muestras 1, PUA 1, protección contra alteraciones prendida; **una exclusión muerta sacada**
(`Descargas\Grounded...0xdeadcode`, la carpeta ya no existía) y ahora ninguna; protección del sistema en C: y
**punto de restauración n.º 94 de hoy, 21:11**. Instantáneas: tope 10 GB. Herramienta: `scripts/blindar-pc.ps1`.

**El juego no entra todavía:** la PC tiene **15,3 GB de RAM** (la ficha pide 24-32) y **122 GB libres** con el
torrent en curso (`Descargas\Grand Theft Auto VI www.gamesfull.app`, 148 GB bajados de ~192). Para instalarlo
faltan ~120 GB más. Lo pesado que sólo Fran puede decidir: STAR WARS Battlefront II 90 GB (`Program Files\EA
Games`, tocado por última vez el 18/07), TLOU Part II 90 y Part I 74 (`C:\Games`), `C:\tts-iise` 19 GB (lo usa
`apunte-iise`, tocado el 05/12) y la caché de sombreadores de NVIDIA 11 GB (se regenera). **No se mueven** de
Descargas: los tres God of War de PS3 (los corre el RPCS3 de `Escritorio\Juegos\Juegos instalados` desde ahí) y
`pluto_t6_full_game` (Plutonium lo usa desde ahí).

**Orden (hecho):** Descargas de 384 a 87 cosas. A la cuarentena del Escritorio 100 archivos (3,65 GB: copias
exactas, instaladores, torrents viejos, mods ya instalados, una descarga rota y **2 sospechosos**: un zip con la
clave en el nombre y un .7z de 2 GB con nombre al azar). A su área 197 (Documentos, De WhatsApp, UNSAM, Docencia,
mods de Minecraft). Deshacer en `Escritorio\_PLANO\orden-2026-12-13_*`. El mecanismo: doble clic en
`Escritorio\_PLANO\Ordenar Descargas.cmd` o pedírselo a la sesión; Fran no quiere tarea semanal.

**Pendiente de Fran:** 1) mirar y vaciar la cuarentena (lo único que libera espacio de verdad del orden); 2) decidir
qué juego grande desinstalar si quiere el GTA, sabiendo lo de la RAM; 3) lo de siempre antes de instalar: cerrar
sesión de Google, Discord, Steam, Epic, banco y Mercado Pago, y sacar las contraseñas del navegador. **Sigue
(sesión):** cuando lo baje, `Start-MpScan` de la carpeta, SHA-256 de cada .exe/.dll y el launcher contra su release
de GitHub (paso 4 del plan de abajo).

**Auditoría (`.claude/auditorias/2026-12-13-017f3c72.md`): P7 en ROJO, dicho y no arreglado.** El commit ba8e70b
cita R-02 (la restricción) y el auditor sólo lee IDs N/L0/L1/L2; el orden de la PC y el blindaje son un pedido
suelto que no traza a ningún L de este proyecto. Si se vuelve trabajo de todos los días, le corresponde un
requisito propio (un L1 de «la bandeja se ordena con un comando y sin pérdida») al abrir la fase que lo pida.

## 2026-12-14 - GTA VI bajado: medido, sin instalar

Fran: «ya se descargo el gta, como hacemos». Medido por SSH: `Descargas\Grand Theft Auto VI www.gamesfull.app\`
es **una ISO de 192,2 GB**, montada por la sesión en **G:** (solo lectura). Adentro: un `setup.exe` (Inno Setup,
«Setup/Uninstall» 51.1052, **sin firma**, SHA-256 `508AD466C5516926872FC4F73C446B61CD7494B40F816A8A50B6CE91EAC70B6A`),
`setup-0.bin` (`EF63B9B3...D945395`), `setup-1.bin` (`EDAACF90...579B169E`), seis `elamigos-N.bin` (196 GB entre
todos) y un autorun. Defender (tiempo real prendido, firmas del 13/12, sin exclusiones): **0 hallazgos** sobre
el instalador; los .bin van comprimidos y lo de adentro (Americas Launcher, Darner) recién se ve al instalar, con
el tiempo real mirando. La web dice que es la versión de Xbox descifrada corriendo con un recompilador de la
comunidad, no un juego de PC; hay clones del launcher con robadatos. **C: tiene 39,1 GB libres** (el torrent
terminó de ocupar lo suyo; uTorrent sigue abierto compartiendo). Para instalar faltan ~155 GB: lo pesado sigue
siendo Battlefront II 90, TLOU II 90 y TLOU I 74, y la elección es de Fran. RAM: 15,3 GB contra 24-32 pedidos.
Sigue: con el disco hecho y las sesiones cerradas (paso 5 de abajo), Fran corre `G:\setup.exe`; después la sesión
compara el launcher instalado con su release de GitHub y saca SHA-256 de cada .exe/.dll (paso 4).

**Hardware de la PC (medido 2026-12-14):** placa ASUS ROG STRIX B450-F GAMING II (BIOS 5602), Ryzen 7 5700G, RTX
3090 en PCIe 3.0 x16; RAM 2×8 GB Corsair Vengeance RGB Pro DDR4-3000 (CMR16GX4M2C3000C15) en A2 y B2, 4 ranuras,
hasta 128 GB; un solo disco, Samsung PM981 NVMe 1 TB (953 GB) en el M.2 que no le quita carriles a la placa de
video. El M.2_2 está libre: un NVMe ahí deja la 3090 en x8 (manual de ASUS). Lo que más ocupa en C: (además del
GTA): EA Games 90,3, TLOU II 89,7, TLOU I 74, Escritorio\00 - Personal 43,3, Sparking ZERO 43,4, PS3-ISOs 53,2
(TLOU de PS3 33, WaW 11,2, Ghost of Sparta 9,1), PS2-ISOs 18,7, pluto_t6 13,7, caché de NVIDIA 11, hiberfil 6,1.
Precios vistos en FullH4rd (contado, 2026-12-14): SSD 2 TB Kingston NV3 $616.280, WD SN3000 $595.970, Hiksemi
Wave SATA $444.664; RAM 2×16 GB DDR4-3200 Corsair Vengeance LPX $678.042, RGB RS $694.530.

**Hecho con el sí de Fran («saca battle front y tlou 2 total despues los agregamos de nuevo»):** guardados
respaldados antes en la PC, `C:\Games\_respaldos\pc-2026-12-14\` (bf2 23, tlou2 31 y Goldberg 4: 58 archivos,
`md5.csv` con 0 distintos). TLOU II desinstalado con su `unins000.exe /VERYSILENT` (carpeta y entrada fuera). Battlefront
II: el `Cleanup.exe` de EA sacó la entrada de desinstalación y se quedó trabado 5 min sin borrar nada (por SSH no
hay ventana); la carpeta se borró a mano (451 archivos). Queda `Common Files\EAInstaller\STAR WARS Battlefront II`
(chico). **C: de 39,1 a 219 GB libres.** Para volver a tenerlos: TLOU II desde su repack, Battlefront II desde la
app de EA (hay que bajarlo de nuevo), y los guardados se copian de vuelta desde el respaldo. **El índice de la PC
(forma vieja) queda con los accesos de los dos rotos** hasta regenerarlo.

**Usuario aparte para el GTA (Fran: «dale crealo»):** en la PC, usuario local **`Juegos`, sin contraseña, en
Administradores y Usuarios** (medido), para instalar y jugar el GTA sin ninguna cuenta de Fran a la vista; la UAC
pide sólo «Sí». **Pendiente de la sesión, apenas termine la instalación: sacarlo de Administradores** (queda
estándar) y revisar tareas programadas, servicios y programas de inicio nuevos, el launcher contra GitHub y un
análisis completo de Defender. El usuario `Fran` es cuenta local (no Microsoft). Visto y no tocado: la cuenta
**Invitado** está habilitada (último inicio 30/11).

**GTA VI instalado por Fran desde `Juegos` (revisión de la sesión, 2026-12-14 09:30):** `C:\Games\Grand Theft Auto
VI\` (ElAmigos 1.0.2.1, 116 archivos, 208,8 GB; entrada `{43817FC0-...}_is1`). **`Juegos` ya no es administrador**
(medido: sólo Usuarios). `AmericasLauncher.exe` 2.1.1 **idéntico al release oficial** de `isaac-btw/AmericasLauncher`
(SHA-256 `893A6A8F...49753F` = el exe del zip v2.1.1, cuyo digest coincide con el que publica GitHub), y
`Data\runners.json` también idéntico (`4B8B1013...DDAB`). El juego en `_game` es el ejecutable de Xbox
(`game_scarlett_master.exe`, sin firma) con DLL de Microsoft con firma rota (lo esperable en un binario de consola
descifrado). Defender sobre los 19 exe/dll: 0 hallazgos; sin tareas programadas de hoy, sin servicios nuevos, sin
entradas de inicio nuevas (el Inicio de `Juegos` sólo tiene desktop.ini). Análisis completo de Defender lanzado
09:33 por SSH (probable que siga corriendo: dos powershell vivos; falta leer el resultado). **Ojo, lo que sigue en
riesgo:** el launcher baja y COMPILA el runner desde un git ajeno al elegirlo (XCL, Darner en codefloe, CGBJ,
ReVIctory, Leila), con Git, VS Build Tools y Rust por winget: ese código no se revisó. **C: con 12,2 GB libres**:
la ISO de 192 GB en Descargas ya se puede borrar (pide el sí de Fran; uTorrent la sigue compartiendo).
**Hecho con el sí de Fran («Sí, borrala»):** ISO desmontada, uTorrent cerrado y la ISO borrada (1 archivo, 192,2
GB): **C: con 204,4 GB libres**. En uTorrent el torrent va a figurar sin archivos.

**Runner: LarpCity v1.3.1** en `C:\Games\GTA VI - LarpCity\Larp`, configurado y verificado: todo en
`docs/gta-vi-larpcity.md`. **Sigue:** cuando Fran lo abra desde `Juegos`, medir por SSH las conexiones de red de
`larp.exe` y del juego, lo que escribe fuera de su carpeta y si aparece algo que arranque solo; leer el análisis
completo de Defender. Con eso se decide si puede pasar a su usuario (la recomendación es que no: ver el doc).

## 2026-12-13 - Blindar la PC antes de un repack de origen dudoso (PENDIENTE: sesión local en la note)

Pedido de Fran: un antivirus o medidas de seguridad para volver atrás, que no le roben datos y poder
analizar antes de instalar. El juego: un repack ElAmigos de 192 GB (v0.2.1) que arranca con **Americas
Launcher** (`isaac-btw/AmericasLauncher` en GitHub) + el runner **Darner** + un «CNF-Larp Info Update» que es
un `.exe` suelto. Las guías de la comunidad avisan de clones del launcher con robadatos (dominios
americas-launcher.com y americaslauncher.org, repos copiados). La sesión no lo baja (R-01) ni lo ejecuta (regla
de seguridad, como Isaac el 2026-11-29): lo baja y lo corre Fran.

**Antes que nada, medir si entra** (lo medido es viejo): la ficha pide Windows 11, 24-32 GB de RAM, GPU serie
4000 con 12-16 GB. La PC tenía **15,3 GB de RAM y 106 GB libres** (2026-11-24) y el repack pesa 192 GB más los
RAR. La note: 8 GB de video y ~10 GB libres. Si la PC no tiene RAM ni disco, se le dice a Fran antes de blindar.

Hecho en la nube (sin máquina): nada en las máquinas. Lo que sigue, desde la note y por SSH a la PC
(`pc-casa-control`, comandos codificados):

1. Medir: RAM, disco libre, edición de Windows (Pro = Windows Sandbox), `Get-MpComputerStatus` (tiempo real,
   protección contra alteraciones) y `Get-MpPreference` (nube, muestras, PUA, **exclusiones**).
2. Prender: protección en la nube y envío de muestras, bloqueo de PUA, firmas al día. La protección contra
   alteraciones no se cambia por script: si está apagada, la prende Fran en Seguridad de Windows.
3. Punto de restauración en C: (prender la protección del sistema si está apagada).
4. Cuando Fran lo baje: examen de Defender de la carpeta, SHA-256 de cada `.exe` y `.dll` (lista para pegar en
   VirusTotal), y el launcher comparado contra el release de GitHub. Un pedido de exclusión o de apagar el
   antivirus es rojo.
5. Lo de Fran, antes de instalar: cerrar sesión en la PC de Google, Discord, Steam, Epic, banco y Mercado Pago, y
   sacar las contraseñas guardadas del navegador. Un robadatos se lleva eso en segundos y el punto de
   restauración no lo devuelve.
6. Después de instalar, con su sí y nadie jugando: análisis sin conexión de Defender (reinicia la PC).

```
Proyecto juegos-casa (claude-acceso), sesion LOCAL en la notebook: blindar la PC antes de un repack dudoso.
0. En la note el perfil se carga solo.
1. .\cascada.ps1 juegos-casa -Necesidad ninguna  y leer lo que pida; despues el bloque 2026-12-13 de HANDOFF.md
   y proyectos/ingenieria/pc-casa-control/CLAUDE.md (todo comando a la PC va codificado).
2. Fase 0 (Pre-Fase A) sin cambio; esto es un pedido suelto dentro del proyecto. Lo cierra: Defender de la PC con
   nube, muestras y PUA prendidos, sin exclusiones, y un punto de restauracion nuevo, todo MEDIDO por SSH.
3. Sonnet, esfuerzo medio, sin agentes: es un runbook decidido.
4. Maquina: PC Fran@10.147.20.3 con ~\.ssh\pc-cable; nada mientras juegan (quser y procesos de juego antes).
5. Resuelto: que es el repack y que lo baja y lo corre Fran (no la sesion).
6. Primer comando: medir RAM, disco libre y edicion de Windows de la PC; si no entra, decirselo a Fran y parar.
7. Efecto: Get-MpPreference de la PC con MAPSReporting 2, SubmitSamplesConsent 1 o 3, PUAProtection 1 y
   ExclusionPath vacio; Get-ComputerRestorePoint con uno de hoy.
```

## 2026-12-12 - Juegos nuevos: auditoría y 5 gratis (note hecha; PC PENDIENTE)

- Leer `docs/juegos-nuevos-2026-12.md` §0 (la opinión) y §10 (lo que decide Fran: Nintendo sí/no, copias de PS1,
  el carrito). Las entradas: `docs/juegos-nuevos-catalogo.json` (ya sumadas a `scripts/catalogo.json`, salvo UT2004).
- Hecho en la note: Ring Racers, SRB2, Hedgewars (extraído con 7-Zip: el instalador pedía UAC), OpenTTD + OpenGFX,
  Mindustry (usa el Java 21 de Oracle). Cada uno abrió con ventana propia y se cerró. Índice note VERDE.
- PENDIENTE (PC, cuando prenda y nadie juegue): copiar las 5 carpetas de `C:\Games` de la note a la de la PC (o
  re-bajarlas de la fuente, sumas en el doc §8), instalar UT2004 con `UT2004.exe` (destino `C:\Games\UT2004`) y sumar
  su entrada de `propuestos_sin_instalar`; Mindustry en la PC necesita Java; `indice.py generar --maquina pc`.
- Ajeno, visto al generar: un Flash de Friv con nombre de más de 260 caracteres («Pushy Elephant…») da ERROR al crear
  su acceso (el resto VERDE).
- Herramientas del relevamiento: `scripts/relevamiento/` (`relevar.py candidatos.json salida.json`, `rewiki.py`,
  `listas.py`); la API de reseñas de Steam redirige a la portada: se usa SteamSpy.

## 2026-12-12 - Segundo orden de Juegos (note hecha; PC PENDIENTE)

- `Escritorio\Juegos` de la note: puertas numeradas (01 Juegos de PC … 09 Por tipo y modo), las tripas sin
  número abajo, nada suelto en la raíz. Verificado: 419/419 accesos, 0 rotos. Detalle y deshacer:
  `docs/orden-2026-12-12.md`. El método: skill `/ordenar` (`perfil-global/ordenar/SKILL.md`).
- Arreglado de paso: los 100 accesos de Friv con nombre chino/coreano ya se crean y se verifican.
- PENDIENTE: `python scripts/indice.py generar --maquina pc` cuando la PC prenda y nadie juegue.
- Cuarentena del Escritorio VACIADA (sí de Fran): 60,9 GB, C: 114 GB libres, índice 462/462 después. El pack
  de 1179 ROMs de Mega Drive se salvó (sólo 18 están en RetroArch): `C:\Games\_instaladores\ROMs Sega - pack
  completo (1179, sin extraer)`; elegir más juegos de ahí es trabajo de la fase 2 (los espacios retro).
- La sesión «Juegos nuevos» suma sus juegos al catálogo al terminar (Mindustry, OpenTTD, Ring Racers, SRB2 ya
  bajados, hoy rojos por sin catalogar).

## 2026-12-12 - Los Sims 3 para Male (notebook), a un paso de jugar

- Hecho: rar de ElAmigos (27 partes) verificado y extraído; ISO en `C:\Games\_instaladores\Sims 3 Ultimate
  Collection\`. 11/11 expansiones y 9/9 packs confirmados en la lista del instalador (innoextract). Biblioteca
  `C:\Games\Sims 3 - Mods\` (LEEME, 3 accesos, 6 categorías); fuente en `scripts/sims3/`; todo en `docs/sims3-male.md`.
- PENDIENTE de Fran, en orden: (1) vaciar la cuarentena del Sims/TLOU si C: tiene menos de 45 GB; (2) `1 - Instalar
  Sims 3` (idioma Español, carpeta `C:\Games\The Sims 3`); (3) en `2 - Despues de instalar`, bajar los 5 NRaas que
  abre y volver a correrlo; (4) en el juego, Insert > Smooth Patch Precise 480 / 60 FPS > Save Settings.
- PENDIENTE de medir con el juego instalado: que el repack cargue el ASI loader y S3SS (Insert abre el panel), que
  el paso 3 haya encontrado el bloque NVIDIA de los `.sgr`, y `DeviceConfig.log` con `found: 1, matched: 1`.
- Los .rar NO se tocaron (la madre los mandó a la cuarentena). Lo que se apartó: `_bajado\_descartado` (un set de
  Sims 2).
- Auditoría (2026-12-12-dd345463): P7 ROJO, el commit 2ba3d27 no cita requisitos porque ninguno cubre esto (los
  de `docs/10-requisitos.md` son del índice y del juego de a dos; respeta R-01 y R-02). Si el Sims 3 sigue
  creciendo, falta su necesidad y su requisito (`-Necesidad nueva`). P8/P11 rojos por archivos de otras sesiones.

## 2026-12-09 - Friv: tiburones, bola de nieve y bartender (en la note; PC PENDIENTE)

- 23 juegos nuevos en `era-flash.json` (grupos tiburon, nieve, bartender), bajados e indexados en la notebook.
- PENDIENTE: la PC no contesto por SSH. Con la PC prendida: `scripts/friv-pc.ps1`.
- Rojos que quedan en el indice de la note: sin catalogar PvZ-World-Tour y ZombieBuilders; 11 accesos del megapack con nombre chino/coreano no se pueden crear.

## 2026-12-06 noche (Finn and Bones: guardado, versión y eventos)

- **Guardado**: `%APPDATA%\Macromedia\Flash Player\#SharedObjects\CZ6TWAEK\i.cartoonnetwork.com\games\adventuretime\finn-and-bones\main.swf\cbjs.sol`
  (711 bytes, nivel 12, mapa 1 completo) respaldado con MD5 igual (`ad4d826e...`) en
  `C:\Games\_partidas\Finn and Bones\2026-12-06 nivel 12`. Fran: **no avanzarle el progreso ni perderlo**.
- **La mejor versión es la que tiene** (Flashpoint, Flash 2013): según la wiki de fans
  (finn-bones.fandom.com, «Game Versions») es la única con mazmorras diarias y legendarias; la HTML5 de 2018
  perdió calidad y se cuelga al terminar las mazmorras 8 y 16 (README de daniemun/FinnAndBones-Archive).
- **Lo trabado no son mapas**: los dos «Available on 11/25/2013» y «11/29/2013» son las **mazmorras
  legendarias** de hielo (25-27/11/2013) y fuego (29/11-1/12/2013), de `dailyBonus.di` (SpecialEvents). El mapa 2
  se abre con la flecha azul. Se juegan con la fecha en esos días (la wiki lo confirma; sin medir acá).
  Opciones: (a) RunAsDate de NirSoft (no está en winget: bajarlo pide el sí de Fran); (b) que Fran cambie la
  fecha de Windows mientras juega; (c) servir un `dailyBonus.di` con fechas de 2026 (sin medir si Flashpoint
  prefiere htdocs al zip). Pantalla completa: Ctrl+F en el Flash Player.
- **Hecho (Fran: «bajá lo que sea sin preguntar»)**: RunAsDate x64 y x86 (firma de Nir Sofer válida) en
  `C:\Games\_herramientas\RunAsDate`; `scripts/finn-and-bones.ps1 -Evento hielo|fuego` respalda el guardado con
  MD5, abre el juego por CLIFp y le engancha RunAsDate x86 al Flash Player (32 bits) con 25/11 o 29/11/2013.
  **Medido**: con hielo, el mapa muestra la legendaria de hielo abierta y el nivel 12 intacto (captura 19:07).
  Fuego sin medir (mismo camino). Dos accesos nuevos en «Arena y gladiadores» (lanzadores del catálogo).
- **Secuelas o fan-made**: ninguna encontrada (wiki de Adventure Time, wiki de fans, una búsqueda web).
- **PC**: seguía en uso (Flashpoint abierto allá); `friv-pc.ps1` pendiente.

## 2026-12-06 tarde (parecidos a Zombie Trailer Park, «Panic Attack» y Zombie Dolls: pedido de Fran)

- **Hecho**: 11 juegos Flash sumados al grupo `defensa` de `scripts/era-flash.json` y bajados en la **notebook**
  (`medir`: los 11 OK; índice note con sólo los 2 rojos de siempre). El «Panic Attack» que recordaba Fran es
  **Battle Panic** (Flipline, publicado por Ninja Kiwi como ZTP): sin secuela ni remake encontrados (una búsqueda
  web, calibre bajo). Su «Doll Zombies» es **Zombie Dolls** (Tinybrute). Más: Stick War 2, Epic War 1-4, War
  Droids, Rebuild 2, Zombie Situation, Zombie Defense Agency. ZTP: lo investigado en `docs/zombie-trailer-park.md`
  sigue valiendo (el remake `ZombieBuilders` ya está en la note, sin catalogar).
- **Después** (Fran: «clasificá bien las carpetas»): `defensa` y `rol` partidos en subcarpetas (grupos
  `defensa-ejercitos`, `defensa-torres`, `defensa-ciudad`, `rol-arena`, `rol-turnos`, `rol-accion`) y grupo nuevo
  `minar` con **Diggy 1 y 2** (el minero que busca la trufa). +9 de rol: Hands of War 1-2, Epic Battle Fantasy 1-2,
  Sonny 1, Elephant Quest, MARDEK 1-3. Todos en disco en la note (`medir` 1496/1508, los 12 que faltan son viejos)
  e índice note con los 2 rojos de siempre.
- **Falta**: la **PC** (estaban jugando Isaac): correr `scripts/friv-pc.ps1` cuando esté libre (lleva todo: juegos
  y carpetas nuevas). Que Fran los pruebe.

## 2026-12-06 (rol de gladiadores, builds y tower defense: pedido de Fran)

- **Hecho**: 25 juegos Flash sumados a `scripts/era-flash.json` y bajados de Flashpoint en las dos máquinas.
  Grupo nuevo `rol` («Rol, gladiadores y builds»): Swords and Sandals 1-4 y Crusader (demo), Swords and Souls,
  Finn and Bones, Epic Battle Fantasy 3-5, Arcuz 1-2, Hands of War 3, Monster Slayers. En `defensa`: GemCraft 0,
  Labyrinth y Chasing Shadows (combinar gemas), Bloons TD 4-5, Protector (Reclaiming the Throne y 4), Hands of War
  TD, Epic War 5, Warlords Call to Arms, Desktop Tower Defense. Note: los 25 en disco (`medir`), índice 419/419
  accesos (2 rojos ajenos de siempre: `ZombieBuilders`, `PvZ-World-Tour`). PC: índice verde 489/489.
- **Falta**: que Fran los pruebe (todos «sin probar»). Swords and Sandals 5 Redux y Crusader completo son pagos
  (Steam): no se bajaron (R-05). Los ids salieron de `C:\Flashpoint\Data\flashpoint.sqlite` (biblioteca arcade).

## 2026-12-05 (Isaac de la PC sigue sin guardar progreso → mods apagados)

- **Hecho**: `EnableMods=0` en el `options.ini` de Isaac de la PC, respaldo de las partidas y el ini (MD5 6/6) en
  `C:\Games\_deshacer\isaac-mods-off-2026-12-05`. Causa probable: partida nueva + mods = run en solo lectura (el
  log dice «ReadOnly to True» al empezar cada run, aunque le gane a Mamá); detalle en `docs/isaac-guardado.md`.
- **Falta**: después de que Joaqui juegue una run, medir por SSH que el log no diga «ReadOnly to True» y que el
  chunk 1 de `persistentgamedata1.dat` tenga por lo menos los 44 bytes de junio y suba. Cuando haya andado una
  run, probar `EnableMods=1` (la de junio ya habría pasado a Mamá) y medir igual. Si sigue en solo lectura sin
  mods, la causa es otra (el emulador del repack).
- **Hecho (12:28, Fran: «sí, poné la de junio»)**: Isaac cerrado, slot 1 de antes respaldado (MD5 4/4) en
  `C:\Games\_deshacer\isaac-junio-2026-12-05`, la partida de junio puesta como `persistentgamedata1.dat` (MD5
  `0A03029F...` igual al origen) y el juego reabierto en la sesión de Fran (tarea `ps-pc`). Sin medir que el juego
  la acepte: la carga sale en el log recién al pasar la portada.

## 2026-12-03 tarde (Fireboy y Watergirl lento → Ruffle)

- **Hecho**: FBWG 1-4 iban lentos en Flashpoint y en Chrome; con Ruffle (`C:\Games\Ruffle`, swf en
  `C:\Games\Fireboy y Watergirl`) Fran dijo «anda muy bien». En la PC los 4 accesos abren Ruffle (lanzadores
  `programa` del Friv en `catalogo.json`); las copias Flashpoint de 1-4 (y las 4 repetidas del megapack) quedaron
  `"solo": "note"` en `era-flash.json`. Índice PC verde.
- **Falta**: medir que el guardado quede: Ruffle escribe en `%LOCALAPPDATA%\ruffle\SharedObjects` y a las 16:40
  estaba vacío (no habían pasado nivel o escribe al cerrar). Si no queda, cambiar de enfoque. En la note FBWG 1-4
  siguen por Flashpoint (lentos, sin medir allá). `generar --maquina pc` da 100 ERROR de accesos con nombres
  chinos/coreanos que no se pueden guardar (`????.lnk`): sin mirar si es de antes.

## 2026-12-03 (megapack de a dos y juegos de PC gratis de a dos)

- **Hecho**: 1.390 juegos Flash de a dos en `Friv 2010\De a dos en el mismo teclado\<6 tipos>` (note 1.268 bajados,
  PC 1.367); Super Smash Flash 2, SuperTuxKart, Teeworlds, OpenRA y Liero en `C:\Games` de las dos. Índice PC verde;
  note con 2 rojos ajenos (carpetas `ZombieBuilders` y `PvZ-World-Tour` sin catalogar: catalogarlas).
- **Falta**: que Fran pruebe (estado «sin probar» en todo); sacar del pack los que no sirvan si él avisa;
  la note quedó con ~6 GB libres.
- Herramientas: `era-flash.py bajar --hilos N` (el servidor tarda ~10 s por pedido), `era-flash-dos.py`,
  `json_curado.py` (lección 262), `pc-de-a-dos.ps1` (zips en `C:\Games\_descargas\pc-de-a-dos-2026-12-03` de la PC).

## 2026-12-02 (Zombie Trailer Park difícil, PvZ Adventures)

- **ZTP «Difícil ×1,5»** instalado en la notebook (`docs/zombie-trailer-park.md` §9). Falta: que Fran lo pruebe, y
  llevarlo a la PC (no respondía por SSH): copiar el .swf a `localflash` y crear el mismo acceso.
- **Remake de ZTP** (`docs/zombie-trailer-park.md` §3): Fran, «quiero lo mejor». La sesión no baja ni corre
  ejecutables de autores desconocidos (regla de seguridad); lo baja Fran: release v0.4.4, versión de escritorio
  (zip de 205 MB, `ZombieBuilders.exe`). Leído sin bajar: sin dependencias de ejecución (sólo Electron para armarlo),
  cuenta de 2023 con 36 repos. **Hecho:** Fran lo bajó, SHA-256 igual al oficial, descomprimido en
  `C:\Games\ZombieBuilders`, acceso en `Friv 2010\Tower defense y estrategia\Zombie Trailer Park - Remake
  (editable).lnk`; sin abrir (lo abre Fran). Falta: el modo difícil desde `resources\app\config\*.json` (los
  originales están en `config\defaults`) y llevarlo a la PC. PvZ Adventures: el barrido de la data vital está en
  `docs/era-flash.md` §4, sin servidores ni dibujos en ningún lado.
- **PvZ Adventures**: dos búsquedas extendidas más, sin copia del cliente ni revival. No se sigue salvo que aparezca
  el .swf.

## 2026-11-30 (desde minecraft-amigos S3b)

La entrada `minecraft` del catálogo quedó con un solo lanzador (el programa «Minecraft», que cada máquina guarda en
`C:\Games\_indice\accesos\Juegos\Minecraft\Minecraft.lnk`); lo viejo, en `C:\Games\_indice\accesos-fuera\`.
`indice.py verificar` en verde en las dos.

## Lo último (2026-11-29, ~17:30: entorno verde, Roblox afuera, Zombie Trailer Park investigado)

- **Entorno verde en las dos**: `indice.py verificar --maquina ambas` y `era-flash.py medir` (71/71) sin rojos. El
  rojo de Roblox de la note no era una autoactualización: Roblox estaba **desinstalado** desde el 28/11. Arreglo a
  nivel herramienta: el inventario mide si el destino de cada acceso existe (`destino_ok`) y el índice deja afuera,
  con aviso, un juego con sólo accesos muertos (control inverso probado).
- **Fran: «no quiero roblox en ninguna pc»** (memoria `sin-roblox`): fuera del catálogo; restos a la papelera de las
  dos (~3,4 GB c/u). Queda la clave de registro `HKCU\Software\Classes\roblox-studio` de la PC (borrarla la frenó el
  clasificador de permisos; es un enlace muerto, inofensivo).
- **Fran: «no me interesan las versiones hackeadas de ningún juego para plata o vida infinita»; «solo versiones
  hackeadas o modeadas, o reinventadas que le den vida al juego»** (memoria `sin-versiones-hackeadas`).
- **Zombie Trailer Park**: investigación completa en `docs/zombie-trailer-park.md` (versiones, cómo está hecho,
  perillas con valores, cómo se arma la versión). JPEXS no se pudo usar: **instalar Java lo frenó el clasificador**;
  se leyó el archivo como datos con lectores propios (`scripts/ztp/`). Fran: «registra todo, otro día haremos avances
  en construir sobre ese juego».
- **Auditoría (2 rojos, dichos y no tapados):** P7, el commit `781c003` del Zombie Trailer Park no citó requisito (traza
  a L0-03 y L1-11: versiones con mods; no se reescribe un commit pusheado); el trabajo de la era Flash sigue sin su
  N-06 en `docs/10-requisitos.md`, que es lo que lo arregla de fondo (con el sí de Fran). P11, tres archivos sin
  commitear que no son de esta sesión (el PDF de IISE y el vigía de BLACK, ya estaban así al abrir).

## Lo último de lo último (2026-11-29, ~18 h; Fran: «configurá en frío y yo testeo», «registrando y cerrando más rápido»)

- **Friv 2010 en pantalla completa**: los 71 accesos de las dos máquinas abren con `CLIFp play -f -i <id>` (el `-f` de
  CLIFp: «fuerza pantalla completa si el programa lo soporta», `doc/COMMANDS.md` de CLIFp). Configurado, **sin probar**:
  lo prueba Fran. Si Flash Player no lo respeta, Ctrl+F dentro del juego. **Ruffle no está instalado** en ese
  Flashpoint (no hay `FPSoftware\Ruffle`): sería el paso siguiente para escalar con GPU y suavizado (`--ruffle`), pero
  no todos los juegos andan con Ruffle; queda para cuando Fran diga.
- **Zombie Trailer Park**: Fran lo terminó en 20 minutos (le resultó fácil). El Ninja Kiwi Archive de la PC trae su
  propia copia (`ninjakiwifiles.com/Games/gameswfs/ztp.swf`, con récords guardados): falta compararla con la 1.041 de
  Flashpoint. La versión difícil se arma con `docs/zombie-trailer-park.md` §6.

## AL ABRIR LA PRÓXIMA SESIÓN DE JUEGOS: preguntarle a Fran si seguimos con esto (2026-11-29, 16 h)

1. **Zombie Trailer Park: construir la versión propia** (Fran lo dejó para otro día). Investigación hecha: leer
   `docs/zombie-trailer-park.md` entero. Preguntarle las opciones de §8 (dificultad y mejoras); leer las oleadas con
   `scripts/ztp/desensamblar.py`; armar el parcheador de §6 con su prueba (lector en la versión = valores nuevos; en
   el original = los de §5); MD5 del original `07E210D0B30ADCF5E64C9E0276351EBF` igual al final. Sin JPEXS.
1b. **Friv 2010**: preguntarle si saca las versiones con trucos (vida o plata infinita) de «versiones».
2. **El PvZ de Facebook (Adventures)**: Fran lo encontró en Google Imágenes en 5 segundos; la sesión lo había dado
   por perdido sin buscarlo por imágenes ni mostrarlo (DA-156, urgencia crítica). Rehacer esa búsqueda a fondo:
   imágenes, videos, versiones, cualquier copia del cliente.
3. FlashPrivateServer (online de SAS y Bloons): Fran dijo sí y lo pospuso; pasos abajo.
4. Spike de Dragon City online (DC-Highs) y «Panic Attack» (preguntarle de qué era).
5. Isaac: medir que el `rep+persistentgamedata1.dat` de la PC tenga fecha nueva después de que Joaqui juegue.

## Lo último (2026-11-29, tarde, segunda parte: Friv 2010 v2 e Isaac)

- **Friv 2010 v2, igual en las dos máquinas**: 7 carpetas por tipo de juego (Fran: «no se entiende eso en tres
  días, títulos buenos»), 55 juegos + 16 versiones modificadas; `era-flash.py medir` 71/71 en cada una. El minijuego
  de Galaxy Life salió (no es el juego). El LEEME de la carpeta (`docs/friv-2010-LEEME.md`) tiene qué hay, el PvZ de
  Facebook, el online, lo que se compra, los mods y lo que falta.
- **Investigación v2** (`docs/era-flash.md`): alcance en el orden de la cátedra; tabla juego por juego con las
  versiones de Flashpoint, las de Steam (precios en USD por la API de la tienda) y los revivals. Fran marcó que las
  investigaciones se quedan cortas: la v2 cruzó cuatro fuentes por juego (Flashpoint, Steam, GitHub, web extendida).
- **Para decidir Fran**: qué comprar; instalar FlashPrivateServer (online de SAS 3/4 y Bloons en el Ninja Kiwi
  Archive de la PC, reemplaza `resources\app.asar`); spike de Dragon City online (DC-Highs, Docker, con los archivos
  del paquete de Flashpoint); de qué era «Panic Attack».
- **Isaac de la PC no guardaba**: `SteamCloud=1` con el emulador del repack (guarda la nube en memoria). Pasado a
  `SteamCloud=0` en las dos máquinas, respaldo con MD5; en la PC el file 1 es la copia de las 13:40. Falta ver
  que después de jugar aparezca el `.dat` con fecha nueva (`docs/isaac-guardado.md`).
- La sesión no puede ejecutar Flashpoint ni CLIFp (clasificador de permisos); Fran abrió un juego y anduvo.
- **FlashPrivateServer: Fran dijo que sí y después «dejalo para otro día»** (2026-11-29). No se tocó nada en la PC.
  Ya revisado: release v5.2.1 (15/11/2026), `app.zip` de 84 687 143 bytes con sha256
  `70af899a4065b2a15c533d40087e47a9ff4456a1db057c5d786634906d2b357a` (lo publica GitHub en el release). Su
  `FlashClient.ps1` hace sólo esto: baja `app.zip`, renombra `resources\app.asar` a `appv.asar` y extrae el
  `app.asar` nuevo. En la PC la carpeta es `%LOCALAPPDATA%\Programs\Ninja Kiwi Archive\resources`. Para hacerlo a
  mano: Ninja Kiwi Archive cerrado, respaldo del `app.asar` con MD5 en `C:\Games\_deshacer\`, bajar y comparar el
  sha256, extraer; se deshace volviendo a poner el original.

## Antes (2026-11-29, tarde: «Friv 2010», la era Flash y Facebook)

- Pedido de Fran: Panic Attack, Zombudoy, todos los Zombotron, los Kingdom Rush, «el trailer park», el PvZ de
  Facebook, Dragon City, «army no sé qué», Galaxy Life; conseguir lo que se pueda, carpeta con nombre de época,
  otros al mismo nivel, inventario de lo que hay y de lo que busca él, mods y versiones nuevas; después a la PC.
- **Hecho en la note** (`ESTADO_ACTUAL.md`): Flashpoint 14.0.3 Infinity en `C:\Flashpoint` + CLIFp; 56 juegos
  bajados y medidos (`era-flash.py medir`: 56/56); carpeta `Escritorio\Juegos\Friv 2010` con subcarpetas e
  inventario (`docs/friv-2010-LEEME.md`, que se copia como «LEEME - inventario.txt»). Lo no conseguible y lo pago,
  en ese LEEME; las fuentes, en `docs/era-flash.md`.
- **Falta**: (1) `scripts/friv-pc.ps1` cuando la PC esté libre (estaba Joaqui con Isaac); (2) Fran abre Flashpoint
  una vez y prueba un juego por carpeta: **la sesión no puede ejecutar Flashpoint ni CLIFp** (el clasificador de
  permisos lo frenó; no se esquiva); (3) «Panic Attack» sin identificar (ni web ni Flashpoint): preguntarle de qué
  era; (4) N-06 a los requisitos con su sí.
- Dos respaldos de la base de Flashpoint de la note: queda `Data\flashpoint.sqlite.antes-era-flash-20261129-1328`.
- Rojos previos y ajenos: 7 accesos de Roblox en la note (se autoactualizó).

## Lo anterior (2026-11-29, madrugada: Isaac instalado y con mods)

- **Isaac Repentance+ v1.9.7.14 instalado y abriendo en las dos** (`resultado.txt` de cada una: «ABRIO», ventana
  con la versión). El índice lo tiene en las dos (note 46 juegos). El script de la note no se reconocía como note
  (`USERNAME` es el nombre largo): arreglado por `USERPROFILE`.
- **Mods** (`docs/isaac-mods.md`, el catálogo en su §4): EID V5.26 y Planetarium Chance 11.1, de los GitHub de sus
  autores, en `mods\` del juego de las dos (misma huella MD5, 224 archivos) y en la biblioteca `C:\Games\Isaac-mods`.
  En la PC los mods ya estaban prendidos (`EnableMods=1`); **en la note están apagados** (`EnableMods=0`): Fran los
  prende en el menú del juego, o con el juego cerrado se pone `EnableMods=1` y `AcceptedModDisclaimer=1` en
  `Documents\My Games\Binding of Isaac Repentance+\options.ini`.
- La danza (Specialist Dance), el «OH» (POG for Good Items) y un piso nuevo **sólo están en el Workshop**. La
  sesión no baja de espejos ni de packs de origen dudoso (regla de seguridad, aunque Fran dijo que no le importa);
  si Fran los baja, los deja en `C:\Games\Isaac-mods\_para-revisar\` de la note y la sesión los revisa (sólo Lua y
  recursos, Defender) y los cataloga. Falta medir en pantalla que EID y el planetario se vean en una partida.
- **Steam (01:53)**: Fran inició sesión en la note con la cuenta `fransalomone8`; su biblioteca tiene 10 juegos y
  **no tiene Isaac**, así que el Workshop no le baja nada. Para la danza y el POG hace falta una cuenta con *The
  Binding of Isaac: Rebirth* (USD 14,99 en Steam AR al 2026-11-29, sin descuento; con el juego base alcanza para
  bajar mods del Workshop): o la compra Fran (con su sí), o la otra cuenta de la casa (la de la PC) si lo tiene.
  Joaqui está jugando Isaac en la PC: allá no se toca nada hasta que termine.

## Lo anterior (2026-11-29, sesión «instalá el Isaac en la note y la PC»)

- **Listo para instalar, sin instalar.** Lo de Descargas es un repack ElAmigos de Isaac *Rebirth* v1.9.7.14
  (Repentance+): `setup.exe` Inno Setup sin firma + `elamigos-1.bin` en FreeArc (7-Zip no lo abre, así que no hay
  instalación sin correr el instalador). Defender lo escaneó limpio. La sesión **no corre ejecutables de fuentes no
  confiables**: el instalador y el primer arranque los hace Fran.
- Instalador en `C:\Games\_instaladores\isaac-elamigos\iso\setup.exe` de las **dos** máquinas (MD5 igual 4/4).
  Carpeta destino a elegir en el instalador: `C:\Games\The Binding of Isaac Rebirth` (el catálogo la detecta por
  `^The Binding of Isaac`).
- La PC **ya tenía** Isaac (`Escritorio\Juegos\Juegos instalados\TBOI`, v1.7.9b según su changelog) con partidas de
  Repentance+ de junio; respaldo con MD5 en `C:\Games\_deshacer\isaac-partidas-2026-11-29`. El viejo **no se
  borró** (R-02): sale sólo con el sí de Fran, cuando el nuevo abra con sus partidas.
- Catálogo: la entrada `isaac` ahora detecta las dos carpetas (una sola entrada, no dos).
- **Para Fran, un doble clic por máquina**: `Instalar Isaac.cmd` en el Escritorio de las dos corre
  `scripts/instalar-isaac.ps1` (copia en `C:\Games\_instaladores\isaac-elamigos\`, MD5 igual en las dos): verifica el
  MD5 del instalador, instala callado en `C:\Games\The Binding of Isaac Rebirth`, abre el juego, mira que tenga
  ventana y siga vivo, lo cierra y anota todo en `resultado.txt` de esa carpeta. En la note además arma el índice
  (de la PC también si su `resultado.txt` ya dice ABRIO): **primero la PC, después la note**.
- **Falta**, en orden: (1) Fran instala en las dos; (2) `python scripts\indice.py generar --maquina ambas` y
  `verificar`; (3) Fran abre Isaac en las dos y confirma (o la sesión mira el proceso `isaac-ng`); (4) con su sí,
  borrar `C:\Games\_instaladores\isaac-elamigos` de las dos (1,9 GB c/u) y decidir el TBOI viejo.
- Rojos previos y ajenos del verificador: 7 accesos de Roblox en la note (Roblox se actualizó y cambió de carpeta) y
  el acceso del server de Minecraft 1.21.4 de la PC (eso es de `minecraft-amigos`).

## Lo último (2026-11-25, 16:30, sesión «seguí con lo que falte»)

- **Hecho y medido en la note**: las carpetas del índice abren solas en íconos grandes. `indice.py generar` escribe
  un `desktop.ini` (plantilla Imágenes, con la marca `juegos-casa indice.py`; uno ajeno no se pisa) en cada carpeta
  y la deja de solo lectura; la limpieza del generador borra esos archivos y carpetas con `-Force`. Lo mide
  `scripts/medir-vista.ps1` (abre, lee la vista, cierra SÓLO las ventanas que abrió): verde en el índice real, rojo
  con una carpeta sin el archivo.
- **La PC, terminada** (Fran: «termina en la pc lo que haga falta», y a las 16:45 «PC libre»): índice con las 65
  carpetas en íconos grandes, medido en su pantalla; los 18 de Mega Drive arrancan (hoja de capturas; Gunstar Heroes
  pide 25 s). Para correr algo en la pantalla de la PC desde la note: `scripts/en-pantalla-pc.ps1 -Script x.ps1
  [-Argumentos "..."]` (copia, tarea interactiva de una vez, trae la salida y borra la tarea).
- **MCR hecha**: Fran aprobó el concepto y los requisitos v0.2 («apruebo la lista que hiciste y el resto tambien»,
  `docs/bitacora.md`). La fase 1 quedó cerrada; de la 0 falta la mitad (b), la demora de Double Dragon II en red.
- **TLOU de PS3 de a dos** (sesión `tlou-factions`, 18:15; Fran: «dejemos acá por ahora»): todo armado en las dos
  (servidor + RPCN propio en la PC, cuentas Fran/Male, ISO de EE. UU. con MD5 igual, la 1.00, parches, acceso en el
  índice, LEEME); la 1.00 entra a Facciones y habla con el servidor, y **frena en el Online Pass**. Arreglo de
  gráficos aplicado sin mirar en pantalla. Lo que sigue, en orden: `docs/tlou-factions.md` §7. Nada abierto en
  ninguna máquina; el servidor de la PC queda corriendo (se para con `servidor-tlou.ps1 -Parar`).

## Lo de la tarde (2026-11-25)

Fran pidió otra forma: **juegos de PC sueltos en `Juegos\`, una carpeta por consola (Sega, PS2, PS3, Android),
Minecraft ordenado (Servidores, Otros launchers, Tienda, Jugar) y la clasificación toda en `Clasificados\`**, con
íconos lindos. Hecho y verificado en las dos (verde, sabotaje rojo). Íconos: `scripts/iconos.py` (carátulas de
libretro-thumbnails en GitHub; thumbnails.libretro.com ya no sirve archivos). En la note las carpetas quedaron
en íconos grandes (Shell.Application); en la PC falta (es por usuario y pide la sesión interactiva: Fran, Ver >
Íconos grandes, o una tarea interactiva cuando nadie la use).

## Lo último (2026-11-25 al mediodía, sesión «ordená la carpeta de juegos»)

- **Hecho y medido**: el índice en las dos máquinas (`scripts/catalogo.json` + `scripts/indice.py`): note 45
  juegos, PC 54, `verificar` en verde y `sabotaje` en rojo por el motivo correcto en las dos. Los accesos viejos
  están en `C:\Games\_indice\accesos\` (planillas en `inventario/`, deshacer en `docs/orden-escritorio-2026-11-25.md`).
  Requisitos v0.2 (eje tipo de 6 valores, L2 del índice; GtWR 0 VIOLA). LEEME nuevo en las dos (MD5).
  RetroArch con la config de red nueva en las dos. Los 18 de Mega Drive arrancan en la note (capturas).
- **Falta, en orden**: (1) el sí de Fran al concepto y a los requisitos (MCR: cierra la 0 y la 1); (2) la prueba
  en caliente en la PC cuando nadie la use: `scripts/caliente-sega.ps1` como tarea interactiva de una vez
  (como `ra-teclas.ps1`), y mirar la hoja de capturas; (3) jugar DD II en red con el arreglo y medir la demora
  (L1-05); (4) sesión 6 del plan (RetroBat, mostrarle 2-3 temas a Fran).
- **Para sumar un juego**: agregarlo a `scripts/catalogo.json` (cómo se detecta, modo, tipo, versión, y si es de
  a dos, su forma y pasos) y `python scripts/indice.py generar --maquina ambas`. Un juego instalado que no está
  en el catálogo hace dar rojo al `verificar` («sin catalogar»): así no se pierde ninguno.
- **Comandos de RetroArch** (ahora los accesos van al almacén, no al Escritorio): note `-Nick Fran -Otra
  10.147.20.3 -NombreOtra "la PC" -Carpeta "C:\Games\_indice\accesos\Juegos\Juegos de a dos"`; PC `-Nick Kheven
  -Otra 10.147.20.2 -NombreOtra "la note" -Carpeta` igual; después `indice.py generar`.

## La sesión de los clásicos (2026-11-25 a la madrugada)

- **Hecho**: 16 clásicos de a dos de Mega Drive en las dos máquinas (MD5 igual, 18/18), accesos por juego
  en `Escritorio\Juegos\Juegos de a dos` de las dos (script generalizado + `scripts/juegos-de-a-dos.csv`),
  LEEME para Fran (`docs/LEEME-lo-hecho-y-lo-que-se-puede.md` y `Escritorio\Juegos\LEEME.txt` de las dos),
  planilla del orden (`docs/orden-escritorio-2026-11-25.md`).
- **Después (misma noche)**: el Double Dragon II en red se ralentizaba y desincronizaba; Fran eligió jugar los
  Sega de a dos **en la PC, pantalla compartida** (`Escritorio\Juegos\Sega - los dos en la PC`, 18 accesos). El
  arreglo de red (2 cuadros de demora, chequeo cada 30) está en `instalar-retroarch.ps1` sin aplicar: «para otro
  momento». `scripts/ra-teclas.ps1` + `ra-paso.ps1` manejan RetroArch de la PC con captura (tarea `juegos-paso`).
  La tienda de Minecraft se terminó acá (ver `minecraft-amigos/ESTADO_ACTUAL.md`). A las ~03:50 la PC dejó de
  contestar SSH (ping sí): no se pudo apagarla como pidió Fran ni copiar la biblioteca de mods.
- **Falta, en orden**: (1) con Fran avisando que terminaron de jugar: prueba en caliente con captura de cada
  juego nuevo (`scripts/abrir-y-capturar.ps1`; en la PC, tarea interactiva de una vez, el script ya está en
  `C:\Games\_scripts\`) y de Minecraft entrando a la juntada y a Better MC 5 (cuentas sin conexión: las pone
  Fran); (2) volver a correr `instalar-retroarch.ps1` con RetroArch cerrado en las dos, para que escriba
  `retroarch.cfg` (con RetroArch abierto lo saltea a propósito).
- (Los comandos de esa sesión apuntaban `-Carpeta` al Escritorio: desde el índice, van al almacén; ver arriba.)

## Arrancá por acá

1. Medir el disco de la notebook antes de creerle a este archivo (al escribirlo: 9 GB libres).
2. Declarar el sistema ajeno antes del primer cambio (DA-145):
   `.\cascada.ps1 -Sistema juegos-pc -Investigacion proyectos/ingenieria/juegos-casa/docs/investigacion-2026-11-24.md -Prediccion "<lo que va a pasar>" -Respaldo "<ruta de la copia | no-cambia: motivo>"`
3. Seguir el plan por sesiones de abajo, en orden.

## El plan por sesiones (Fran: «separá en sesiones y gestioná el uso»)

Cada sesión de ejecución: **Sonnet, esfuerzo medio, sin agentes** (Fran: nada de delegar), un solo
hilo, y cierra con commit, push y auditoría. Si la ventana de 5 h pasa del 80 %, se corta con retome. La
de diseño (2026-11-24, Opus, esfuerzo máximo) usó alrededor de un cuarto de una ventana de 5 h.

| # | Sesión | Qué deja hecho | Lo de Fran |
|---|---|---|---|
| 2 | **La notebook liviana y Double Dragon II** | las 6 ISOs de PS2 en la PC (God of War II sólo el PAL), MD5 verificado, borradas de la notebook (Fran ya dijo sí); RetroBat en las dos máquinas con un tema de cajas (mostrarle 2 o 3 antes de fijar); Double Dragon II en red con la predicción escrita antes y lo medido después (`docs/spike-double-dragon.md`); accesos «ser anfitrión» y «unirse» | jugar con Kevin y decir si va |
| 3 | **El índice** | requisitos L2 del índice; catálogo único; inventario por máquina; generador de las carpetas y su verificador con sabotaje; las carpetas viejas se migran con planilla y deshacer, sin borrar | mirar la primera página del índice y decir si le gusta |
| 4 | **Minecraft: la tienda de mods** (en `minecraft-amigos`) | ver `minecraft-amigos/HANDOFF.md` | — |
| 5 | **Minecraft: server en la notebook y las instancias** (en `minecraft-amigos`) | ídem, con el paquete de Kevin preparado | entrar al server con Kevin |
| 6 | **Los espacios retro** | Sega (Master System, Game Gear, Sega CD, 32X, Saturn, Dreamcast con DCNet), PS1 (DuckStation, OnlineCTR), PS2 en RetroBat; 5 juegos de a dos probados cada uno en su pantalla | poner sus ROMs e ISOs en las carpetas que deja la sesión |
| 7 | **Lo pesado en la notebook por streaming** | Apollo en la PC y Moonlight en la notebook; Remote Play Together probado con un juego de Steam | jugar una partida para medir |
| 8 | **El método: investigar antes** (en `arquitectura-se`, Opus, esfuerzo alto) | DA-081 (el barrido de antecedentes como producto exigido al abrir un concepto) y DA-147/155 (la ficha de lecciones de un proyecto nuevo) | aceptar el cambio |
| 9 | **Pantalla dividida a dos pantallas** (spike, fase 3) | un juego de pantalla dividida con cada vista en su pantalla, o la medición que lo descarta | jugar la prueba |

## Lo que quedó a medias

- **Fase 0 (a)**: el concepto y los requisitos L0-L1 están escritos (`PDP.md`, `docs/10-requisitos.md`,
  0 VIOLA del GtWR, 29 REVISAR de aviso); falta el sí de Fran en la revisión de concepto.
- **Pedidos de Fran que esperan su sesión**: Chase H.Q. II (Mega Drive) en la biblioteca; otros clásicos
  de Sega; espacios de originales, con mods e innovaciones.
- La planilla de Retro Rusty que mandó Fran son links de descarga de packs de ROMs: no se bajan (R-01).

## Lo que NO hay que volver a intentar

- Leer `emulation.gametechwiki.com` desde el navegador del panel: Cloudflare lo bloquea.
- Medir la cobertura de mods de Modrinth bajando la lista entera de versiones de cada mod: se trabó; se
  consulta filtrado por versión y loader (`?loaders=[..]&game_versions=[..]`).

## Datos que no se pueden aproximar

- ROM: `C:\Users\frans\Downloads\Double Dragon II - The Revenge (Japan).zip` (adentro
  `Double Dragon II - The Revenge (Japan).md`, 1 MB).
- ISOs de PS2 en la cuarentena de la notebook:
  `Escritorio\_CUARENTENA - candidatos a borrar\07 - No se que es\` → `Z-dcdcJ8892l.rar` (God of War II
  NTSC, 6,05 GB, **no va**), y en `_Sin clasificar (con contrasena)\`: `P-S9t8lXi3gE.rar` (God of War II
  PAL, 2,87 GB), `U-rZqDyxjmcP.7z` (GTA SA latino v1.3, 2,36 GB), `8-lebuuOtfgO.7z` (Simpsons Hit & Run
  latino v0.8, 0,66 GB), `B-ivSvV2UUrj.rar` (PES 6, 1,26 GB), `Y-VbdE7ZzlaD.rar` (LEGO Batman PAL,
  1,19 GB). La contraseña la tiene Fran (no se escribe en el repo).
- PC: SSH `ssh -i ~\.ssh\pc-cable Fran@10.147.20.3`; Ethernet 192.168.1.7. Notebook: ZeroTier 10.147.20.2.
- PCSX2 de BLACK: `C:\Program Files\PCSX2` (2.6.3) en la PC, intocable.

## Si hay que abrir un chat nuevo (2026-11-25, mediodía)

```
Proyecto juegos-casa (claude-acceso), fase 0 (Pre-Fase A) con la 1 (el indice) ya cumplida; pendientes y sesion 6.
0. En la PC el perfil se carga solo; en otra maquina: bash .claude/nube/traer-perfil.sh y leer lo que lista.
1. .\cascada.ps1 juegos-casa -Necesidad diseno  y leer lo que pida. Despues, enteros: ESTADO_ACTUAL.md,
   HANDOFF.md (bloque "Lo ultimo") y docs/LEEME-lo-hecho-y-lo-que-se-puede.md. La investigacion, solo §1-§3 si se
   toca RetroBat.
2. La 0 la cierra el si de Fran al concepto y a docs/10-requisitos.md v0.2 (su frase textual a docs/bitacora.md);
   la 1 ya cumplio su criterio y se cierra con ese mismo si.
3. Sonnet, esfuerzo medio, sin agentes: es operar lo construido; RetroBat pide mostrarle 2-3 temas a Fran.
4. Maquina: indice en Escritorio\Juegos de las dos (PC sueltos, Sega/PS2/PS3/Android, Minecraft, Clasificados; generado),
   iconos en C:\Games\_indice\iconos (39), lista de los sueltos en C:\Games\_indice\generado-raiz.txt, almacen C:\Games\_indice\accesos,
   inventarios y planillas en proyectos/ingenieria/juegos-casa/inventario/ (ignorado). RetroArch en C:\Games\RetroArch
   de las dos con red a 2 cuadros. Capturas en C:\Games\_pruebas\caliente-2026-11-25\ (note 18/18). PC:
   Fran@10.147.20.3, todo comando con proyectos/ingenieria/pc-casa-control/scripts/en-pc.ps1.
5. Resuelto, no rehacer: catalogo (63 juegos), indice verde y sabotaje en rojo en las dos, la config de RetroArch,
   el LEEME (MD5 igual en las dos).
6. Primer comando: python proyectos\ingenieria\juegos-casa\scripts\indice.py verificar --maquina ambas
7. Efecto: "[note] VERDE: el indice esta completo" y "[pc] VERDE: ..."; un "sin catalogar" es un juego nuevo
   instalado: va al catalogo y se corre generar.
Despues, con la PC libre (quser sin actividad y ningun juego abierto): indice.py generar --maquina pc (iconos
grandes por desktop.ini), y como tareas interactivas de una vez scripts/medir-vista.ps1 (sale 0) y
scripts/caliente-sega.ps1 (hoja de capturas); y la sesion 6 (RetroBat).
```

### El retome anterior (2026-11-24, sesión 2), como historia

```
Proyecto juegos-casa (claude-acceso), fase 0 (Concepto, Pre-Fase A), sesión 2 del plan:
«La notebook liviana y Double Dragon II». Sonnet, esfuerzo medio, sin agentes.
1. .\cascada.ps1 juegos-casa -Necesidad ingenieria-inversa  y leer lo que pida.
2. Leer enteros: proyectos/ingenieria/juegos-casa/ESTADO_ACTUAL.md y HANDOFF.md;
   PDP.md §4 y §6; docs/investigacion-2026-11-24.md §1-§3 y §6.
3. Declarar el sistema: .\cascada.ps1 -Sistema juegos-pc -Investigacion
   proyectos/ingenieria/juegos-casa/docs/investigacion-2026-11-24.md -Prediccion "..." -Respaldo "..."
4. En orden: (a) las 6 ISOs de PS2 de la cuarentena a la PC, con MD5, sin el God of War II NTSC,
   y recién verificadas, borrarlas de la notebook (Fran ya dijo sí); (b) RetroBat en las dos
   máquinas, mostrarle a Fran 2-3 temas de cajas antes de fijar; (c) Double Dragon II en red
   entre las dos: predicción escrita en docs/spike-double-dragon.md ANTES de jugar.
Lo que cierra la sesión: Fran y Kevin juegan Double Dragon II cada uno en su pantalla, con la
conexión, la demora en cuadros y el MD5 de la ROM igual en las dos máquinas, medidos.
```
