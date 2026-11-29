# La era Flash y Facebook — investigación (2026-11-29)

Pedido de Fran (2026-11-29): revisar si tiene Panic Attack, Zombudoy, todos los Zombotron, los Kingdom Rush, «el
trailer park», el Plants vs. Zombies de Facebook, Dragon City, «army no sé qué», Galaxy Life «etc.»; conseguir todo
lo que se pueda, armar una carpeta con un nombre memorable de esa época, sumar otros juegos del mismo nivel, dejar
inventario de lo que hay y de lo que tendría que buscar él, y buscar mods, remakes y versiones nuevas que los
renueven. Después, todo pasa a la PC para jugar ahí y de a varios.

## 1. Lo medido en las máquinas antes de tocar nada (2026-11-29)

| Máquina | Qué había | Cómo se midió |
|---|---|---|
| notebook | **nada** de la lista: ni Flashpoint, ni Ruffle, ni Kingdom Rush, ni Zombotron; 14 GB libres en C: | `medir-flash.ps1` (nombres en C:\, C:\Games, Escritorio, Descargas, Documentos, Programas, Steam) |
| PC | **Flashpoint 14.0.3 Infinity** en `C:\Flashpoint` (3,8 GB, base de 453 MB) **con 0 juegos bajados** (`Data\Games` vacío); Ninja Kiwi Archive instalado; Bloons TD Battles y PvZ Garden Warfare 2 en Steam; 39 GB libres | el mismo script por SSH (`en-pc.ps1`) |

## 2. Fuentes (búsqueda externa)

