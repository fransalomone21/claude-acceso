# Los Sims 3 para Male — Ultimate Collection a un paso, con mods elegibles

**2026-12-12.** Pedido de Fran: «alistá el juego de los Sims 3 que descargué, con todas las expansiones y lo que a
Malena le podría llegar a gustar, hipotetizá, mods de conejos si se puede y de otras cosas que podamos activar o
desactivar, pero que queden bajados». Sesión hija de «Escritorio, descargas y juegos». Máquina: la notebook
(i7-12650H, RTX 4060 Laptop `PCI\VEN_10DE&DEV_28A0`, Windows 11 26200).

Lo que lee Fran está en `C:\Games\Sims 3 - Mods\LEEME.txt`. Esto es lo técnico.

## 1. El instalador (medido, sin correrlo)

| Qué | Cómo se midió | Resultado |
|---|---|---|
| Las 27 partes del rar | tamaños (26 × 1 048 576 076 B + 1 039 032 512 B) | completas |
| Integridad | `7z x` (verifica CRC al extraer) | **Everything is Ok**; un aviso «data after the end of archive» en la parte 1 (76 B de relleno por parte, normal en ElAmigos) |
| Contenido del rar | `7z l` | un ISO de 28 301 969 408 B + `elamigos.jpg` |
| Contenido del ISO | `7z l` | `setup.exe` (Inno Setup 5.5, unicode) + `setup-1..31.bin` |
| Qué instala | `innoextract 1.9 --list` (winget, lee el instalador sin ejecutarlo; los archivos van cifrados, la lista no) | 4603 entradas; ver abajo |

