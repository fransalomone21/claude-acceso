# Isaac en la PC no guarda (2026-11-29)

Fran: «a Joaqui no se le guarda el progreso en Isaac, mató dos veces a la mamá y le aparece vacío el file 1».

## Medido en la PC (antes de tocar)

- El juego que corre es el repack nuevo: `C:\Games\The Binding of Isaac Rebirth\isaac-ng.exe` (Repentance+
  v1.9.7.14, emulador de Steam `steam_api.dll` + `steam_emu.ini`, AppId 250900, usuario «elamigos»).
- `Documents\My Games\Binding of Isaac Repentance+\options.ini`: **`SteamCloud=1`**.
- El log del juego (`log.txt` de esa carpeta): «Saving PersistentGameData to Steam Cloud: rep+persistentgamedata1.dat»
  y, al arrancar de nuevo, «SteamCloud could not find or open rep+persistentgamedata1.dat ... Starting with a clean
  save state».
- No hay **ningún** `rep+persistentgamedata*.dat` en todo `C:\Users\Fran`, `C:\Games`, `C:\ProgramData` ni
  `C:\Users\Public` fuera de `save_backups`: el emulador guarda la «nube» en memoria y la pierde al cerrar.
- `save_backups\20261129.rep+persistentgamedata1.dat` (13:40, 4 676 bytes): la copia diaria que hace el juego, con
  el progreso de hoy hasta esa hora. Las de junio (6 788 bytes) son del Isaac viejo.
- Acceso controlado a carpetas de Defender: apagado (no es eso).

## Fuentes

- La comunidad: `options.ini` elige la partida de la nube (1) o la local (0); con `SteamCloud=0` el juego usa la de
  `Documents\My Games\...`; respaldar antes; en Repentance+ la carpeta es «Binding of Isaac Repentance+».
  [Steam, hilo 1](https://steamcommunity.com/app/250900/discussions/0/4030222029799573528),
  [hilo 2](https://steamcommunity.com/app/250900/discussions/0/1368380934277953807),
  [guía de bilibili](https://www.bilibili.com/opus/622507590612970671).

## Conclusion

Causa probable: Steam Cloud prendido con un emulador que no persiste la nube. Arreglo: con el juego cerrado,
`SteamCloud=0` en ese `options.ini` (respaldo con MD5 antes), y la copia de hoy de `save_backups` puesta como
`rep+persistentgamedata1.dat` para recuperar lo que se pueda. Se confirma cuando el log diga «Saving ... local» (o
aparezca el `.dat` en la carpeta) y la partida siga ahí después de cerrar y abrir.
