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

**Lo que Fran pidió:** pulir Minecraft y su ejecutable. Que ande en las dos PC sin fallas de conexión, IP, mods ni
compatibilidad. Un cliente personalizable (shaders y packs), una base amplia de mods y buena arquitectura. Lo visual y
el rendimiento los maneja él.

**Lo que el exe ya hace (no se toca, salvo un error):** elegir el mundo y el jugador, y JUGAR (el server prende desde
cualquier máquina, se pone al día y abre conectado). También la memoria, el mundo nuevo con un combo, apagar el server
y abrir la tienda, la carpeta y Prism. Más el semáforo, el Doctor del server y del cliente, la red sin IP, la
autoactualización, la instancia única y la puesta al día única (incremento 1). El kit del invitado existe desde V2: se
valida cuando Kevin traiga su note.

**Cómo se prueba de ahora en más.** Cada cosa nueva se prueba una vez, de verdad: se corre en la máquina donde importa,
en 5 minutos o menos, y se mira el efecto. Sin saboteadores, salvo que la pieza misma sea un freno. El banco entero
corre **una sola vez**, al final. Si un arreglo toca algo que ya andaba, se repite sólo la prueba de esa cosa.

**E0 va primero: un solo programa para la operación que se repite.** Fran, 2026-12-05: «es diseniar un buen programa
de python o lo que sea y que funcione siempre y se use siempre el mismo, mas si vamos a realizar 400 veces la misma
operacion».

Lo medido en los 3 mobs: cambiar mods costó tres corridas de pruebas sobre lo mismo (`probar_sin_publicar` de las cartas
solas, `probar_sin_publicar` del combo y las barreras de `armar.py`). A eso se sumaron el server prendido y apagado a
mano, la PC puesta al día a mano, monitores y reintentos (el `prender` de la Casa bloquea más de 30 s y el script lo
daba por caído). Cada paso era un turno de la sesión.

- **`tienda/operar.py publicar <mundo>`**: la única forma de cambiar los mods de un mundo. Hace todo de una vez:
  1. Respaldo del mundo.
  2. **Una sola prueba**: las barreras de `armar.py`. Si fallan, recién ahí corre sola la prueba de las cartas
     nuevas sueltas, para nombrar la culpable, y se detiene con un mensaje claro. Si el pack no cambió contra lo
     publicado, no prueba nada.
  3. Aviso por RCON si hay gente adentro y apagar el server.
  4. Publicar y prender el server, esperando «Done» hasta 5 minutos sin darlo por caído.
  5. Poner al día la PC en silencio por SSH, con el exe.
  6. Una línea de resumen y un log.
  - **Sale 0 o 1. Se corta y se retoma: correrlo dos veces no rompe nada.**
- **El botón «Publicar» de la página de la tienda llama a la misma función.** Fran y Joaqui cambiando cartas, y la
  sesión, usan el mismo camino.
- **`operar.py abrir <mundo> --pc|--note [--cuenta X]`**: abre el juego en segundo plano.
- **`operar.py estado`**: una pantalla con los servers, quién está adentro, el último respaldo, la versión del exe en
  cada máquina y si la PC contesta.
- `probar_sin_publicar.py` queda sólo como herramienta de diagnóstico. No es parte de la rutina.
- **Hecho cuando**: sumar o sacar una carta en Apretundo es **un** comando (o un botón) que termina solo en 10
  minutos o menos, con la PC al día. Se cronometra una vez.
- El respaldo «al publicar» de E2 queda incluido acá. E2 se queda con el diario y el apagado solo.

**Lo que falta, en este orden.** Cada pieza es un commit y un aviso de dos líneas.

| # | Pieza | Qué hace, para Fran | Hecha cuando (una prueba) |
|---|---|---|---|
| E1 | **Cerrar V2** | la cuenta de Male | Fran crea `malita_3` en Prism (note y PC) y Male entra con doble clic: se ve el «joined» — **HECHA 18:14**: la cuenta quedó `malitabonnita` (el server rechaza espacio y «:»), `malitabonnita joined the game` desde la PC, abierta con `abrir_en_pc.py --cuenta malitabonnita` |
| E2 | **Los mundos se cuidan solos** | respaldo antes de cada publicación y uno por día con el server prendido (se guardan los últimos 7); el server se apaga solo a los 20 min vacío; el semáforo muestra la fecha del último respaldo | un respaldo nuevo en disco al publicar; un server vacío que se apaga solo (con el tiempo bajado a 1 min para probar) |
| E3 | **Mi estilo** (cliente personalizable) | en el exe, una sección «Mi estilo»: el shader (de los que trae el pack, o ninguno) y los packs de texturas, tildando; se guarda por máquina y jugador y no toca a los demás; la puesta al día no lo pisa | en la PC se elige otro shader, se abre el juego y ese shader está puesto; en la note sigue el de antes |
| E4 | **Voz** | Simple Voice Chat como carta prendida en Apretundo (server y cliente), con el puerto UDP | la note y la PC conectadas a la voz: lo dice el log del mod en los dos clientes |
| E5 | **Mundos nuevos con concepto** | los cuatro combos con concepto y receta en el «Mundo nuevo» del exe; crear un mundo es elegir el combo, el nombre y un ícono, y nace con respaldo y apagado solo | se crea un mundo de prueba desde el exe y se entra |
| E6 | **Base amplia** | el catálogo de la tienda generado desde Modrinth y CurseForge (mods, shaders, packs) para que Fran elija más; `verificar_cartas.py` en verde | el generador corre en 60 s o menos y la página muestra las cartas nuevas |
| E7 | **Cierre** | limpieza de lo viejo (lo de `B` que ya no se usa queda señalado, no se borra); **el banco entero, una vez**; el aviso «listo para jugar» a Fran con lo que hacen él y Joaqui | banco en verde (salvo lo de Fran) y el aviso enviado |

**Afuera, por el reparto:** V3 (FPS, perfiles de calidad, TPS), la calibración de rendimiento de los indicadores
(L1-45..48) y elegir qué se ve lindo.

**Cuándo frenar y preguntarle a la coordinadora:** si una pieza no cierra contra el código o necesita una decisión de
diseño que no está acá. Lo mecánico se decide solo.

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
