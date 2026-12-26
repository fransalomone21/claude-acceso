# Friv 2010: los juegos Flash y de Facebook — investigación

Versión 2, 29/11/2026. La versión 1, de la misma mañana, se quedó corta (Fran: «siempre que te pido investigación te
quedás corto y es la parte más importante»). Lo que lee Fran está en `friv-2010-LEEME.md`; la lista, en
`../scripts/era-flash.json`.

## 0. Antecedentes

Entre 2008 y 2015 Fran y su hermano jugaban los juegos Flash de los portales (Friv, Armor Games, Kongregate,
Miniclip) y los juegos de Facebook. Adobe dejó de dar soporte a Flash el 31/12/2020 y Facebook cerró sus juegos
Flash; los navegadores ya no los abren. El 29/11/2026 Fran pidió: Panic Attack, Zombudoy, todos los Zombotron, los
Kingdom Rush, «el trailer park», el Plants vs. Zombies de Facebook, Dragon City, «army no sé qué», Galaxy Life y
otros al mismo nivel; una carpeta con nombre de época; el inventario de lo que hay y de lo que tiene que buscar él;
mods, versiones modificadas, niveles, gráficos y dificultades nuevas; todo en la notebook y en la PC, para jugar
también de a varios.

## 1. Alcance

(En el orden de la cátedra de IISE, M18: cada elemento acota al siguiente. La forma, de `alcance-como-se-escribe.md`.)

- **Necesidad:** los juegos Flash y de Facebook con los que crecieron Fran y su hermano dejaron de poder jugarse.
- **Meta:** que Fran y su hermano vuelvan a jugar esos juegos y conozcan sus versiones renovadas.
- **Objetivo 1:** que cada juego nombrado por Fran que exista preservado arranque sin internet en las dos máquinas.
- **Objetivo 2:** que cada juego tenga identificadas, con su fuente, sus versiones modificadas, sus versiones
  oficiales posteriores y su forma de jugarse online hoy.
- **Objetivo 3:** que cada juego que no se consiga quede registrado con su motivo y con lo que Fran puede hacer.
- **Criterios de éxito.** Mínimo: los juegos nombrados que existen, jugables en una máquina. Completo: además en la
  otra máquina, con sus versiones modificadas y el inventario de lo que falta.
- **Misión:** una biblioteca de juegos de esa época, igual en las dos máquinas, que arranca cada juego y cuenta qué
  más existe de él.
- **Hipótesis:** lo que preserva Flashpoint corre como el original; los juegos de un jugador no necesitan servidor;
  los recuerdos de nombres de Fran pueden no coincidir con el título real («Panic Attack», «army no sé qué»).
- **Restricciones:** la sesión no baja copias de juegos que hoy se venden (R-01: el derecho de autor y las reglas
  de la sesión); cada compra lleva el sí de Fran (R-05: Fran); la sesión no ejecuta programas recién bajados (el
  sistema de permisos de la sesión); Flash Player no tiene soporte desde el 31/12/2020 (Adobe); los servidores de
  los juegos de Facebook están cerrados (sus editores).
- **Autoridad y responsabilidad:** Fran decide qué se juega, qué se compra y qué código de terceros se instala; la
  sesión investiga, baja lo preservado, ordena y verifica.
- **ConOps.** (1) Se abre `Escritorio\Juegos\Friv 2010` en cualquiera de las dos máquinas. (2) Se elige la carpeta
  por tipo de juego. (3) Doble clic: Flashpoint abre el juego sin internet. No nominal: un juego que no está
  bajado se baja solo la primera vez (con internet); uno que no existe preservado está en el LEEME con su
  alternativa. (4) Online: los oficiales de Steam (Galaxy Life, SAS 4, Bloons Battles 2) o los servidores
  revividos (§5).

## 2. Cómo se buscó

| Fuente | Qué se le preguntó | Qué cubre |
|---|---|---|
| Base de Flashpoint 14.0.3 (219 394 juegos) | título, título alternativo, serie y notas de cada saga; las versiones alternativas (`additional_app`) de los 55 juegos | lo preservado de la web |
| Tienda de Steam (API `storesearch` y `appdetails`, precios en USD) | cada saga por nombre | las versiones oficiales nuevas |
| GitHub (API y README) | servidores revividos | los proyectos de fans con código |
| Búsqueda web extendida | revivals, mods, versiones de Facebook, lost media | foros, wikis, prensa |
| Wayback Machine (CDX) | archivos `.swf` del PvZ de Facebook | pvzadventures.com y subdominios de popcap.com: 0 |

## 3. Juego por juego

«Flash: sí» = bajado y medido (sha256) en las dos máquinas.