**Expansiones (11/11)**: World Adventures (EP01), Ambitions (EP02), Late Night (EP03), Generations (EP04), Pets
(EP05), Showtime (EP06), Supernatural (EP07), Seasons (EP08), University Life (EP09), Island Paradise (EP10), Into
the Future (EP11). **Accesorios (9/9)**: High-End Loft (SP01), Fast Lane (SP02), Outdoor Living (SP03), Town Life
(SP04), Master Suite (SP05), Katy Perry's Sweet Treats (SP06), Diesel (SP07), 70s 80s & 90s (SP08), Movie (SP09).
Cada una con su `Game\Bin\TS3EPxx.exe`/`TS3SPxx.exe` y su carpeta `app\The Sims 3 <nombre>\`. No falta ninguna.

Además pone en Documentos: `Mods\Resource.cfg` (836 B), `Mods\Packages\Sims 3 Store Updates 001-020/021-040/041-055
v1.4.package` (~5,8 GB, la tienda entera fusionada), `Sims 3 Store Fixes 12-17-2013.package`,
`velocitygrass_nomosaic_1_63.package`, y ~550 lotes de la tienda en `Library\` y `Downloads\`.

**La carpeta de Documentos depende del idioma** (medido en la lista): `es_ES` → `Los Sims 3`; `es_MX`, `en_US` y
casi todos los demás → `The Sims 3`. Los scripts detectan las dos.

**Tamaño instalado** (suma de la lista): ~32,6 GB de juego + ~8 GB en Documentos ≈ 41 GB. Con 54-56 GB libres en C:
(medido hoy) queda justo: el instalador frena con menos de 45 GB y manda a vaciar la cuarentena (los .rar del Sims
y el zip de TLOU PS3, ~57 GB, que la sesión madre ya movió ahí; borrarlos es decisión de Fran, R-02).

El exe del juego base es `app\The Sims 3\Game\Bin\TS3W.exe` (13,8 MB). Eligiendo `C:\Games\The Sims 3` en el
instalador, el Bin queda en `C:\Games\The Sims 3\The Sims 3\Game\Bin` (**probable**: el `{app}` del Inno contiene
las carpetas por pack).

**El instalador lo corre Fran**: es un ejecutable de una fuente no confiable (repack); la sesión no lo ejecuta, ni
al juego.

## 2. Qué hace falta para que ande bien en esta máquina (investigación)

Fuente principal: la guía de Steam «The Sims 3 Performance & Bug Fix Guide 2026»
(steamcommunity.com/sharedfiles/filedetails/?id=1131162350, actualizada hasta el 16/02/2026), cruzada con el
README de S3SS (GitHub) y las páginas de cada mod.

| Problema | Por qué pega acá | Arreglo elegido | Fuente | Grado |
|---|---|---|---|---|
| No arranca en Intel 12.ª-14.ª gen | i7-12650H es Alder Lake | **S3SS** (Sims 3 Settings Setter 1.6.3, julio 2026): su «CPU Thread Optimization» hace de Alder Lake patch, prendido por defecto | README de sims3fiend/Sims3SettingsSetter; guía de Steam, paso 2 | confirmado en la fuente; sin probar acá |
| Pantalla negra / diálogo de mods en Windows 11 25H2 | la notebook es 26200 (25H2) | S3SS «Startup Warning Dialog Fix», prendido por defecto | README de S3SS | probable |
| Tirones, CPU al 100 % | el juego no limita los ticks | Smooth Patch: el de S3SS (Precise, 480) + `ld_SmoothPatch.package` que S3SS recomienda | README de S3SS; MTS 658759 (LazyDuchess, act. 27/01/2026) | confirmado en la fuente |
| Placa desconocida → todo en mínimo | la RTX 4060 es de 2023, el juego de 2009 | `GraphicsCards.sgr`: `card 0x28a0` en el bloque NVIDIA de cada `.sgr` del árbol; `GraphicsRules.sgr`: `seti textureMemory 32` → `1024` | práctica conocida de la comunidad (la guía de Steam la reemplazó en 02/2026 por el spoof de DXVK) | **hipótesis** sobre el texto exacto de los `.sgr` de esta copia: no se pudo leer (van cifrados en el instalador); el script dice si no encuentra el patrón y no toca nada |
| Memoria de video, gráficos que se resetean | DirectX 9 de 32 bits | **DXVK 3.2.1** (`x32\d3d9.dll` + `dxvk.conf` con `d3d9.presentInterval = 1`) | guía de Steam paso 3; github.com/doitsujin/dxvk | confirmado en la fuente |
| La notebook tiene dos placas | Optimus | `HKCU\Software\Microsoft\DirectX\UserGpuPreferences`: `<TS3W.exe> = GpuPreference=2;` | configuración estándar de Windows | confirmado (mecanismo de Windows) |
| Cargar los .asi | — | Ultimate ASI Loader 10.1.2 (`dinput8.dll` de Win32 renombrado a `wininet.dll`) | guía de Steam paso 1 (pide `wininet.dll`); README de S3SS | probable (el nombre lo soporta el loader; sin probar con este exe) |
| Errores de partida, sims trabados | — | NRaas ErrorTrap (por versión), Overwatch, Saver | guía de Steam paso 5 | confirmado en la fuente |
| La versión del ejecutable | repack de 1.67.2, ni Steam ni EA App | **sin core mods** (simler90 y similares exigen la versión exacta; S3SS avisa que Steam, EA App y retail tienen números internos distintos). El ErrorTrap se elige leyendo `skuversion.txt` después de instalar | README de S3SS; guía de Steam | decisión |

**NRaas no se pudo bajar**: nraas.net está detrás de un desafío de Cloudflare (curl → «Just a moment», el
navegador del panel → 403 «verificación en curso»). La sesión no pasa controles anti-robots, y el auto-mode negó
traerlos por el Wayback Machine. Queda para Fran: `despues-de-instalar.ps1` abre las 5 páginas, él aprieta
Download, y el script los toma de Descargas (`NRaas_<Mod>_*.zip`) y los ubica en su categoría.

## 3. Lo de Male (hipótesis de gusto, con fuente)

Lo que se sabe de ella (memoria del proyecto malena): «conejita», lo tierno. Hipótesis: conejos en todas las formas
que el juego admite, y mascotas que no se pierdan. Pocos y buenos (pedido de la madre: «qué la haría sonreír»).

| Mod | Qué hace | Fuente | Requiere |
|---|---|---|---|
| Rabbits as Pets EP Rodents (DR) | la rata, la musaraña y la chinchilla pasan a ser conejos | murfeelee.tumblr.com/post/654001561270435840 (2021), SimFileShare 2540705 | Pets |
| Bunnydogs | 3 perros chicos con look de conejo, sin CC (`.sim`) | MTS 481795 (2012) | Pets |
| Jellybean Bunny | peluche de conejo | MTS 381105 (2009) | base |
| Bunny ears hats for pets | orejitas para gatos y perros (`.sims3pack`) | aroundthesims3.com/clothes/pets_sets_01.shtml | Pets |
| Male bunny slippers hidden | destapa las pantuflas de conejo para varones | MTS 430222 (2011) | base |
| Pets need less space | mascotas que no se traban | MTS 683307 (act. 10/2025) | Pets |
| Happy Pets 0.1.0n | la asistente social no se lleva las mascotas | MTS 701074 (11/2026, beta) | Pets |

Descartados: «TS3_TS2 Year of the Rabbit» (MTS 673758) — se bajó y al leer la descripción era una conversión **al
Sims 2** (SimPE, CEP, «Open for Business»); apartado en `_bajado\_descartado`. Las orejitas de Lilit (tumblr, venta
en Wix) y el «Bunny Set» de RedheadSims (Sims 4): no se pudieron bajar sin cuenta o no son del 3.

## 4. Lo que quedó en el disco

```
C:\Games\_instaladores\Sims 3 Ultimate Collection\   el ISO, Sims3.ico, "Instalar Sims 3.lnk"
C:\Games\Sims 3 - Mods\
  LEEME.txt                       lo que lee Fran
  1 - Instalar Sims 3.lnk         -> scripts\instalar-sims3.ps1
  2 - Despues de instalar.lnk     -> scripts\despues-de-instalar.ps1
  3 - Prender y apagar mods.lnk   -> scripts\mods.ps1
  categorias\1 Motor\Bin          wininet.dll, Sims3SettingsSetter.asi, d3d9.dll, dxvk.conf      (prendida)
  categorias\2 Esenciales\Packages ld_SmoothPatch, nointromaxis, NRaas\ (ErrorTrap, Overwatch, Saver)   (prendida)
  categorias\3 Conejos            Packages (5), SavedSims (3 .sim), Downloads (3 .sims3pack)      (pregunta)
  categorias\4..6                 mascotas, mascotas sin descuido, comodidad (NRaas)               (apagadas)
  _bajado\                        cada descarga tal cual, por mod; _descartado\
  _para-bajar\                    otra carpeta donde dejar los zips de NRaas
