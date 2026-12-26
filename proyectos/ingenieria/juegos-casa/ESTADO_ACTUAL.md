# Estado actual — juegos-casa

**Última actualización:** 2026-12-26 (la PC ordenada: Escritorio, Juegos y Minecraft. Antes, el 24/12: los clásicos de Friv, en la note. Antes, el 21/12: GTA VI pasado a VODKA 0.8.1. Antes, el 17/12: GTA VI 0.7.7 equilibrado. Antes, el 2026-12-16, Fireboy 4 arreglado en la PC: HANDOFF. Antes, 2026-12-15: Friv en un pendrive para Agustín, listo y verificado: HANDOFF. Antes, el procesador medido, sin tocarlo. Antes, 2026-12-13: la PC blindada y Descargas ordenada de un clic. Antes, 2026-12-12: Los Sims 3 Ultimate Collection para Male, a un paso: ISO verificado y extraído, mods elegibles bajados; `docs/sims3-male.md`. Antes, 2026-12-06: 25 juegos Flash en «Friv 2010»)

**La PC ordenada (2026-12-26, 00:30-01:10):** Escritorio de 46 a 16 cosas (también el público, donde caen los instaladores),
`Juegos` con la forma numerada de la note más `10 - Tiendas y emuladores`, y un solo Minecraft. `indice.py verificar --maquina pc`
VERDE: 51 juegos, 444 de 444 accesos, 0 rotos (medido); el control nuevo ve los accesos que existen y no abren nada (salieron 8
juegos borrados). Deshacer probado; Minecraft abre desde su acceso (medido). **La note da 6 rojos ciertos** con ese control: LEGO
Star Wars de PS3 ya no está en su disco; falta regenerarla. `docs/orden-pc-2026-12-26.md`.

**Friv (2026-12-24), en la notebook:** 630 juegos (630 de 630 en disco) y 20 enlaces a friv.com, en carpetas
numeradas 00 a 14: a los 447 que dejo la limpieza se sumaron 183 clasicos de 2007-2014, con *The Right Mix* primero; sin abrir. Los 1.289 que salieron, borrados con su si (medido: C: con
107,4 GB libres). Solo en la note: lo decidio Fran.

**Notebook (2026-12-14, madrugada):** los tres God of War de PS3 traídos de la PC por ZeroTier (2106 archivos,
78,9 GB, SHA-256), God of War III arrancado en el RPCS3 de la note (51 FPS, medido); TLOU 2 borrado con el guardado
respaldado antes (28 archivos, MD5): C: con 111,8 GB libres; índice VERDE con 56 juegos. Después, con el sí de Fran:
el GoW III viejo de la note borrado (18,9 GB; C: 130,5 GB libres) y el acceso abre la copia nueva del RPCS3 de
`C:\Games`; y **los tres GoW borrados de la PC** por SSH, cada uno con su cantidad de archivos igual a la de la note
(PC: de 4,2 a 82,7 GB libres, para el GTA).

**GTA VI en la notebook: guardado por las dudas** (Fran, 2026-12-15), no es un pendiente. El comando está armado y probado
en la PC; `HANDOFF.md`, «POR LAS DUDAS».

**Isaac de a dos PC + note vieja (2026-12-21, 22:00):** se juega en la PC en coop local y la note vieja mira y manda
por Sunshine + Moonlight (el online no anda con el repack). Mods prendidos en la PC con respaldo; se instaló y
se jugó el 21-22/12. **2026-12-24:** la note vieja volvió al teclado normal (tarea `TecladoAMando` deshabilitada; Fran:
«Anda bien»); para el coop se prende de nuevo. `docs/notebook-vieja.md`, `docs/isaac-coop-dos-maquinas.md`, `HANDOFF.md`.

**Overclock de la PC (2026-12-21, 18:55):** RAM identificada (Hynix 8 Gb AFR) y medida de fábrica (3000 CL16, bus interno a 1700 sin
emparejar). Fran aplica en la BIOS DDR4-3400 CL18-20-20-40 con el bus 1:1 a 1700, 1,40 V y SoC 1,10 V, y Curve Optimizer −10; sin
pruebas por decisión suya, se ajusta si hay problemas. **Sin verificar todavía.** `docs/gta-vi-comunidad.md` §8.