| Juego | Flash | Versiones modificadas (Flashpoint) | Versión oficial nueva (Steam, USD, 29/11/2026) | Online hoy |
|---|---|---|---|---|
| Zombotron 1-3 | sí | 1: vida, armadura y balas infinitas; 2: vida y plata infinitas; versión Miniclip | Zombotron (2019) 14,99; **Re-Boot** (la trilogía rehecha) «próximamente» con demo gratis, completo en itch.io | — |
| Zombudoy 1-3 | sí | — | — | — |
| Kingdom Rush 1 y Frontiers | sí | **1: v1.14b con lo premium desbloqueado** (y v1.072, 1.081, 1.12, 1.13, china); **Frontiers: premium con héroes** | Origins 5,24, Vengeance 9,99, **5 Alliance 10,99**, **6 Genesis 15,99** | — |
| Kingdom Rush: mods de fans | — | **ReBBBorn** (niveles, héroes y torres nuevos), **KRInfinityLevels** (mapas generados), Conquest (conversión total), mod de Origins en Nexus | piden el KR de Steam | — |
| Zombie Trailer Park («el trailer park») | sí (Newgrounds 2010); el de Ninja Kiwi, en el Ninja Kiwi Archive de la PC | — | — | — |
| Plants vs Zombies | sí (la versión web de PopCap) | **en castellano**, con trucos, GameHouse, otros idiomas, versiones de 2009 | **Replanted** 10,99 (cooperativo local en PC); GOTY 4,99 | — |
| PvZ: mods de fans | — | **texturas HD** del GOTY, PvZ Ano Alpha (fusión de plantas), Fun Adventure, HD Ultimate, Malice 9.0, Prophecy (Nexus, ModDB); Fusion e Hybrid sin fuente oficial | piden el GOTY | — |
| PvZ de Facebook (Adventures) | **no existe** | §4 | — | no |
| Dragon City (Facebook) | sí, hackeado para jugar sin internet | — | sigue en el celular | **servidor revivido en desarrollo** (§5) |
| Social Empires | sí, hackeado sin internet (4399) | — | — | — |
| Social Wars | en Flashpoint, pero no guarda progreso: no se sumó | — | — | — |
| Galaxy Life | sólo un minijuego promocional (se sacó: no es el juego) | — | **Galaxy Life, gratis en Steam** | **sí** |
| Army Attack | no existe | — | — | cerrado el 4/11/2016 |
| Strike Force Heroes 1-3 | sí | trucos en los tres; v19 y v20.8s del 3 | **Strike Force Heroes (2023)** 19,99: rehecho, con voces, **cooperativo y PvP online** | **sí** |
| SAS Zombie Assault 3 | sí (y 1-2 en Flashpoint) | — | **SAS 4 gratis** con cooperativo online | **sí: SAS 4; SAS 3 con FlashPrivateServer** |
| Earn to Die 1-4 | sí | — | Earn to Die 2: 4,99 | — |
| Learn to Fly 1-3 | sí | trucos en los tres; v3.51 del 1 | **Learn to Fly 3 gratis** | — |
| Fireboy and Watergirl 1-6 | sí | versiones Miniclip | remakes oficiales **a 0,99 cada uno** (1, 2, 3, Elements, Fairy Tales, and Friends) | — |
| Gun Mayhem 1-3 | sí | 1 y 2: todos los niveles, vidas y balas infinitas | — | — |
| Raze 1-3 | sí | 1 y 2 con trucos; el 2 ya es premium; **el premium del 3 no está en los servidores** (404) | — | — |
| The Last Stand 1-3 | sí | trucos en 1 y 2; Union City ya trae lo premium | **Legacy Collection** 9,99; Aftermath 24,99 | — |
| Cursed Treasure 1-2 | sí | — | Cursed Treasure 2 4,99; Ultimate Edition 8,99 | — |
| Age of War 1-2 | sí | oro y XP infinitos; construir al instante | — | — |
| Stick War | sí | **modo Insane** con recursos infinitos | Stick War: Castle Defence 7,99 | — |
| Boxhead | sí (2Play Rooms, Zombie Wars) | — | BOXHEAD: Immortal 4,99 | — |
| Papa's Pizzeria | sí | versión vieja; «clientes siempre felices» | **Papa's Pizzeria Deluxe** 5,99 (y la saga Deluxe) | — |
| Crush the Castle | sí | todo desbloqueado | Legacy Collection 9,99 | — |
| Sonny 2 | sí | **mod de objetos raros garantizados** | Sonny Legacy Collection 9,99 | — |
| Super Mario 63 | sí | **editor de niveles**; betas 1 y 2 | — | — |
| Doodle God | sí | versión Mochi | 1,19 | — |
| Rebuild | sí | v1.19 | Rebuild 3 14,99 | — |
| Bloons (PC: Ninja Kiwi Archive) | — | — | BTD 6 2,79; **BTD Battles 2 gratis** | **sí: BTD 5 cooperativo y Battles con FlashPrivateServer** |
| «Panic Attack» | **sin identificar** | ninguno de los ~60 «Panic» de Flashpoint se llama así | — | — |

