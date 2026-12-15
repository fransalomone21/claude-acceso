# GTA VI en la PC con LarpCity (2026-12-14)

El juego instalado (`C:\Games\Grand Theft Auto VI\_game\game_scarlett_master.exe`) es el ejecutable de Xbox Series;
se corre con un **runner** (capa de compatibilidad). Elegido: **LarpCity** (`larpcity/larp`), por ser el más usado
(16,8 k estrellas, GPL-3.0), recomendado para NVIDIA por el Americas Launcher y por venir **armado** (no compila
nada en la PC: sin Git, VS Build Tools ni Rust).

## Por qué este y no otro (medido el 2026-12-14 en GitHub)

| Runner | Estado | Nota |
|---|---|---|
| LarpCity v1.3.1 | vivo, release del 11/12 | zip armado con `SHA256SUMS`; NVIDIA es el paquete `windows-FULL` |
| Vodka v0.7.1 | vivo, 8 días, 1508 issues | fork de larp, «NVIDIA RTX tested»; candidato si LarpCity anda mal |
| ReVIctory | vivo | NVIDIA «untested upstream» |
| Leila | vivo | binario armado, poca comunidad |
| XCL | bloqueado en GitHub | — |
| CGBJ (cool_fox) | borrado | — |
| Darner | borrado de codefloe | — |

El Americas Launcher instalado es el 2.1.1 (idéntico al oficial); el actual es 3.2.2 y es el que trae Vodka y
LarpCity en su lista. LarpCity se usa **solo**, sin el launcher.

## Lo verificado

- `larp-v1.3.1-windows-FULL.zip`: SHA-256 `646510D4...6DD7A8`, igual al digest de GitHub. Defender: 0.
- Firmas válidas en las DLL de terceros (NVIDIA DLSS, AMD FSR, Microsoft D3D12 y VC++); `larp.exe` sin firma
  (proyecto de la comunidad).
- `configure.ps1` sólo escribe `game-dir.txt`; los scripts no tienen descargas, registro ni tareas.
- **No se corre** `2b-Optional-Defender-Exclusion-RunAsAdmin.bat`: agrega una exclusión de Defender (la caché de
  shaders, 75 000 archivos). Cuesta unos % de CPU la primera vez y nada más.

## Configuración para esta PC (RTX 3090 24 GB, Ryzen 7 5700G, 16 GB de RAM)

- Arranque: **`series-s.cmd`** al principio. La VRAM da para Series X (la guía pone 3090 en `series-x`), pero el
  límite de esta PC es la RAM (16 GB contra 24-32 pedidos); si anda estable, probar `series-x.cmd`.
- `options.ini`: `frame_rate = 60`, `stream_budget = default` (no tocar).
- Perfil NVIDIA: `larp.exe nv-profile --mb 2048` (admin), el valor de la guía para 12 GB o más.
- En el juego (F10): DLSS Calidad, Reflex encendido, generación de cuadros apagada al empezar.
- La primera vez compila shaders: puede tardar decenas de minutos y el mando no responde hasta el 100 %.
- Jugar con la sesión de Fran **cerrada** (no «cambiar de usuario»): lo abierto en su sesión come RAM.

## Hecho en la PC (medido, 2026-12-14)

- `C:\Games\GTA VI - LarpCity\Larp\game-dir.txt` = `C:\Games\Grand Theft Auto VI\_game` (con su `configure.ps1`).
- `Juegos` con permiso Modificar en `C:\Games\GTA VI - LarpCity` (partidas en `Larp\data`, logs). La carpeta del
  juego queda de sólo lectura para `Juegos`. **Corrección (medido 10:55):** la caché NO va a `%LOCALAPPDATA%`: va a
  `C:\Games\GTA VI - LarpCity\Larp\cache` (por eso hacía falta el permiso Modificar).

## Primera corrida en `Juegos` (medido el 2026-12-14, 10:55, desde la sesión de Fran)

- `larp.exe` arrancó 10:11:56 en la sesión de `Juegos` (sesión 2, quedó **desconectada**: se cambió de usuario,
  no se cerró). Sigue vivo: 3,1 GB de RAM, GPU 3D al 24 %.
- Caché de shaders: 66 898 archivos, 1,55 GB (pipelines 58 320 / 1,03 GB; shaders 8 571 / 0,41 GB), escrita de
  10:11:57 a **10:40:23**; en 45 s medidos después, +0. Compilación de unos **28 min**, y terminada: `probable`
  (la caché quieta con la GPU trabajando; la pantalla de esa sesión no se ve desde la de Fran).
- `logs\play.log` vacío; `data\7952987A\settings.ini` escrito 10:13 (el juego llegó a sus opciones).
- Red de `larp.exe`: 0 conexiones TCP, 0 UDP. Tareas programadas nuevas hoy: 0. Disco: 193 GB libres.
- Sin medir (piden admin): las claves Run del usuario `Juegos` y los hallazgos de Defender. Último análisis
  completo: 01/06; el rápido, 13/12.
- RAM libre del equipo: 2,4 GB de 15,3 con las dos sesiones abiertas.
- Perfil NVIDIA «Larp (shader heap)» para `larp.exe`, 2048 MiB (antes: el del driver, 512). Se saca con
  `larp.exe nv-profile --remove`.
- Memoria virtual: administrada por Windows (5,1 GB hoy, crece sola; 204 GB libres). No se tocó.
- Driver NVIDIA 32.0.15.9186. El zip descargado, borrado.

## Segunda vuelta (2026-12-14, 11:00-12:30): rendimiento, estela, ventilador, RAM y runners

**Lo que reportó Fran:** ~19 FPS estables, estela al mover la cámara, ventiladores que «no van al 100».

