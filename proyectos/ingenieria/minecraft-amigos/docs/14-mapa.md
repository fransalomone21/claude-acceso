# Mapa de Minecraft Casa — dónde está cada cosa y en qué orden se fabrica

**Regla del mapa:** toda sesión que crea, mueve o retira un archivo, una carpeta, un puerto o un endpoint lo anota
acá **en el mismo commit**. Si el mapa y el disco no coinciden, manda el disco y el mapa se corrige en ese turno.
Buscar empieza acá; recién después, `Grep`.

Requisitos (línea base v0.4): [`10-requisitos.md`](10-requisitos.md). Concepto: [`13-concepto-sistema.md`](13-concepto-sistema.md).
Lo medido y lo de afuera: [`12-investigacion-sistema.md`](12-investigacion-sistema.md).

## 1. Dónde buscar, por pregunta

| Pregunta | Dónde (repo = `proyectos/ingenieria/minecraft-amigos/`) |
|---|---|
| ¿Qué tiene que cumplir el sistema? | `docs/10-requisitos.md` (IDs N-, R-, L0-, L1-) |
| ¿Qué sigue, en qué orden y cómo se verifica que jugar no falle? | `docs/16-producto-v2.md` (2026-12-05: el producto cuestionado, las tres capas Mundo · Mi estilo · Máquina, el banco de la noche, el semáforo, el Doctor; **§6 manda sobre el orden del §4 de acá**) |
| ¿Cómo se ven los indicadores? | `docs/15-indicadores-diseno.md` y la maqueta `docs/maqueta-indicadores.html` |
| ¿Cómo es una noche de juego, qué piezas hay y por qué? | `docs/13-concepto-sistema.md` §1-§2 (ConOps y arquitectura), §3 (decisiones) |
| ¿Qué mods hay en el catálogo, con qué versión y SHA-1? | `tienda/datos/catalogo.json` (generado por `tienda/catalogar.py`; no se edita a mano). `--ultimas` sube versiones en lote (~13 s); `--salida <archivo>` escribe aparte para comparar |
| ¿Cómo se habla con Modrinth? | `tienda/modrinth.py`: en lote (`ultimas_por_hash`, `versiones_por_hash`, `proyectos`), lo demás `en_paralelo` a ≤ 280 pedidos/min; `tienda/red.py` pone IPv4 primero (la red de casa no saca IPv6: 1-42 s por pedido) |
| ¿Qué cartas, combos, castigos y arreglos de dependencias hay? | `tienda/datos/curado.json` (lo único del catálogo que se edita a mano) |
| ¿Qué choca con qué y por qué? | `tienda/datos/choques.json` (barrera 2, L1-22: pares con motivo, fecha y evidencia; `bloquea` o aviso); siguen andando `curado.json` (`deps_faltan`, `sin_dep`, `lado_forzado`, `fuera`) y `pack/agregar.txt` (`slug==versión`) |
| ¿Qué declara cada jar (dependencias, incompatibles)? | `tienda/jars.py` (barrera 1, L1-21/L1-23; lee jarjar y multi-cargador); lo leído se guarda por SHA-1 en `MinecraftServer\tienda\cache\indice-jars-v2-neoforge.json`. En `armar.py`: `barrera_jars`, `choques_de`, `armar(..., hasta="jars")` corta antes de los servers |
| ¿Qué está publicado ahora y para qué mundo? | `C:\Users\frans\MinecraftServer\tienda\publicado\`: `mundo-<id>.json` por mundo (la fuente). `lista.json` y `combo-<id>.json` quedan congelados: desde la S3 (`legado` vacío) publicar un mundo ya no los escribe, y desde la S4a `POST /api/armar` sin mundo responde 400: nada escribe `lista.json` |
| ¿Dónde están los jars bajados? | `C:\Users\frans\MinecraftServer\tienda\cache\` (note); copia por familia en `C:\Games\Minecraft-mods\` (PC) |
| ¿Dónde está cada server y en qué puerto? | `C:\Users\frans\MinecraftServer\tienda\mundos.json` (desde S2; `python tienda/mundos.py` lo lista con el estado de cada server); el cuadro del §3 |
| ¿En qué máquina se puede prender un mundo, y quién lo tiene? | `docs/25-un-mundo-dos-casas.md`; `tienda/relevo.py` (el testigo; `python tienda/relevo.py` lo muestra), `MinecraftServer\tienda\casa.json` (quién es cada Casa) y `tienda\relevo\<id>.json` (no se edita a mano). La Casa de la PC: `C:\Games\MinecraftCasa\`, la pone `paquete/instalar-casa-pc.ps1` (el botón del programa) y la mantiene igual a la note `tienda/casa_pc.pyw` |
| ¿Se puede apagar la note? ¿Dónde está guardado un mundo compartido? | el renglón naranja o gris de `Minecraft.exe`; `docs/25` §5, `tienda/nube.py`, y `Mi unidad/Minecraft/Mundos compartidos/` (no se toca a mano) |
| ¿Cómo se prueba el programa y el pase sin abrir el juego? | `tienda/probar_jugar.py` (JUGAR con un Prism de mentira), `tienda/probar_relevo.py` (dos Casas de juguete, cortes y azar; `--sabotaje`) |
| ¿Cómo se crea, se cambia, se prende o se vuelve atrás un mundo? | `tienda/mundos.py` (registro, `nuevo`, `respaldar`, `volver`, `apartar`, `prender`/`apagar`, `aviso_memoria`) y `armar.py` `armar(mundo=<id>)` / `armar(nuevo={...})`; por consola `armar.py --mundo <id>`, `--nuevo "Nombre" --combo <c>`, `--server --mundo <id>` |
| ¿Dónde están los respaldos y lo apartado? | `MinecraftServer\tienda\respaldos\<id>\<fecha>\` (lista.json + `mundo\` + `respaldo.json`), `MinecraftServer\tienda\apartados\` (nada se borra) |
| ¿Cómo se arma y se prueba un pack? | `tienda/armar.py` (resolver, castigos, cache, `lado_por_jar`, server de prueba, publicar, `--activar`, `--server --propio`) |
| ¿Cómo se pone al día una instancia? | **el programa** (S3, `PonerAlDia` en `Lanzador.cs`): al apretar JUGAR, contra `/pack/mundo-<id>.json`, por SHA-1 (recordados en `<instancia>\.minecraft\casa-sha1.txt` por nombre, tamaño y fecha), bajando de a 6; lo que sobra va a `mods_fuera_de_pack` y vuelve de ahí. El programa **saca el comando previo** de las instancias de los mundos vivos (`OverrideCommands=false`) y les pone la memoria elegida. `tienda/sincronizar.ps1` queda para instancias armadas a mano y el paquete de Kevin (S5); `tienda/verificar-instancia.ps1` sólo mide |
| ¿Qué hace el programa de cada máquina? | `tienda/lanzador/Lanzador.cs` (compila `tienda/lanzador/compilar.ps1`; el `.exe` no se versiona). **Compilar es publicar**: la Casa sirve `tienda/lanzador/Minecraft.exe` y cada programa se iguala al abrirse (L1-36). Instalado en la note en `C:\Users\frans\MinecraftServer\lanzador\Minecraft.exe` y en la PC en `C:\Games\_scripts\Minecraft.exe`, cada uno con **un** acceso `Escritorio\Minecraft.lnk` (L1-35). Al lado del exe: `lanzador.ini` (mundo, quién, memoria) y `lanzador.log` (cuánto tardó cada puesta al día). Lo de antes de la S3 (exe viejo y los accesos «Jugar Apretundo», «Jugar Vegeta», «Minecraft (elegir quien juega)»): `MinecraftServer\lanzador-antes-S3\` de cada máquina. Busca la Casa por ZeroTier primero (la IP de la note en la red de casa es DHCP) |
| ¿Cómo se prueba que las barreras frenan? | `tienda/probar_tienda.py` (S1-S4 de la tienda; S5-S9, C3, C4 y C6 de las cuatro barreras: `--barreras` corre sólo esas, log en `MinecraftServer\tienda\probar-barreras-<fecha>.log`; S10-S12 y C5-C9 de los mundos: `--mundos`, log en `probar-mundos-<fecha>.log`), `tienda/probar_sin_publicar.py`, `tienda/verificar_cartas.py` |
| ¿Anda una noche de juego? (el banco de la noche, V1) | `tienda/banco_noche.py` (16 §5.3; mide, no arregla): la Casa, la red desde la PC (y el firewall de la note leído), el programa de cada máquina, un mundo de PRUEBA `banco-noche` con los clientes de la note (`fran`, a 127.0.0.1) y de la PC (por ZeroTier) a la vez, TPS y tick con spark, FPS con PresentMon (`docs/17-banco-v1.md`), errores de cada `debug.log`. Su lado PC es `tienda/banco_pc.ps1` (se copia a `C:\Games\_scripts\banco`). Informe en `C:\Users\frans\MinecraftServer\tienda\banco\<fecha>.md/.json`; `--sabotaje casa\|firewall\|jar\|shader\|cuenta\|todos` prueba que cada chequeo se ponga en rojo por su motivo |
| ¿Cómo es la prueba de cliente? | `tienda/cliente.py` (barrera 4, L1-24): instancia `%APPDATA%\PrismLauncher\instances\Prueba cliente 1.21.1` (la arma sola, mods por enlace duro), cuenta `fran`, busca «Caught exception during event» en su `logs\debug.log`; corre en paralelo con el server de prueba (`armar.py`, L1-02) |
| ¿Cómo se mide el tick del server de prueba? | `armar.py` `probar(tick=True)`: spark (del catálogo, sólo en `prueba\mods`) 60 s después del Done, `spark tps`, mediana del último minuto ≤ 30 ms (L1-37) |
| ¿Qué falló antes y cómo se arregló? | `perfil-global/aprendizaje/fichas/proyectos/minecraft-amigos.md` (lecciones, por síntoma) y `HANDOFF.md` |
| ¿Cómo se maneja la PC desde la note? | proyecto `pc-casa-control` (SSH `~\.ssh\pc-cable` a `Fran@10.147.20.3`; las direcciones de la red de casa cambian: el 26/12 la PC era 192.168.1.3 y la note, .10). La consola del otro lado es PowerShell 5.1 |
| ¿Las combinaciones y la perilla de peligro cumplen lo que dicen? | `python tienda/aspectos.py --calibrar` (segundos; `--sabotaje`) y `tienda/probar_combos.py` (cada una en server y en juego, sin publicar, y los seis biomas de Full Minecrafty) |
| ¿El mundo Vegeta (1.21.4)? | congelado (R-05): server `C:\Users\frans\MinecraftServer\agus-1.21.4` (:25566), pack `pack/agregar.txt` + `herramientas/armar_pack.py`, instancia «Nuevo 1.21.4» |
| ¿Un server se atrasa o se traba (lag, «vuelvo a un punto»)? | `herramientas/diagnostico/` (`LEEME.md`: primero `prioridad.ps1`; el banco entero con los dos juegos, `ensayo_dos.py`; generar mapa, `pregenerar_todo.py` + `instalar_mapa.py`; red o server, JFR con `jcmd`, reparto por mod `jfr_por_mod.py`, antes/después `medir_quieto.py` en pacífico); el caso del 2026-12-06 en `ESTADO_ACTUAL.md` |
| ¿Qué herramientas hay afuera para armar y reparar packs (perfiladores, lectores de crash, buscadores de choques, foros)? | `docs/23-kit-arma-y-repara.md` |
| ¿Herramientas de rescate de un server colgado? | `herramientas/jvm/` (SaveAgent, Mirar, Banderas, Foto; `LEEME.md`) y `herramientas/escribir-en-consola.ps1` |

## 2. El contrato entre la Casa y el programa (lo fija S2, lo usa S3)

La Casa sigue en `C:\Users\frans\MinecraftServer\tienda\` (no se muda: lo que ya anda no se toca). El servicio local es
`tienda/tienda.py` en `:8765`.

**`mundos.json`** (`C:\Users\frans\MinecraftServer\tienda\mundos.json`, una lista; la Casa es dueña, el programa sólo
lee; lo escribe `tienda/mundos.py`, nunca a mano):

```json
{"id": "conejito", "nombre": "Mundo conejito", "combo": "granja-bichos", "concepto": "…", "version": "1.21.1-neoforge",
 "puerto": 25570, "carpeta": "server-conejito", "nivel": "mundo-granja-bichos", "ram_gb": 8, "estado": "vivo",
 "instancia": "Conejito 1.21.1", "legado": ["combo-granja-bichos.json"], "cartas": []}
