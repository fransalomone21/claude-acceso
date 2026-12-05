# Plan hasta terminar (diseño de la coordinadora, 2026-12-05)

Lo diseña Opus y lo ejecuta tal cual la sesión de Sonnet, a pedido de Fran. El reparto es de Fran (2026-12-05): los
shaders, las pruebas de rendimiento y lo visual son de él. La sesión hace funcionamiento, compatibilidad y el exe.
V3 no va. Se trabaja en incrementos cortos: cada uno deja algo que se nota al jugar, medido y publicado. Después de
cada incremento, dos líneas a la coordinadora: qué cambió y el % semanal. Fran y Joaqui juegan cuando esto termine.

> **Rehecho el 2026-12-05 a la tarde.** Fran: «quiero el ejecutbale terminado con todo lo que te pedi, haces 400
> pruebas y no terminas mas. Disenia y contstrui planifica bien y ve testeando». Desde acá manda la sección **«El exe
> terminado»**, más abajo. Reemplaza los incrementos 2 a 10. El incremento 1 está hecho (`8bc7256`).

## Incremento 1 — un solo dueño de la puesta al día: el exe (L1-03, L1-04, L1-26, L1-50)

**El problema.** Hay dos mecanismos que igualan la instancia al pack y tienen contratos opuestos:
- el comando previo de Prism (`sincronizar.ps1` contra el pack genérico `lista.json`). Lo escriben `crear-instancia.ps1`,
  `comando-previo.ps1`, `preparar-prism.ps1` y `paquete-kevin/instalar-tienda.ps1`; lo exigen `verificar-instancia.ps1`
  y `probar_tienda.py`;
- `PonerAlDia` del exe, contra `/pack/mundo-<id>.json`. `PrepararInstancia` borra el comando previo.

Si se abre Prism directo, gana el viejo y deshace el mundo. Es lo que le pasó a Joaqui el 2026-12-05.

**La decisión.** Un dueño para la lógica y para la línea: el exe. El comando previo no desaparece, porque abrir Prism
directo también tiene que dejar el juego al día (L1-04). Lo que cambia es que delega en el exe. Así hay una sola
implementación (`PonerAlDia`) con dos disparadores: el botón del programa y el comando previo de Prism.
`sincronizar.ps1` deja de usarse para los mundos de la tienda; el archivo no se borra.

**El exe, tres modos nuevos sin ventana** (antes del mutex, como `--al-dia`):
1. `--previo <mundo> <carpeta .minecraft>`: lo corre Prism antes de abrir.
   - Sin Casa: sale **0** y se juega con lo que hay. Sin la note no hay server al que entrar, así que trabar no sirve.
   - Con Casa: `PonerAlDia` y sale 0 o 1. Si sale 1, Prism no abre, y la razón queda en `al-dia.txt`.
   - No se auto-actualiza: los modos sin ventana nunca llaman a `Actualizarme`.
2. `--linea-previo <mundo>`: imprime la línea `PreLaunchCommand=` exacta, ya escapada para el INI de Qt como en
   `comando-previo.ps1` (`\\` y `\"`), con la ruta real del exe (`Application.ExecutablePath`) y `$INST_MC_DIR` de Prism.
   Es la única fuente de la línea: nadie más la arma.
3. `--preparar <mundo>`: corre `PrepararInstancia` sin ventana y sale 0 o 1.
   - Falla si Prism está abierto, como hoy `comando-previo.ps1`.
   - Lee el mundo de `/api/mundos` y la memoria de `lanzador.ini`.

**`PrepararInstancia`:** en vez de borrar el comando previo, deja `OverrideCommands=true` y la línea de
`--linea-previo`. Los mundos congelados siguen como están.

**El programa se cura solo:** al abrirse, con Prism cerrado, recorre las instancias de los mundos vivos de esta
máquina y deja la línea canónica en cada una. Guarda una copia `instance.cfg.antes-<fecha>` sólo si la cambió. El
semáforo suma una línea:
- VERDE: todas las instancias de mundos vivos tienen la línea canónica.
- AVISO: había una línea vieja o faltaba, y el programa la arregló. Nombra la instancia.

**Los scripts dejan de armar la línea:**
- `crear-instancia.ps1`, `comando-previo.ps1`, `preparar-prism.ps1` y `instalar-tienda.ps1` llaman a
  `Minecraft.exe --preparar <mundo>`. `crear-instancia.ps1` pasa a exigir `-Mundo`.
- `instalar-tienda.ps1` deja el exe en la máquina del invitado antes de preparar.
- `verificar-instancia.ps1` compara contra `--linea-previo`: una línea vieja o faltante da ROJO.
- `probar_tienda.py`, en sus líneas 339-362, prueba el contrato nuevo.

