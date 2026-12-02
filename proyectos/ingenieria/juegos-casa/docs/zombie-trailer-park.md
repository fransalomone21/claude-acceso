# Zombie Trailer Park: qué existe, cómo está hecho y qué perillas tiene

Investigación del 29/11/2026 (sesión de juegos-casa). La pidió Fran mientras jugaba Zombie Trailer Park en la notebook:
ajustarle la dificultad y hacerle mejoras. La versión modificada entra como un juego nuevo en el grupo «versiones» de
`../scripts/era-flash.json`, sin tocar el original.

## 0. Antecedentes

Zombie Trailer Park es un juego Flash de estrategia en tiempo real de 2010: los zombis arrasaron la ciudad y van por
el parque de casas rodantes; se junta plata de la chatarrería, se entrenan unidades (el de la pala, el granjero
enojado, el supervivencialista, el de las bombas de alcohol casero, el predicador) y se gasta el poder «Yee-Haw» en
súper armas. Son 4 niveles; gana el que rompe la base del otro. En la casa está en Flashpoint, en las dos máquinas
(`C:\Flashpoint\Legacy\htdocs\localflash\zombie trailer park.swf`, 4 092 674 bytes, MD5
`07E210D0B30ADCF5E64C9E0276351EBF`).

Lo que Fran pidió buscar (29/11/2026, durante esta sesión): no le interesan las versiones hackeadas «para plata o
vida infinita»; sí «versiones hackeadas o modeadas, o reinventadas que le den vida al juego».

## 1. Alcance

(En el orden de la cátedra de IISE, M18; la forma, de `alcance-como-se-escribe.md`.)

- **Necesidad:** Zombie Trailer Park ya no le presenta a Fran un desafío nuevo.
- **Meta:** que Fran vuelva a encontrar desafío y novedad en Zombie Trailer Park.
- **Objetivo 1:** identificar, con su fuente, cada versión existente del juego y si le da vida.
- **Objetivo 2:** determinar cómo está hecho el juego y el valor de cada parámetro que fija su dificultad.
- **Objetivo 3:** que Fran elija, entre opciones concretas, la dificultad y las mejoras de su versión.
- **Criterios de éxito.** Mínimo: los objetivos 1 y 2 escritos acá, con fuentes. Completo: además, la versión
  elegida por Fran jugable en las dos máquinas, al lado del original.
- **Misión:** una versión propia de Zombie Trailer Park, jugable en la biblioteca de las dos máquinas junto al
  original.
- **Hipótesis:** la planilla de números del juego alcanza para cambiar su dificultad sin reescribirlo; Flashpoint
  abre la versión modificada igual que el original.
- **Restricciones:** el original queda intacto (Fran); nada de versiones de trampa (Fran, 29/11/2026); la sesión no
  ejecuta programas recién bajados ni Flashpoint (el sistema de permisos de la sesión).
- **Autoridad y responsabilidad:** Fran decide la dificultad y las mejoras y prueba el juego en pantalla; la sesión
  investiga, arma la versión y la verifica en el archivo.
- **ConOps.** (1) Fran abre `Escritorio\Juegos\Friv 2010` y la carpeta de versiones modificadas. (2) Doble clic en la
  versión nueva: Flashpoint la abre como el original. (3) Los récords quedan aparte de los del original. No nominal:
  si la versión no abre, el original sigue igual y se vuelve a la copia anterior.

## 2. Cómo se buscó

| Fuente | Qué se le preguntó | Qué dio |
|---|---|---|
| Base de Flashpoint 14.0.3 | título, títulos alternativos, autor, descripción («Yee-Haw»), versiones alternativas, el nombre chino (建筑工大战僵尸) | una sola entrada (Warnockworld, Newgrounds, 5/12/2010), sin versiones alternativas; el nombre chino no está |
| Búsqueda web extendida (3 búsquedas) | autor, versiones hackeadas, secuelas, remakes, Steam, celular | lo de §3 |
| **Búsqueda por imágenes** (Bing Imágenes, 60 resultados con su página de origen) | «Zombie Trailer Park» game | el remake de fan, *Trailer Park Zombies* de Steam, la app de iPhone, portales y videos |
| API de la App Store | la app `id398941864` | la versión de iPhone de Ninja Kiwi |
| API de GitHub | repositorios con «zombie trailer park» y los del autor del remake | 5 repositorios (§3) |
| API de Steam | *Trailer Park Zombies* (3104850) | otro juego, sin relación |
| Wayback Machine (CDX) | el parche de MochiAds del juego | sólo una redirección muerta de 2024 |
| Registros de Flashpoint de la notebook (`CLIFp.log`) | qué pidió el juego cuando Fran lo jugó | el parche de MochiAds dio 404 y el juego anduvo igual |
| El propio archivo del juego, en una copia | cómo está hecho y sus tablas de datos | §4 y §5 |

