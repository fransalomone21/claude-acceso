# Isaac: los mods y de dónde salen (2026-11-29)

Pedido de Fran: «los mods más útiles de herramientas como descripciones, la danza de Isaac con objeto de mayor
calidad, el OH para calidad 3, alguna dimensión nueva, algo sencillo popular, en ambas PC, alguno de planetarios»; y
después: «alguno que haya publicado un pack de mods grande y de ahí sacamos los que vayamos queriendo y los
catalogás».

Juego: *The Binding of Isaac: Repentance+* v1.9.7.14 (repack, sin Steam) en `C:\Games\The Binding of Isaac Rebirth`
de las dos máquinas. Un mod suelto es una carpeta con `metadata.xml` + Lua + recursos, y va en `<juego>\mods\<mod>\`
(documentación oficial de modding: https://wofsauge.github.io/IsaacDocs/rep/tutorials/directories-and-save-files.html).
Un mod se apaga sin borrarlo poniendo un archivo `disable.it` en su carpeta.

## 1. Los mods pedidos, uno por uno

| Pedido | Mod | Dónde se publica | Repentance+ | Pide |
|---|---|---|---|---|
| descripciones | External Item Descriptions (EID), Wofsauge | GitHub releases https://github.com/wofsauge/External-Item-Descriptions/releases (V5.26, 2026-10-27, `external.item.descriptions.zip` 8,9 MB) y Workshop https://steamcommunity.com/sharedfiles/filedetails/?id=836319872 | sí: «compatible with … Repentance+ v1.9.7.17» (notas de V5.26) | nada |
| planetarios | Planetarium Chance [REP+] (Sectimus) | repo del autor https://github.com/Sectimus/isaac-planetarium-chance (`main.lua` + `metadata.xml`, v11.1) y Workshop https://steamcommunity.com/sharedfiles/filedetails/?id=2489006943 | sí (su metadata dice «[REP+]» y trae el arreglo del bug de shaders de 1.9.7.16) | nada |
| la danza con calidad 4 | Specialist Dance for Good Items (Jiftoo) | **sólo Workshop** https://steamcommunity.com/sharedfiles/filedetails/?id=2575911103 | sí según su página | Mod Config Menu (opcional) |
| el «OH» con calidad 3 | POG for Good Items (la base del de la danza: reacción con calidad 3+) | **sólo Workshop** https://steamcommunity.com/sharedfiles/filedetails/?id=2490515687 | dudoso: último cambio 2021, comentarios divididos | Mod Config Menu |
| — alternativa con sonido | Item Pickup Sounds (sonidos «mid» para calidad 2-3) | Workshop https://steamcommunity.com/sharedfiles/filedetails/?id=3002939062 (un resultado lo da por retirado) | sin confirmar | — |
| dimensión nueva | Revelations (pisos Glacier y Tomb), Last Judgement (Mortis), Fiend Folio | Workshop; Revelations tiene un espejo en GitHub sólo para problemas de descarga | sí, pero | **StageAPI**, y REPENTOGON «muy recomendado» / requerido desde el cap. 3 |
| (extra) planetarios con contenido | From the Stars, Zodiac Planetariums | Workshop | From the Stars dice «not yet compatible with Repentance+» | — |

Fuentes de la tabla: las páginas del Workshop citadas, la API de GitHub (releases, README y `metadata.xml` leídos
el 2026-11-29), https://www.nexusmods.com/thebindingofisaacrebirth/mods/62 (Planetarium Chance) y
https://github.com/D00NIK/Specialistabp (port de la danza: su autor avisa que **sólo anda con AB+**, no con
Repentance).

## 2. ¿Un pack grande publicado por alguien?

Buscado en GitHub (`binding of isaac modpack`, `isaac repentance mods collection`), en Nexus Mods
(https://www.nexusmods.com/games/thebindingofisaacrebirth) y en la web general:

- **No hay un pack grande y confiable fuera de Steam.** En GitHub sólo hay colecciones chicas de un autor
  (`illixion/BindingOfIsaacMods`, 10 mods de ajustes) y un gestor de mods, **Bookworm**
  (https://github.com/catinsurance/bookworm), que arma packs pero no los trae.
- Las «colecciones» grandes viven en el Workshop (https://steamcommunity.com/workshop/browse/?section=collections&appid=250900)
  y se bajan con una cuenta de Steam que tenga Isaac.
- Lo que aparece como «pack para no-Steam» está en hosts de archivos o páginas de SEO sin autor: **no se usa**
  (fuente no confiable; además los ejecutables que traen algunos no se corren).
- Bajar del Workshop sin cuenta (SteamCMD anónimo) quedó **frenado por el control de permisos de la sesión**; no se
  insiste por otro camino.

## 3. Cómo se arma la «tienda» igual

El catálogo no depende de dónde salga cada mod: una biblioteca `C:\Games\Isaac-mods\` con cada mod en su carpeta
(como `Minecraft-mods`) y el juego leyendo de `mods\`; prender o apagar un mod es poner o sacar `disable.it`. Lo que
entre (de GitHub hoy, o de una cuenta de Steam con Isaac después) se suma ahí y a la tabla de §1.

## 4. Lo instalado (el catálogo de mods)

| Mod | Versión | Origen | Note | PC |
|---|---|---|---|---|
| External Item Descriptions | V5.26 (`eid-V5.26.zip`, MD5 `3A77F1FB...`) | GitHub releases del autor | `mods\external item descriptions` | ídem |
| Planetarium Chance [REP+] | 11.1 (repo `main`, 2026-08-07) | GitHub del autor | `mods\planetarium chance` | ídem |
| Specialist Dance for Good Items (la danza, calidad 4) | 1.2 (`2575911103_...zip`, MD5 `59F050A4...`) | Workshop, bajado por Fran | `mods\specialistforgooditems` | ídem |
| POG for Good Items (la reacción, calidad 3) | 2.13 (`2490515687_...zip`, MD5 `9FF5D7A6...`) | Workshop, bajado por Fran | `mods\pogforgooditems` | ídem |
| Mod Config Menu Pure (la config de los dos de arriba) | 113 (`2681875787_...zip`, MD5 `CE1B741E...`) | Workshop, bajado por Fran | `mods\!!mod config menu` | ídem |

Revisión de los tres del Workshop (2026-11-29): sólo Lua, imágenes, animaciones y sonido; ningún ejecutable (MCM trae
`release.py`/`release.sh`, herramientas de publicación del autor que el juego no corre); ninguna llamada a
`os.execute`, `io.popen`, `io.open`, `loadstring` ni `package.loadlib`; Defender sin amenazas. Las dos carpetas
`mods\` dan la misma huella MD5 (366 archivos). Relanzar en la PC: `en-pantalla-pc.ps1 -Script relanzar-isaac.ps1
-Copiar relanzar-isaac.ps1` (cierra como la X, nunca mata el juego).

**Medido en la PC (2026-11-29 02:07):** Isaac **ignora** el pedido de cierre de ventana (30 s sin cerrarse); se cerró
forzado con el sí de Fran («forzalo ya») y `relanzar-isaac.ps1 -EsperarCierre` lo abrió solo. El `log.txt` del juego
muestra `LOADED MOD` de los 5 y sus `main.lua` corriendo (EID v5.26, Mod Config Menu v113). El juego avisa «Cannot
continue a game that doesn't have the same modding state»: una partida empezada sin mods no se continúa con mods (el
archivo queda; con los mods apagados se puede seguir).

Biblioteca: `C:\Games\Isaac-mods\` de las dos (fuera del índice de juegos: `no_son_juegos`). Las dos carpetas
`mods\` dan la misma huella MD5 (224 archivos). Lo que Fran baje de otro lado va a
`C:\Games\Isaac-mods\_para-revisar\` de la note: la sesión lo abre, mira que sea sólo Lua y recursos (nada de
`.exe`/`.dll`), lo escanea con Defender y recién ahí lo suma acá.

## Conclusión

Hoy se instalan en las dos máquinas los dos que sus autores publican fuera de Steam: **EID** (release V5.26 de
GitHub) y **Planetarium Chance** (repo del autor, v11.1). La danza, el «OH» (POG) y un piso nuevo **sólo existen en
el Workshop**: para tenerlos hace falta una cuenta de Steam con Isaac (Fran decide si la compra o si ya la tiene);
con las carpetas en mano, se suman a la biblioteca igual que estos. Un piso nuevo además pide StageAPI y,
probablemente, REPENTOGON, que modifica el ejecutable: eso se evalúa aparte.