**Medido (con el juego en la sesión de `Juegos` desconectada y Fran en la suya):** GPU 43-55 % a 1965 MHz (su
máximo), 245 W, 61 °C, ventilador 78 %, sin ningún recorte (`clocks_throttle_reasons` 0x0); CPU 22-37 % con el
núcleo más cargado en 33-69 %; RAM libre 2,3-2,9 GB de 15,3, comprometido 40,8 de 42,7 GB; `larp` 26 GB privados y
2 GB residentes; páginas traídas del disco ~0/s. **La sesión de Fran come 6,7 GB** (Claude 1,6, WebView 0,9, node
0,7, overlays de NVIDIA y Epic). Ojo: medido con la sesión de juego sin pantalla; lo representativo lo da el registro
(abajo).

**La configuración que tenía el juego** (`data\7952987A\settings.ini`): salida 2560×1440, escalador `default` (el del
juego: 2/3 de la salida + su antialiasing temporal), motion blur del juego (`default` = prendido), sin tope de
cuadros, Reflex `default`. La estela al mover la cámara cuadra con el motion blur y el antialiasing temporal a pocos
cuadros (`probable`; se confirma jugando con los ajustes nuevos).

**Ajustes fijos (hecho):** `Larp\user.ps1` (copia en el repo: `scripts/larpcity-user.ps1`), que el lanzador lee en
cada arranque: DLSS Equilibrado, Reflex, motion blur apagado, tope 30 (`LARP_FRAME_RATE`). Probado sobre una copia del
`settings.ini`: cambian exactamente 4 líneas y una segunda pasada no cambia nada. Rige desde el próximo arranque;
sacar el archivo = volver atrás. Lo que se cambie en F10 para esas cuatro cosas vuelve a quedar así al arrancar.

**Ventilador (medido, `C:\Games\_respaldos\afterburner-2026-12-14\informe.txt`):** el Afterburner 4.6.5 **no mueve
el ventilador de esta 3090**: con `[Startup]` fijo en 60 % quedó en 78 % (12:22). La curva propia y el modo de
arranque quedaron escritos pero no actúan; los originales están respaldados en esa carpeta. La tarea extra
`MSIAfterburner-Juegos` se sacó (confirmado: el archivo de la tarea ya no existe). Y no hace falta para rendir: la
placa está a 61 °C, sin recortes y a su reloj máximo; al 100 % sumaría ruido, no cuadros. No hay ningún «Command
Center» de MSI instalado: lo único de MSI es el Afterburner (la placa madre es ASUS ROG Strix B450-F Gaming II).

**Registro automático (hecho):** tarea `Registro-rendimiento-juegos` (SYSTEM, al prender la PC;
`scripts/registro-rendimiento.ps1`, copia en `C:\Games\_herramientas`). Solo con `larp`, `vodka` o el exe de Xbox
abiertos anota cada 5 s quién está en pantalla, GPU, CPU (total y núcleo máximo), RAM libre, páginas/s y el juego, en
`C:\Games\_registros\rendimiento-AAAA-MM-DD.csv`. Cuesta un PowerShell residente (~70 MB). Se saca con
`registro-rendimiento.ps1 -Desinstalar` (admin).