```

Fuente de los scripts: `scripts/sims3/` de este proyecto (`armar-biblioteca.ps1` rearma `categorias\` desde
`_bajado\` y copia los scripts con BOM, porque PS 5.1 lee un .ps1 sin BOM como ANSI).

**Cómo prende y apaga** (`comun.ps1`): prender copia la categoría a su destino (`Mods\Packages\_casa\<categoría>`,
`Game\Bin`, `SavedSims`, `Downloads`) y anota cada archivo con su MD5 en `Documentos\<juego>\_casa\<categoría>.txt`;
en el Bin respalda lo que pisa en `Bin\_casa-respaldo\`. Apagar saca sólo lo anotado si el MD5 sigue igual, y
devuelve el respaldo. `Resource.cfg` se reescribe sólo si no lee 4 niveles de subcarpetas (con copia
`.antes-casa`).

## 5. Verificación

- **En seco** (sin el juego): `instalar-sims3.ps1 -Seco`, `despues-de-instalar.ps1 -Seco` y `mods.ps1 -Prender 3,4
  -Seco` dicen qué harían; Documentos\Electronic Arts no se creó (medido: `Test-Path` = False). El seco encontró un
  bug: `-Prender 3,4` por `-File` llegaba como 34; arreglado.
- **En caja aislada** (`probar-sims3.ps1`: juego y Documentos falsos en %TEMP%, biblioteca real): **34 de 34**,
  con dos ciclos de prender/apagar el Motor (vuelve el `d3d9.dll` original por MD5), conejos en sus tres destinos,
  un archivo cambiado a mano que se respeta al apagar, el `.sgr` con la placa dentro del bloque NVIDIA y no en el de
  ATI, idempotencia (la segunda corrida no duplica la placa), y `Resource.cfg`. Tres sabotajes en rojo, cada uno con
  su «llegó».
- **Mutante**: `comun.ps1` sin la devolución del respaldo → la prueba da **ROJO 2 de 34**, justo en «volvió el
  d3d9.dll original» de los dos ciclos.
- **Sin medir** (necesita el juego instalado): que TS3W.exe de este repack cargue el ASI loader y S3SS; el texto
  real de los `.sgr`; que el juego lea `_casa\` con el `Resource.cfg` del repack. Lo mide Fran: el juego arranca,
  la tecla Insert abre S3SS, y `Documentos\<juego>\DeviceConfig.log` nombra la placa con `found: 1, matched: 1`.

## 6. Riesgos

| Riesgo | Disparador observable | Qué se hace |
|---|---|---|
| El juego no arranca con el Motor | se cierra al abrir | `3 - Prender y apagar mods` → apagar 1 (devuelve el Bin original) y probar |
| El `.sgr` de esta copia tiene otra forma | el paso 3 dice «no encontré el bloque NVIDIA» | no toca nada; DXVK sigue ayudando; se mira el archivo |
| Disco | menos de 45 GB libres | el instalador frena; vaciar la cuarentena con el sí de Fran |
| Happy Pets beta | errores con mascotas | viene apagada |
