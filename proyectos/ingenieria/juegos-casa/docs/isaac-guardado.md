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

# Segunda causa: los mods (2026-12-05)

Fran: «mi hermano jugó varias y no se le guarda el progreso».

## Medido en la PC

- `SteamCloud=0` anda: el log dice «SteamCloud is either not available or disabled» y «Loading Repentance
  PersistentGameData from disk: ...\persistentgamedata1.dat». Con la nube apagada el juego usa
  `persistentgamedata1-3.dat` (sin `rep+`) y los reescribe (el MD5 del 1 cambia: 29/11, 2/12, 4/12).
- Pero están vacíos: en el bloque de logros (chunk 1, 642 bytes) hay 2 bytes distintos de cero en el actual,
  3 en el `rep+` del 29/11 y 44 en la partida de junio (`save_backups\20260628.rep+persistentgamedata1.dat`).
- `EnableMods=1` con 5 mods cargados (Mod Config Menu, EID, Planetarium Chance, POG y Specialist for good items).
- En la run del 4/12 el log dice «Setting PersistentGameData ReadOnly to True» al empezar (línea 427), le gana a
  Mamá (línea ~1815: «Mom clear time», cutscene 3) y recién al terminar «ReadOnly to False». Toda la run corrió
  con los datos en solo lectura.

## Fuentes

- Regla del juego (foros, sin declaración oficial; las fuentes no coinciden en si vale igual en Repentance): con
  mods prendidos los logros quedan bloqueados hasta que esa partida le haya ganado a Mamá una vez; es por partida.
  [Steam, hilo 1](https://steamcommunity.com/app/250900/discussions/0/3032599880801920374),
  [hilo 2](https://steamcommunity.com/app/250900/discussions/0/3363649883732160335),
  [cyberpost](https://cyberpost.co/do-isaac-mods-disable-unlocks/).
- Ninguna fuente explica el «ReadOnly to True»: en los logs que subieron otros sólo aparece «False».

## Conclusion

Causa **probable** (regla de foro + el log la acompaña): partida nueva + mods prendidos = run en solo lectura, y
como ganarle a Mamá también pasa en solo lectura, nunca se destraba. Segunda explicación viva: que el emulador
del repack ponga la partida en solo lectura por otra razón; la mata la prueba de abajo.

Arreglo hecho el 2026-12-05: `EnableMods=0` en el `options.ini` de la PC, con respaldo de todo (6 archivos, MD5
iguales) en `C:\Games\_deshacer\isaac-mods-off-2026-12-05`. Se confirma cuando, después de una run de Joaqui, el
log NO diga «ReadOnly to True» al empezar y el chunk 1 de `persistentgamedata1.dat` tenga más de 2 bytes distintos
de cero. Cuando esa partida le gane a Mamá sin mods, se vuelven a prender (`EnableMods=1`). Se deshace copiando el
`options.ini` del respaldo. En la notebook los mods estaban apagados al 29/11 (no medido hoy).

## La partida de junio en el slot 1 (2026-12-05, Fran: «sí, poné la de junio»)

- Isaac estaba abierto (desde las 11:32): se cerró a pedido de Fran («cerrá lo que esté abierto y abrí lo nuevo»).
- Respaldo antes de pisar: `C:\Games\_deshacer\isaac-junio-2026-12-05` (`persistentgamedata1-3.dat` y `options.ini`,
  MD5 iguales; el slot 1 de antes era `32629CDE...`, 4 676 bytes).
- `save_backups\20260628.rep+persistentgamedata1.dat` (44 logros, mismo encabezado `ISAACNGSAVE09R`) copiado como
  `persistentgamedata1.dat`: MD5 `0A03029F267490BC6B869F4C804D3C3F`, igual al de origen.
- Reabierto en la sesión de Fran por la tarea `ps-pc` (12:28). El log, a la portada: «SteamCloud ... disabled»; los
  `content/` de los mods se listan pero no corre ningún `main.lua` de mod (`EnableMods=0` vigente). La línea de carga
  de la partida no sale hasta pasar la portada: **sin medir que el juego la acepte**.
- Se confirma cuando el slot 1 muestre el progreso de junio y, después de una run, el `.dat` siga con por lo menos
  44 bytes distintos de cero en el bloque de logros. Se deshace copiando el `persistentgamedata1.dat` del respaldo.
