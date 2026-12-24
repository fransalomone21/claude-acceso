# La notebook vieja (ASUS X555LB): Isaac y las trabas (2026-12-17)

i5-5200U, 8 GB, GeForce 940M, Windows 10, SSD Lexar NQ100 480 GB (firmware SN11873). Se entra desde la note:
`ssh -i ~\.ssh\pc-cable Usuario@10.147.20.179` (solo llave, solo desde la note; `conectar-remoto.ps1 -Sacar` lo quita).

## Las trabas

- **Medido:** en reposo el SSD pasa a 100 % ocupado con 0 MB/s y la cola creciendo (2, 5, 8). Latencia maxima que registra
  Windows: 74 s leyendo, 82 s escribiendo. SMART sano (4644 h, 0 reasignados), 4,8 GB de RAM libres, CPU 0-6 %.
- **Causa `probable`:** la controladora SATA Intel (9C83, driver 14.8.16.1063) con modo MSI prendido y un SSD que no lo
  cumple: el sintoma exacto de [Dell 000125194](https://www.dell.com/support/kbdoc/en-us/000125194/windows-10-task-manager-reports-100-disk-utilization-with-msi-mode-enabled).
  El ahorro de energia del enlace (HIPM/DIPM) ya estaba apagado: no es eso.
- **Arreglo puesto:** `MSISupported` 1 -> 0; **vale recien al reiniciar**. Se confirma si, en 60 s de reposo, no hay
  muestras con cola >= 2 y 0 MB/s. Si sigue: driver AHCI de Microsoft, y despues firmware o cambiar el SSD.

## Limpieza

22 apps de fabrica sacadas, 8 servicios deshabilitados, apps en segundo plano, noticias, grabacion de juegos y
transparencia apagados. Edge no se deja desinstalar (codigo 93, region): quedo sin arranque ni segundo plano. Defender
queda. Deshacer: punto de restauracion «Antes de la limpieza 2026-12-17» y `Documents\deshacer-limpieza-2026-12-17`.

## Isaac

No estaba. Copiado de la note (1628 archivos, 2004 MB, huella MD5 igual), acceso en el Escritorio, `SteamCloud=0`,
`EnableMods=0`, pantalla completa. **Falta:** que Fran reinicie y lo abra; medir los FPS y que guarde.

**Teclado normal (2026-12-24).** Fran: «quedó raro de la vez que usamos sunshine y moonlight». La tarea `TecladoAMando`
(Keyboard2Xinput, teclado -> mando virtual para el coop con la PC) arrancaba en cada inicio de sesion: quedo
**deshabilitada**, no borrada. Medido despues: tarea `Disabled`, ningun proceso del conversor, ningun mando virtual,
sin remapeo de Windows (`Scancode Map` vacio) y el Isaac sin teclas propias guardadas (no hay `inputconfigs.dat`: usa
las de fabrica). Causa `probable`: al medir, el conversor ya estaba cerrado (ultima corrida 23/12 12:28, termino con
0x8007042B) y el Isaac seguia abierto desde el 23/12 12:31. **Fran, el mismo dia: «Anda bien»** (se le pidio reabrir el Isaac; cual de las dos cosas lo arreglo no se separo).
Para volver a jugar de a dos con la PC, en la note vieja: `Enable-ScheduledTask TecladoAMando`, y al terminar
`Disable-ScheduledTask TecladoAMando`.
