# Diagnóstico de lag de los servers (2026-12-06)

Lo que se usó el 2026-12-06 para encontrar por qué Apretundo se atrasaba 10 s (eran los bichos: 31 Glares, el terror y
los hámsters; resultado en `ESTADO_ACTUAL.md`). Las salidas van a `C:\Users\frans\MinecraftServer\diagnostico\`
(fuera del repo). El kit completo investigado en internet: `docs/23-kit-arma-y-repara.md`.

**Antes de meter jugadores en un mundo real:** dificultad pacífica y nunca el personaje de otro (ese día murió el
caballo de Agus). `medir_quieto.py` ya lo hace solo.

## El orden: de lo barato a lo caro

0. **¿El server corre con prioridad normal?** `prioridad.ps1 8765,<puerto>`: en rojo, se traba cada vez que la note hace otra cosa (por
   ejemplo, abrir el juego). Se mide siempre sobre el server que prende la Casa: una copia prendida a mano no lo tiene y sale sana.

1. **¿Es la red o el server?** Si el log del server dice `Can't keep up! ... Running N ms`, es el server: la red no
   se arregla. La red se mide una vez, desde la PC:
   por SSH a la PC (como en `pc-casa-control`), `ping -n 60 <IP de casa de la note>` y `ping -n 60 <IP ZeroTier de la note>`
   (medido: 3 ms de media por la red de casa y 6 ms por ZeroTier).
2. **¿Qué hace el server cuando se traba?** Flight Recorder de Java, sin consola ni mods:
   `jcmd <pid> JFR.start name=x settings=profile duration=180s filename=C:\Users\frans\MinecraftServer\diagnostico\x.jfr`
   El pid sale de `(Get-NetTCPConnection -LocalPort <puerto> -State Listen).OwningProcess`.
   Para Apretundo, el `jcmd` del Java de Prism; para Vegeta, el del JDK.
3. **¿Qué mod se lo come?** `python jfr_por_mod.py <jfr.exe> <archivo.jfr>` reparte el hilo del server por fase
   (entidades, chunks, red, datapacks, guardado) y por mod. `python jfr_metodo.py <jfr.exe> <archivo.jfr> <paquete>...`
   dice qué método de cada mod. Si ves el tiempo en `ServerFunctionManager`, `python tick_funcs.py <carpeta mods>`
   lista las funciones de datapack que corren en cada tick.
4. **Arreglar y medir igual que antes.** `python medir_quieto.py <etiqueta> 10 <jug1,jug2>` (Apretundo) prende el
   server con consola propia, espera a los jugadores, pone pacífico, mata los Glares, graba JFR, cuenta las trabas
   10 min y devuelve la dificultad. Las órdenes de consola se mandan escribiendo
   `diagnostico\<etiqueta>.orden` (por ejemplo `stop`).

## Los archivos

