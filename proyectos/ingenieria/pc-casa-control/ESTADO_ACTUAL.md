# Estado actual — pc-casa-control

**Última actualización:** 2026-12-26 (de paso, desde juegos-casa: abajo, «Lo nuevo (2026-12-26)»; la fase no se tocó)

## Dónde estamos

| Fase | Estado |
|---|---|
| 0 — Pre-A: registrar el camino | **en curso** (scripts, tareas y mapa de menús en el repo; falta que una sesión nueva lo repita) |

**Qué cierra la fase en curso:** una sesión nueva, con solo `docs/camino.md` y `scripts/`, llega a la lista
«Música de fondo» de J1 contra J2 con una captura que la muestre y el guardado con el mismo md5.

## Lo confirmado

| Qué | Evidencia | Fecha |
|---|---|---|
| El camino portada → Menú principal → Batalla y entrenamiento → Batalla → Sin conexión → J1 contra J2 → Música de fondo, con sus esperas | capturas `v5-r1..r6` en `lp-trabajo\_intermedios\capturas-pc\` | 2026-11-21 |
| Teclas durante la carga caen en el menú equivocado (arrancó Nuevo juego de Goku) y cambian el guardado | md5 del guardado vivo distinto del respaldo (100716 B) | 2026-11-21 |
| El guardado se devuelve cerrando el juego y copiando el respaldo | md5 de vuelta igual a `0C0BB9E095C4DF702968FFBA49F8DB69` | 2026-11-21 |
| `leer-ejes.ps1` lee joy0 y joy2 (los dos DualShock 4) | `ejes.log` en la PC, 19:18:56 | 2026-11-21 |
| `scripts/en-pc.ps1` corre PowerShell en la PC codificado (comillas y variables llegan bien); el SSH de la PC aplana cualquier código distinto de 0 a 1 | prueba con `$x = "C:\Games\_indice\accesos"` (103 archivos, True) y control `exit 3` → 1 | 2026-11-25 |

## Lo que es hipótesis

| Hipótesis | Qué la confirmaría | Por qué todavía no se probó |
|---|---|---|
| `pc-teclas.ps1` de `scripts/` apunta a rutas de la notebook (`$dst`): hay que ajustarlas para otra máquina | correrlo desde otra carpeta | solo se usó desde la notebook de Fran |

## Callejones sin salida

| Se intentó | Resultado | Conclusión |
|---|---|---|
| Mandar la secuencia entera de teclas de un tirón | cayó en Episodio de batalla | un paso, una captura |
| `ESC`/`BACKSPACE` para volver atrás | no vuelven en las pantallas de menú | usar `HOLD_BACK_1500` |

## Lo nuevo (2026-12-26)

| Qué | Grado | Evidencia |
|---|---|---|
| Una tarea interactiva por `conhost --headless` no muestra consola (el arreglo de P1); faltan `captura-pc`, `ps-pc` y `paso-sz` | confirmado | fotos del Escritorio y de ventanas sin consola, `juegos-casa/scripts/en-pantalla-pc.ps1` |
| El Escritorio y una ventana se fotografían aunque estén tapados, sin minimizar nada; y se mide hace cuánto nadie toca mouse ni teclado | confirmado | `juegos-casa/scripts/foto-orden.ps1`, 1500 s medidos esa noche |
| Por el cable, la PC es 192.168.1.3; por ZeroTier sigue en 10.147.20.3 | dato de la sesión que abrió esta | — |

## Lo nuevo (2026-11-21 ~20:45)

| Qué | Grado | Evidencia |
|---|---|---|
| Las tareas `captura-pc`/`ps-pc`/`paso-sz` abren una consola visible sobre el juego | confirmado | captura 20:16 en plena pelea (P1, DA-151) |
| `oir.py` (loopback) por SSH da silencio exacto en las 6 salidas | confirmado; la causa (SSH no oye la sesión interactiva) es probable | corrida ~20:30 (P2, DA-150) |
| Un juego en pelea gasta ~4 núcleos (22 s de CPU en 5 s) | una medición | q4, 20:1x |

## Lo próximo

Con el juego cerrado: pasar las tres tareas a `conhost --headless` (P1) y probar `oir.py` en la sesión interactiva con
un tono de control (P2). Después lo de antes:

Llenar el PDP (el hook pide leer las fichas de alcance); repetir el camino desde una sesión nueva y cerrar la fase 0.