## 3. Qué existe del juego

| Versión | Qué es | ¿Le da vida? | Fuente |
|---|---|---|---|
| **Web 1.041** (Newgrounds y Ninja Kiwi, dic. 2010) | la que hay en Flashpoint; la hizo Warnockworld (Kaiparasoft Ltd) y la publicó Ninja Kiwi | es el original | Flashpoint; los textos «Zombie Trailer Park 1.041» y «Copyright 2010 Kaiparasoft Ltd» adentro del juego; [Wikigrounds](https://newgrounds.wiki.gg/wiki/Zombie_Trailer_Park) |
| **iPhone y iPad 1.3** (Ninja Kiwi, ene.-oct. 2011, gratis, con Game Center) | el port oficial; sin cambios desde 2011 | no corre en iPhone modernos | [App Store](https://apps.apple.com/us/app/zombie-trailer-park/id398941864) |
| **Prototipo 0.33** | una compilación anterior, con física Box2D, que circula en GitHub (4 657 139 bytes) | curiosidad: es más vieja, no más nueva | [HellOwhatAs](https://github.com/HellOwhatAs/zombie-trailer-park) |
| Port a Android (sep. 2026) | ese prototipo 0.33 metido en un APK con Ruffle | no | [chaofan147-cmyk](https://github.com/chaofan147-cmyk/ZombieTrailerPark-Android) |
| Remake de fan en Unity (2024) | abandonado (último cambio 8/11/2024), con una página de presentación genérica | no se puede jugar | [VladimirDan](https://github.com/VladimirDan/Zombie-Trailer-Park), [página](https://vladimirdan.github.io/ZombieTrailerParkLandingPage/) |
| Remake de fan en Godot (2025) | un esqueleto de 7 KB, abandonado | no | [Parker-Vetter](https://github.com/Parker-Vetter/ZombieTrailerPark) |
| **Ninja Kiwi Archive** (en la PC) | la copia de Ninja Kiwi (`ninjakiwifiles.com/Games/gameswfs/ztp.swf`), ya jugada (récords guardados en el archivo); sin comparar todavía con la 1.041 | a medir | listado de la PC, 29/11/2026 |
| Versiones «hacked» (plata infinita) | portales de juegos hackeados | **descartadas por Fran** | [Hacked Free Games](https://www.hackedfreegames.com/game/1305/zombie-trailer-park), [Hacked Online Games](http://www.hackedonlinegames.com/game/248/zombie-trailer-park) |
| *Trailer Park Zombies* (Steam, Piston Media) | otro juego: un roguelite de disparos estilo *Survivors*, «próximamente», con demo | no es este juego | [Steam](https://store.steampowered.com/app/3104850/Trailer_Park_Zombies/) |

**Corrección (2026-12-02):** hay un remake entero, que la búsqueda del 29/11 no vio:
[**zombie-builders-rebuild**](https://github.com/learner20230724/zombie-builders-rebuild) (learner20230724, creado el
22/10/2026, último cambio el 27/10, 0 estrellas). Rehecho en JavaScript (Canvas 2D, sin Flash): los 4 niveles, las
mismas unidades, zombis y edificios con los valores de §5, versión de escritorio (`ZombieBuilders.exe`) y de
navegador, y **todo editable en JSON y desde adentro del juego** (multiplicadores de tropas, colas de aparición
propias, topes de edificios, poderes). Es justo lo que Fran pedía: un juego para construir encima. No se bajó ni se
corrió: el autor es desconocido y el repo tiene cinco días de vida; decide Fran.

Hasta el 29/11: no hay secuela, remake terminado ni mod que le dé vida al juego: además del original sólo hay trampas (descartadas),
ports viejos y remakes abandonados. **La versión con vida hay que hacerla**, y se puede (§4 y §5).

## 4. Cómo está hecho (medido en una copia, sin ejecutar nada)

1. **Una envoltura MochiCrypt 3.1c** (la de MochiAds, 2010): el archivo de Flashpoint es un cargador de 32 KB con el
   juego cifrado adentro (4 072 620 bytes). El cifrado es RC4 con la clave en los últimos 32 bytes, **sólo sobre los
   primeros 128 KB**, y después zlib. Descifrado, sale un `.swf` válido de 4 402 538 bytes, el largo exacto que
   declara su cabecera (SHA-256 `c71fedde7c3252573eee51aa99b23b7c672d4efb31fda5673876cf7bdb93f563`). La envoltura
   pide además un parche a `games.mochiads.com`, que ya no existe (404 en Flashpoint y en la Wayback Machine); el
   juego anda igual sin él (`CLIFp.log` del 29/11, 16:39).
2. **El juego está escrito en Monkey X** (el lenguaje de Blitz Research que compila a Flash): las clases se llaman
   `bb_Unit`, `bb_Zombie`, `bb_ZTPGame`, `bb_Zomba`. Toda la planilla de datos está en una sola función de arranque,
   como números sueltos: cambiar un número es cambiar el juego.
3. Guarda los récords en el disco (`ZTPBestScores`) y tiene un candado de dominio (`ninjakiwi.com`) que en Flashpoint
   no frena.

**Herramienta.** El plan era decompilar con JPEXS, que necesita Java. Instalar Java lo **frenó el sistema de permisos
de la sesión** y no se esquivó. Lo de arriba y lo de §5 sale de leer el archivo como datos con un lector propio en
Python (las tablas del código y un desensamblador mínimo de AVM2), sin ejecutar nada del juego ni de terceros. Los
lectores están en `../scripts/ztp/`: `sacar-binarios.py` (los bloques de la envoltura), `mochi-descifrar.py` (el
juego adentro), `leer-swf.py` (tablas y textos del código) y `desensamblar.py` (las instrucciones de cada función;
con nombres de función como filtro). Se corren sobre una copia, nunca sobre el archivo de `localflash`.

## 5. Las perillas, con sus valores (versión 1.041)

**Unidades de Fran.** El orden de los campos se leyó del constructor (`bb_Unit.bbUnit_new`): costo, tiempo de armado
(× 50 tics), velocidad, vida, daño, a cuántos pega, edificio que pide, lugar que ocupa.

| Unidad | Costo | Armado | Velocidad | Vida | Daño | Pega a | Pide | Lugar |
|---|---|---|---|---|---|---|---|---|
| Shovel Man (el de la pala) | 50 | 1 | 5 | 50 | 10 | 3 | — | 1 |
| Angry Farmer (granjero enojado) | 200 | 6 | 4 | 100 | 15 | 4 | Farm House | 2 |
| Survivalist (supervivencialista) | 900 | 10 | 15 | 400 | 5 | 2 | Garage | 5 |
| Moonshine Bomber (bombas de alcohol) | 350 | 6 | 4 | 80 | 60 | 10 | Still | 2 |
| Preacher Man (predicador: convierte zombis) | 1500 | 30 | 5 | 100 | 0 | 1 | Chapel | 3 |
| Tu base | — | — | — | **4000** | — | — | — | — |

**Zombis** (el «costo» es lo que gasta la inteligencia de los zombis para mandarlos):

| Zombi | Costo | Armado | Velocidad | Vida | Daño | Pega a |
|---|---|---|---|---|---|---|
| Zombie | 20 | 1 | 3 | 25 | 10 | 1 |
| Jumping Ghoul (el que salta) | 100 | 2 | 6 | 60 | 16 | 1 |
| Fast Zombie | 400 | 2 | 15 | 150 | 20 | 1 |
| Big Fat Zombie (el gordo) | 500 | 4 | 3 | 1000 | 60 | 2 |
| Corpse Thrower (el que tira cadáveres) | 1000 | 5 | 2 | 1500 | 100 | 1 |
| Base zombi | — | — | — | **16000** | — | — |

**Edificios** (`bb_Building.bbBuilding_new`: costo, armado × 100 tics, edificio que pide, máximo): Salvage Yard
(chatarrería: da la plata) 500, 3, —, 5; Trailer 250, 3, —, 15, **cada uno +5 de población**; Farm House 1000, 5,
—, 1; Garage 1500, 5, Farm House, 1; Still (alambique) 1200, 10, Farm House, 1; Chapel 1500, 20, Garage, 1.

**Súper armas** (Yee-Haw para usarlas / espera): Angry Mob 3000 / 5000; Harvester 4000 / 10000; Air Strike 5000 /
10000.

**La dificultad, nivel por nivel** (`bb_Zomba.bbResetGame`): cada uno de los 4 niveles multiplica **la vida y el daño
de los zombis** por 1 / 1,25 / 1,5 / 1,75, y el ritmo de aparición baja 200 por nivel (1000 − 200 × nivel). La plata
arranca en 100, y cada 600 monedas juntadas se cobran 50. Las oleadas de cada nivel son cuatro tablas más
(`bb_leveldata_level1..4`), todavía sin leer en detalle.

## 6. Cómo se armaría la versión modificada (decisión técnica, sin tocar nada todavía)

1. Sobre la copia descifrada, cambiar los números elegidos **sin cambiar el largo de las instrucciones** (un número
   chico sigue chico; los multiplicadores nuevos se agregan a la tabla de constantes). Así no se corre ningún salto
   del código.
2. Volver a cifrarla con el mismo esquema y meterla en **la misma envoltura**, para que corra igual que el original.
3. Guardarla como `zombie trailer park - <nombre>.swf` en `localflash` de las dos máquinas, con su MD5, y sumarla al
   grupo «versiones» de `era-flash.json`. El original queda igual (MD5 de §0).
4. Verificación: el lector propio vuelve a leer las tablas del archivo nuevo y tienen que dar los valores elegidos
   (y el original, los de §5). La prueba en pantalla la hace Fran: la sesión no abre Flashpoint.

## 7. Conclusión

No existe una versión que le dé vida a Zombie Trailer Park: sólo trampas, ports viejos y remakes abandonados. Pero el
juego guarda toda su planilla de números en un solo lugar y la envoltura se pudo abrir, así que una versión propia
(más difícil, con más ejército, con súper armas más seguido, con oleadas distintas) se arma cambiando números, sin
reescribir el juego.

## 8. Lo que decide Fran

**Actualización (29/11/2026, ~18 h):** Fran lo terminó entero en 20 minutos: la dirección es **más difícil**. Antes de
armar, comparar la copia del Ninja Kiwi Archive con la 1.041 (puede ser otra versión).

Fran, 29/11/2026, al ver la investigación: **«dale registra todo que otro dia, haremos avances en construir sobre ese
juego»**. Queda para esa sesión elegir, con él:

- **Dificultad:** más difícil en los 4 niveles (por ejemplo, zombis con 1,5 × vida y daño y aparición un 30 % más
  rápida), un quinto nivel «pesadilla» aparte (multiplicador 2,5), o más fácil.
- **Mejoras:** ejército más grande (cada trailer +10 en vez de +5), súper armas más seguido (menos Yee-Haw y menos
  espera), oleadas más grandes y variadas (los gordos y los que tiran cadáveres antes), base zombi más dura para un
  final más largo (16000 → 32000).
- **Lo técnico de esa sesión:** leer las oleadas (`bb_leveldata_level1..4`) con `../scripts/ztp/desensamblar.py`,
  escribir el parcheador (§6) con su prueba: el lector tiene que dar los valores nuevos en la versión y los de §5 en
  el original.

## 9. La versión «Difícil ×1,5» (2026-12-02)

Fran eligió **Difícil ×1,5**. `../scripts/ztp/parchear.py` la arma desde una copia del original (corta si el MD5 no
es el de §0 o si un byte a pisar no es el esperado):

- vida y daño de los zombis por nivel: 1 / 1,25 / 1,5 / 1,75 → **1,5 / 1,875 / 2,25 / 2,625**;
- aparición: 1000 − 200 × nivel → **700 − 140 × nivel** (un 30 % más seguido).

Ninguna instrucción cambia de largo; los tres decimales nuevos van al final de la tabla del ABC; se vuelve a cifrar
con la misma clave y la misma envoltura. Medido con los lectores: la versión da los valores nuevos, el original los
de §5, y el desensamblado entero difiere sólo en esas 10 instrucciones. Archivo: `localflash`, `zombie trailer park -
dificil.swf` (MD5 `868E6AE31FF2D0CD0E254E65D2F49581`); el original sigue con el MD5 de §0. Acceso: `Friv 2010`,
carpeta «Versiones modificadas», `Zombie Trailer Park - Dificil x1,5.lnk`: `CLIFp run -a
"FPSoftware/Flash/flashplayer_32_sa.exe" -p "http://localflash/zombie trailer park - dificil.swf"`.

- **Notebook:** instalada, sin probar en pantalla (la prueba Fran). Riesgo: el candado de dominio o que `run` no
  levante los servicios de Flashpoint; si no abre, se suma como app adicional de la entrada del juego.
- **PC:** pendiente; el 2026-12-02 no respondía por SSH. Son los mismos dos pasos (copiar y crear el acceso).
