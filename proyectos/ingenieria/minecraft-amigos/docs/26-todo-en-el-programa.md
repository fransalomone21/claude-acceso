# Todo Minecraft se configura desde Minecraft.exe

**Pedido de Fran, 2026-12-24, textual:** «quiero que este todo en esa app, de forma tal que configure todo lo del minecraft ahi»; y
antes, el mismo día: «Integra la pagina de mods al .exe asi todo se maneja desde ahi. despeus lo actualizamos a los demas
dispositivos».

**Cómo se ve cumplido:** Fran no abre Prism, ni carpetas, ni archivos, ni una sesión para configurar nada de lo de abajo. Los
requisitos se escriben con IDs (v0.6 de `10-requisitos.md`) antes de fabricar.

## Lo que ya está en el programa (2026-12-24)

Elegir mundo, jugador y memoria; JUGAR; prender y apagar el server; en qué máquina corre; pasar el mundo; mods, mundo nuevo;
volver al de ayer; compartir shaders y texturas; preparar la PC.

## Lo que hoy obliga a salir (punto de partida, a completar mirando el sistema)

| Qué | Dónde se hace hoy |
|---|---|
| Elegir shader y texturas por mundo y jugador («Mi estilo», diseñado en `20-plan-hasta-terminar.md` E3) | adentro del juego |
| Distancia de visión, gráficos, idioma y demás opciones del juego | adentro del juego, `options.txt` |
| Skin | Quick Skin, adentro del juego |
| Reglas del server: dificultad, modo de juego, PvP, quién puede usar comandos, cuántos entran, distancia del server | `server.properties`, `ops.json`, consola |
| Mandar un aviso o un comando al server, sacar a alguien | consola del server |
| Ver los respaldos y volver a uno en particular | carpeta `respaldos` (hay «Volver al de ayer») |
| Renombrar, cambiar de ícono, apartar un mundo o compartirlo entre máquinas | `mundos.py`, `relevo.py activar` |
| Las cuentas sin conexión | Prism. **R-01: la crea cada uno; el programa puede llevar hasta ahí, no hacerlo** |
| El estado de todo (semáforo), por qué falló algo | `--semaforo`, el cartel del primer rojo |
| Preparar una máquina nueva | kits por separado en `paquete/` |

Los combos con concepto (`13-concepto-sistema.md` §7) también siguen pendientes.

## Reparto y límites

- Fran maneja shaders, rendimiento y lo visual: el programa le da la perilla, la sesión no elige por él.
- Simple a la vista: la pantalla principal no crece (L1-30, L1-31); lo nuevo va en su lugar propio.
- Un dueño por dato: una perilla del server la escribe la Casa, y viaja con el mundo (`relevo.py`).
- Nada que abra un cuadro de Windows ni el juego de Fran mientras no está; las pruebas, en `127.0.0.1`.