| Archivo | Para qué | Cómo |
|---|---|---|
| `jfr_por_mod.py` | % del hilo del server por fase y por mod | `python jfr_por_mod.py <jfr.exe> <x.jfr>` |
| `jfr_metodo.py` | qué método de un mod come el tiempo | `python jfr_metodo.py <jfr.exe> <x.jfr> com.faboslav.friendsandfoes` |
| `tick_funcs.py` | funciones de datapack en `#minecraft:tick` y cuántos `@e` recorren | `python tick_funcs.py <carpeta mods>` |
| `medir_mundo.py` | antes/después de **cualquier** mundo (vivo o congelado): jugadores en creativo (la carga es la real y los bichos no atacan), cuenta entidades, JFR, trabas | `python medir_mundo.py vegeta vegeta-x 10 fran,APRETIN1`; órdenes en `diagnostico\<etiqueta>.orden` |
| `jfr_inclusivo.py` | marcos más presentes del hilo del server: sirve en Fabric (nombres `class_XXXX`), donde el reparto por fase no clasifica | `python jfr_inclusivo.py <jfr.exe> <x.jfr>`; en 1.21.4 `class_1948` = aparición de bichos, `class_2991` = funciones de datapack, `class_5574` = entidades |
| `medir_reloj.py` | **el atraso que siente el jugador**: cronometra la respuesta del server con dos clientes, uno viajando por terreno nuevo, y guarda qué hacía el server en cada traba. Da ROJO si el viajero está muerto o no viajó. Sólo sobre una copia | `python medir_reloj.py <copia> <etq> fran APRETIN1 "nuevo:70:8000,-3500,12,0;quietos:8"` |
| `prioridad.ps1` | prioridad de CPU, disco y memoria de la Casa y los servers; `-Normal` la corrige en vivo | `.\prioridad.ps1 8765,25570` |
| `ensayo_dos.py` | **todo de un comando** (NeoForge): copia nueva, mods o mapa de prueba, los dos juegos reales, `medir_reloj.py` y cierre | `python ensayo_dos.py conejito etq --mods c2me-neoforge==<ver>` o `--pregenerar` |
| `preparar_copia.py` | la copia de prueba de un mundo vivo, en el puerto + 12 | `python preparar_copia.py conejito chunky==1.4.23 --rehacer` |
| `abrir_clientes.py` | abre y cierra los juegos reales de la note y la PC contra un puerto | `python abrir_clientes.py conejito 25582 note pc`; `--cerrar` |
| `pregenerar_todo.py` | genera en la copia el mapa de varias dimensiones (con C2ME sólo para eso) | `python pregenerar_todo.py conejito 64 48 minecraft:overworld=3000 ad_astra:moon=500` |
| `instalar_mapa.py` | pone ese mapa en el mundo real, con respaldo; frena si alguien jugó en el medio | `python instalar_mapa.py conejito` |
| `medir_generacion.py` | pedazos de mapa nuevos por segundo, sin jugadores (Chunky), siempre en la misma zona | `python medir_generacion.py <copia> <etq>` |
| `medir_quieto.py` | antes/después con jugadores quietos (Apretundo), en pacífico | arriba, paso 4 |
| `prueba_lag.py` | un jugador en espectador por terreno nuevo (generación) | `python prueba_lag.py <etq> <x0> <z0> <dx> <dz> <min>`; ojo: un salto a terreno sin generar colgó el server 60 s |
| `contar_bichos.py` | entidades guardadas por tipo, en total y cerca de cada jugador; sólo lee el disco, sirve con el server prendido | `python contar_bichos.py <carpeta world>` |
| `jfr_traba.py` | qué hacía el server adentro de una traba contra el resto. Ojo: arrancar JFR en vivo puede trabar el server unos segundos | `python jfr_traba.py <jfr.exe> <x.jfr> HH:MM:SS HH:MM:SS` |
| `medir.ps1` | tráfico de la note por adaptador (Wi-Fi, ZeroTier) cada 10 s + JFR | `.\medir.ps1 -Puerto 25568 -Minutos 10` |
| `cap-pc.ps1` | captura de pantalla de la PC y lo último del log del cliente | se pasa codificado por SSH (ver `pc-casa-control`) |

## Binarios que se usaron (no van al repo)

| Qué | Dónde | Versión / SHA-1 |
|---|---|---|
| spark (Apretundo) | `MinecraftServer\tienda\server\mods\spark-1.10.124-neoforge.jar` | 1.10.124, `9430CC2AB64F` |
| spark (Vegeta) | `MinecraftServer\agus-1.21.4\mods\spark-1.10.121-fabric.jar` | 1.10.121, `DAE3B27664CA` |
| jcmd / jfr | `%APPDATA%\PrismLauncher\java\java-runtime-delta\bin\` (Java 21.0.7) y `C:\Program Files\Java\jdk-21\bin\` | `jfr.exe` `A10E5C8312CC` |
| Chunky (pregenerar) | lo baja `tienda\operar.py pregenerar` de Modrinth | 1.4.23 NeoForge |

spark no da números legibles por la consola de un server que prendió la Casa: la Casa se queda con su entrada.
`spark tps` sí anda con `medir_quieto.py` (consola propia). Por eso el camino principal es JFR.

## Lo que se aprendió

- El «vuelvo a un punto cada 1-2 s» es el server atrasado, no la red: con el arreglo, la parte del hilo del server que
  se iba en red bajó del 10 % al 2 %.
- `operar.py` y la Casa reescriben `user_jvm_args.txt` al prender: un ajuste de Java a mano se pierde.
- Cortar `operar.py pregenerar` matando el proceso mata el java sin guardar: se apaga por la Casa.
- Un bicho que no desaparece solo (el Glare) se acumula: 31 alrededor de los jugadores. Para contarlos,
  `kill @e[type=<id>]` devuelve «Killed N».