**Antes de tocar:** clasificar los 19 archivos de `tienda/` que nombran `PreLaunch`, `sincronizar` o `lista.json`.
- Los que escriben o exigen la línea vieja pasan a la del exe.
- Los que leen `lista.json` para otra cosa (la página, el combo genérico) quedan como están.
- La clasificación va en una tabla corta al final de este archivo.

**Verificación, por el efecto:**
- Prueba funcional, como la haría Prism: sobre una copia de la instancia de Apretundo, sacar un jar del pack y poner
  uno de más. Después, correr la línea que imprime `--linea-previo` con `$INST_MC_DIR` expandido, igual que Prism.
  - Tiene que volver el jar, el de más tiene que ir a `mods_fuera_de_pack` y tiene que salir 0.
- Sabotajes, cada uno con su rojo y por su motivo:
  - (a) la línea vieja escrita a mano: `verificar-instancia.ps1` da ROJO y el semáforo da AVISO. Al abrir el
    programa, la línea queda canónica.
  - (b) `--previo` con otro mundo: el jar no vuelve y la prueba funcional da ROJO.
  - (c) `--previo` sin Casa (puerto cerrado): sale 0 y no toca `mods/`.
- Control positivo: la instancia real de Apretundo en la note y en la PC, con la línea canónica, entra al server. Se
  ve la línea «joined» en el log.
- Medir cuánto tarda el doble paso (el programa pone al día y después Prism corre el comando previo). Si pasa de 5 s,
  el programa le pasa a Prism la variable de entorno `MINECRAFT_CASA_AL_DIA=<mundo>` y `--previo` sale enseguida si
  la ve. Si no pasa de 5 s, se deja así.

**Registro:** una lección con `aprender.py`, sobre cómo se trabajó: «un verificador que exige la línea exacta de un
mecanismo lo congela; cuando aparece un segundo mecanismo para lo mismo, el verificador defiende al viejo». Grupo
`herramientas`, triage `foldeada`.

## El exe terminado (manda sobre todo lo que sigue en este archivo)

**Rehecho por Opus el 2026-12-05 a la noche, en frío** (Fran: «programa el exe y después lo que sí va a tardar quizás es
comprobar la compatibilidad de los mods, para eso investigá»; «cuando lo hayas programado todo en frío, me decís y lo
abro»). Se lee el código, se diseña, se programa y se compila. No se abre Minecraft ni se corren bancos: Fran abre y
prueba. Lo único que se chequea es que compile y la lógica pura que corre en segundos sin el juego. Sin voz (Fran: «eso
del chat de voz no sé qué es»): E4 sale. E6 (base amplia) queda para después: no estaba en el pedido de hoy.

**Lo que ya hace y no se toca:** elegir mundo y jugador y JUGAR, memoria, mundo nuevo, apagar, tienda, carpeta, Prism,
semáforo, Doctor, red sin IP, autoactualización, instancia única y la puesta al día única (`--previo`, `8bc7256`).

### La decisión que ordena todo: la Casa es el único que opera

Cambiar mods, prender, apagar, respaldar y crear mundos corre **adentro del proceso de la Casa** (`tienda.py`). Es el
único que tiene la entrada de los servers que prendió (por ahí se escribe `stop`, `say` y `save-all`: los servers de la
tienda no tienen RCON). La página, el exe y la consola sólo **piden** y miran el avance en `/api/estado`. Así hay una
sola implementación, y cortar al que pide no corta el trabajo.

### E0 — `tienda/operar.py`, la operación que se repite (L1-02, L1-05, L1-06, L1-38, L1-49, L0-10)

`operar.publicar(mundo, cartas | sumar | sacar)`, en la Casa:
1. **¿Cambió?** Resuelve la selección y pasa las barreras 1 y 2 (`armar(..., hasta="jars")`: dependencias, choques,
   lo que declara cada jar). Si los SHA-1 son los de lo publicado, **no prueba nada**: sólo anota las cartas.
2. **Una prueba:** `armar` con las barreras 3 y 4 (server y cliente a la vez). Si falla, el Doctor lee el log del
   server de prueba y, si no nombra a nadie, prueba **las cartas nuevas sueltas** (hasta 4) para nombrar la culpable.
3. **Antes de publicar** (`armar(antes_de_publicar=...)`): si hay gente adentro, `say` por la consola del server y 30 s;
   después apagar. Así el respaldo se hace con el mundo quieto.
4. Respaldo, publicar (lo de `armar`) y **prender esperando hasta 5 min** (en la misma Casa: no hay pedido HTTP que
   se dé por caído).