**GTA VI, VODKA 0.9.0-rc.4 (2026-12-21, 21:00, pedido de Fran):** principal en `C:\Games\GTA VI - VODKA`, con la partida y los ajustes
que Fran eligio en el lanzador (MD5 iguales); 0.8.1 y 0.7.7 de respaldo. `LARP_DSTORAGE_STORE_ZLIB=0` contra los congelones de las rc.
Sin jugar todavia. Los ajustes se leen sin fotos con `scripts/leer-vodka.py`.

**GTA VI, VODKA 0.8.1 (2026-12-21):** el 17/12 se jugo con la 0.7.7 equilibrada: 33,7 FPS y tirones de 156 a 13 (medido). Hoy, en frio:
0.8.1 como principal (partidas MD5 iguales; la 0.7.7 de respaldo), perfil de 16 GB, driver 591.86 sin tocar. Comparados con VIrage: 0.8.1
empata con la 0.7.7 en la ciudad y tironea menos en la ruta; 0.9 y LMB sin dato. Falta jugarla. `docs/gta-vi-comunidad.md` §7.

**GTA VI, equilibrio (2026-12-17):** VODKA 0.7.7. Medido en las dos últimas partidas: en la ciudad ~28 FPS, frenado por el
procesador (94 %) con la placa al 72-78 %. DLSS vuelve a Calidad; distancia 80 %, gente 75 %, tráfico 65 %, tope 40. Se espera
32-37 FPS: `hipótesis` hasta que Fran juegue. `docs/gta-vi-comunidad.md` §6.

**GTA VI, imagen limpia (2026-12-15, 16:00):** VODKA 0.7.5 ajustado contra estelas (DLSS Calidad, sin cuadros generados, nitidez
0,2, tres interruptores por reportes probados) y lo que dice la comunidad registrado en `docs/gta-vi-comunidad.md`. El antes:
38-41 FPS reales con la placa al 91 %. **Falta que Fran juegue y mire:** todo es `probable` hasta eso.

**GTA VI (2026-12-15, 01:50):** Resizable BAR prendido en la 3090 (BAR1 32768 MiB, antes 256), con el vBIOS de Zotac;
cuatro runners con los mismos ajustes (VODKA medido a 30 FPS, escena quieta); memoria liberada. Falta jugar 10 min por la
ciudad en cada uno y comparar. `docs/gta-vi-larpcity.md` y `docs/actualizar-vbios-3090.md`.
**El procesador (02:20):** medido de fábrica (73 °C con 6 hilos, 79 °C a fondo, 4,25-4,42 GHz; lo frena el tope de corriente,
`probable`) e investigado en foros. No se tocó: con el disipador de fábrica se ganaría 1-3 % (estimado). Lo decide la
partida por la ciudad.

**GTA VI con VODKA (2026-12-14, 13:05), en la PC:** VODKA 0.7.2 instalado y configurado (lee el `settings.ini`;
partida copiada; Series S; mando por SDL); sombreadores Full hechos como Juegos; ventilador inteligente por NvAPI
como SYSTEM en carpeta solo-admin, con la version sin oscilacion instalada a las 15:32 (VERDE por efecto); accesos
en el Escritorio publico. Falta que Fran juegue y medir. `docs/gta-vi-larpcity.md`, «tercera parte».

**GTA VI (2026-12-14), en la PC:** instalado y corrido con LarpCity en el usuario `Juegos`; la primera compilación
de sombreadores duró ~28 min (10:12-10:40) y terminó (`probable`: caché quieta en 1,55 GB con la GPU trabajando);
larp sin conexiones de red. Después (12:30): ~19 FPS con estela; ajustes fijos en `Larp\user.ps1` (DLSS
Equilibrado, Reflex, sin motion blur, tope 30); registro automático de rendimiento mientras se juega
(`C:\Games\_registros`); el Afterburner **no mueve** el ventilador de esta 3090 (medido) y no hace falta (61 °C, sin
recortes); partidas respaldadas con MD5. Pendiente: el sí de Fran para probar VODKA 0.7.2 (más FPS y menos RAM en
comparaciones) y medir jugando. Falta el análisis completo de Defender. `docs/gta-vi-larpcity.md`.

