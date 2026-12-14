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
  juego queda de sólo lectura para `Juegos`: la caché va a su `%LOCALAPPDATA%\larp\cache`.
- Perfil NVIDIA «Larp (shader heap)» para `larp.exe`, 2048 MiB (antes: el del driver, 512). Se saca con
  `larp.exe nv-profile --remove`.
- Memoria virtual: administrada por Windows (5,1 GB hoy, crece sola; 204 GB libres). No se tocó.
- Driver NVIDIA 32.0.15.9186. El zip descargado, borrado.

## Seguridad: cuándo puede pasar al usuario de Fran

Primero, con Fran jugando en `Juegos`: conexiones de red de `larp.exe` y del juego, archivos que escribe fuera de
su carpeta, entradas de inicio nuevas, y el análisis completo de Defender. Aunque dé limpio, el riesgo que queda
son las **actualizaciones** (cada versión nueva es código nuevo); jugar desde `Juegos` no cuesta nada y lo evita.
