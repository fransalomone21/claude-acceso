# Isaac de a dos, cada uno en su máquina (2026-12-21)

Fran: «quiero jugar al isaac que tengo en mi notebook y en la notebook vieja, yo en mi pc y joaqui en la note vieja en
coop», y después: «si es posible con el mod de stats y breve descripción».

Juego: *Repentance+* v1.9.7.14, repack ElAmigos con emulador de Steam (`steam_api.dll` + `steam_emu.ini`), en
`C:\Games\The Binding of Isaac Rebirth` de la note, la PC y la notebook vieja (`docs/notebook-vieja.md`). Traza a N-02 y
L0-02; como el juego no se puede jugar en red con esta copia (abajo), cae en L1-13: el juego corre en la PC y la vista
viaja a la otra máquina.

## Fuentes

- El online de Repentance+ es por **Steam**: salas de amigos de Steam, partida rápida o pública; hace falta tener el
  DLC verificado en Steam, y **los mods no van online**.
  [wiki.gg, Online](https://bindingofisaacrebirth.wiki.gg/wiki/Online_(open_beta)),
  [playnews, guía del online](https://www.playnews.gg/en/guides/the-binding-of-isaac-repentance-the-guide-to-4-player-online-co-op-and-steam-epic-crossplay),
  [PC Gamer](https://www.pcgamer.com/12-years-since-release-the-binding-of-isaac-is-getting-proper-online-co-op-soon).
- Foro de Steam (hilo leído): a los de la biblioteca familiar no les aparece el online hasta que su cuenta tiene el DLC;
  el online mira la **propiedad** en Steam. [Steam, hilo](https://steamcommunity.com/app/250900/discussions/0/6330467073266858602/).
- Antes del online, la forma de jugar a distancia era **transmitir la partida local** (Remote Play Together o Parsec);
  el costo es la demora de la red. [PC Gamer](https://www.pcgamer.com/modders-find-native-online-co-op-code-in-the-binding-of-isaac-repentance),
  [speedrun.com, guía](https://www.speedrun.com/blanc/guides/1zze6).
- Coop local: cada jugador con su entrada (un teclado o un mando por persona); el segundo aprieta Start en el sótano.
  [wiki.gg, Multiplayer](https://bindingofisaacrebirth.wiki.gg/wiki/Multiplayer),
  [progameguides](https://progameguides.com/binding-of-isaac/how-to-play-coop-in-the-binding-of-isaac-repentance/).
- Sunshine + Moonlight: el mando del que mira entra a la PC como mando virtual (ViGEmBus); con un mando físico en la
  PC, a veces el virtual se queda con el jugador 1 o el físico queda mudo; el arreglo reportado es el orden de
  conexión o desconectar el sobrante.
  [Sunshine, troubleshooting](https://docs.lizardbyte.dev/projects/sunshine/latest/md_docs_2troubleshooting.html),
  [Sunshine #4193](https://github.com/LizardByte/Sunshine/issues/4193),
  [Reddit r/ShieldAndroidTV](https://lr.in.psf.lt/r/ShieldAndroidTV/comments/zyrvq8/sunshine_moonlight_no_controller).
- Mods de stats para coop: **Stats+** (stats al lado del HUD, con API en GitHub; en sus comentarios unos dicen que
  anda en Rep+ y otros que no), **Co-Op HUD+** (stats de los cuatro jugadores, pero es `[RGON]`: pide REPENTOGON, que
  modifica el ejecutable) y **Co-op Enhanced**.
  [Stats+, comentarios](https://steamcommunity.com/sharedfiles/filedetails/comments/2627014611),
  [Co-Op HUD+](https://catalogue.smods.ru/archives/256726), [Co-op Enhanced](https://catalogue.smods.ru/archives/430849).
- Vacías: ningún reporte de Isaac por Sunshine/Moonlight en particular; ninguna fuente que diga si el HUD propio del
  juego (Found HUD) muestra las stats del jugador 2.

## Las salidas

| Salida | Qué pide | Veredicto |
|---|---|---|
| Online de Repentance+ entre las dos copias | Steam con el DLC en cada cuenta | **no** con este repack (el emulador no tiene salas de Steam; cambiarle el emulador no lo hace la sesión), y además el online no lleva mods |
| Comprar Isaac en Steam (dos cuentas) | plata, R-05 | posible; decide Fran; sin mods online |
| Parsec | una cuenta de Parsec por máquina | anda; pide cuentas |
| **Sunshine en la PC + Moonlight en la note vieja** | nada de cuentas; la red de la casa | **elegida**: el juego corre en la PC en coop local, **con los mods de la PC**; Joaqui ve la pantalla y manda su teclado o su mando |

Los mods: **EID** (la descripción breve) ya está en `mods\` de la PC (`docs/isaac-mods.md` §4) y en coop describe lo
que mira cada jugador. Las stats: el HUD del juego (opción *Found HUD*); si no muestra las del segundo, Stats+ es la
candidata (no viene con REPENTOGON). Prender mods tiene el costo medido en `docs/isaac-guardado.md`: una partida que
todavía no le ganó a Mamá con mods corre en solo lectura y no guarda logros.

## Conclusion

Isaac se juega de a dos con el juego corriendo **sólo en la PC**, en coop local con EID prendido, y la notebook vieja
como pantalla y mando de Joaqui por Sunshine (PC) + Moonlight (note vieja). La copia de la note vieja no se usa para
esto. Como en Isaac un teclado es un jugador y cada mando otro, uno de los dos va con mando. `probable` hasta jugar: lo
confirma una partida con los dos personajes moviéndose, cada uno desde su máquina, y el log sin «ReadOnly to True».