**PC (2026-12-13):** blindada (Defender con nube, muestras y PUA, sin exclusiones, punto de restauración de hoy,
medido) y Descargas ordenada de 384 a 87 cosas con el doble clic `Escritorio\_PLANO\Ordenar Descargas.cmd`
(cuarentena por reglas, con deshacer; prueba 24/24). El GTA VI que baja Fran **no entra**: 15,3 GB de RAM (pide
24-32) y faltan ~120 GB de disco; qué desinstalar lo decide él (HANDOFF). **2026-12-14:** bajado entero (una ISO
de 192,2 GB, montada en G: en solo lectura); el instalador sin firma, Defender sin hallazgos; C: con 39,1 GB libres,
así que para instalar faltaban ~155 GB. Con el sí de Fran, Battlefront II y TLOU II sacados de la PC (guardados
respaldados con MD5): **C: con 219 GB libres**, ya entra. Instalado por Fran desde el usuario estándar `Juegos`,
revisado limpio (launcher igual al oficial de GitHub, Defender 0) y la ISO borrada: **C: con 204 GB libres**.

**Orden de Juegos (2026-12-12), en la notebook:** `Escritorio\Juegos` con puertas numeradas (01 Juegos de PC,
02 Sega, 03 PS2, 04 PS3, 05 Android sólo PC, 06 Friv 2010, 07 Minecraft, 08 De a dos, 09 Por tipo y modo) y las
tripas sin número abajo; 462/462 accesos, 0 rotos (medido). La PC tomó esta forma el 2026-12-26.
`docs/orden-2026-12-12.md`. **Cuarentena vaciada** con el sí de Fran: 60,9 GB, C: con 114 GB libres; antes se midió
que cada juego seguía instalado (ISO de TLOU del mismo tamaño que el del zip). El pack de 1179 ROMs de Mega Drive
(sólo 18 en RetroArch) se guardó en `C:\Games\_instaladores\ROMs Sega - pack completo (1179, sin extraer)`.