- Zombotron: serie de Anton «Ant.Karlov» Karlov; Zombotron 1 (2011), 2 (2012) y 3: Time Machine (2013) en Flash,
  Zombotron (2019, Unity, Steam) y **Zombotron Re-Boot** (2023, remaster de la serie Flash con física y efectos
  nuevos; itch.io, iOS, Android). [Wikipedia](https://www.wikipedia.com/wiki/Zombotron),
  [itch.io de AntKarlov](https://antkarlov.itch.io), [Re-Boot en itch.io](https://antkarlov.itch.io/zombotron-reboot/comments).
- Zombudoy: juego Flash de **eanjo7**, Kongregate, 21/08/2012.
  [Kongregate](https://www.kongregate.com/games/eanjo7/zombudoy).
- «El trailer park»: **Zombie Trailer Park**, de Ninja Kiwi (los de Bloons), tower defense; está **dentro del Ninja
  Kiwi Archive** junto con la serie SAS: Zombie Assault. [Giant Bomb](https://www.giantbomb.com/ninja-kiwi-archive/3030-79880/),
  [Steam](https://store.steampowered.com/app/1275350/Ninja_Kiwi_Archive), [AppSpy](https://www.appspy.com/review/4836/zombie-trailer-park).
- Kingdom Rush: el original y Frontiers salieron gratis en Flash por Armor Games; el navegador ya no los corre y
  quedaron preservados en Flashpoint (comentario de comunidad, sin confirmar en el catálogo).
  [Wikipedia](https://www.Wikipedia.org/wiki/Kingdom_Rush), [nota de prensa de Frontiers](https://pressreleases.triplepointpr.com/md/browser-based-kingdom-rush-frontiers-free-today-via-armor-games.md),
  [Flashpoint Archive](https://flashgaming.fandom.com/wiki/Flashpoint_Archive).
- Plants vs. Zombies Adventures (Facebook): cerrado por EA en 2014; **no hay revival ni servidor privado conocido**;
  hay un fangame inspirado (PvZ Road Trip, Gamejolt). EA relanzó el clásico como **Plants vs. Zombies: Replanted**.
  [foro EA](https://forums.ea.com/discussions/plants-vs-zombies-3-discussion-en/feedback-can-we-bring-pvz-adventures-back/10271665),
  [Epic: Replanted](https://store.epicgames.com/news/plants-vs-zombies-replanted-roguelike-multiplayer-classic-tower-defense).
- Galaxy Life: **sigue vivo**, gratis en Steam (app 1927780), de Phoenix Network; 220-450 jugadores promedio en 2026,
  reseñas muy positivas. [Steam](https://store.steampowered.com/app/1927780/Galaxy_Life),
  [steambase](https://steambase.io/apps/1927780).
- «Panic Attack»: **sin identificar** en la web con ese nombre (ni Armor Games ni Kongregate) ni en la base de
  Flashpoint (219 394 juegos, búsqueda por título, título alternativo y serie: ~60 «Panic», ninguno «Panic Attack»).
- Army Attack (Facebook, Digital Chocolate, 2011): cerrado el 4/11/2016, sin revival conocido.
  [Wikipedia](https://en.wikipedia.org/wiki/Army_Attack).
- Dragon City: la versión de Facebook cerró el 2/2/2020; sigue en celular. Sin revival offline creíble (sólo spam
  de «servidores de prueba»). Flashpoint preserva el cliente Flash de 2012. [Wikipedia](https://en.wikipedia.com/wiki/Dragon_City).
  El revival offline de AcidCaos es de *Empires & Allies*, no de Social Empires.
  [GitHub AcidCaos](https://www.github.com/AcidCaos/raisetheempires).
- PvZ: Replanted (Steam app 3654560) USD 19,99, con cooperativo local en PC.
  [steambase](https://steambase.io/games/plants-vs-zombies-replanted/info). Mods de fans PvZ Fusion / PvZ Hybrid:
  sin fuente oficial verificable, por sitios de descarga, con el juego adentro.
  [traducción de Fusion en GitHub](https://github.com/Teyliu/PVZF-Translation/releases).
- Kingdom Rush en Steam (Ironhide): 1-5 y el 6 anunciado; ofertas a USD 4,99 (marzo 2026) y 0,99 (sept. 2026).
  [nota de prensa](https://www.gamespress.com/Kingdom-Rush-Series-Headlines-Steam-Tower-Defense-Fest).
- Zombotron Re-Boot en Steam: «próximamente», con demo gratis; Zombotron (2019) USD 14,99.
  [Steam](https://store.steampowered.com/app/1892580), [SteamDB](https://steamdb.info/app/664830).
- **Flashpoint desde la consola**: CLIFp (oblivioncth, v0.9.19.1, 2026-11-06) abre un juego por su id y baja su
  paquete si falta: `CLIFp play -i <id>`. [CLIFp](https://github.com/oblivioncth/CLIFp).
- Flashpoint Infinity 14.0.3 portátil (1 148 857 725 bytes, el mismo que tiene la PC):
  [descargas oficiales](https://flashpointarchive.org/downloads).

### Medido en la base de Flashpoint de la PC (2026-11-29)

Están: Zombudoy 1-3, Zombotron 1-3 (el 3 se llama «Zombotron II: Time Machine»), Kingdom Rush y Frontiers,
Zombie Trailer Park (Warnockworld, Newgrounds 2010), Plants vs Zombies (PopCap, la demo web), Dragon City
(SocialPoint 2012, corre en el navegador de Flashpoint), Social Empires, el minijuego secreto de Galaxy Life,
Fireboy and Watergirl 1-4 (Flash) y 5-6 (HTML5), Gun Mayhem 1-2 y Redux. No están: Bad Ice-Cream (Nitrome),
Ninja Saga, Pandemic 2, Infectonator, Fancy Pants. Happy Wheels sí, pero su paquete pesa 9,2 GB.
La lista elegida (54 juegos, ids y grupos) es `scripts/era-flash.json`.

### Cómo se bajan sin el launcher

El paquete de cada juego es `<gameId>-<ms de dateAdded>.zip` en `gameDataSources` (medido: 200 con el tamaño
exacto; con 1 ms más, 404). `scripts/era-flash.py bajar` lo baja, compara el sha256 de la base y marca
`presentOnDisk` como el launcher; los 12 juegos «legacy» (sin paquete) bajan su .swf principal del htdocs en línea
de `Server/proxySettings.json`. La sesión no ejecuta Flashpoint ni CLIFp (el clasificador de permisos frena
correr programas recién bajados): el primer arranque lo hace Fran.

## Conclusion

Lo que la comunidad ya resolvió: los juegos Flash viven en **Flashpoint** (preservación, gratis, offline) y en
lanzadores oficiales de sus estudios (Ninja Kiwi Archive); los de Facebook murieron salvo **Galaxy Life**, que
renació en Steam. Kingdom Rush, Zombotron y PvZ tienen versiones nuevas oficiales (Steam, itch.io) que son la
«nueva vida» que pide Fran. La PC ya tiene Flashpoint Infinity y el Ninja Kiwi Archive: el trabajo es bajar los
juegos dentro de Flashpoint (la base de la PC dice cuáles están), instalar lo mismo en la notebook y armar la carpeta.
