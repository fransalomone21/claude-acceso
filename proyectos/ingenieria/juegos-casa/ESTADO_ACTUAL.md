# Estado actual — juegos-casa

**Última actualización:** 2026-11-29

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
| El catálogo tiene **una** entrada `isaac` que detecta las dos carpetas (`TBOI` y `The Binding of Isaac...`) | `indice.py verificar --maquina ambas`: Isaac sin rojos; 8 rojos previos ajenos (7 accesos de Roblox en la note: se autoactualizó; 1 del server Minecraft 1.21.4 en la PC) | 2026-11-29 |

| **Isaac instalado y abriendo en las dos** (Repentance+ v1.9.7.14, `C:\Games\The Binding of Isaac Rebirth`); en el índice de las dos | `resultado.txt` de cada máquina: «ABRIO: ventana 'Binding of Isaac: Repentance+ v1.9.7.14'», `indice.py verificar` sin rojos de Isaac | 2026-11-29 |
| Mods EID V5.26 y Planetarium Chance 11.1 en `mods\` de las dos, iguales (catálogo en `docs/isaac-mods.md` §4); en la note el juego tiene los mods apagados (`EnableMods=0`) | huella MD5 de las dos carpetas `mods\` igual (224 archivos); `options.ini` leído | 2026-11-29 |

## Lo que es hipótesis

| Hipótesis | Qué la confirmaría | Por qué todavía no se probó |
|---|---|---|
| RetroArch en red con Genesis Plus GX conecta la notebook y la PC con 0-2 cuadros de demora (L1-05) | el indicador de netplay en una partida | la conexión se midió; la demora no |
| El arreglo de red de RetroArch (2 cuadros) saca la desincronización | jugar Double Dragon II en red note-PC | escrito en la config, sin jugar todavía |
| El `.pkg` de God of War: Ghost of Sparta (9,1 GB) de la cuarentena ya está instalado en RPCS3 | encontrar su carpeta de juego en `dev_hdd0\game` del RPCS3 de la notebook | no se miró (la puerta pide declarar el sistema `rpcs3`) |
| TLOU PS3 Facciones se juega de a dos (note-PC) una vez pasada la traba de entrada: la 1.00 pide el Online Pass de la caja y la 1.11 los mapas gratis de la tienda muerta | una partida de dos con los logs del servidor | la traba sigue; camino propuesto en `docs/tlou-factions.md` §7 |
| El arreglo de gráficos de TLOU PS3 (parche sin MLAA + iluminación por GPU + buffers y tiling de la RSX) saca el verde de los menús | mirar el menú en pantalla | aplicado y con `PAT: Applied`; Fran pidió no abrir más ventanas |
| La PC dibuja dos instancias y manda una a la notebook (Apollo + Nucleus Co-op u OBS) | fase 3, spike | nadie documenta la combinación; es lo último de la escalera |

## Callejones sin salida

| Se intentó | Resultado | Conclusión |
|---|---|---|
| Leer la wiki de emulación (gametechwiki) desde el navegador del panel | Cloudflare la bloquea | usar otras fuentes o pedirle a Fran que la abra |

## Lo próximo

**Isaac**: prender los mods en la note y ver EID y el planetario en una partida; sumar los del Workshop si Fran los
trae a `C:\Games\Isaac-mods\_para-revisar\`. Ver `HANDOFF.md`.

De la fase 0 falta (b): jugar Double Dragon II en red y leer la demora (L1-05). El TLOU de PS3 de a dos lo lleva la
sesión `tlou-factions` (`docs/tlou-factions.md`). Después
RetroBat con tema de cajas (sesión 6 del plan). El plan por sesiones está en `HANDOFF.md`.
