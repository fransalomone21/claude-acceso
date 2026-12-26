# Handoff — pc-casa-control

**Escrito el:** 2026-11-21 ~20:45 · **Fase al cerrar:** 0 (registrar el camino), en curso

> **Primero (2026-11-21 noche):** las tareas «ocultas» NO son ocultas (P1) y no hay medidor de «están jugando»: no
> lanzar ninguna tarea interactiva si el juego está en pelea. Arreglo pendiente, con el juego cerrado:
> `New-ScheduledTaskAction -Execute conhost.exe -Argument "--headless powershell.exe <argumentos actuales>"` en
> `captura-pc`, `ps-pc` y `paso-sz`, y probarlo con una captura que NO se vea a sí misma. Después, `scripts/oir.py`
> en la sesión interactiva con tono de control (P2).

> **2026-11-25:** todo PowerShell a la PC va por `scripts/en-pc.ps1` (`-Comando` o `-Archivo`): la lección 501
> se repitió dos veces en una sesión y subió a herramienta. La fase 0 de este proyecto no se tocó.

> **2026-12-26:** para correr algo en la pantalla de la PC o sacarle una foto sin molestar, usar los de juegos-casa
> (`scripts/en-pantalla-pc.ps1`, `foto-orden.ps1`, `probar-acceso.ps1`): van por `conhost --headless`. La fase no se tocó.

## Arrancá por acá

1. Leer `docs/camino.md` entero. 2. Llenar `PDP.md`: el hook de la puerta pide leer 8 fichas de alcance
   (`alcance-como-se-escribe.md`, `nasa-seh/stakeholders.md`, `glosario.md`, `requisitos.md`, m18 y m20 del
   apunte de IISE) antes de escribir; el PDP actual es la plantilla sin llenar (la tabla de fases y el criterio
   de salida están escritos en el HANDOFF y en ESTADO_ACTUAL, no todavía en el PDP).
3. Repetir el camino con capturas y cerrar la fase 0.

## Lo que quedó a medias

- El PDP sin llenar (ver arriba). Criterio de salida de la fase 0: ver ESTADO_ACTUAL.
- Falta la fila de este proyecto en la tabla de `CLAUDE.md` del enrutador (puesta a mano en la misma sesión).

## Lo que NO hay que volver a intentar

Mandar la secuencia entera de teclas sin mirar: arrancó «Nuevo juego» de Goku y cambió el guardado.

## Datos que no se pueden aproximar

- PC: `Fran@10.147.20.3`, llave `~\.ssh\pc-cable`, `-EncodedCommand`. Tareas `paso-sz` y `probar-juego`.
- Guardado vivo: `C:\Games\Dragon Ball Sparking ZERO\SaveGame\76561197960271872\`; bueno: Main
  `0C0BB9E095C4DF702968FFBA49F8DB69`, System `13EC118DB7FD136526F54D62723F6D56`.
- Respaldos en la PC: `C:\Users\Fran\lp-todo\respaldo-save-v5-20261121-1918` (bueno) y
  `respaldo-save-tras-error-1925` (el estado con el error).

## Si hay que abrir un chat nuevo

`.\cascada.ps1 pc-casa-control -Necesidad ingenieria-inversa`, leer `docs/camino.md`, abrir el juego con la
tarea `probar-juego`, y repetir el camino con una captura por paso. Motor: Sonnet, esfuerzo medio.
