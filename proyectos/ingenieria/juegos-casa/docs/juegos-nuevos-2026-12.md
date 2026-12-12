# Juegos nuevos — qué hay, qué falta y qué vale la pena (2026-12-12)

Pedido de Fran: ver si están los juegos más conocidos de cada época, qué clásicos populares faltan, **con criterio y
opinión**, y bajar lo gratis después de haber investigado bien cuáles son los mejores. Y después, por mensaje de la
sesión que ordenaba el Escritorio: «dedicale exclusivo tiempo a opinar y pensar, que tenga sentido, útil y lindo». Así
que esto es, primero, una opinión con fundamento; las descargas son la parte chica.

## 0. La opinión, en corto

1. **La biblioteca ya es muy buena en lo que más se juega en casa**: beat-'em-ups de Sega de a dos (Streets of Rage
   1-3, Golden Axe 1-3, Gunstar Heroes, Contra Hard Corps, las Tortugas: es casi el canon entero), Dragon Ball con mods,
   Flash (más de 1.400 juegos: no hace falta sumar ni uno) y juegos de fiesta de PC (Gang Beasts, Ultimate Chicken
   Horse, Isaac, Gungeon). No hay que llenarla de más cosas: hay que tapar **cuatro agujeros**.
2. **El agujero más grande es PlayStation 1: cero juegos.** Es la consola de la infancia de casi todos en casa y la que
   tiene los clásicos con mejor nota de toda la lista: Tony Hawk's 2 (98), Tekken 3 (96), Metal Gear Solid (94), Medal of
   Honor (92), Crash Warped (91) y **Crash Team Racing (88)**, que encima tiene un mod (OnlineCTR) para jugar **cada uno
   en su pantalla**, la regla de Fran. Las copias las pone Fran (R-01); el emulador (DuckStation) es gratis.
3. **El segundo: juegos de historia para dos en PC.** Lo que hay de a dos es de fiesta (a las piñas, cinco minutos).
   Falta lo que se juega una tarde entera de a dos: **Portal 2** (95 de crítica, 98,7 % de los jugadores, **USD 5,69**:
   es la mejor compra de toda la lista), **It Takes Two** (89; el juego para Fran y Male, uno solo lo compra) y
   **Stardew Valley** (98,5 %, USD 4,99; para Male y Fran, en pantalla dividida).
4. **El tercero: Sonic 3 está por la mitad.** El Sonic 3 que hay pesa 2 MB: es la mitad del juego. Con **Sonic 3 &
   Knuckles** (la ROM de 4 MB) se completa, y abre **Sonic 3 A.I.R.**, la remasterización gratis de fans (pantalla ancha,
   60 cuadros, Tails jugable por el segundo jugador). Para Joaqui es la mejora más barata de toda la biblioteca.
5. **El cuarto, y el que más me importa: Nintendo no existe.** En Argentina los 90 fueron del Family (el clon del NES)
   y del Super Nintendo: Mario, Contra, Battletoads, ISS Deluxe, Mario Kart. Los requisitos dicen Sega, PS1 y PS2 (N-03),
   así que no lo toqué; pero si la biblioteca es «la de la casa», es el hueco cultural más grande. **Es decisión de
   Fran** (cambia N-03 y sube los requisitos a v0.3).
6. **Gratis y bajado hoy** (cinco, todos de su fuente oficial, abren, medido): **Ring Racers** (karting de Sonic, hasta
   4 en pantalla dividida), **Sonic Robo Blast 2** (Sonic en 3D, de a dos), **Hedgewars** (los Worms, por turnos hasta
   8: el único juego de la lista que le sirve a toda la familia junta), **OpenTTD** (Transport Tycoon, para Fran y Kevin
   en red) y **Mindustry** (torres de defensa más fábrica, en cooperativo). **Unreal Tournament 2004** quedó listo para
   instalar en la PC: Epic lo liberó gratis este año y es *el* shooter de LAN de su época (93), pero baja ~5 GB y la
   notebook necesita el lugar para el Sims 3 de Male.

## 1. Cómo se armó (y qué tan firme es cada dato)

