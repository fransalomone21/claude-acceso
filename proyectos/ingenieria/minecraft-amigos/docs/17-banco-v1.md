# V1 — el banco de la noche: el spike de FPS y lo que el banco toca

**2026-12-05, sesión V1.** El banco (`tienda/banco_noche.py`, `16-producto-v2.md` §5.3) mide antes de arreglar. Este
documento guarda la búsqueda de afuera que pide la puerta de los sistemas ajenos (DA-145) antes de tocar la PC, los
servers y las instancias de prueba, y el resultado del spike de FPS.

## 1. Qué toca el banco, y qué no

| Toca | Cómo vuelve |
|---|---|
| la Casa (`tienda.py` :8765) | si estaba apagada, la prende el banco y la deja como la encontró (apagada) |
| un **mundo de prueba** propio (`banco-noche`, server en un puerto libre ≥ 25571, nunca Apretundo ni Mundo conejito) | se aparta al cerrar (`mundos.apartar`, nada se borra) |
| una instancia «Banco noche» en el Prism de cada máquina (mods por el contrato del programa: `sincronizar.ps1` contra la lista del mundo de prueba en la Casa; opciones copiadas de «Tienda 1.21.1», la de jugar) | son de prueba: al cerrar salen de Prism a `MinecraftServer\banco-instancia\` y vuelven en la corrida siguiente |
| lo publicado de Fran (`publicado\mundo-apretundo.json`, `mundo-conejito.json`) | **no se toca**: SHA-1 antes y después |

## 2. Fuentes (búsqueda del 2026-12-05)

- PresentMon (Intel / GameTechDev), README: sin administrador falla con «failed to start trace session (access
  denied)» salvo que el usuario esté en el grupo *Performance Log Users* (y eso pide cerrar sesión):
  <https://raw.githubusercontent.com/GameTechDev/PresentMon/main/README.md>
- Intel PresentMon 2.3.1: el servicio nuevo deja correr la app sin administrador **después de instalarla** (el
  instalador sí pide administrador): <https://www.kitguru.net/gaming/joao-silva/intel-presentmon-2-3-1-brings-new-gpu-telemetry-features/>,
  <https://game.intel.com/intel-presentmon/>
- winget: `Intel.PresentMon.Console` 2.6.1.0 y `Intel.PresentMon` 2.6.0.0 (medido con `winget search PresentMon`).
- Mods de cliente que registran FPS en 1.21.1 NeoForge: Governor (CurseForge, abandonado; escribe cada cuadro a CSV):
  <https://www.curseforge.com/minecraft/mc-mods/governor>; BenchMark: <https://www.curseforge.com/minecraft/mc-mods/benchmark>;
  FrameTrace sólo dibuja en pantalla: <https://www.curseforge.com/minecraft/mc-mods/frametrace>. En **Modrinth** (la
  única fuente de la tienda) la búsqueda con 1.21.1 NeoForge da sólo benchmarks sintéticos (nullie's FPS Benchmark,
  282 descargas) y Hydrogen (auto-ajusta, no registra): ninguno registra FPS de una partida real a un archivo.

## 3. Predicción del spike (escrita antes de correrlo)

- La sesión de la note **no** es administrador (medido: `IsInRole(Administrator)` = False) → PresentMon por ETW va a
  dar «access denied» en la note.
- El SSH de la PC abre con el token completo de la cuenta Fran (es administradora) → PresentMon por ETW **sí** arranca
  desde el SSH y ve el `javaw.exe` del escritorio de la PC (ETW es de todo el sistema).
- Ningún mod de Modrinth sirve de instrumento pasivo.

## 3b. Spike del arranque directo al mundo (2026-12-05, 02:00; predicción escrita antes)

La 1.ª corrida: el cliente de la note cargó (121 s) con `--quickPlayMultiplayer 127.0.0.1:25571` en sus argumentos
(medido en `debug.log`) y en 420 s **no intentó conectarse** (ni «Connecting to» en su log ni nada en el del server).
La instancia de prueba arrancó con `config/` vacío; la de jugar (`Tienda 1.21.1`) tiene el suyo.

- **Predicción:** con el `config/` de la instancia de jugar copiado, el juego sí intenta conectarse (sale «Connecting
  to 127.0.0.1, 25599» en `latest.log`): lo frena una pantalla de primera vez de algún mod, que en la de jugar ya se
  cerró. Si no sale, la causa es otra y se mira la pantalla con una captura.
- **Control:** la 1.ª corrida (config vacío, no se conectó).
- **Resultado: la predicción falló.** Con el `config/` de jugar tampoco se conectó. La captura de la note mostró la
  pantalla de bienvenida de accesibilidad («Welcome to Minecraft!»), que en 1.21.1 va antes del ingreso directo, y
  `debug.log` dijo por qué: *Failed to load options — Expected a string but was BEGIN_OBJECT*. La línea de
  `options.txt` quedó `resourcePacks:[{"value":["fabric"],"Count":1},"file/FreshAnimations_v1.10.4.zip"]`: la escribe
  `sincronizar.ps1` al sumar un pack de texturas nuevo (PowerShell 5.1: `@(... | ConvertFrom-Json)` envuelve la lista
  en otra lista y `ConvertTo-Json` la saca como objeto). El juego descarta TODO el archivo y arranca con las opciones
  de fábrica: bienvenida, no entra solo al mundo y pierde lo del jugador (teclas, distancia, idioma). Pasa la primera
  vez que una instancia recibe un pack: toda máquina o instancia nueva. La de jugar se salvó porque su línea no
  cambió (`resourcePacks:["fabric"]`); en su último arranque se conectó sola (`Connecting to 127.0.0.1, 25568`).
  **Confirmado** (intervine: la línea rota está, el error del juego la nombra, y la de jugar sin esa línea entra).
- **Qué hace el banco:** lo anota en rojo en cada corrida (borra la marca de packs ya prendidos para que la
  sincronización sea la de una instancia nueva) y repara SOLO la copia de su instancia de prueba, para poder medir
  lo demás con los dos adentro. El arreglo del sistema es de V2.

## Conclusion

El instrumento de FPS es **PresentMon Console** (winget `Intel.PresentMon.Console`) donde la sesión tenga
administrador; donde no, el chequeo sale **sin medir** con el motivo («la note no es administrador: hace falta sumar la
cuenta al grupo Performance Log Users una vez»). No se usa un mod: el banco no le agrega a la instancia de prueba nada
que la de jugar no tenga, y en Modrinth no hay uno que registre una partida real.

## 4. Resultado del spike (2026-12-05, 01:30): la predicción se cumplió entera

| Máquina | Qué se corrió | Resultado |
|---|---|---|
| PC (por SSH) | `IsInRole(Administrator)` | **True**: el SSH abre con el token completo |
| PC | `winget install Intel.PresentMon.Console` | instalado (PresentMon 2.6.1, portable, en `%LOCALAPPDATA%\Microsoft\WinGet\Packages\Intel.PresentMon.Console_…\presentmon.exe`) |
| PC | `presentmon --process_name isaac-ng.exe --timed 5` (control positivo: el juego que estaba abierto en el escritorio de la PC, sin tocarlo) | 297 cuadros en 5 s, mediana 16,66 ms → **60 FPS** (sincronía vertical): ETW por SSH ve el escritorio (confirmado) |
| note | `IsInRole(Administrator)` | False |
| note | el mismo `presentmon` (instalado igual por winget, sin administrador) | **«failed to start trace session: access denied … administrative privileges or Performance Log Users»** (confirmado) |
| note | ¿SSH propio para elevar? | no hay `sshd` |

Decisión: el banco mide FPS de la PC con PresentMon por SSH; en la note intenta igual y, si da «access denied», el
chequeo sale **sin medir** con ese motivo. Para medir en la note hace falta, una vez, sumar la cuenta de Fran al grupo
*Usuarios del registro de rendimiento* (pide administrador y cerrar sesión): queda para V2/V3 como cosa de Fran.

Lo que vio el spike de paso: a la 1:30 la PC tenía **The Binding of Isaac abierto** (desde las 21:44) y Spotify: alguien
la estaba usando o la dejó así. El banco no abre Minecraft encima de un juego (regla 3 de `pc-casa-control`): mira con
PresentMon quién presenta cuadros en la PC y, si hay un juego, el cliente de la PC sale *sin medir: la PC está en uso*.