## 4. El Plants vs. Zombies de Facebook

- Fue **Plants vs. Zombies Adventures**: beta cerrada en marzo de 2013, lanzamiento mundial el 20/05/2013, cerrado
  el **12/10/2014**, con borrado de todos los datos. EA lo presentó como la primera adaptación social de PvZ: un
  mapa con caminos, ciudades que defender y vecinos.
  [EA](https://news.ea.com/press-releases/press-releases-details/2013/Plants-vs.-Zombies-Adventures-Launches-Worldwide-on-Facebook/default.aspx),
  [GeekWire](https://www.geekwire.com/2013/plants-zombies-facebook/),
  [CNCNZ](https://forums.cncnz.com/topic/18835-plants-vs-zombies-adventures-is-shutting-down-oct-2014/).
- **No está preservado:** no está en Flashpoint (por título, título alternativo, notas y PopCap: 0), un hilo de
  2016 de vg-resource no encontró copias, un foro de EA lo da por perdido y el soporte de EA se negó a darlo.
  [vg-resource](https://archive.vg-resource.com/thread-29235.html),
  [foro EA](https://forums.ea.com/discussions/plants-vs-zombies-franchise-en/pvz-adventures/10385446).
- **Corrección (2026-12-02): el cliente SÍ está en la Wayback**, en otro dominio que el buscado antes
  (`ecl.popcapsf.com/facebook/pvzadventures/`, pista de la wiki de lost media en castellano). Hay dos versiones,
  bajadas y medidas: `GameClient.0b73f503...swf` (934 407 bytes, marzo de 2014) y `GameClient.164a556f...swf`
  (910 790 bytes); el MD5 de cada una coincide con el que PopCap le puso en el nombre, así que son las originales.
  Están en `C:\Games\_indice\pvz-adventures\` de la notebook. **Solas no arrancan**: el cliente es sólo el código
  (LZMA, 2,2 MB descomprimido) y le pide todo a un servidor AMFPHP de PopCap (`LoadService.load`, partidas,
  `gameTemplates/SavedGameStateTemplates.xml`) y los dibujos a otros archivos. De todo `popcapsf.com` la Wayback
  guardó 22 direcciones: los dos clientes, la portada, `about.php` y fichas de Open Graph; ningún dibujo, plantilla
  ni respuesta del servidor. Para jugarlo habría que escribir un servidor falso e inventar las plantillas: es un
  proyecto de revival, no una instalación.
- **Barrido de la data vital (2026-12-02, segunda vuelta):**
  - Los dibujos y el contenido vivían en un depósito de Amazon, `s3.amazonaws.com/popcapsf/facebook/pvzadventures/`
    (sale de la página `about.php` guardada). Hoy el depósito **no existe** (`NoSuchBucket`) y la Wayback no guardó
    **ningún** archivo de ahí: cero por prefijo y por subdominio. El índice sí andaba: el mismo pedido, sobre
    `ecl.popcapsf.com`, devolvió los dos clientes. Tampoco guardó el logo, que la página nombraba.
  - El servidor (`pvza-production.popcapsf.com`): sólo la portada, `about.php` y cinco fichas de Open Graph; ninguna
    respuesta del servidor AMFPHP. `ecs.popcapsf.com`: sólo dos errores 403.
  - Las direcciones del contenido no están adentro del cliente: se las pasaba la página al arrancar.
  - **Servidores hechos: ninguno.** GitHub (pvz adventures, pvzadventures): sólo remakes del PvZ de siempre y un
    proyecto escolar brasileño. En el foro de EA, alguien dice que armaría un servidor propio si tuviera los
    `.swf`, que cree perdidos (y no lo están). Hay un video titulado «Adventures REBORN», que es PvZ Road Trip.
    En Internet Archive: una wiki rusa «PvZ Adventures it's BACK!» de 09/2026, vacía (dos páginas, una captura de
    100 × 118), un volcado de la wiki de Miraheze y una guía de 2013.
  - **Conclusión:** de la data vital quedó sólo el código del cliente, y lo tenemos. Los dibujos, sonidos,
    plantillas y el servidor no están en ningún archivo público encontrado. Lo que queda es un fangame (Road Trip)
    o un revival desde cero que reconstruya los dibujos.
  - **Hilo de Reddit (Fran, 2026-12-02), leído desde la Wayback (Reddit bloquea a la sesión):** «If you have the
    cache data for PvZ Adventures», de hace unos 5 meses. Es un grupo de restauración, el de «PvZ3 + Mini programs»,
    que hoy junta gente en [este Discord](https://discord.gg/UTkJ5zE6wX); el link viejo era
    `discord.gg/7XWuevvXFn`. Tienen el mismo cliente que nosotros y le piden a la gente la **caché del navegador**
    de computadoras viejas donde se jugó (dibujos, sonidos), con
    [la guía de Flashpoint](https://flashpointarchive.org/datahub/Recovering_Files_from_Browser_Cache). Pistas
    del hilo: el Discord de PitchingAce88 (`discord.com/invite/bbv5YNY`, jugaba en su momento) y alguien que dice
    tener caché en los comentarios del [tráiler](https://www.youtube.com/watch?v=75m1oEdh_Vc). Hubo un troll que
    hizo perder tiempo, y el servidor de Road Trip en castellano dijo que la caché no les servía. Hace 1 mes y hace
    26 días preguntaron «¿ya se puede jugar?» y nadie contestó: **sigue sin poder jugarse**.
  - **Remakes jugables (YouTube + Game Jolt, 2026-12-02).** Fran no tiene la compu vieja, así que la caché queda
    descartada. Lo que se puede jugar hoy:

    | Remake | Equipo | Estado | Descarga | Fuente |
    |---|---|---|---|---|
    | **PvZ World Tour** (el mejor) | TeamRoadTrip, 1143 seguidores | v0.35.0, 02/04/2026; SylviaYSI: «remakes Adventures, REALLY good» (22 mil vistas) | Windows, zip de 380 MB; Android, APK de 446 MB | [Game Jolt](https://gamejolt.com/games/PvZ-World-Tour/808663), [video](https://www.youtube.com/watch?v=pFqBP_0R7mw) |
    | PvZ Road Trip | TeamRoadTrip, 5253 seguidores | v0.1.2 de 2022, parado | Windows, zip de 106 MB | [Game Jolt](https://gamejolt.com/games/PvZ-Road-Trip/533116) |
    | PvzA Project | rik2, 3 seguidores | demo 2, del 30/11/2026 | Windows, exe de 147 MB | [Game Jolt](https://gamejolt.com/games/Pvzaproject/1105597), [video](https://www.youtube.com/watch?v=vluHvE4vqyM) |
    | **PvZ: Adventurez** (segundo) | AGGStudios, 90 seguidores | v0.3.0, último cambio 08/11/2026; «fan re-imagining» de Adventures | zip de 277 MB | [Game Jolt](https://gamejolt.com/games/adventurez/808151) |
    | PvZ Adventure 0.1.0 | uno solo, 1 seguidor | 2024, rar de 20 MB | — | Game Jolt 871150 |
    | Fangame de Enxo318 | uno solo | alpha 2.0, 08/2026 | por su Discord | [video](https://www.youtube.com/watch?v=vGe9yAPTfDU) |

    **Instalado (2026-12-02):** Fran bajó World Tour; el zip pesa lo mismo que declara Game Jolt (380 195 347
    bytes). Quedó en `C:\Games\PvZ-World-Tour`, con su acceso en `Friv 2010\Facebook - versiones sin
    internet\PvZ Adventures - World Tour (remake).lnk`. Sin abrir: lo abre Fran. Es una beta (0.35) que recrea el
    juego, no el original: no es «mejor» que Adventures, es lo único jugable que hay de él.
    Tercera vuelta (2026-12-02): en Game Jolt, buscando «pvz adventures», «plants vs zombies adventures» y
    «pvza», apareció Adventurez. En itch.io sólo hay otros fangames que usan la palabra «adventure» (Last
    Adventure, Adventure Time 2, A World-Class Adventure), ninguno de Adventures. ModDB: nada. Bilibili niega la
    búsqueda a la sesión, así que lo chino quedó sin mirar.
    **Cuarta vuelta (2026-12-02, «lo quiero como sea»):**
    - **Por qué no aparecen los dibujos:** el cliente recibe al arrancar `staticClientBaseURL` y `serverBaseURL`;
      adentro no hay ninguna dirección fija. La página de arranque guardada en la Wayback (`pvza-production`, 9
      capturas de 2013-2014, unos 535 bytes cada una) sólo redirige al inicio de sesión de Facebook (app
      `472659226122203`). El robot nunca entró al juego, así que nunca pidió los dibujos.
    - **Archivos y foros:** archive.today no devolvió nada (o no hay, o bloquea a la sesión). Spriters Resource,
      Flashpoint (búsqueda web), dumps en Mega/MediaFire/Drive, torrents, rutracker, VK, 4chan/archived.moe,
      ripper.store, foros chinos y novedades de 2025-2026: ninguno tiene archivos de Adventures. El foro de EA
      sólo trae pedidos de que vuelva.
    - **GitHub, por código** (`gh search code`): `popcapsf`, `pvza-production`, `staticClientBaseURL` y el hash
      del cliente sólo aparecen en listas de dominios y en este repo. `pvzadventures` aparece en
      [PvZCubed](https://github.com/GrassyDev/PvZCubed), un mod de Minecraft con plantas de Adventures redibujadas.
      Repositorios: ningún servidor ni volcado.
    - **Conclusión:** el original no está en ningún lugar público. Sólo podría volver si alguien que lo jugó
      tiene la caché en una compu vieja, y eso es lo que busca el Discord de restauración.
    El «PVZ ADVENTURES CACHE FOUND?!» de Carter Gaming es una broma del Día de los Inocentes de 2025. Discords:
    [inglés](https://discord.gg/SsF4dXyp8p) y
    [castellano](https://discord.gg/pvz-road-trip-server-espanol-737417832903606272).
  [foro EA](https://forums.ea.com/discussions/plants-vs-zombies-franchise-en/pvz-adventures/10385446),
  [video](https://www.youtube.com/watch?v=As6ZrgRYFdc), [wiki rusa](https://pvz-adventures-its-back.fandom.com/ru/).
  [lost media](https://lostmedia.fandom.com/es/wiki/Plants_vs._Zombies_Adventures_(videojuego_inaccesible_de_Facebook;_2013)),
  [cliente en la Wayback](https://web.archive.org/web/20140323080950/https://ecl.popcapsf.com/facebook/pvzadventures/GameClient.0b73f50325ce0b41821b2195293f8e1a.swf).
- Lo más cercano: **PvZ Road Trip** (fangame que lo recrea, Game Jolt) y **Plot & Rot** (fangame en desarrollo,
  itch.io). [Road Trip](https://gamejolt.com/games/PvZ-Road-Trip/533116),
  [Plot & Rot](https://cryptbuild.itch.io/plants-vs-zombies-plot-rot).
- Otras versiones «distintas» que pueden ser la que recuerda Fran, todas en Flashpoint: **PvZ Online** de Tencent
  (china, sólo el tutorial sin hackear), **Plants vs. Zombies 2** de xpadian (Flash) y decenas de versiones chinas
  de 4399 (tanque, voladora, «Dave loco acelerado difícil»).
- **Falta saber cuál es**: si Fran recuerda un mapa con caminos y vecinos, es Adventures (perdido); si era el PvZ
  de siempre adentro de una página, es el que ya está (la versión web de PopCap, ahora también en castellano).

## 5. Online y de a varios, hoy

- **FlashPrivateServer** (GlennnM, v5.2.1 del 15/11/2026, activo): rehízo desde cero los servidores que Ninja Kiwi
  apagó el 29/04/2022: **SAS 3 y SAS 4 cooperativo, BTD 5 cooperativo y desafíos, BTD Battles, Bloons Monkey City y
  Countersnipe**, con guardado. Se instala reemplazando `resources\app.asar` del Ninja Kiwi Archive (la PC lo tiene).
  Código de un tercero: la sesión no lo instala, decide Fran. [GitHub](https://github.com/GlennnM/FlashPrivateServer).
- **Dragon City Legacy Server** (DC-Highs, Rust, activo en octubre de 2026, sin estrellas): servidor del Dragon City
  Flash original con cuentas, amigos y vecinos y cría andando (60 de 104 comandos); corre en Docker y se juega en el
  navegador con Ruffle. No trae los archivos del juego: los del paquete de Flashpoint (361 MB, ya bajados) podrían
  servir. Es un spike: levantarlo en la PC y entrar desde la note.
  [GitHub](https://github.com/DC-Highs/dc-legacy-private-server-rs).
- **Empires & Allies** (Facebook, Zynga) tiene revival sin internet de AcidCaos. **Social Empires, Pet Society,
  Restaurant City, Ninja Saga**: sin revival confiable encontrado.
  [Raise the Empires](https://www.github.com/AcidCaos/raisetheempires).
- **Oficiales, online y gratis en Steam**: Galaxy Life, SAS: Zombie Assault 4 (cooperativo), Bloons TD Battles 2
  (PvP), Learn to Fly 3.

## 6. Conclusion

Todo lo nombrado por Fran que existe preservado está bajado en las dos máquinas, con 15 versiones modificadas
(premium, trucos, castellano, editor de niveles, modo Insane): 71 entradas en 7 carpetas. Lo que renueva de verdad
son las versiones oficiales nuevas (Kingdom Rush 5 y 6, Strike Force Heroes 2023, PvZ Replanted, las Legacy
Collection, los Fireboy a USD 0,99) y los mods de PC de Kingdom Rush y PvZ, que piden el juego de Steam. Lo online
de Facebook murió salvo Galaxy Life; lo online de Ninja Kiwi vive con FlashPrivateServer, y Dragon City tiene un
servidor revivido en desarrollo. Decisiones de Fran: qué comprar, si se instala FlashPrivateServer, si se hace el
spike de Dragon City online y de qué se trataba «Panic Attack».

## 7. Cómo se bajan sin el launcher (lo técnico)

El paquete de cada juego es `<gameId>-<ms de dateAdded>.zip` en `gameDataSources` (medido: 200 con el tamaño
exacto; con 1 ms más, 404). `scripts/era-flash.py bajar` lo baja, compara el sha256 de la base y marca
`presentOnDisk` como el launcher; los juegos «legacy» y las versiones alternativas que no vienen en el paquete bajan
su `.swf` del htdocs en línea de `Server/proxySettings.json`. Los accesos abren por CLIFp (`play -i <id del juego o
de su versión>`). La sesión no ejecuta Flashpoint ni CLIFp (el clasificador de permisos frena correr programas
recién bajados): los abre Fran; el 29/11 abrió uno y anduvo.

#### Quinta vuelta: Discord con la cuenta de Fran (2026-12-02)

Server «The Jolly Spirit, Inc.» (1945 miembros, revival de juegos de Facebook; hilo propio de PvZ Adventures en #game-search). Búsquedas «adventures» (202 resultados) y «cache» (367):

- El hilo de PvZA (oct-nov 2026) sigue en «¿es causa perdida?»: nadie publicó assets; se habla de contactar a los artistas y de remakes (PvzA Project).
- La guía del server (#guides, 28/10/26) dice que los archivos de PVZA llevan **un hash único en el nombre**, imposible de adivinar: sin una lista de esos nombres el juego queda «prácticamente perdido», y la única salida es la caché de navegador de alguien que lo jugó.
- 8/11/26 otro usuario con el disco viejo pidió lo mismo; le recomendaron Decache (sindexmon.github.io/decache) y la guía de Flashpoint para recuperar caché. Sin resultado publicado.

Conclusión (confirmado por la comunidad que lo busca): el original no se consigue hoy. Si aparece un disco viejo de alguien que lo jugó, se corre Decache sobre él.

## 8. El megapack de a dos (2026-12-03)

Fran: «prepara mas juegos de a dos [...] capaz podes conseguir megapacks, y descargalos sin preguntar, ordena todo
bien». El megapack no hace falta buscarlo afuera: **es la base de Flashpoint**. Medido en `Data/flashpoint.sqlite`
de la note (Flashpoint 14.0.3 Infinity): 2.202 juegos Flash/HTML5 de la biblioteca arcade, no extremos ni rotos,
con `playMode` Multiplayer o Cooperative (de 186.000). El filtro de `scripts/era-flash-dos.py` deja los que tienen
alguna etiqueta de acción, peleas, plataformas, deportes, carreras, tiros o arcade y saca los de ta-te-ti, ajedrez y
juegos de mesa, preguntas, educativos, solo mouse, Unity WebGL y online muerto: **1.390 juegos (8,0 GB)**, sin
repetir el mismo título en Flash y HTML5. Van a `era-flash.json` con seis grupos nuevos, subcarpetas de «De a dos en
el mismo teclado»: deportes 207, carreras 54, peleas 248, tiros 155, plataformas 391, arcade 335.

- **No se probaron uno por uno** (estado: sin probar). La etiqueta Multiplayer de Flashpoint la pone el curador:
  algunos pueden ser de turnos o tener el modo de dos escondido.
- **La note** baja los de hasta 15 MB (1.289; ~3,9 GB): los 101 más pesados se bajan solos la primera vez que se
  abren (CLIFp). **La PC** baja todos.
- **El servidor tarda ~10 s en contestar cada pedido** (`curl -I`: 12 s por IPv4, 3 s por IPv6, 2026-12-03): de a
  uno, 1.390 juegos eran horas. `era-flash.py bajar --hilos 12` e `iconos` bajan de a 12.
- Algunos dan 404 en el servidor (p. ej. «Fart King Brother 2»): quedan con su acceso y se bajan si el archivo vuelve.

## 9. Angry Birds, tirar la base del otro y Bad Piggies (2026-12-24, pedido de Fran)

56 juegos nuevos y 7 cambiados de grupo, en tres grupos: `dos-base` (13), `angry` (37) y `construir` (13). Fuente: la
base de Flashpoint, por título, etiquetas y descripción, y dos búsquedas web.

- **Avatar Fortress Fight 1 y 2 figuran como «Single Player» en Flashpoint y son de a dos**: el `.swf` trae «Two Player
  Versus Battle» y «Player 2 choose your fortress» (leído adentro; sin jugar). La etiqueta del curador falla también
  por omisión: el megapack de §8 se los había perdido.
- **Bad Piggies de Rovio** (el de armar vehículos) no está en Flashpoint. Lo más parecido es el clon chino
  `BadPiggiesOnline 2018`; «Bad Piggies Build» es el de Facebook, de armar niveles, y va parcial (la tienda no anda).
- **Cargadores:** Sieger 2, Sieger Rebuilt, Siege Hero Pirate y Fantastic Contraption 1 bajan como una página de ~2 KB
  que pide el juego aparte, y `medir` los da OK igual. En la note se bajó la segunda pieza. A Fantastic Contraption 1
  le falta además `i.adultswim.com/swfobject.js` (404): `probable` que no abra. A Crush the Castle Adventures le
  falta `CTC3_SoundMusic.swf` (404): puede ir sin música.
- **Afuera de Flash:** Hedgewars (ya instalado) tiene modo de fuertes. Principia (código abierto) es lo más parecido a
  Bad Piggies en PC; no se instaló.
- Ninguno se abrió: estado «sin probar».

## 10. Los más jugados, primero (2026-12-24, Fran: «son bastante feos los que pusiste»)

- **Cómo se ordena:** en `era-flash.json`, `"puesto": n` pone el número adelante del acceso en su carpeta y `"tambien":
  {grupo: n}` lo repite en otra carpeta: `dos-top` («00 - LOS MÁS JUGADOS»), `dos-stick`. `indice.py` arma los nombres.
- **Con qué se eligió:** las listas de dos jugadores de [Miniplay](https://www.miniplay.com/2-players-games) y de
  [Y8](https://www.y8.com/tags/2_players?sort=plays), leídas el 2026-12-24, y la captura de Flashpoint de unos 200
  candidatos, miradas en láminas. Ningún portal publica conteos históricos: el orden fino es criterio de la sesión.
- **15 sumados** que el megapack no tenía, casi todos mal etiquetados como de un jugador: Bomb It 2 a 4, Money Movers 1 a
  3, Sports Heads (básquet, hockey, vóley), Rooftop Snipers, Getaway Shootout, House of Hazards, Tube Jumpers, Basket
  Random, Squid Fighter.
- **No están en Flashpoint:** Bad Ice Cream (los tres) y Dragon Ball Z Devolution, que están entre los más jugados.
- **Defecto arreglado:** los ocho juegos con `"solo": "note"` (Fireboy 1 a 4 entre ellos) no aparecían en la note:
  `indice.py` comparaba «note» con el nombre de Windows («MSI»). Ahora, si no lo sabe traducir, corta.

## 11. Stickman y los de a dos que faltaban (2026-12-24)

- **Método:** se cruzaron por título los rankings de Y8 (dos jugadores y stick, ordenados por partidas), Miniplay (dos
  jugadores, stick), Kongregate, [Flash Legacy](https://www.flashlegacy.com/games/stickman-games/) y twoplayergames.org con
  toda la base de Flashpoint, sin filtrar por su etiqueta de modo. El megapack de §8 filtraba por `playMode`, y ahí se perdía
  lo mejor: Stick Figure Badminton, Puppet Soccer, Basketball Legends, G-Switch 2 y 3, Dragon Fist figuran «Single Player».
- **134 sumados:** 64 stickman (grupo `stickman`) y 70 de a dos, 18 de ellos de autos 3D.
- **Modo de dos:** leído adentro del `.swf` (textos como «player2»). Quedaron afuera por no mostrarlo Foosball, Head Action
  Soccer, Hot Blood Boxing, Minecraft Badminton, Cute y Kirby Bomberman, Comic Stars Fighting; y Superfighters Ultimate da 404.
  Entraron sin poder leerlo, por figurar en esos rankings o en la etiqueta: GunBlood, Anime Battle 4, Crazy Zombie, Contra Twins,
  Red and Blue Huggy y los HTML5.
- Ninguno se abrió.

## 12. La limpieza: sólo lo popular (2026-12-24)

Fran: «borra todos los juegos feos y antiguos, solo deja los populares de juegos friv y páginas populares, ordena todo».

- **Quedan 447 de 1.736.** Salieron 1.289: casi todo el megapack de §8 (elegido por etiqueta, sin mirar ninguno).
- **Con qué se eligió:** evidencia de popularidad (la lista vigente de [friv.com](https://www.friv.com/), 921 juegos leídos de
  su portada; Y8 y Miniplay por ranking; Kongregate, Flash Legacy, twoplayergames.org y juegosfriv2015.com) **y** la captura.
  Unos pocos sin evidencia por título quedaron por ser de una saga popular o por verse bien (Avatar Fortress Fight, One Piece,
  los Mario & Luigi). Lo que Fran pidió por su nombre (tower defense, zombies, rol, tiburones, bartender) no se tocó.
- **Orden:** carpetas numeradas 01 a 14, y adentro de las de a dos 00 a 08; cada juego lleva su puesto.
- **No se borró: se apartó** (R-02) en `C:\Games\_deshacer\friv-1224` de la note, 6,96 GB, con `scripts/friv-retirar.py`.
  Probado: `deshacer` devolvió los 2.565 archivos idénticos y la lista vieja volvió a medir 1724 de 1736. La lista vieja es
  `git show d5af21f8:proyectos/ingenieria/juegos-casa/scripts/era-flash.json`. **Borrada el 2026-12-24** con su sí
  («Borralos»), por él: medido que la carpeta no existe, C: de 101,0 a 107,4 GB libres, 447 de 447 en disco. Para recuperar un
  juego: su línea de la lista vieja a `era-flash.json` y `era-flash.py bajar`.
- **La PC tiene su propia lista desde el 2026-12-26** (`scripts/era-flash-pc.json`, la del 6/12): regenerar su índice no la cambia.
  Para pasarla a esta forma: `flashpoint_lista`, los `sub` y el `leeme` de `friv-2010` en `catalogo.json`, y `friv-pc.ps1`.

## 13. Los clásicos de Friv: lo que faltaba de verdad (2026-12-24)

Fran, con una captura de *The Right Mix*: «el juego del bartender no es el que quería, este era; fijate de que los juegos sean
de esa era y de ese calibre [...] asegurate de que sí o sí estén los más conocidos», «muchas fuentes y foros».

- **El error:** las listas de §10 a §12 salieron de rankings de HOY (Y8, Miniplay) y de la etiqueta de Flashpoint. Cruzada contra
  los menús reales de Friv, la biblioteca tenía **24 de 1.330** juegos. Se eligió por popularidad actual, no por la época.
- **Fuentes nuevas, y cómo se leen:**

  | Fuente | Qué dio |
  |---|---|
  | [Menú viejo oficial](https://www.friv.com/old/) (`frivMenuPhoenix.swf`) | 348 juegos: los nombres están en el pool de cadenas del Flash |
  | Wayback, `friv.com/menu.swf` de 2009 | 108 juegos, el menú real de esa fecha |
  | [mylegend.games](https://mylegend.games/) (proyecto de fans) | un menú por año, 2007 y 2009 a 2019: cuántos años estuvo cada juego |
  | Listas de «mejores Flash»: [TechCult](https://techcult.com/the-150-best-online-flash-games/), [TheTopTens](https://www.thetoptens.com/games/top-ten-flash-games/), [TheGamer](https://www.thegamer.com/best-flash-games-ever-made/), [TechPlayGuide](https://techplayguide.com/best-flash-games-of-all-time/), [Ant Games](https://ant.games/blog/lists/best-flash-games/), [Digidang](https://www.digidang.com/en/blog/best-flash-games) | los de Miniclip, Armor Games, Kongregate y Newgrounds |
  | Foros de Steam: [en castellano](https://steamcommunity.com/discussions/forum/29/3833171151470911527), [en inglés](https://steamcommunity.com/discussions/forum/12/3115897635596363419) | *Haunt the House* («el fantasmita en una mansión») y *Mix a Monster* («mezclar cosas y te salían monstruos») |

  Reddit no deja leer a la sesión: no se usó. Los menús de cada año de mylegend.games son casi iguales entre 2009 y 2015: sirven
  para saber qué estuvo, no el año exacto.
- **Sumados 183 y 20 enlaces.** Grupo `fc-*`, carpeta «00 - CLÁSICOS DE FRIV». Los enlaces (`"enlaces"` en `era-flash.json`) son
  páginas oficiales de friv.com para lo que Flashpoint no tiene: Nitrome (Bad Ice Cream, Twin Shot, Icebreaker) y otros.
- **Afuera:** Papa's Burgeria y Pastaria (**Defender apartó los dos paquetes**, `Trojan:JS/Redirector.ATKB!AMTB`, 24/12 21:45; no se
  forzó: Burgeria va por enlace), Super Drift 3D (le faltan las pistas) y Baseball (era una publicidad).
- **De a dos:** se reordenó. Primero lo hecho en Flash, al final lo hecho en HTML5: `releaseDate` de Flashpoint no sirve para la época
  (Stick Figure Badminton figura 2018).
- Ninguno se abrió. Uphill Rush 2 y 4 eran cargadores: se bajó la segunda pieza.