**Sims 3 (2026-12-12), en la notebook:** rar verificado (CRC OK) y extraído a `C:\Games\_instaladores\Sims 3 Ultimate
Collection\`; el instalador trae las 11 expansiones y los 9 packs (leído con innoextract, sin correrlo). Biblioteca
`C:\Games\Sims 3 - Mods\` con 6 categorías y tres accesos (instalar, después de instalar, prender/apagar);
`scripts/sims3/probar-sims3.ps1` 34/34 en caja aislada, mutante en rojo. **Falta (Fran):** instalar (pide 45 GB
libres: hay ~55), bajar los 5 NRaas (nraas.net tiene Cloudflare) y probar que arranca.

**Juegos nuevos (2026-12-12), en la notebook:** auditoría con opinión en `docs/juegos-nuevos-2026-12.md` (150
candidatos cruzados con Wikipedia/Metacritic, Steam, SteamSpy, GOG y GamesRadar; los huecos: PS1 entera, historia de
a dos en PC, Sonic 3 sin Knuckles, y Nintendo si Fran lo suma). **Bajados y abiertos (medido):** Ring Racers 2.4,
Sonic Robo Blast 2 2.2.15, Hedgewars 1.0.0, OpenTTD 15.3 y Mindustry v160.8 en `C:\Games`, con su suma oficial
(SRB2 no publica: medida). Catálogo 72 juegos (+ PvZ World Tour y ZombieBuilders, que estaban sin catalogar); índice
de la note VERDE, 0 sin catalogar. **UT2004** (gratis con permiso de Epic): instalador verificado en
`C:\Games\_descargas\juegos-nuevos-2026-12\UT2004`, sin instalar (baja ~5 GB: va a la PC). **La PC no contestó.**

## Dónde estamos

| Fase | Estado |
|---|---|
| 0 — Concepto (Pre-Fase A), con el spike de Double Dragon II | **en curso**: (a) el sí de Fran, dado el 2026-11-25 (requisitos v0.2 en línea base); falta (b), la demora de Double Dragon II en red |
| 1 — El índice | **cerrada** el 2026-11-25 (criterio cumplido y el sí de Fran) |
| 2 — Los espacios retro | sin abrir |
| 3 — Pantalla dividida a dos pantallas (spike) | sin abrir |

**Qué cierra la fase en curso:** (a) el sí de Fran al concepto y a los requisitos L0-L1; (b) Double
Dragon II jugado de a dos entre la notebook y la PC, cada uno en su pantalla, con la conexión, la demora
en cuadros y el MD5 de la ROM medidos (`PDP.md` §4).

## Lo confirmado

| Qué | Evidencia | Fecha |
|---|---|---|
| Notebook: 9 GB libres de 931, 23,8 GB de RAM; sin RetroArch, RetroBat, Playnite, Moonlight ni Apollo | `Get-PSDrive`, `Test-Path` de cada ruta | 2026-11-24 |
| PC: 106 GB libres de 953, 15,3 GB de RAM, RTX 3090; su cuarentena ya está vacía (0 GB) | por SSH: `Get-PSDrive`, tamaño de la carpeta | 2026-11-24 |
| La ROM de Double Dragon II ya está bajada por Fran | `Descargas\Double Dragon II - The Revenge (Japan).zip`, adentro un `.md` de 1 MB (7-Zip) | 2026-11-24 |
| Los 7 comprimidos «no sé qué es» de la cuarentena de la notebook son 6 juegos de PS2 (God of War II NTSC y PAL, GTA SA latino, Simpsons Hit & Run latino, PES 6, LEGO Batman) | listados con 7-Zip y la contraseña que dio Fran | 2026-11-24 |
| La planilla que mandó Fran es la base pública de packs de ROMs de Retro Rusty (links de descarga), con nombres de carpeta de RetroBat | leída como CSV | 2026-11-24 |
| 1.21.1 es la versión de Minecraft más nueva con casi tantos mods como 1.20.1 | API de Modrinth (va a `minecraft-amigos`) | 2026-11-24 |
| **Double Dragon II en red anda**: RetroArch 1.22.2 portable en `C:\Games\RetroArch` de las dos, Genesis Plus GX, ROMs con MD5 igual; la PC se unió a la notebook por ZeroTier en ~40 s | `Get-NetTCPConnection`: `10.147.20.2:55435 <- 10.147.20.3 Established`; `docs/spike-double-dragon.md` | 2026-11-24 |
| Ghost of Sparta (pkg + rap) en `C:\Games\PS3-ISOs\` de la PC y 5 ISOs de PS2 en `C:\Games\PS2-ISOs\` (GoW II PAL, GTA SA latino, Simpsons latino, PES 6, LEGO Batman), MD5 y tamaño verificados | log de la copia y tamaños exactos por SSH | 2026-11-24 |
| La notebook pasó de 9 a 121 GB libres: cuarentena vaciada, zip de CoD y rar de DBZ duplicados borrados (cada ISO verificado antes), intermedios del Sparking borrados (quedó `LISTO`), todo con el sí de Fran | `Get-PSDrive` antes y después | 2026-11-24 |

| 16 clásicos de a dos de Mega Drive (Streets of Rage 1-3, Golden Axe I-III, Double Dragon 1 y 3, Battletoads & DD, TMNT Hyperstone Heist, Gunstar Heroes, Contra Hard Corps, ToeJam & Earl, Sonic 2 y 3, Mega Bomberman) en `C:\Games\RetroArch\roms\megadrive` de las dos, MD5 igual (18/18 con DD II y Chase) | `Compare-Object` de los dos listados MD5; tabla en `docs/spike-double-dragon.md` | 2026-11-25 |
| Accesos «ser anfitrión / unirse / los dos en esta máquina» de los 17 de red + Chase, una subcarpeta por juego en `Escritorio\Juegos\Juegos de a dos` de las dos (52 cada una), generados por `scripts/instalar-retroarch.ps1` + `scripts/juegos-de-a-dos.csv` | conteo de `.lnk` y argumentos leídos por COM en las dos | 2026-11-25 |
| Los dos escritorios ya tenían una sola carpeta `Juegos`; los 4 accesos sueltos viejos de DD II/Chase se mudaron a `C:\Games\_deshacer\accesos-sueltos-2026-11-25` (planilla y deshacer: `docs/orden-escritorio-2026-11-25.md`) | listado de los escritorios por SSH y local; Grep del repo | 2026-11-25 |
| `LEEME.txt` en `Escritorio\Juegos` de las dos = `docs/LEEME-lo-hecho-y-lo-que-se-puede.md` (reescrito con el índice) | MD5 igual en los tres | 2026-11-25 |
| **El índice en las dos máquinas** (L1-01, L1-02, L1-11, L1-12, L2-*): note 45 juegos, PC 54, desde `scripts/catalogo.json` (63 juegos) | `indice.py verificar`: «VERDE: el indice esta completo», 0 sin catalogar, 0 accesos viejos sin lugar, 0 accesos rotos | 2026-11-25 |
| **Forma nueva del índice** (pedido de Fran, tarde): juegos de PC sueltos, Sega / PS2 / PS3 / Android, Minecraft ordenado (Servidores, Otros launchers), `Clasificados\`; 39 íconos de juego (carátulas de libretro-thumbnails para Sega y PS2, ICON0 de cada juego de PS3) en `C:\Games\_indice\iconos` de las dos | `generar` verde en las dos, dos veces seguidas (el almacén no cambia: 66 accesos en la note); sabotajes en rojo y control verde en las dos; captura de la carpeta Sega con las carátulas | 2026-11-25 |
| El generador dejaba accesos vacíos cuando un servidor no existe en esa máquina (`continue` dentro de un `switch` de PowerShell) y el control los perdonaba | arreglado: el control da rojo con un destino vacío (lo dio con los dos accesos malos puestos) y el generador los saltea | 2026-11-25 |
| El verificador discrimina | `indice.py sabotaje`: un acceso borrado del disco da rojo nombrando el juego; un juego sacado del catálogo da «sin catalogar» con su ROM; el índice real, verde (en las dos) | 2026-11-25 |
| El control de accesos rotos encontró uno que ya estaba: Ghost of Sparta apuntaba a `Escritorio\Programas` (no existe desde el 12/11); ahora sale del RPCS3 donde está instalado | rojo L1-03 → verde después del arreglo | 2026-11-25 |
| **Las carpetas del índice de la notebook abren solas en íconos grandes** (las carátulas se ven): `indice.py generar` escribe un `desktop.ini` (plantilla Imágenes) en las 62 carpetas y las deja de solo lectura | `scripts/medir-vista.ps1`: Juegos, Sega y la carpeta más honda de Clasificados en vista 1 / ícono 96 (sale 0); una carpeta sin el archivo, vista 4 / ícono 16 (sale 1); `generar` dos veces seguidas y `sabotaje` en rojo como debe, control verde | 2026-11-25 |
| **Las carpetas del índice de la PC abren en íconos grandes** (65 `desktop.ini`, `generar --maquina pc`) | `medir-vista.ps1` en la pantalla de la PC (por `scripts/en-pantalla-pc.ps1`, tarea interactiva de una vez que se borra sola): Juegos, Sega y la carpeta más honda de Clasificados en vista 1 / ícono 96, sale 0 | 2026-11-25 |
| **Los 18 de Mega Drive arrancan en la PC** | `caliente-sega.ps1` en la pantalla de la PC: 18 capturas con MD5 distinto, 17 con la pantalla de inicio a los 12 s; Gunstar Heroes negro a los 12 s (fundido de la intro) y con la intro a los 25 s. Hoja en `C:\Games\_pruebas\caliente-pc-2026-11-25\hoja.png` de la note | 2026-11-25 |
| Los 18 de Mega Drive arrancan en la notebook con la config nueva | capturas en `C:\Games\_pruebas\caliente-2026-11-25\` (hoja.png): 18 pantallas de inicio | 2026-11-25 |
| **TLOU PS3 Facciones, armado en las dos** (sesión `tlou-factions`): servidor casero + RPCN propio corriendo en la PC (tarea a pedido `TLOU-servidor`, firewall sólo LAN y ZeroTier), cuentas Fran (note) y Male (PC), ISO de EE. UU. con MD5 `4E2B4C0E...` igual en las dos, la 1.00 en uso (la 1.11 apartada en `C:\Games\_deshacer\`), parches aplicados, acceso «The Last of Us - Facciones de a dos» en el índice | log de RPCN (`logged in RPCN(Fran)`), `ticket_server`/`session_manager` con `Fran` desde 10.147.20.2, `PAT: Applied` ×6, `indice.py generar` verde en las dos; detalle en `docs/tlou-factions.md` | 2026-11-25 |
| RetroArch de las dos con la config de red nueva (2 cuadros de demora, chequeo cada 30) | `retroarch.cfg` leído: `netplay_input_latency_frames_min = "2"`, `netplay_check_frames = "30"`, nick Fran / Kheven | 2026-11-25 |

| **Isaac (2026-11-29)**: lo que bajó Fran es un repack ElAmigos de *Rebirth* v1.9.7.14 (Repentance+), instalador Inno Setup **sin firma** con los datos en FreeArc (7-Zip no los abre). Defender: sin amenazas. El instalador está en `C:\Games\_instaladores\isaac-elamigos\iso\` de las dos (MD5 igual 4/4, `setup.exe` `287134548CDB...`). **No está instalado**: la sesión no corre ejecutables de fuentes no confiables; lo corre Fran | `7z l`, `Get-AuthenticodeSignature`, `MpCmdRun`, `Get-FileHash` en las dos | 2026-11-29 |
| La PC **ya tenía** un Isaac en `Escritorio\Juegos\Juegos instalados\TBOI` (1,8 GB, changelog v1.7.9b) con partidas de Repentance+ del 21-28/06; respaldadas con MD5 (7/7) en `C:\Games\_deshacer\isaac-partidas-2026-11-29` de la PC | listado y `Compare-Object` de MD5 por SSH | 2026-11-29 |
| El catálogo tiene **una** entrada `isaac` que detecta las dos carpetas (`TBOI` y `The Binding of Isaac...`) | `indice.py verificar --maquina ambas`: Isaac sin rojos; 8 rojos previos (7 accesos de Roblox en la note: **corregido el 29/11 a la tarde**, no se había autoactualizado sino desinstalado; 1 del server Minecraft 1.21.4 en la PC) | 2026-11-29 |

| **Isaac instalado y abriendo en las dos** (Repentance+ v1.9.7.14, `C:\Games\The Binding of Isaac Rebirth`); en el índice de las dos | `resultado.txt` de cada máquina: «ABRIO: ventana 'Binding of Isaac: Repentance+ v1.9.7.14'», `indice.py verificar` sin rojos de Isaac | 2026-11-29 |
| Mods EID V5.26 y Planetarium Chance 11.1 en `mods\` de las dos, iguales (catálogo en `docs/isaac-mods.md` §4); en la note el juego tiene los mods apagados (`EnableMods=0`) | huella MD5 de las dos carpetas `mods\` igual (224 archivos); `options.ini` leído | 2026-11-29 |

| **Friv 2010 (2026-11-29, tarde)**: lo pedido por Fran de la era Flash/Facebook no estaba en la note (nada) y en la PC había Flashpoint 14.0.3 Infinity con **0 juegos bajados**. En la note: Flashpoint 14.0.3 Infinity portátil en `C:\Flashpoint` (el mismo 7z oficial, 1 148 857 725 bytes) + CLIFp 0.9.19.1; los **56 juegos** de `scripts/era-flash.json` bajados (44 paquetes con sha256 igual al de la base, 12 legacy con su .swf principal; 2,3 GB); 56 íconos `fp-<id>.ico`; lista «Friv 2010» en el launcher; carpeta `Escritorio\Juegos\Friv 2010` con 4 subcarpetas (10 pedidos, 3 de Facebook, 11 de a dos, 32 al nivel) + LEEME; la note quedó con 10,2 GB libres | `era-flash.py medir`: 56 de 56; `sabotaje`: rojo por tamaño; `indice.py verificar --maquina note`: 47 juegos, 420 accesos, Friv sin rojos (7 rojos previos de Roblox) | 2026-11-29 |
| **La PC todavía no tiene Friv 2010**: Joaqui jugaba Isaac (desde 12:40) y la regla es no tocar mientras juegan. Su Flashpoint 14.0.3 Infinity tiene 0 juegos bajados. Todo se hace con `scripts/friv-pc.ps1` desde la note (frena solo si hay un juego abierto) | `Get-Process isaac-ng` por SSH | 2026-11-29 |
| La sesión **no puede ejecutar** Flashpoint ni CLIFp: el clasificador de permisos frenó correr CLIFp recién bajado («Undermining Oversight»). El primer arranque y la prueba de cada juego los hace Fran | la negación del clasificador | 2026-11-29 |

| **Isaac no guardaba en la PC** (Joaqui mató dos veces a Mamá y el file 1 aparecía vacío): `SteamCloud=1` con el emulador del repack, que guarda la «nube» en memoria (log: «Saving ... to Steam Cloud», al reabrir «could not find ... clean save state»; ningún `rep+persistentgamedata*.dat` en todo el disco). `SteamCloud=0` en las dos (respaldo con MD5 en `C:\Games\_deshacer\isaac-guardado-2026-11-29`); en la PC el file 1 es la copia diaria de las 13:40 (MD5 `CE0AB06B...`). `docs/isaac-guardado.md` | log, búsqueda en el disco, `options.ini` releído | 2026-11-29 |
| **Friv 2010 v2** (pedido de Fran: «ordená bien, títulos buenos», «investigá a fondo», versiones modificadas): 7 carpetas por tipo de juego, 55 juegos + 16 versiones (premium de Kingdom Rush 1 y 2, PvZ en castellano, editor de niveles de Super Mario 63, Stick War Insane, trucos), igual en las dos (71 de 71 en disco en cada una); el minijuego de Galaxy Life sacado; investigación v2 con el alcance en el orden de la cátedra, la tabla juego por juego (Flashpoint, Steam, GitHub) y el PvZ de Facebook (Adventures, perdido) en `docs/era-flash.md` | `era-flash.py medir` 71/71 en las dos; `indice.py verificar --maquina ambas`: Friv sin rojos | 2026-11-29 |

| **Roblox fuera de las dos máquinas** (Fran: «no quiero roblox en ninguna pc»). En la note estaba **desinstalado desde el 28/11** (log del instalador: «Remove installation target»); en la PC tampoco estaba instalado (sin entrada de desinstalación, acceso del Inicio a una versión inexistente). Los restos (~3,4 GB cada una: datos, instaladores, accesos del Inicio y el del almacén) a la papelera; Roblox sacado del catálogo. Queda en la PC la clave `HKCU\Software\Classes\roblox-studio` (enlace muerto): borrarla la frenó el clasificador de permisos | listados antes y después en las dos; `catalogo.json` 60 juegos sin `roblox` | 2026-11-29 |
| **El índice ya no muestra juegos desinstalados** (L1-01, L1-03): el inventario mide si el destino de cada acceso existe en su máquina (`destino_ok`) y un juego con sólo accesos muertos sale del índice con aviso | `verificar`: «aviso: Roblox ... desinstalado»; control inverso: con un acceso vivo de prueba Roblox vuelve a estar presente | 2026-11-29 |
| **Entorno de juegos verde en las dos**: `indice.py verificar --maquina ambas` VERDE (note 46, PC 54 juegos); `era-flash.py medir` 71 de 71 en las dos, con los mismos scripts (MD5 igual) | salidas de los dos comandos | 2026-11-29 |
| **Zombie Trailer Park investigado** (`docs/zombie-trailer-park.md`): no existe versión que le dé vida (sólo trampas, ports viejos y remakes abandonados); es Monkey X adentro de una envoltura MochiCrypt que se descifró como datos (RC4 sobre los primeros 128 KB + zlib; el largo coincide con la cabecera); perillas con valores (unidades, zombis, edificios, súper armas, multiplicadores por nivel 1-1,75). JPEXS no: instalar Java lo frenó el clasificador. Fran: «otro día construimos sobre ese juego» | lectores en `scripts/ztp/`; MD5 del original igual antes y después | 2026-11-29 |

| **Megapack de a dos (2026-12-03)**, pedido de Fran («más juegos de a dos, megapacks, descargalos sin preguntar, ordená todo bien», sin Sega): 1.390 juegos Flash/HTML5 de dos jugadores sacados de la base de Flashpoint (`scripts/era-flash-dos.py`, filtro en `docs/era-flash.md` §8) en 6 subcarpetas de `Friv 2010\De a dos en el mismo teclado`. Note: 1.268 bajados (los de ≤15 MB; los 101 pesados se bajan al abrirlos), PC: 1.367; 7-9 dan 404 en el servidor. Íconos 1.442 en las dos; lista «Friv 2010» del launcher con 1.445 | logs de `era-flash.py bajar --hilos 12` («listo: 1268 bajados, 7 con falla» / «1367, 9»); `indice.py verificar`: PC VERDE (59 juegos, 489 accesos), note 51 juegos con 2 rojos ajenos (carpetas `ZombieBuilders` y `PvZ-World-Tour` sin catalogar, de otras sesiones) | 2026-12-03 |
| **5 juegos de PC gratis de a dos** en `C:\Games` de las dos, de sus fuentes oficiales (GitHub y supersmashflash.com), zips con SHA-256 comprobado en la PC y Defender sin amenazas: Super Smash Flash 2 1.4.0.1, SuperTuxKart 1.5, Teeworlds 0.7.5, OpenRA 20250330, Liero 1.36; en el catálogo con su forma de a dos (plantilla `red-casa`). **Sin abrir**: los abre Fran | `pc-de-a-dos.ps1` en la PC («ok» ×5), índice verde en la PC | 2026-12-03 |
| No se bajaron ROMs ni ISOs comerciales para PS2/PS3 (R-01): «megapacks» de esas carpetas son copias de juegos con derecho de autor | R-01 | 2026-12-03 |

## Lo que es hipótesis

| Hipótesis | Qué la confirmaría | Por qué todavía no se probó |
|---|---|---|
| RetroArch en red con Genesis Plus GX conecta la notebook y la PC con 0-2 cuadros de demora (L1-05) | el indicador de netplay en una partida | la conexión se midió; la demora no |
| El arreglo de red de RetroArch (2 cuadros) saca la desincronización | jugar Double Dragon II en red note-PC | escrito en la config, sin jugar todavía |
| El `.pkg` de God of War: Ghost of Sparta (9,1 GB) de la cuarentena ya está instalado en RPCS3 | encontrar su carpeta de juego en `dev_hdd0\game` del RPCS3 de la notebook | no se miró (la puerta pide declarar el sistema `rpcs3`) |
| TLOU PS3 Facciones se juega de a dos (note-PC) una vez pasada la traba de entrada: la 1.00 pide el Online Pass de la caja y la 1.11 los mapas gratis de la tienda muerta | una partida de dos con los logs del servidor | la traba sigue; camino propuesto en `docs/tlou-factions.md` §7 |
| El arreglo de gráficos de TLOU PS3 (parche sin MLAA + iluminación por GPU + buffers y tiling de la RSX) saca el verde de los menús | mirar el menú en pantalla | aplicado y con `PAT: Applied`; Fran pidió no abrir más ventanas |
| Con `SteamCloud=0` Isaac guarda y recarga la partida local | un `rep+persistentgamedata1.dat` con fecha nueva después de jugar, que siga al reabrir | la sesión no ejecuta el repack; lo juega Joaqui |
| Las 16 versiones modificadas abren por CLIFp con el id de su app adicional (`play -i <id>`) | Fran abre una (Kingdom Rush 1 premium) | la sesión no ejecuta CLIFp; el README de CLIFp dice que acepta el id de una app adicional |
| La PC dibuja dos instancias y manda una a la notebook (Apollo + Nucleus Co-op u OBS) | fase 3, spike | nadie documenta la combinación; es lo último de la escalera |

## Callejones sin salida

| Se intentó | Resultado | Conclusión |
|---|---|---|
| Leer la wiki de emulación (gametechwiki) desde el navegador del panel | Cloudflare la bloquea | usar otras fuentes o pedirle a Fran que la abra |

## Lo próximo

**Blindar la PC antes de un repack de 192 GB de origen dudoso** (pedido de Fran, 2026-12-13): sesión local en la
note, retome en `HANDOFF.md` (bloque 2026-12-13). Primero medir si entra: la PC tenía 15,3 GB de RAM y 106 GB
libres (2026-11-24) y la ficha pide 24-32 GB y 192 GB.

**Zombie Trailer Park** (cuando Fran diga): elegir con él dificultad y mejoras (`docs/zombie-trailer-park.md` §8),
leer las oleadas y armar la versión (§6). **Friv 2010**: preguntarle si saca las versiones con trucos (vida o plata
infinita) que hay en «versiones»: dijo que no le interesan.

**Friv 2010**: (1) Fran prueba una versión modificada (Kingdom Rush 1 premium); (2) Fran dice de qué era «Panic
Attack» y si el PvZ que recuerda es Adventures; (3) decisiones de Fran: compras, instalar FlashPrivateServer (online
de SAS 3/4 y Bloons), spike de Dragon City online (servidor revivido en Docker en la PC); (4) N-06 (la era Flash)
a la próxima versión de `docs/10-requisitos.md`, con su sí. **Isaac**: mirar después de que Joaqui juegue que el
`rep+persistentgamedata1.dat` de la PC tenga fecha nueva.

**Isaac**: prender los mods en la note y ver EID y el planetario en una partida; sumar los del Workshop si Fran los
trae a `C:\Games\Isaac-mods\_para-revisar\`. Ver `HANDOFF.md`.

De la fase 0 falta (b): jugar Double Dragon II en red y leer la demora (L1-05). El TLOU de PS3 de a dos lo lleva la
sesión `tlou-factions` (`docs/tlou-factions.md`). Después
RetroBat con tema de cajas (sesión 6 del plan). El plan por sesiones está en `HANDOFF.md`.