- **Lo que hay**: los 65 juegos de `scripts/catalogo.json` y los nombres de `scripts/era-flash.json`, más el disco de
  la notebook medido (`C:\Games`, la carpeta de ROMs de RetroArch).
- **Candidatos**: 150 juegos en 8 grupos (PC de a dos, gratis para siempre, libres, PS1, PS2, PS3, Sega), elegidos
  por estar en listas de «los mejores» de su época y por cómo se juega en casa. La lista y los scripts que cruzan las
  fuentes quedaron en `scripts/relevamiento/` (se pueden volver a correr).
- **Fuentes, una por columna de las tablas** (medido el 2026-12-12):
  - **Crítica**: el Metacritic (MC) o GameRankings (GR) que trae Wikipedia en inglés en la ficha de cada juego
    (plantilla *Video game reviews*); para PC se cruzó con el Metacritic que publica Steam: coinciden en todos los que
    tienen los dos. Los de Mega Drive son anteriores a los agregadores: ahí va la nota de EGM o Famitsu de su época.
  - **Jugadores**: % de reseñas positivas de Steam, de SteamSpy, con la cantidad de reseñas entre paréntesis.
  - **Precio**: la tienda de Steam para Argentina (en dólares, como cobra Steam en la región), por su API. Algunos
    están en oferta hoy (se marca el %). **GOG** sólo donde el título coincide.
  - **Lista**: si el juego aparece en el ranking de GamesRadar de esa consola ([PS1, 25](https://www.gamesradar.com/best-psx-games/),
    [PS2, 25](https://www.gamesradar.com/best-ps2-games-all-time/), [Mega Drive, 50](https://www.gamesradar.com/best-sega-genesis-games-all-time/)),
    buscado por nombre en el texto (un «no» puede ser el nombre escrito distinto: FF7 por Final Fantasy VII). La
    lista de GameSpot no se pudo leer (la página no deja).
- **Lo que NO se midió**: ninguno se jugó; los juegos de consola no se probaron en el emulador (la compatibilidad de
  PS3 en RPCS3 es hipótesis); los pasos de a dos de los juegos nuevos salen de su documentación, no de abrir el menú.

## 2. PlayStation 1 — el agujero grande (copias: Fran)

| Juego | Crítica | Lista | De a dos | Para quién | Mi opinión |
|---|---|---|---|---|---|
| Tony Hawk's Pro Skater 2 | MC 98 | GamesRadar | 2 en pantalla dividida | Fran, Joaqui | la nota más alta de toda la auditoría; la música sola vale el viaje |
| Tekken 3 | MC 96, GR 96 % | GamesRadar | 1 contra 1 | todos | **el** juego de pelea de la PS1; de a dos en la misma pantalla, para hermanos |
| Metal Gear Solid | MC 94 | GamesRadar | no | Fran | historia de película; si Fran tiene tiempo para uno solo, este |
| Medal of Honor | MC 92 | no | no | Fran | el abuelo de Call of Duty; para el que juega BLACK |
| Crash Bandicoot: Warped | MC 91 | GamesRadar | no | Joaqui, mamá | el mejor Crash; ojo: el remake de PC está en USD 39,99, la ISO de PS1 la tiene cualquiera |
| **Crash Team Racing** | MC 88 | no | **4 en pantalla dividida, y en red con OnlineCTR** | todos, Kevin | **el primero de la lista**: con OnlineCTR se juega cada uno en su compu (pide la copia NTSC-U) |
| Spyro the Dragon | GR 85 % | GamesRadar | no | Joaqui, Male | Spyro Reignited (los tres rehechos) está **USD 3,99 (−90 %)** hoy en Steam: comprar eso antes que buscar la ISO |
| Silent Hill | MC 86 | GamesRadar | no | Fran | sólo si le gusta el miedo |
| Gran Turismo 2 | MC 93 | GamesRadar | 2 en pantalla dividida | Fran | el de autos de verdad; ya está NFS Heat para lo arcade |
| Castlevania: Symphony of the Night | MC 93 | GamesRadar | no | Fran | un clásico enorme, de los que se juegan solos |
| Twisted Metal 2 | GR 86 % | GamesRadar | 2 en pantalla dividida | Fran, Kevin | autos a los tiros de a dos: muy de juntada |
| Winning Eleven (ISS Pro Evolution 2) | sin agregador en Wikipedia | no | 2 | todos | el fútbol de la infancia argentina; ya está PES 6, que es su heredero directo |
| Crash Bash | MC 68 | no | 4 | Joaqui | nota baja, pero es de fiesta para 4; sólo si sobran ganas |
| Digimon World | GR 52 % | no | no | — | **no**: la nota es mala; sólo por nostalgia pura |

Lo que pide: **DuckStation** (gratis, el mejor emulador de PS1 y el que usa OnlineCTR) y la BIOS de la consola (la pone
Fran). L1-10 ya pide PS1 en la notebook: estos juegos son livianos (≈ 0,5 GB cada uno).

## 3. PlayStation 2 — falta poco, pero lo que falta es grande (copias: Fran)

Ya están GTA San Andreas, God of War II, Battlefront, PES 6, Los Simpson, LEGO Batman, BLACK y los Dragon Ball.

| Juego | Crítica | Lista | De a dos | Para quién | Mi opinión |
|---|---|---|---|---|---|
| GTA: Vice City | MC 95 | no (está San Andreas) | no | Fran | si gustó San Andreas, el de los 80 es el que sigue |
| Burnout 3: Takedown | MC 93 | GamesRadar | 2 en pantalla dividida | Fran, Joaqui | el mejor de choques de su época; de a dos es una fiesta |
| Ōkami | MC 93 | GamesRadar | no | Male, Fran | precioso; está en PC (HD) si se prefiere comprar |
| God of War (el 1) | MC 94 | GamesRadar | no | Fran | **ya está**: viene en la God of War Collection de PS3 |
| Shadow of the Colossus | MC 91 | GamesRadar | no | Fran | corto y emocionante; de los que no se olvidan |
| Ratchet & Clank: Up Your Arsenal | MC 91 | GamesRadar | 4 en pantalla dividida (modo batalla) | Joaqui | el mejor de la saga en PS2 |
| Tekken 5 | MC 88, GR 89 % | no | 1 contra 1 | todos | si entra Tekken 3, este es el mismo pero más lindo |
| Bully | MC 87 | no | no | Fran, Joaqui | GTA en la escuela; ideal para la edad de Joaqui |
| Sly 2 | MC 88 | GamesRadar | no | Joaqui | sigilo para chicos, muy bien hecho |
| WWE SmackDown! HCTP | MC 85 | no | 2 a 4 | Fran, Kevin | la lucha de la época; de a dos rinde muchísimo |
| Marvel: Ultimate Alliance | MC 83 (Xbox) | no | **cooperativo de 4** | Fran, Joaqui | superhéroes de a dos del mismo lado: justo lo que falta en PS2 |
| Mortal Kombat: Shaolin Monks | GR 81 % (Xbox) | no | **cooperativo de 2** | Fran, Joaqui | un beat-'em-up de a dos, como los de Sega pero en 3D |
| NFS Most Wanted (2005) | MC 80 (GameCube) | no | no | Fran | el NFS que todos recuerdan; ya está Heat en PC |
| Jak and Daxter | sin dato (Wikipedia no respondió) | GamesRadar | no | Joaqui | **mejor en PC nativo** con OpenGOAL (gratis, pide la ISO) |
| Kingdom Hearts | MC 85 | GamesRadar | no | Male, Joaqui | Disney y Final Fantasy; largo |
| Crash Nitro Kart | MC 70 (Xbox) | no | 4 | — | **no**: CTR es mejor en todo |

## 4. PlayStation 3 — sólo dos o tres, y algunos ya conviene en PC

| Juego | Crítica | De a dos | Mi opinión |
|---|---|---|---|
| GTA IV | MC 98 | no | en PC existe y anda mejor que emulado |
| Uncharted 2 | MC 96 | no | sólo existe en PS3/PS4; en RPCS3 es hipótesis que ande bien |
| Red Dead Redemption | MC 95 | no | **ya salió en PC**: USD 19,99 hoy (−60 %) en Steam; mejor que emularlo |
| LittleBigPlanet | MC 95 | **4 en el mismo sillón** | el mejor de PS3 para jugar de a muchos; para Joaqui y Male |
| Metal Gear Solid 4 | MC 94 | no | para Fran, si le gustó el 1 |
| Batman: Arkham City | MC 96 (PS3) | no | ya está Arkham Asylum en PC; City es la secuela y también está en PC |
| Skate 3 | MC 80 | en línea (servidores de EA, hipótesis) | de culto; liviano |
| Rayman Origins | MC 87 (PS3) | **4 en el mismo sillón** | precioso de a dos; Rayman Legends (la secuela) en PC es mejor opción |

## 5. Sega — casi completo; lo que falta es poco y bueno (ROMs: Fran)

| Juego | Nota de la época | Lista | De a dos | Mi opinión |
|---|---|---|---|---|
| **Sonic 3 & Knuckles** (la ROM completa) | EGM 10, 9, 9, 9 (S&K) | GamesRadar | sí | **la primera**: completa el Sonic 3 que hay y habilita Sonic 3 A.I.R. (gratis) |
| Sonic the Hedgehog (el 1) | EGM 9 ×4 | GamesRadar | no | el que empezó todo; para que estén los tres |
| Micro Machines 2 | GameSpot 8 (PC) | GamesRadar | **hasta 8 con un joystick cada dos** | el más de juntada de toda la Mega Drive |
| World of Illusion (Mickey y Donald) | — | GamesRadar | **cooperativo** | dulce y de a dos: para Male y Joaqui |
| Aladdin | EGM 9, 8, 9, 8 | GamesRadar | no | precioso; de los que se juegan en una tarde |
| Earthworm Jim | EGM 9, 9, 9, 8 | GamesRadar | no | humor y plataformas |
| Comix Zone | MC 71, GR 76 % | GamesRadar | no | original (pelear adentro de un cómic) |
| Mortal Kombat II | GR 86 % (MD) | GamesRadar | 1 contra 1 | si hay pelea en PS1 (Tekken), sobra |
| NBA Jam | EGM 9 (SNES) | GamesRadar | 2 a 4 | de fiesta |
| Phantasy Star IV | GR 87 % | GamesRadar | no | el RPG de la consola; largo |
| Castlevania: Bloodlines | GR 82 % | no | no | para el que le gusta el difícil |
| Alex Kidd in Miracle World (Master System) | GR 80 % | — | no | venía adentro de la consola: pura nostalgia |
| Dreamcast: Jet Set Radio (MC 94), Marvel vs. Capcom 2 (MC 90), Sonic Adventure 2 (MC 89), Power Stone 2 (MC 87, 4 de a dos) | | | | ya hay Flycast previsto en la PC (L1-09); Power Stone 2 es el de juntada |

## 6. PC — lo que compraría, en orden de lo que rinde por dólar

Precio de Steam Argentina hoy (USD, sin los impuestos de la tarjeta). Todos con el % de los jugadores de Steam.

| Juego | Crítica | Jugadores | Precio | De a dos | Para quién | Mi opinión |
|---|---|---|---|---|---|---|
| **Portal 2** | MC 95 | 98,7 % (394 mil) | **USD 5,69** | cooperativo en pantalla dividida y en línea | Fran con Male, Joaqui o Kevin | **compra número 1**: una campaña de a dos pensada para dos cabezas, a precio de un alfajor |
| **Stardew Valley** | MC 89 | 98,5 % (910 mil) | **USD 4,99** | cooperativo hasta 4, pantalla dividida | Male y Fran | la granja más querida de la historia; el «Sims tranquilo» de a dos |
| Stick Fight: The Game | — | 93,6 % (100 mil) | USD 2,69 | hasta 4 en la misma compu | Fran, Joaqui, Kevin | piñas de palitos con física; el mejor «uno más» para los hermanos |
| Spyro Reignited Trilogy | MC 82 | 92,9 % | **USD 3,99 (−90 %, hoy)** | no | Joaqui, Male | la oferta del día; dura poco |
| Deep Rock Galactic | MC 85 | 97,3 % (308 mil) | USD 4,49 (−70 %, hoy) | cooperativo de 4 en línea | Fran y Kevin | enanos mineros a los tiros; uno de los mejores cooperativos que existen |
| Left 4 Dead 2 | MC 89 | 97,6 % (829 mil) | USD 5,69 | cooperativo de 4 en línea | Fran y Kevin | el clásico de zombis de a cuatro |
| Terraria | MC 83 | 97,5 % (1,25 millones) | USD 5,79 | cooperativo en línea | Joaqui, Fran | «el Minecraft en 2D»: la reseña más votada de la lista |
| Hollow Knight | MC 87 | 97,0 % | USD 2,49 (−50 %, hoy) | no | Fran | difícil y hermoso, para jugar solo |
| Plants vs. Zombies GOTY | MC 87 | 97,7 % | USD 4,99 | no | Joaqui, Male | el original que tantos Flash copiaron |
| **Streets of Rage 4** | MC 84 (PC, Steam) | 92,5 % | USD 12,49 (GOG USD 3,79 hoy) | 2 en el mismo sillón y en línea | Fran y Joaqui | **la secuela natural** de lo que más se juega en casa; comprarlo en GOG |
| **TMNT: Shredder's Revenge** | MC 84 (PC) | 94,5 % | USD 12,49 | hasta 6 en el sillón | Fran y Joaqui | las Tortugas de Mega Drive hechas hoy; con SoR4, el par perfecto |
| Broforce | MC 83 | 97,0 % | USD 7,99 (GOG 1,89) | 4 en el sillón | Fran, Kevin | Contra con humor; de a dos es un caos glorioso |
| Cuphead | MC 88 | 96,3 % | USD 19,99 | 2 en el sillón | Fran y Joaqui | difícil y precioso (dibujo de los años 30) |
| **It Takes Two** | MC 89 | 95,7 % (224 mil) | USD 39,99 | **sólo de a dos** (sillón o en línea con un pase gratis) | **Fran y Male** | el mejor juego de pareja que existe; caro hoy: esperar la oferta de fin de año |
| Split Fiction | MC 91 (PS5) | 97,1 % | USD 49,99 | sólo de a dos | Fran y Male | el sucesor; después de It Takes Two |
| Overcooked! 2 | MC 81 | 90,8 % | USD 12,49 (GOG 4,99) | hasta 4 en el sillón | Fran y Male, la familia | cocinar a los gritos: divertido y pone a prueba la pareja |
| Rayman Legends | MC 89 | — | **ojo**: Steam devuelve «Rayman Legends Retold» (USD 31,99), no el original | 4 en el sillón | Joaqui, Male | confirmar cuál se compra antes de pagar |
| PICO PARK | — | 89,8 % | USD 2,99 (el 2: USD 4,99) | 2 a 8 en el sillón | toda la familia | el «Classic» gratis **ya no se consigue** (lo sacaron en junio) |
| DOOM + DOOM II | — | — | USD 6,99 (GOG 2,79) | cooperativo en pantalla dividida y en línea | Fran, Kevin | la versión de 2024 trae pantalla dividida para 4 |
| Half-Life 2 | MC 96 | 97,7 % | USD 5,69 | no | Fran | una de las mejores campañas de la historia |
| Age of Empires II DE | MC 84 | 95,0 % | USD 19,99 | en red | Fran, Kevin | el de estrategia de siempre; OpenRA ya cubre lo gratis |
| GTA V Enhanced | MC 97 | — | USD 14,99 (−50 %, hoy) | en línea | Fran | pesado (va a la PC) |
| Red Dead Redemption 2 | MC 97 | 92,8 % | USD 59,99 | en línea | Fran | enorme y caro; esperar oferta |

**Lo que no recomiendo** (con datos): Human: Fall Flat (MC 70: divertido diez minutos), Unravel Two (78 % de los
jugadores), Minecraft Dungeons (MC 70: sólo si Joaqui lo pide), Crash N. Sane Trilogy a USD 39,99 (la ISO de PS1 hace
lo mismo), Marvel Rivals y Counter-Strike 2 para Joaqui (en línea, con chat de desconocidos), Warframe (MC 69 en
Steam, mucho grind).

**Mi carrito barato** (lo que sumaría hoy, ~USD 21 más impuestos): Portal 2, Stardew Valley, Stick Fight, Spyro
Reignited (por la oferta) y Streets of Rage 4 en GOG. It Takes Two, cuando baje. Cada compra la decide Fran (R-05).

## 7. Gratis para siempre (con cuenta de Steam o Epic: el paso es de Fran)

| Juego | Jugadores | De a dos | Mi opinión |
|---|---|---|---|
| Trackmania Nations Forever | 90,2 % (25 mil) | en red | el de autos gratis más querido; liviano (≈ 1 GB) |
| Brawlhalla | 79,4 % (418 mil) | **hasta 4 en el mismo sillón** | el «Smash» gratis; ya está Super Smash Flash 2, pero este es más completo |
| Team Fortress 2 | MC 92, 91,1 % | en línea | gratis desde 2011; para Fran y Kevin |
| Bloons TD Battles 2 | 84,5 % | en línea | ya está el Battles 1; el 2 es gratis |
| Stumble Guys | 85,1 % | en línea | para Joaqui (como Fall Guys) |
| Rocket League (Epic) | MC 87 | **hasta 4 en pantalla dividida** | gratis en Epic; el mejor de fútbol con autos, de a dos en la misma pantalla |
| Fall Guys (Epic) | MC 80 | en línea | para Joaqui |

## 8. Bajado hoy: lo gratis y legal (notebook, `C:\Games`)

| Juego | Crítica / jugadores | Por qué es legal | Fuente | Suma | Abre (medido) |
|---|---|---|---|---|---|
| **Dr. Robotnik's Ring Racers 2.4** | sin agregador (juego de fans) | gratis y de código abierto (Kart Krew) | [GitHub KartKrewDev](https://github.com/KartKrewDev/RingRacers/releases) | SHA-256 igual a la de GitHub | sí, «Dr. Robotnik's Ring Racers v2.4» |
| **Sonic Robo Blast 2 2.2.15** | sin agregador (juego de fans, desde 1998) | gratis, de STJr | [GitHub STJr](https://github.com/STJr/SRB2/releases) | no publicada: medida `3eda3080…a10` | sí, «SRB2 v2.2.15» |
| **Hedgewars 1.0.0** | — | código abierto (GPL) | [hedgewars.org](https://www.hedgewars.org/download.html) | SHA-256 igual a la de la página | sí |
| **OpenTTD 15.3** + OpenGFX 8.0 | 96,2 % en Steam (14 mil) | código abierto (GPL) | [cdn.openttd.org](https://cdn.openttd.org/openttd-releases/15.3/) | SHA-1 igual al manifiesto oficial (los dos) | sí, «OpenTTD 15.3» |
| **Mindustry v160.8** | 95,8 % en Steam (26 mil; ahí cuesta USD 9,99) | código abierto (GPL); el autor lo regala en GitHub | [GitHub Anuken](https://github.com/Anuken/Mindustry/releases) | SHA-256 igual a la de GitHub | sí, «Mindustry» (usa el Java 21 de la notebook) |
| Unreal Tournament 2004 (sólo el instalador) | MC 93, GR 94 % | Epic autorizó a OldUnreal (feb. 2026) | [GitHub OldUnreal](https://github.com/OldUnreal/FullGameInstallers/releases/tag/windows-game-installers) | SHA-256 igual y firma digital válida | **no instalado**: va a la PC |

Prensa de UT2004 gratis: [PC Gamer](https://pcgamer.com/games/fps/unreal-tournament-2004-is-now-available-for-free-thanks-to-its-fan-community-and-theyve-even-updated-the-game-for-modern-pcs-this-is-the-first-public-patch-for-unreal-tournament-2004-in-over-20-years),
[VGC](https://www.videogameschronicle.com/news/fan-group-makes-unreal-tournament-2004-available-to-play-for-free-and-in-4k-with-epics-permission),
[Time Extension](https://www.timeextension.com/news/2026/02/unreal-tournament-2004-is-available-for-free-and-has-just-got-its-first-patch-in-over-20-years),
[OldUnreal](https://oldunreal.com/downloads/ut2004/full-game-installers/). PICO PARK Classic gratis y después retirado:
[VGC](https://www.videogameschronicle.com/news/critically-acclaimed-10-player-co-op-platformer-pico-park-is-accidentally-made-permanently-free-on-steam),
[GamingOnLinux](https://www.gamingonlinux.com/2025/10/co-op-puzzler-pico-park-classic-edition-is-now-permanently-free/page=1/);
hoy la API de Steam lo da sin precio y sin «gratis» (medido).

**Cómo se probó**: cada juego se abrió en ventana (`-win` en los de Sonic), se midió que el proceso tuviera ventana
con título propio y siguiera vivo 3 s después, y se cerró. El medidor sabe dar rojo: el primer intento con Mindustry
dio «sin ventana» porque medía el proceso lanzador de Java, no el del juego; se corrigió midiendo el proceso hijo.
Defender escaneó la carpeta de descargas sin amenazas. Hedgewars se extrajo con 7-Zip en vez de instalarse (el
instalador pedía permisos de administrador y no había nadie para aceptarlos): queda portátil, igual que los demás.

**Lo que descarté bajar, y por qué**: 0 A.D. y Battle for Wesnoth (buenos, pero OpenRA ya cubre la estrategia y
suman 3 GB), Xonotic (UT2004 es mejor y es el clásico), Cave Story y Spelunky clásicos (sólo se consiguen en sitios de
fans: no los bajo sin una fuente oficial con suma), Jazz Jackrabbit 2 (el motor libre pide los archivos del juego, que
están en GOG a USD 4,08), Sonic 3 A.I.R. (pide la ROM de Sonic 3 & Knuckles, que no está).

## 9. Por persona — qué le pondría en las manos a cada uno

- **Fran y Kevin** (cada uno en su compu): Crash Team Racing con OnlineCTR, UT2004, OpenTTD, Mindustry, Ring Racers en
  red; si compran, Deep Rock Galactic y Left 4 Dead 2.
- **Fran y Joaqui** (el mismo sillón): Ring Racers, Sonic Robo Blast 2, Hedgewars; Streets of Rage 4 y las Tortugas
  nuevas; Tekken 3; Stick Fight; Brawlhalla gratis.
- **Fran y Male**: It Takes Two (el primero), Portal 2, Stardew Valley, Overcooked 2, PICO PARK.
- **Joaqui solo**: Spyro, Crash Warped, Bully, Terraria, Sonic 3 completo.
- **Toda la familia junta**: Hedgewars por turnos, PICO PARK, Micro Machines 2, Overcooked 2.

## 10. Qué tiene que decidir Fran

1. **¿Sumamos Nintendo (Family, Super Nintendo, Nintendo 64)?** Cambia N-03 y los requisitos pasan a v0.3. Mi voto:
   sí, empezando por los de a dos (Contra, Battletoads, ISS Deluxe, Mario Kart 64).
2. **Las copias de PS1** que tenga (o quiera conseguir): Crash Team Racing NTSC-U primero, por OnlineCTR.
3. **El carrito**: qué compra y cuándo (R-05). Spyro y Deep Rock están en oferta hoy.

## Conclusion

La biblioteca está fuerte en Sega de a dos, Dragon Ball, Flash y fiesta de PC; los huecos que valen la pena son PS1
(entero), juegos de historia para dos en PC, Sonic 3 incompleto y, si Fran lo decide, Nintendo. Se bajaron sólo
juegos gratis de distribución legal (código abierto, gratis de sus autores o liberados por su dueño), de la fuente
oficial y con la suma comparada donde existe; los cinco abren. Lo comercial no se baja (R-01): va con precio a la
lista de recomendación, para que Fran decida (R-05). UT2004 espera a la PC por el disco de la notebook.