```

`estado`: `vivo` (se juega y recibe mods) o `congelado` (se juega como está: Vegeta, juntada, bmc5; `prender` usa su
`start.bat` sin tocarle los mods). Sin tope de cantidad (R-06). `carpeta` relativa = dentro de la Casa; absoluta = un
server de afuera (los congelados). `nivel` = la carpeta del mundo adentro del server. `cartas` = las que el mundo suma a
su combo (las pone `armar(mundo=…)`). **`legado`** = los archivos de `publicado\` que la S2 sigue escribiendo al publicar
ese mundo para no romper lo de hoy (Apretundo: `lista.json` y `combo-todo.json`; conejito: `combo-granja-bichos.json`):
**vaciados en la S3** (2026-11-30), cuando el programa pasó a leer `mundo-<id>.json`. `instancia` null (los mundos
creados) = el programa crea en Prism una instancia con el `nombre` del mundo (1.21.1 NeoForge, R-04) al primer JUGAR. Los mundos nuevos nacen en el puerto libre desde **25571** (sin los reservados:
el de prueba 25598 y el de control 25599), en `server-<id>`, con su lista en `publicado\mundo-<id>.json`.

**Endpoints** (todos GET salvo indicado; respuestas JSON):

| Endpoint | Qué devuelve o hace | Requisito |
|---|---|---|
| `/api/mundos` (**S2, hecho**) | `{"mundos": [entrada + prendido, jugadores, lista, respaldos], "libre_gb", "margen_gb"}`; `jugadores` sale de `logs\latest.log` del server (joined − left, sin RCON) | L1-30, L1-52 |
| `/pack/mundo-<id>.json` (**S2, hecho**) | la lista del mundo, mismo formato que `lista.json` más `"mundo": <id>` | L1-03, L1-50 |
| `/pack/archivos/<archivo>` | hoy sólo los jars que no están en Modrinth; un jar de la biblioteca: S5 | L1-34 |
| `POST /api/server/<id>/prender` y `/apagar` (**S2, hecho**) | prender: pone al día el server (vivos) y lo prende sin ventana, espera el puerto (≤ 5 min); 409 con el aviso si la memoria libre < `ram_gb` + 2 GB. Apagar: `stop` por su entrada o escrito en su consola. Respuesta `{ok, motivo, log}` | L1-52 |
| `POST /api/mundos/<id>/volver` (**S2, hecho**) | lista y mundo al respaldo previo al último cambio; lo de ahora va a `apartados\`; 409 si el server está prendido | L1-38 |
| `POST /api/armar` (**S2, hecho**) | `{mundo: id, cartas?}` cambia los mods de un mundo (las cartas se suman a su combo; sólo ese se prueba; respalda antes); con `reemplazar: true` las cartas son la lista entera, sin combo (la tienda lo manda si sacaron una carta del combo); `{nuevo: true, nombre, combo o cartas, ram_gb?}` crea uno (se registra sólo si pasa las pruebas); sin `mundo` ni `nuevo`: 400 (S4a: el canal único de antes no existe). La página la abre Minecraft.exe («Mods de este mundo», ventana propia, `?mundo=<id>`) | L1-02, L1-22..24, L1-38, L1-49, L1-51 |
| `/api/estado` | progreso del armado en curso; `resultado.mundo` = el id armado | L1-02 |
| `/api/programa` y `/programa/Minecraft.exe` (**S3, hecho**) | `{"sha1", "bytes", "url"}` de `tienda/lanzador/Minecraft.exe`, y el archivo | L1-36 |
| `/instalar` | el instalador para máquinas invitadas | L1-32 |
| `POST /api/server/<id>/prender` con `{"en": "auto"\|"note"\|"pc"}` (**2026-12-24**) | lo prende la Casa que corresponda, trayendo el mundo si hace falta; `/apagar` lo apaga donde esté | L1-53, L1-54, L1-57 |
| `/api/relevo`, `/api/relevo/<id>/manifiesto`, `/archivo`, `POST …/ceder`, `/copiar`, `/pasar`, `/soltar`, `/resolver` | el testigo entre las dos Casas y Drive (`relevo.py`, `nube.py`) | L1-55, L1-56, L1-58 |
| `/api/codigo`, `/casa/codigo.zip`, `/casa/casa_pc.pyw`, `/casa/instalar-casa-pc.ps1` | con lo que la PC arma su Casa y la mantiene igual | L1-16 |
| `POST /api/mundos/<id>/estilo` | los shaders y texturas de la instancia de la note, para todos (`publicado\estilo-<id>.json`, se suma al servir la lista) | L0-20 |

## 3. Puertos y carpetas hoy (2026-11-30)

| Qué | Puerto | Carpeta |
|---|---|---|
| Tienda 1.21.1 (página y pack) | 8765 | `tienda/tienda.py` |
| Tienda 1.21.4 (se retira, §5 del concepto) | 8766 | ídem con `TIENDA_VERSION=1.21.4` |
| Vegeta (congelado) | 25566 | `MinecraftServer\agus-1.21.4` |
| bmc5 (se congela) | 25567 | `MinecraftServer\bmc5` |
| Server de la tienda (Apretundo, combo Todo) | 25568 | `MinecraftServer\tienda\server` |
| Server tienda 1.21.4 (se retira) | 25569 | `MinecraftServer\tienda-1.21.4\server` |
| Mundo conejito | 25570 | `MinecraftServer\tienda\server-conejito` |
| La juntada (congelado, fase 1) | 25565 | `MinecraftServer\juntada` |
| Mundos nuevos (S2) | el primero libre desde 25571 | `MinecraftServer\tienda\server-<id>` |
| Server de prueba | `P["puerto_prueba"]` en `tienda/perfil.py` (25598) | `MinecraftServer\tienda\prueba` |

## 4. El orden de fabricación (una sesión por fila, de a una: cada una arranca cuando la anterior cerró en verde)

**Desde el 2026-12-05 el orden lo da `docs/16-producto-v2.md` §6**: V1 (banco de la noche) → V2 (anda siempre) → V3
(rendimiento y shaders por máquina) → S4b → S7 (Mi estilo) → S8 (base amplia) → S9 (asistente) → S5 → S6. Las filas de
abajo quedan como historia y detalle de S1-S6.

| Sesión | Qué fabrica | Requisitos | Archivos | Cierra con |
|---|---|---|---|---|
| **S1 — el motor** (**cerrada en verde 2026-11-30**: `probar_tienda.py --barreras` 8/8, Apretundo 227 s, catálogo 12,5 s) | Modrinth en lote (`catalogar.py`, `modrinth.py`, `herramientas/armar_pack.py`), descargas en paralelo, lectura de jars (dependencias, `incompatible`/`breaks`, lado), `choques.json`, prueba de cliente sola en paralelo con la de server (lee `debug.log`), presupuesto de tick con spark | L1-02, L1-21, L1-22, L1-23, L1-24, L1-25, L1-37 | `tienda/*.py`, `tienda/datos/choques.json` | sabotajes nuevos en rojo por su motivo (Cosmicore+Galosphere, dependencia no declarada, incompatible declarado, Deeper Dark sin freno) y el catálogo igual al de hoy en < 60 s |
| **S2 — mundos y servers** (**cerrada en verde 2026-11-30**: `probar_tienda.py --mundos` 12/12; crear por la API y entrar en 104 s + 55 s; cambiar uno con una sola prueba) | `mundos.json`, un server por mundo, crear mundo, respaldo y «volver al de ayer», la API del §2 | L1-38, L1-49, L1-50, L1-51, L1-52 | `tienda/armar.py`, `tienda/tienda.py`, `tienda/mundos.py` | crear un mundo nuevo por la API y entrar; cambiar uno sin re-probar los otros |
| **S3 — Minecraft.exe** (**fabricada 2026-11-30**: en la note JUGAR dejó conejito al día en 0,7 s y fran entró; autoactualización en note y PC; un acceso por máquina; **falta la captura de Fran** con Male entrando desde la PC. Los accesos que genera el índice de juegos-casa —Prism, Tienda, Servidores— se apartan en S6 desde su catálogo) | Jugar · Armar · Al día, Avanzado plegado, RAM en tres opciones, puesta al día adentro, autoactualización, un acceso por máquina | L1-26, L1-27, L1-30, L1-31, L1-35, L1-36 | `tienda/lanzador/` | Male entra desde la PC con un doble clic (captura de Fran) |
| **S3b — la cara del programa y la carpeta ordenada** (**hecha 2026-11-30**, falta que Fran la mire; logos en `tienda/iconos/`, cuarentena `C:\Games\_indice\accesos-fuera\minecraft-S3b-2026-11-30\`) (pedido de Fran del 2026-11-30, por la sesión «Vegeta world loading issue»: «ordenes bien la carpeta de minecraft as queda todo claro, pone imagenes de vegeta, de conejtios abrazandose y de un gatito atigrado para apretundo, si se trata de logos. que no queden accesos directos inutiles») | un logo por mundo dibujado con código (Pillow/SVG, nada bajado; Vegeta estilizado propio, dos conejitos abrazados, gatito atigrado para Apretundo) en el programa, el acceso y la instancia de Prism (`iconKey`); `Escritorio\Juegos\Minecraft` de las dos máquinas sin accesos inútiles: lo que el programa reemplaza o lo que apunta a nada va a cuarentena (no se borra), desde el catálogo de juegos-casa (entrada `minecraft`, su dueño), y nada se saca antes de probar su reemplazo | L1-35 | `tienda/lanzador/`, `juegos-casa/scripts/catalogo.json` | capturas de las dos carpetas y del programa con los tres logos; `indice.py verificar` en verde en las dos |
| **S4 — indicadores y combos** | `aspectos.json`, puntajes en vivo, perilla de dificultad, texturas y shaders en el armado, los cuatro combos de entrada con su concepto | L1-28, L1-29, L1-39 … L1-48 | `tienda/datos/aspectos.json`, `tienda/web/`, `curado.json` | calibración L1-45..48 en verde |
| **S5 — invitados** | spike AutoModpack (240 mods, sin internet, dos mundos en una instancia), instalador, `.mrpack` por mundo | L1-04, L1-32, L1-34 | `tienda/instalador/` | una máquina invitada instalada y adentro, con el cronómetro |
| **S6 — limpieza y validación** | se aparta lo del §5 del concepto; prueba sin internet; Fran crea un mundo y suma un mod solo | L0-10, L0-11, L1-33, L1-35 | — | la fila 3 del `PDP.md` |

**Presupuesto (Fran, 2026-12-05):** «no pases de 50 porciento semanal» (antes, 2026-11-30: 80 %). Cada sesión mira
`get_usage` antes de un tramo caro; con el semanal en 45 % asegura el repo, deja el retome y corta; la coordinadora no
abre sesiones nuevas desde el 40 % (`docs/16-producto-v2.md` §9). Las sesiones van de a una, sin apuro.

Cada sesión: lee este mapa y `HANDOFF.md`, declara `.\cascada.ps1 minecraft-amigos -Necesidad diseno` (y
`-Sistema juegos-pc` si toca la PC o los servers), cita en cada commit los IDs que cumple, corta y deja retome al
pasar ~50 % de contexto, y antes de cerrar escribe el retome de la siguiente en `HANDOFF.md`.