**Partidas:** guardado `SARC0015` de las 11:55 (251 KB) y el perfil del jugador de las 11:38. Respaldo en
`C:\Games\_respaldos\gta6-partidas-2026-12-14-1216\` (12 de 12 archivos, MD5 iguales). Si el prólogo terminó no se
sabe desde afuera: un guardado a las 11:55, ~20 min después de crear el perfil, es compatible con el autoguardado
al final del prólogo (`hipótesis`).

### Los runners (investigado el 2026-12-14; Reddit y Facebook no se pueden leer desde acá)

| Runner | Estado | Lo que importa para esta PC |
|---|---|---|
| **LarpCity v1.3.1** (larpcity/larp) | el que está; v1.4-rc.1 de prueba salió hoy | estable; sus issues se reiniciaron para la 1.4 |
| **VODKA v0.7.2** (skuza-oss/vodka, 9,3 k ⭐) | fork de larp, salió hoy | más cuadros y menos RAM que LarpCity en una comparación directa; la 0.7.2 dice «las PC con 16 GiB o menos guardan menos páginas sin usar»; su lanzador trae ajustes de memoria virtual y HAGS |
| Vodka Legacy, Allan, LVEGAS-vodka | forks de Vodka | para placas viejas o casos puntuales |
| VIctory (cool_fox), El1xr, Tahiti, CNF | otras ramas | El1xr dice ~24 FPS a 1440p; cool_fox apuntó a los cuelgues por memoria en PCs de 16 y 24 GB |
| Darner (el del «compilado» de Pivigames) | lo baja el Americas Launcher | Pivigames pide RTX 40 con 12-16 GB y **24-32 GB de RAM**; su imagen de ajustes usa generación de cuadros DLSS, que **la 3090 no tiene** (DLSS-G pide RTX 40) |

Comparación directa (gamegpu, RTX 3060): VODKA 0.5.1 58 FPS de promedio con 1 % bajo de 42 contra 44 y 20 de
LarpCity 1.3.1-rc.3 en un tiroteo; en la calle, 60 contra 46. RAM del sistema: 21,4-21,9 GB contra 24,3-24,9 GB.
Los dos tienen reportes de «device removed» (NVIDIA). En los issues de Vodka, la estela aparece sobre todo con
generación de cuadros y con DLSS en 0,77 o nativo (#79, #573, #775); en LarpCity, la generación de cuadros FSR a pocos
cuadros arrastra el auto y su sombra (PR #4130, #3969).

**Pasarse a Vodka (no hecho: falta el sí de Fran para bajarlo):** carpeta aparte (`C:\Games\GTA VI - VODKA`),
LarpCity queda como estaba; zip de 19 MB más lo que baja su lanzador (Agility SDK, DLSS, Streamline); compila los
sombreadores de nuevo (acá LarpCity tardó 28 min; Vodka dice 30-60); las partidas se llevan copiando `saves` (mismo
juego; `probable`, se confirma cargando la partida).

**RAM:** Corsair Vengeance RGB Pro CMR16GX4M2C3000C15 (2×8, 3000, CL15) en A2 y B2. Un módulo de 8 GB en A1 deja 24 GB
(16 en doble canal y 8 en canal simple: anda bien). Dos de 4 GB en A1 y B1 dejan 24 GB en doble canal completo
(8+4 por canal), con riesgo de bajar a 2933-2666 por mezclar cuatro módulos distintos. Lo mejor: otro kit igual (2×8)
para 32 GB.

## Conclusion (que se eligio y por que, 2026-12-14)

**VODKA v0.7.2** como runner principal, con LarpCity v1.3.1 instalado de respaldo. Lo que pidió Fran, en su
orden: el mejor para esta PC (16 GB, 3090, 5700G) con menos fallas visuales; el más configurable y transparente
para que la sesión intervenga. VODKA gana en lo primero (más FPS y mejores mínimos, ~3 GB menos de RAM, la 0.7.2
apunta a 16 GB) y empata o gana en lo segundo (mismo sistema de variables `LARP_*` que larp, lanzador con diagnóstico,
`bindings.ini` que se recarga en vivo, mandos de PlayStation por SDL3). En fallas visuales ninguno es limpio; el
riesgo de VODKA es que cambia muy rápido, y por eso LarpCity queda. Fuentes:

- <https://github.com/skuza-oss/vodka> y <https://github.com/skuza-oss/vodka/releases/tag/v0.7.2>
- <https://github.com/larpcity/larp/releases> (v1.3.1 estable, v1.4-rc.1 de prueba)
- <https://en.gamegpu.com/news/igry/stabilnye-60-fps-protiv-46-fps-v-pryamom-sravnenii-vodka-v0-5-1-i-larpcity-v1-3-1-v-gta-vi>
- <https://www.notebookcheck.net/Unofficial-GTA-6-PC-project-targets-crashes-on-16-GB-PCs-as-RTX-3050-performance-improves.1467191.0.html>
- issues de VODKA sobre estela: <https://github.com/skuza-oss/vodka/issues/775>, <https://github.com/skuza-oss/vodka/issues/573>

## Pasarlo a la notebook (2026-12-15, pedido de Fran)

**El comando** (en la note, PowerShell, con la ventana del servidor abierta en la PC): lo imprime
`scripts/gta-a-la-note.ps1`, que corre en la PC y sirve el juego por HTTP, de solo lectura y sólo a la red de casa. La note
corre `instalar-gta-note.ps1`: mide el disco y el cable **antes** de bajar, copia con SHA-256 y retoma, deja el acceso en el
Escritorio, elige la NVIDIA en Windows y prepara los sombreadores (los de la PC no sirven: son de otra placa).

- **Peso medido:** 347 archivos, 209,2 GB; pide 20 GB más de aire. La note tenía 130,5 GB el 14/12: **faltarían ~100 GB**. Si no
  entra, la línea lo dice, lista lo que más ocupa y no baja nada. Los God of War (79 GB) están **sólo** en la note.
- **Cable:** las dos al router, no un cable directo (que pide configurar direcciones a mano). Con 1 Gbps, ~35 min
  (estimado); el copiador solo, con verificación, dio 246 MB/s en la PC: no frena. SSH de la PC a la note: cerrado (puerto 22,
  medido); no hace falta.
- **La partida** viaja como copia y sólo se pone si en la note no había: después cada máquina sigue con la suya.
- **Probado en la PC** (`scripts/probar-gta-note.ps1`, 8/8): frena sin lugar, instala de punta a punta con una lista
  recortada, `vodka.exe` de la copia contesta 0.7.5 y repetirla no pisa la partida. Aparte: frena en la PC misma y sin cable.
  **Sin probar:** en la note, los sombreadores en su placa y el juego.
- **Alternativa sin copiar nada:** la regla 4 del contrato (lo pesado por streaming desde la PC). Con la 4060 se esperan ~20
  FPS reales contra 38-41 de la PC.

## Seguridad: cuándo puede pasar al usuario de Fran

Primero, con Fran jugando en `Juegos`: conexiones de red de `larp.exe` y del juego, archivos que escribe fuera de
su carpeta, entradas de inicio nuevas, y el análisis completo de Defender. Aunque dé limpio, el riesgo que queda
son las **actualizaciones** (cada versión nueva es código nuevo); jugar desde `Juegos` no cuesta nada y lo evita.

## Armado de VODKA (2026-12-14, 12:40 en adelante)

**Leído antes de correr** (`scripts\get-runtimes.ps1` y `README.md` de la 0.7.2):

| Componente | De dónde baja | Tamaño | ¿Se instala? |
|---|---|---|---|
| Direct3D 12 Agility SDK 1.620.2 | `api.nuget.org` (Microsoft) | 35 006 223 B | sí, obligatorio |
| DLSS 310.9.16 (`nvngx_dlss.dll`) | `github.com/NVIDIA/DLSS` | 58 956 912 B | sí |
| Streamline 2.14.16 (trae Reflex) | `github.com/NVIDIA-RTX/Streamline` | 276 016 170 B | sí |
| SDL3 3.4.20 | `github.com/libsdl-org/SDL` | 1 166 032 B | sí |
| FidelityFX 2.4.0 / XeSS 3.0.2 | GitHub de AMD / Intel | — | no (placa NVIDIA) |
| MFG-Unlocker 1.7.3, DLSS INT8 | GitHub de **terceros** (no es el fabricante), sin firma exigida | — | no: se preguntaría antes |

El script fija el SHA-256 de cada archivo y exige la firma Authenticode de Microsoft y NVIDIA.

- `vodka.exe` tiene línea de comando (`config`, `prepare-shaders [--prepare-mode full]`, `run`, `nvprofile`).
- Modo portátil: `data` y `cache` van junto a `vodka.exe` **sólo si las carpetas existen**; sin ellas usa
  `%LOCALAPPDATA%\larp` de cada usuario. Creadas las dos; `vodka config` ya las muestra. La configuración del
  lanzador queda junto al exe (`vodka-portable.txt`).
- **Partida copiada** a `data\7952987A\saves`: 12 archivos, 0 distintos por MD5 contra la de LarpCity.
- El DualShock 4 por USB anda desde la 0.4.6 sin SDL3 (changelog, `probable` hasta probarlo); SDL queda de plan.
- Los sombreadores traducidos quedan en `cache` (compartidos); las tuberías que compila el driver van a la caché
  de NVIDIA **de cada usuario** (`probable`): la preparación Full que sirve es la que se corre en `Juegos`.

**Ventilador:** candidato FanControl V289 (`FanControl_289_net_4_8.zip`, 12,4 MB, `github.com/Rem0o/FanControl.Releases`,
portátil; desde la V238 sin WinRing0). Usa NvAPI para NVIDIA, igual que el Afterburner, así que **puede fallar
igual**: se prueba con un pedido fijo, con el juego cerrado, antes de armar la curva. Sin bajar todavía.

**El juego viejo sigue abierto** (12:37: `larp` pid 49760 en la sesión de `Juegos` desconectada, placa a 248 W y
62 °C). Hay que cerrarlo antes de compilar y antes de la prueba del ventilador. *(Cerrado por Fran a las 12:43.)*

## Armado de VODKA, segunda parte (12:43-13:00, medido) — para revisar en frío con Opus

- **Componentes** por `get-runtimes.ps1` (SHA-256 fijado): D3D12, DLSS, DLSS-RR, Streamline, SDL3, y de terceros
  MFG-Unlocker y DLSS INT8 (Fran: «quiero todo lo que ayude»). Defender sin hallazgos. INT8 apagado
  (`dlssInt8 = off`); el lanzador trae `useMfgUnlocker = true` y la generación de cuadros en `default` (sin medir
  si eso la prende).
- **Lanzador** (`launcher-config.json` junto al exe): carpeta `_game` (versión 1.0.2.1), `series-s`,
  `prepareMode full`, `dsInput sdl`. `data\7952987A\settings.ini` copiado de LarpCity con `dlss` / `balanced` /
  `reflex on` / `motion_blur off` / `frame_rate 30` / 2560x1440. Sin probar que VODKA los lea.
- **Sombreadores traducidos** (modo Fast, como `Fran`): 25 752 de 25 985, 217 s. Falta la parte Full en `Juegos`.
- **Perfil NVIDIA** de `vodka.exe` puesto (con admin): `0x001abc0f = 0x40000000`.
- **Ventilador** (`scripts/probar-ventilador.ps1`, informe en `C:\Games\_respaldos\ventilador-2026-12-14\`):
  estaba en **Manual 78 %** (~2120 RPM) a 36-39 °C; Auto → 0 RPM; Manual 40 → 0 RPM (no arranca desde parado);
  Manual 100 → 3065 RPM. **La placa obedece**; quedó como estaba. Quién la puso en manual: sin saber.
- **Registro de rendimiento** ya cuenta `vodka`. DualShock 4 presente por USB. FanControl V289 bajado (hash igual,
  firma válida) en `C:\Games\_herramientas\FanControl`, sin ejecutar.
- **Falta:** cómo abre VODKA el usuario `Juegos` (el `Grand Theft Auto VI.lnk` público abre
  `AmericasLauncher.exe`), diseño del ventilador, preparar Full, jugar y leer el CSV.

## Armado de VODKA, tercera parte (Opus, 12:55-13:05, medido; Fran se fue a las 13:05)

- **VODKA lee el `settings.ini`** (confirmado por su log del 13:01): toma `dlss` / `balanced` / `reflex on` /
  `motion_blur off` / `frame_rate 30` y avisa que ignora `language`, `hud_placement`, `hud_scale` y `exposure`
  (claves de LarpCity) y la **resolución**, que la da el lanzador (`launcher-config.json`, `resolution: default`).
- **`useMfgUnlocker` = false**: en la 3090 la generación de cuadros DLSS no existe y el MFG Unlocker sin OptiScaler
  no genera nada; es una pieza de terceros menos que pueda meter fallas. `dlssInt8` sigue apagado.
- **Ventilador inteligente (andando, probado):** escribir por NvAPI pide admin (`NVAPI_INVALID_USER_PRIVILEGE`
  sin admin). Tarea `Ventilador-inteligente` (SYSTEM, al prender) con `scripts/ventilador-inteligente.ps1`: juego
  abierto (no cuenta `prepare-shaders`) o `C:\Games\_herramientas\ventilador\forzar-100.txt` → 100 %; si no, ≥56 °C
  100 %, ≥50 °C 80 %, ≥42 °C 60 %, menos → automático de fábrica (la placa para el ventilador en reposo); sube al
  instante, baja tras 30 s. Prueba por efecto como SYSTEM (13:00): reposo → Auto 0 RPM a 33 °C; forzado → Manual
  100 y 2897 RPM; sin forzar → Auto. Log de cada cambio en `C:\Games\_registros\ventilador-AAAA-MM-DD.log`.
- **Afterburner fuera del ventilador:** perfil de la 3090 original de vuelta y `SwAutoFanControl=0`; sigue para
  mirar (RivaTuner).
- **Seguridad (defecto propio, arreglado):** los scripts que corre SYSTEM vivían en `C:\Games\_herramientas`, que
  cualquier usuario puede modificar: Juegos podía cambiarlos y ganar SYSTEM. Ahora en `C:\Games\_herramientas\sistema`
  (sin herencia: Administradores y SYSTEM total, Usuarios leer/ejecutar). Probado sin admin: escribir ahí →
  denegado; crear el forzado → permitido. Lo viejo, borrado. `scripts/cerrar-permisos-2026-12-14.ps1`.
- **Accesos** en el Escritorio público: «GTA VI (VODKA)» (`vodka-launcher.exe`) y «GTA VI (LarpCity, respaldo)»
  (`series-s.cmd`).
- **Sombreadores Full como `Juegos`:** tarea `VODKA-sombreadores-Juegos` (Juegos, interactiva; la puede arrancar
  cualquier usuario), corre `C:\Games\_herramientas\vodka-preparar.ps1` si existe `vodka-preparar.pedido` (adentro
  el modo). Arrancó 13:01 en la sesión 6 de Juegos; log `C:\Games\_registros\vodka-sombreadores-Juegos-*.log`.
- Todo lo de admin: `scripts/pedido-admin-2026-12-14.ps1` + el cierre de permisos; informe en
  `C:\Games\_respaldos\admin-2026-12-14\informe.txt`.
- **Sombreadores Full como Juegos: hechos** (13:01-13:18, código 0): 25 758 tuberías en 1 060 s, 25 752 traducciones
  ya estaban (`cached`), 227 salteados. La caché de VODKA sigue con `shaders` solo (0,70 GB): las tuberías quedan en
  la caché del driver **del usuario** que las compila, o sea la de Juegos (`probable`, por lo que no aparece en la
  carpeta compartida). El pedido se borró solo.
- **Defecto del ventilador visto en su log (13:14-13:19):** en reposo oscilaba cada ~2 min entre Auto (la placa
  para el ventilador y sube a 42-44 °C) y 60 % (baja a 37 °C). Arreglado en el repo: debajo de 50 °C manda el
  automático de fábrica, y para bajar tiene que sobrar 4 °C durante 60 s. Probado sin admin con
  `ventilador-inteligente.ps1 -Simular`: reposo 37-44 °C queda en Auto; 51 °C → 80; 57 °C → 100; enfriando baja recién
  tras 60 s con margen; juego → 100 al instante; una baja de 30 s no lo baja. **Instalarlo pide admin** (la carpeta
  de SYSTEM está cerrada a propósito): `scripts/actualizar-ventilador.ps1`, que lo prueba por efecto.
- **Instalado (2026-12-14, 15:32; Fran aceptó la ventana): VERDE.** MD5 del instalado = el del repo (`A007B5D9…`);
  reposo: Auto, 0 rpm, 40 °C; con `forzar-100.txt`: Manual 100 %, 2808 rpm; 70 s sin forzar: Auto, 0 rpm, 34 °C. El
  log del control: arranca como SYSTEM (`PCFRAN$`, sesión 0), `inicio -> Auto (temp 43 < 50)`, sube por el forzado y
  baja a los 61 s. Ojo al medirlo sin admin: `Get-ScheduledTask` dice «no existe» y `schtasks` «acceso denegado» (la
  tarea es de SYSTEM y un usuario común no la ve); lo que prueba que corre es su log.

### VODKA 0.7.3 (2026-12-14, 15:45, con el sí de Fran)

- Salió a las 14:36 (hora local). Conserva la caché de 0.7.2 (sin recompilar); trae prioridad de CPU por demanda y
  subprocesos según núcleos (+4,4 % de FPS en escenas pesadas y −14 % en el p99 en su prueba con Ryzen 5 7600 y
  RTX 3070: en esta PC es `probable`), descompresión BCPack 2× y arreglos de audio. El DLSS 5 NR es opcional y viene
  apagado: no se prende, porque gasta GPU y la meta es llegar a 30.
- `vodka-win64.zip` SHA-256 `6fc2091e…61047`, igual al digest de GitHub y a `SHA256SUMS.txt`; Defender limpio.
  Bajado en `C:\Games\_descargas\vodka-0.7.3`. El paquete no trae configuración ni datos: 195 archivos, todos ya
  existían.
- Respaldos: partida en `C:\Games\_respaldos\gta6-partidas-2026-12-14-pre073` (12 de 12, MD5 iguales; último
  guardado 11:55:02) y los 195 archivos de 0.7.2 en `C:\Games\_respaldos\vodka-0.7.2-archivos` (para volver atrás,
  se copian encima).
- Instalado encima: 195 de 195 iguales al paquete (SHA-256), `shader-replace` con 182; `vodka.exe --version` →
  `vodka 0.7.3`; `launcher-config.json` intacto (series-s, full, sdl, MFG Unlocker apagado).

### Dónde publica VODKA, y las 0.7.4 y 0.7.5 (2026-12-15, 10:20; SIN instalar)

- **Canales oficiales** (los que enlaza su README): versiones y notas en <https://github.com/skuza-oss/vodka/releases>;
  charla, ayuda y noticias en **Fluxer**, no en Discord: <https://fluxer.gg/KWtkSeP9> (81 914 miembros; pide cuenta, no se
  entró); espejo en <https://git.gtahub.st/skuza/vodka> (a las 10:17 su versión más nueva era la 0.7.3). No apareció ningún
  Discord oficial. Aviso sin cuenta: <https://github.com/skuza-oss/vodka/releases.atom>.
- **Cuidado:** en los reportes de GitHub un filtro borra mensajes por malware (6 en una hora el 15/12). Se baja sólo de
  «releases», con su SHA-256.
- **0.7.4 (15/12, 02:16):** la que importa acá. Conserva la caché; arregla la falta de datos al manejar rápido, el reparto de
  trabajo y el audio en procesadores de 8 núcleos y 16 hilos (el 5700G lo es), y anota la RAM libre en su log.
- **0.7.5 (15/12, 02:57):** suma sólo la descarga en un clic de Reflex 2 Frame Warp, experimental y apagado de fábrica. No se prende.
- **Quejas con la 0.7.5** (GitHub, leídas): tirones nuevos contra la 0.7.3 en una RTX 5060 Ti (#2852, sin confirmar). Caídas al
  manejar rápido por la ciudad, del lado del procesador: 21-25 FPS en un i7-14700K (#2832) y tirones en un i5-11400F con 16 GB
  (#2828; su log era de una versión vieja). Si a un 14700K le pasa, un 1-3 % más de 5700G no lo arregla.
- **Orden:** partida por la ciudad con la 0.7.3, que es el antes; respaldo, 0.7.5 y la misma vuelta.

## Ajustes en frio de los cuatro runners (2026-12-15, 00:20)

**Medido en el log de VODKA** (`logs\launcher.log`, trae los FPS cada 5 s; 14/12, 16:31-17:39, Series X 1440p, DLSS calidad, tope 30):
30,0 FPS de promedio y mediana, peor 10 % en 30,0, minimo 18,6 (al arrancar), p99 entre cuadros 34,5 ms; GPU ~71 %.
Ojo: desde las 16:50 la escena casi no cambia (3 800-3 900 dibujos por cuadro), asi que **manejar por la ciudad sigue
sin medirse**.

**Gimzzy no se puede comparar todavia:** corria con otros ajustes (tope 60, GI alta, generacion apagada), por eso la
GPU iba al 95 % y la VRAM a 14,6 GB; su log guardado es solo de compilacion (la partida de las 21:50-22:05 se piso).
Dagorhir y MiniXS no corrieron nunca (cache vacia).

**Los cuatro quedan iguales:** Series X, 2560x1440, tope 30, DLSS calidad, generacion de cuadros 2x por FSR, Reflex si,
desenfoque no. Por que: es el perfil que los proyectos dan para 16-32 GB de VRAM (cnfgta6.wiki/settings y
docs/setup-and-quickstart.md de MiniXS); la GPU tenia ~29 % libre a 30; el monitor (Dell S2716DG) es de 143 Hz. Es FSR
y no DLSS porque en RTX 30 la de DLSS pide el MFG Unlocker. La generacion no esta medida aca: si deja estela, F10.

| Runner | Donde viven los ajustes | Que se puede tocar en frio |
|---|---|---|
| VODKA | `launcher-config.json` (consola, resolucion, RT, presupuestos) y `data\7952987A\settings.ini` | todo |
| Gimzzy | `options.ini`, `bin\extra-env.txt` y `%APPDATA%\GimzzyLarp\data\7952987A\settings.ini` **de Juegos** (pide admin) | todo; trae claves propias (`memory_saver`, `texture_cache`, `ray_tracing`) |
| Dagorhir | `jugar.cmd` (variables `LARP_*`) y `data\7952987A\settings.ini` | todo |
| MiniXS | `jugar.cmd` (opciones de `play`) y `data\7952987A\settings.ini` | todo |

Una variable `LARP_*` le gana al archivo y **deja sin efecto esa fila del F10**: por eso el tope y el DLSS pasaron de los
`.cmd` al `settings.ini`. No se tocan las claves de `[untested]` (nadie midio que hacen).

**Perfil NVIDIA (memoria de sombreadores, 0x001abc0f):** vodka.exe 1 GB, larp.exe 2 GB (vale para Gimzzy y Dagorhir),
MiniXS.exe 2 GB (nuevo; sin el, su guia avisa cierres 0x887A0005).

**Sin aprovechar:** Resizable BAR esta apagado (BAR1 = 256 MiB) y los proyectos lo piden prendido; se prende en la BIOS
(Above 4G Decoding + Re-Size BAR). Si el vBIOS de la Zotac (94.02.42.80.9f) lo admite, `hipotesis` hasta probarlo.

Admin: `scripts/admin-runners-2026-12-15.ps1` (informe y `settings.ini.antes` en `C:\Games\_registros\gimzzy`). Config
anterior de los cuatro: `C:\Games\_respaldos\runners-config-2026-12-15`.

## Acelerar el procesador: lo investigado (2026-12-15, antes de tocar nada)

Las cuatro búsquedas, con foros (pedido de Fran). **No apareció ningún 5700G con placa aparte medido con y sin Curve
Optimizer**: esa búsqueda dio vacía, y lo de abajo es lo más cercano.

| Pregunta | Lo que hay | Grado |
|---|---|---|
| Cuánto rinde PBO | HotHardware (disipador Wraith Prism): núcleos apenas arriba de 4,7 GHz, pico a mitad de los 80 °C. Tom's Hardware: con placa aparte, acelerado no alcanza a un 5800X de fábrica | leído en la reseña |
| Techo del chip | SkatterBencher: el tope de fábrica es 4,65 GHz; PBO solo no lo pasa, hace falta subir el tope (Fmax) | leído |
| Curve Optimizer | En contra: −30 inestable, hubo que ir núcleo por núcleo (ComputerBase, leído); −15 que cerró el sistema entero (buscador, chip sin confirmar). overclock.net: ajustes finales de −10 a −24 según el núcleo, y uno en −3 | foros; overclock.net sólo por el buscador (cobra la lectura automática) |
| ¿Se ve en esta placa? | Foro de ASUS: en una TUF B450M-PRO S (BIOS 4604), con 5700G aparecen PBO y Curve Optimizer. El manual de la B450-F II (2021) muestra PBO (p. 22 y 43), no Curve Optimizer | `probable` |
| Ryzen Master | La guía de AMD da Curve Optimizer para los Ryzen 5000 de escritorio desde la 2.9 | `probable`, falta verlo acá |
| Temperatura | ComputerBase, 5700G con 3070 Ti y disipador de caja: hasta 85 °C jugando; el foro lo da por normal (límite 95) | foro, leído |
| RAM de 3000 a 3600 | Sin medición con placa aparte. Phoronix (foro, Linux): 3200 y 3600 empatan. Con módulos Corsair 3000 parecidos: 3600 a 1,45 V en uno, cierres a 3400 en otro | `hipótesis` que ayude; sólo por el buscador |
| El GTA | gamegpu: 5800X, RTX 2060 y 16 GB a 3600 caía a 13-15 FPS en la ciudad; lo atribuyen a la VRAM y la RAM | sólo por el buscador |

**Registros propios:** el informe de CPU-Z del 15/12 00:42 ya traía sensores: topes de fábrica (88 W, 65 A, 95 A, 95 °C,
4,65 GHz), núcleos a 4,47-4,65 GHz y **71 °C con 29 W**, 1,40 V. Jugando con VODKA (14/12, 16:30-17:39) el núcleo más
cargado iba al 64-76 % de mediana y el total al 54-59 %, con los 30 FPS clavados por el tope. Sin errores de hardware (WHEA)
en el registro de Windows.

**El dato que distingue:** si el juego pierde cuadros con un núcleo al 100 % y la placa libre, manda el procesador; si los
pierde con poca RAM libre y páginas entrando del disco, manda la memoria. Falta la partida por la ciudad.

Fuentes: <https://hothardware.com/reviews/amd-ryzen-5-5600g-and-ryzen-7-5700g-review?page=4>,
<https://www.tomshardware.com/uk/reviews/amd-ryzen-7-5700g-review/4>,
<https://skatterbencher.com/2021/04/27/skatterbencher-24-amd-ryzen-7-5700g-overclocked-to-4850-mhz/>,
<https://www.computerbase.de/forum/threads/ryzen-7-5700g-hat-im-idle-zwischen-50-60grad-aber-im-spiel-bist-zu-85grad.2134945/>,
<https://rog-forum.asus.com/t5/gaming-motherboards/tuf-gaming-b450m-pro-s-lost-pbo-settings-after-upgrade-to-ryzen/td-p/1032854>,
<https://www.overclock.net/threads/official-amd-5700g-5600g-5300g-apu-apu.1792840/page-4>,
<https://www.amd.com/content/dam/amd/en/documents/products/software-tools/faq-curve-optimizer.pdf>,
<https://www.phoronix.com/forums/forum/hardware/processors-memory/1275217-amd-ryzen-7-5700g-linux-performance/page2>,
<https://forums.tomshardware.com/threads/corsair-ram-cmk16gx4m2b3000c15-overclocking-with-ryzen-issue.3159013/>,
<https://en.gamegpu.com/news/igry/neofitsialnyj-port-grand-theft-auto-vi-protestirovali-na-pk-s-videokartoj-geforce-rtx-2060-6gb>
y el manual de BIOS E18263 de ASUS.

**Conclusión de la investigación:** la ganancia esperable es chica y depende de la temperatura. Primero se mide (reposo,
6 hilos, 16 hilos, con `scripts/medir-procesador.ps1`); recién con eso se propone un cambio.

### El antes, medido (2026-12-15, 02:07-02:10, todo de fábrica, sin el vidrio del gabinete, sin juego abierto)

Disipador: **el de fábrica** (lo dijo Fran; en el 5700G es el Wraith Stealth). Datos en
`C:\Games\_registros\procesador\2026-12-15-0207-antes3`. La medición dura 3 minutos por pedido de Fran.

| Carga (7-Zip) | Reloj | Temperatura (encapsulado / núcleo peor) | Consumo | Corriente de pico (tope 95 A) |
|---|---|---|---|---|
| Reposo | salta hasta 4,65 GHz | 50 / 43 °C | 9 W | 68 |
| 1 hilo (corrida de las 02:00) | 4,58 GHz el más rápido | sin leer | sin leer | sin leer |
| 6 hilos, ~45 s | 4,34 GHz promedio, 4,40-4,45 por núcleo | 73 / 72 °C | 47 W | **95** |
| 16 hilos, ~60 s | 4,25 GHz (4,30 según CPU-Z) | 79 / 74 °C | 51 W de 88 | **95** |

Puntaje de 7-Zip con 16 hilos: 79 076 MIPS. Errores de hardware (WHEA) en 24 h: 0.

- **Lo que lo frena es el tope de corriente (EDC, 95 A), no la temperatura ni los vatios** (`probable`: sale de la tabla
  cruda de CPU-Z, que no trae los nombres; los topes 88 W / 65 A / 95 A coinciden con los de fábrica que da SkatterBencher).
- **La predicción falló:** se esperaban 80-95 °C y 88 W; dio 79 °C y 51 W. También cae la sospecha de que el disipador le
  estuviera recortando velocidad: a 79 °C está lejos de 95. Un disipador mejor, solo, bajaría temperatura y ruido, no
  sumaría cuadros.
- **Pero el disipador sí limita el acelerar:** de reposo a fondo sube 29 °C con 42 W más, unos 0,7 °C por vatio. Subir los
  topes a ~70 W lo dejaría cerca de 92 °C sin la placa trabajando al lado (estimado). Por eso PBO con topes altos no conviene
  con este disipador.
- **Techo de la ganancia:** con carga de juego va a ~4,42 GHz y su tope es 4,65: como mucho 5 % más de procesador; con un
  ajuste prudente, 1 a 3 % (estimado).
- **Límites de la medición:** carga corta, 3090 en reposo y 7-Zip en vez del juego; en una partida larga va a dar más.

**La partida del 14/12 cruzada (FPS del log de VODKA contra el registro de rendimiento, 16:31-17:39, 800 muestras):**

| | Muestras | FPS | Núcleo más cargado | Procesador total | RAM libre | Páginas leídas por segundo |
|---|---|---|---|---|---|---|
| 29 FPS o más | 795 | 30,0 | 69 % | 55 % | 3,0 GB | 0 |
| menos de 29 | 5 | 18,6-28,9 | 100 % | 93 % | 2,3 GB | 12 931 |

(medianas). En 4 de las 5 caídas el procesador estaba al 91-100 % y entraban muchas páginas del disco. Son pocas y la escena
era casi quieta: sirve para saber qué mirar en la ciudad, no para decidir.

### Conclusión sobre el procesador (2026-12-15): todavía no conviene tocarlo

1. **PBO con topes altos, no**, con el disipador de fábrica: ganaría pocos puntos y lo llevaría cerca de su límite.
2. **El único ajuste que tendría sentido** es Curve Optimizer en −10 para todos los núcleos, con los topes de fábrica: menos
   tensión, menos corriente, algo más de reloj. Ganancia estimada 1-3 % y algún grado menos; con el juego clavado en 30 no
   se vería. Riesgo: cuelgues, sobre todo en reposo, y AMD lo trata como overclock (garantía). Vuelta atrás: Curve Optimizer en
   Off y reiniciar; si Windows no arranca, valores de fábrica en la BIOS, y ahí hay que volver a poner la memoria a 3000 y
   revisar Resizable BAR. Hay foros con casos que terminaron en borrar la BIOS o reinstalar Windows (leído sólo por el
   buscador).
3. **Ryzen Master quedó sin abrir**: si deja tocar esto en la B450-F II sigue **sin confirmar**. Se abre sólo si el punto 4 lo pide.
4. **Lo que decide:** 10 minutos manejando por la ciudad con VODKA. Con cuadros perdidos, el procesador al máximo y sin
   lecturas de disco, se prueba el −10. Si coinciden con poca RAM libre y páginas entrando, el problema es la memoria (16 GB) y
   acelerar no lo arregla.

**Foro, caso casi igual** (Steam, 2022, leído): 5700G, RTX 3080 y disipador de fábrica, 96 °C jugando; lo resolvió poniendo
un tope de temperatura en la BIOS. <https://steamcommunity.com/discussions/forum/1/3426690213913712150>. Disipadores en un
5700X (ComputerBase, usuario): con 3 hilos, Stealth 79,9 °C y Pure Rock 2 52,9 °C.
<https://www.computerbase.de/forum/threads/reicht-ein-amd-wraith-prism-fuer-einen-5700x-und-wie-schlagen-sich-andere-kuehler.2148134/>

## VODKA 0.7.5: ajuste para imagen limpia (2026-12-15, 15:20-16:10)

Por qué cada cosa y las fuentes: [`gta-vi-comunidad.md`](gta-vi-comunidad.md). Acá, lo medido y lo hecho.

**El antes, la partida del 15/12 con la 0.7.3 (11:42-12:49):** Fran fue probando modos con F10. Desde las 11:58 jugó con DLSS Ultra
Calidad (1968x1104), sin cuadros generados: **38-41 FPS reales** de promedio por tramo, mínimo 31,7 desde las 12:00. Desde esa hora:
placa al 91 % de promedio (305 W, 68 °C), núcleo más cargado al 94 %, procesador total 77 %, RAM libre 2,4 GB (mínimo 2,1), video
10,3 de 24 GB. La placa es el límite en ese modo y el procesador viene pegado atrás.

**Lo que había quedado puesto para la próxima:** DLSS nativo, generación DLSS 2x con MFG Unlocker y nitidez al máximo: las tres
cosas que dan estelas o titileo según los reportes.

**La generación de DLSS no había corrido en esa partida:** el registro dice «not supported on current hardware» y caía sola en la de FSR.
Con el MFG Unlocker prendido, que es como quedó el lanzador, habría corrido.

**Hecho:** 0.7.5 confirmada (`926b76cb0a93-20261215054955`, la misma compilación que las notas oficiales); respaldo en
`C:\Games\_respaldos\vodka-config-2026-12-15-pre075` (configuración, acceso, registro y partidas, MD5 iguales); ocho ajustes con
`scripts/ajustar-vodka.py`; tres interruptores en `scripts/vodka-variables.txt`; el acceso «GTA VI (VODKA)» abre `vodka-jugar.cmd`,
que los pone. Sombreadores Full como `Juegos` (15:42-15:47, código 0): 25 752 traducidos de nuevo y 0 de la caché, o sea que el
interruptor les llegó; el efecto en pantalla sigue sin ver. **El que abra `vodka-launcher.exe` directo juega sin los arreglos.** Volver atrás: copiar los archivos del respaldo.