5. **La PC al día por SSH**, con el exe: `Minecraft.exe --al-dia <mundo> <.minecraft>`; si la PC tiene el juego
   abierto o no tiene la instancia, se dice y se sigue (el comando previo la pone al día al abrir).
6. Una línea de resumen y un log en `MinecraftServer\tienda\operar\`.

Idempotente: correrlo dos veces con lo mismo no prueba ni apaga nada. La página («Confirmar y publicar») y el exe
(«Crear mundo») llaman al mismo `/api/armar`, que ahora corre `operar`. Por consola: `python operar.py publicar
<mundo> [--sumar a,b] [--sacar c] [--sin-pc]` (prende la Casa si hace falta, pide y sigue el avance; Ctrl+C sólo deja
de mirar), `operar.py abrir <mundo> --pc|--note [--cuenta X]` y `operar.py estado`. `probar_sin_publicar.py` queda
como diagnóstico.

### E2 — los mundos se cuidan solos (L1-38, L1-52)

Un cuidador en la Casa, cada minuto, para los mundos **vivos** (los congelados como Vegeta no se tocan):
- **apagado solo:** un server prendido sin nadie adentro (`joined`/`left` del log) durante 20 min se apaga
  (`CASA_APAGAR_VACIO_MIN` lo baja para probar);
- **respaldo diario:** si el server está prendido y no tiene el respaldo de hoy: `save-off`, `save-all flush`, copia,
  `save-on`. Van a `respaldos\<id>\diario-<fecha>` y se guardan los últimos 7. «Volver al de ayer» sigue usando sólo
  los respaldos de antes de un cambio de mods.
- `/api/mundos` suma `ultimo_respaldo`; el semáforo lo muestra para el mundo elegido.

### E3 — Mi estilo (cliente personalizable; L0-20, N-18)

Botón «Mi estilo» en Avanzado: una ventanita con el shader (los del pack del mundo, o «Ninguno») y los packs de
texturas tildables. Se guarda en `estilo.txt` al lado del exe, **por mundo y por jugador** (no toca a nadie más). Se
aplica después de cada puesta al día (JUGAR con el jugador elegido; el comando previo de Prism con el último jugador de
esa máquina): `config\iris.properties` (shader) y la línea `resourcePacks` de `options.txt` (los packs del mundo que
no tildó salen; los demás de la lista quedan). Sin estilo guardado, todo como hoy: la puesta al día no lo pisa.

### E5 — mundos nuevos con concepto (L0-14, L1-28, L1-51)

Los cuatro combos del concepto (`13-concepto-sistema.md` §7: Mega pack, Full Minecrafty, Difícil, Tranqui para Male)
entran a `curado.json` con su **receta**: qué es, qué no tiene y su balance, armados con cartas que ya existen. En
«Mundo nuevo» del exe: nombre, combo (abajo se lee su receta) e ícono (gatito, conejitos, Vegeta). El mundo nace
probado, con su primer respaldo y con el apagado solo del cuidador; el ícono va al registro y a Prism.

### Compatibilidad, por investigación (L0-13, L1-22, L1-23)

`tienda/compat.py` junta las incompatibilidades conocidas de **todo el catálogo**, sin arrancar nada:
- Modrinth: las dependencias `incompatible` de cada versión (un pedido en lote por SHA-1);
- CurseForge: las relaciones «Incompatible» de cada archivo, por huella (murmur2) de los jars del cache; la clave vive
  fuera del repo y no se imprime;
- lo que declara cada jar (`incompatible` en `mods.toml`, `breaks` en Fabric);
- los conflictos clásicos con su fuente (dos cargadores de shaders, Sodium con Embeddium, etc.).

Lo vuelca en `datos/incompatibles.json` (generado). `armar` lo usa como barrera 2 junto con `choques.json`, y la página
lo usa para **no dejar** sumar una carta que choca con el carrito, con el motivo en la carta. La tabla con la fuente de
cada fila: `docs/21-compatibilidad.md`.

### Hecho cuando (lo prueba Fran)

Compilado, publicado por la Casa (las dos máquinas lo bajan al abrir) y el aviso a Fran con qué abrir y qué mirar.

---

*(Lo de abajo es el plan anterior, reemplazado por la sección de arriba. Queda como historia.)*

## Incremento 2 — el banco final de V2, sin FPS

`banco_noche` en las dos máquinas, sin la medición de FPS (es de Fran). Todo en verde salvo lo de Male (la cuenta
`malita:3` y su doble clic), que es de Fran y queda como el único punto abierto de V2. Si algo da rojo, se arregla
dentro de este incremento.

## Incrementos que siguen, en este orden (cada uno con su verificación de `16-producto-v2.md` §6)

3. **Los mundos se cuidan solos** (de S9: el respaldo automático y el apagado solo). Antes de cada publicación y una
   vez por día con el server prendido, un respaldo con rotación. El server se apaga solo después de N minutos vacío,
   con N en el contrato, para liberar los 8 GB de la note. Es lo que protege a Apretundo mientras Fran y Joaqui
   prenden y apagan mods.
   - Sabotaje: borrar el respaldo del día tiene que dar ROJO en el semáforo.
4. **Invitados (S5):** el kit de Kevin con el exe, que entra por ZeroTier con un doble clic y en frío. Se valida en
   una carpeta limpia de la PC que hace de máquina invitada.
5. **Voz (de S8):** Simple Voice Chat entre la note y la PC, con el UDP medido por el banco.
6. **Los combos (S4b), sólo compatibilidad:** los cuatro combos con su receta, publicados y pasados por el banco. La
   calibración de rendimiento de los indicadores (L1-45..48) es de Fran: no va.
7. **El asistente de mundos (S9):** receta, pregeneración y logo. Fran crea un mundo sin la sesión, cronometrado.
8. **La base amplia (S8):** el catálogo generado en 60 s o menos [TBR], con `verificar_cartas.py` en verde.
9. **Mi estilo (S7):** el mecanismo de la capa por jugador, sin curar lo visual. Lo elegido lo valida Fran.
10. **Limpieza y validación (S6):** la fila 3 del `PDP.md`, y al final el aviso «listo para jugar» a Fran. Dice qué
    hacen él y Joaqui: doble clic y elegir el mundo.

**Terminado** = los incrementos 1 a 10 en verde, salvo lo que es de Fran (lo de Male, lo visual y el rendimiento).

## Tabla del incremento 1: los 19 archivos de `tienda/` que nombran `PreLaunch`, `sincronizar` o `lista.json`

Medido con `grep -rlE "PreLaunch|sincronizar|lista\.json" tienda/` (2026-12-05, sin los `.pyc` ni el `.exe`). A = pasa al
exe; B = queda como está.

| Archivo | Qué hace con el nombre | Clase |
|---|---|---|
| `lanzador/Lanzador.cs` | `PrepararInstancia` borra la línea | **A**: la deja canónica; suma `--previo`, `--linea-previo`, `--preparar` y la curación en el semáforo |
| `crear-instancia.ps1` | escribe la línea vieja y corre `sincronizar.ps1` | **A**: llama `--preparar <mundo>`; exige `-Mundo` (la rama `-Version 1.21.4`, otra Casa en :8766, queda como está) |
| `comando-previo.ps1` | escribe la línea vieja | **A**: llama `--preparar <mundo>` |
| `preparar-prism.ps1` | copia `sincronizar.ps1` y arregla la línea con `comando-previo.ps1` | **A**: llama `--preparar`; deja de copiar el sincronizador |
| `paquete-kevin/instalar-tienda.ps1` | llama `crear-instancia.ps1` (y toca `lista.json` sólo para ver si la tienda contesta) | **A**: deja el exe antes de preparar |
| `verificar-instancia.ps1` | exige la línea vieja exacta | **A**: compara contra `--linea-previo` (`-Mundo` obligatorio) |
| `probar_tienda.py` | líneas 339-362: arma la línea vieja y la prueba | **A**: prueba el contrato nuevo; el resto (`lista.json` publicado) queda |
| `LEEME.md` | describe `sincronizar.ps1` como comando previo | **A** (sólo el texto) |
| `sincronizar.ps1` | el sincronizador viejo | **B**: ningún comando previo lo llama más; lo siguen probando `probar_opciones.py` y el banco (`options.txt`) |
| `probar_opciones.py` | prueba `options.txt` con `sincronizar.ps1` | **B** |
| `banco_noche.py`, `banco_pc.ps1` | la instancia de prueba y `options.txt` pasan por `sincronizar.ps1` | **B** en este incremento; **se revisa en el 2** (el banco final tiene que probar el camino real: el exe) |
| `armar.py`, `mundos.py`, `tienda.py` | `lista.json` es la lista publicada y la copia del respaldo | **B** |
| `probar_red.py`, `probar_sin_publicar.py` | leen `lista.json` publicado | **B** |
| `iniciar-server-tienda.bat` | un comentario | **B** |
| `datos/contrato.json` | `PreLaunchCommand` en «_fuera_de_la_casa» (claves de Prism que la Casa no maneja) | **B** |
