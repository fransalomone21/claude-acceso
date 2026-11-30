# Minecraft Casa — el concepto del sistema (borrador para el sí de Fran, 2026-11-30)

Pedido de Fran (2026-11-30): pensar Minecraft como **un sistema**, no piezas sueltas; que él sea **independiente**
(armar, sacar y poner mods, poner al día la PC, sin internet y sin pedirle a Claude); compatibilidad automática;
combos fáciles de identificar; un apartado sencillo para armar la partida con un «avanzado» que no ensucie; y que una
notebook ajena se instale y se ponga al día sola. «Lo más importante es el alto nivel; la fabricación se puede ir
viendo.» Lo medido y lo buscado afuera: [`12-investigacion-sistema.md`](12-investigacion-sistema.md). Los requisitos
que esto cumple: [`10-requisitos.md`](10-requisitos.md) v0.4.

Esto **reabre el concepto** de la fase 2 (delta de requisitos y de arquitectura, `nucleo-ise` §2b): no se fabrica lo
grande hasta el sí de Fran.

## 0. La pregunta de marco

*¿Qué tendría que ser verdad para que este sea el problema equivocado?* Que lo lento y lo frágil no fuera la tienda
sino **la cantidad de piezas a mano**: hoy hay 5 servers con puertos sueltos, 2 páginas, 13 accesos y 2 tareas
programadas, y cada mundo se prueba y se pone al día a mano. Por eso el concepto arranca **restando piezas** (§5).
**La cantidad de mundos no se limita** (Fran, 2026-11-30: «no quiero limitar los servers que quiera tener»): el diseño
hace que agregar un mundo no le cueste nada a nadie (§6c).

## 1. Cómo es una noche (ConOps)

**Noche con Male, en casa.** Fran abre **Minecraft** en la notebook (el único acceso del Escritorio). Ve tres tarjetas
de mundos; toca «Mundo conejito», marca quién juega (Fran en la note, Male en la PC) y aprieta **Jugar**. El programa
prende el server de ese mundo si estaba apagado, deja la note al día (sin cambios: segundos) y abre el juego ya
apuntando al server. En la PC, Male abre **Minecraft**, elige «Male» y **Jugar**: la PC se trae de la note sólo lo que
cambió y entra. Nadie abre Prism, ni una página, ni una consola.

**Fran suma un mod un martes, solo.** En la pestaña **Armar**, busca «más conejos», ve las cartas con fotos y un
semáforo: verde (los jars dicen que es compatible con su mundo), amarillo (no se probó), rojo (choque conocido, con el
motivo). Lo agrega a «Mundo conejito» y aprieta **Probar y publicar**. Se va a hacer otra cosa: la note respalda el
mundo, prueba el server y el cliente sola, y le avisa «listo, 4 min» o «no se publicó: X choca con Y». Si algo se
rompe después, **Volver al de ayer** deja mods y mundo como estaban.

**Agus trae su notebook.** Se conecta al wifi de casa, abre `http://192.168.1.2:8765/instalar` (o escanea el QR que
muestra el programa de Fran), baja **Instalar Minecraft Casa**, lo corre y elige su nombre. Se instala Prism, Java y
los mundos; desde ahí, cada vez que abra **Minecraft**, se pone al día solo. **Kevin desde su casa**: lo mismo por
ZeroTier (lo único a mano es unirse a la red y que Fran lo autorice).

**Sin internet.** Todo lo anterior anda igual con lo que ya está en la biblioteca de la note: jugar, cambiar de mundo,
armar combos con mods ya bajados, poner al día la PC, instalar la notebook de un amigo por la red de casa. Sólo buscar
mods **nuevos** pide internet.

## 2. La arquitectura

```
                         LA CASA (la notebook: la única fuente)
   biblioteca de mods (jars + SHA-1) · catálogo · registro de mundos · respaldos
   motor de armado:  lote Modrinth -> resolver -> CHEQUEO POR LECTURA (jars) -> choques conocidos
                     -> prueba server  ||  prueba cliente   (en paralelo, sin nadie mirando)
                     -> publicar: lista del mundo + .mrpack + server propio al día
   servicio local :8765  (una sola página y API: mundos, jars, .mrpack, instalador, versión del programa)
        |                        |                         |                         |
   Minecraft.exe (note)    Minecraft.exe (PC)     Minecraft.exe (notebook     Minecraft.exe (Kevin,
   Jugar · Armar · Al día  Jugar · Al día         de un amigo, por LAN)       por ZeroTier)
        \_______________ Prism, por debajo: motor del juego, nadie lo abre ______________/
```

| Pieza | Qué hace | Interfaz con | Reemplaza |
|---|---|---|---|
| **La Casa** (note) | guarda todo, arma, prueba, publica, sirve | todas, por HTTP en `:8765` | las dos tiendas (8765 y 8766), los scripts copiados a la PC |
| **Motor de armado** (Python) | de «quiero estos mods» a «mundo publicado y probado» | la biblioteca, Modrinth, los servers | `catalogar.py` + `armar.py` + pruebas a mano |
| **Registro de mundos** (`mundos.json`) | cada mundo: combo, concepto, server, puerto, RAM, estado (vivo / congelado) | el motor, el programa | puertos y carpetas sueltos en `.bat` y en `Lanzador.cs` |
| **Minecraft.exe** | la única puerta de cada máquina; se actualiza solo desde la Casa | la Casa (HTTP), Prism (línea de comandos) | 13 accesos, 2 tareas `mc-abrir-*`, `jugar.ps1`, `preparar-prism.ps1` |
| **Puesta al día** | deja la máquina igual al mundo elegido, por SHA-1, trayendo sólo lo que cambió | la Casa | `sincronizar.ps1` como comando previo de Prism (queda adentro del programa) |
| **Instalador** | Prism + Java + Minecraft.exe en una máquina nueva | la Casa | `paquete-kevin.zip`, `instalar-juntada.ps1` |

**Interfaces y dueño**: la Casa es dueña del formato de `lista.json`/`mundos.json`; el programa sólo lee. Prism queda
como motor (instancias, Java, cuentas sin conexión: R-01) y nadie lo abre a mano.

## 3. Las decisiones (con alternativa y por qué)

| # | Decisión | Elegida | Descartada | Por qué |
|---|---|---|---|---|
| D1 | Fuente de todo | la note | Modrinth / GitHub / la nube | tiene que andar sin internet (N-10) y la note ya es el server (L1-16) |
| D2 | Programas | **uno**: Minecraft.exe con pestañas Jugar · Armar · Al día; Armar muestra la página de la Casa en una ventana propia (Edge en modo aplicación) | dos programas (exe + navegador), o rehacer las cartas en WinForms | las cartas con fotos ya existen en la página; en modo aplicación no se ve navegador |
| D3 | Cómo se pone al día cada máquina | **la propia, adentro del programa** (lo de `sincronizar.ps1`, ya probado), **y un spike con AutoModpack** | quedarse sólo con lo propio sin medir lo de afuera | AutoModpack haría en un jar lo que hoy son 3 piezas, y una sola instancia para todos los mundos; dos dudas abiertas (240 mods, sin internet): se mide, no se supone |
| D4 | Cómo se prueba | **lectura de jars primero** (segundos), después server y cliente **en paralelo y solos** leyendo `debug.log` | sólo arrancar el server | los tres choques del 29-30/11 los vio un jugador; los jars ya los declaraban o el `debug.log` los mostraba |
| D5 | Catálogo | **en lote** (`/version_files/update`, `/projects?ids=`) | de a uno | 2 s contra ~89 min, medido |
| D6 | Versión | **una**: 1.21.1 NeoForge para todo lo nuevo; Vegeta (1.21.4 Fabric) **congelado**: se juega, no recibe mods | mantener dos tiendas | decisión de Fran del 2026-11-30 |
| D7 | Un server por mundo | sí, cada mundo con su carpeta y puerto fijo, como Mundo conejito | un server que cambia de mundo | cambiar el pack de un server compartido rompía el otro mundo (lo vivido el 30/11) |
| D8 | Instalar afuera | instalador servido por la Casa **y** cada mundo exportado como `.mrpack` | sólo el zip de Kevin | el `.mrpack` lo abre cualquier launcher y sirve de respaldo |

## 4. La compatibilidad como sistema (cuatro barreras, de la más barata a la más cara)

1. **Lectura de jars** (segundos): cada dependencia obligatoria presente y en rango de versión; `incompatible` y
   `breaks` declarados; el lado de cada jar (lo de `lado_por_jar`, extendido a todo); dependencias que el autor no
   declaró en Modrinth pero sí en el jar. Entra todo lo que hoy es `deps_faltan`, `sin_dep` y `lado_forzado` a mano.
2. **Choques conocidos** (`choques.json`, con motivo, fecha y evidencia): Cosmicore + Galosphere, Reese's + Sodium
   Options API, CorgiLib SNAPSHOT con BWG, Celestria al entrar. Un choque conocido no vuelve a costar una noche. Las
   versiones fijadas (`slug==versión`) viven acá también, con su motivo.
3. **Server de prueba** (1-3 min): hasta «Done», más un **presupuesto de tick** (idea mía, ver §6).
4. **Cliente de prueba** (~3 min, en paralelo con el 3): la note abre la instancia sola, espera `gameLoadFinished`,
   busca «Caught exception during event» en `debug.log`, y la cierra.

Lo que pasa las cuatro se publica. Lo que no, no se publica, y el motivo queda escrito en la tarjeta.

## 5. Lo que se saca (con el sí de Fran; nada se borra: se aparta)

- La tienda 1.21.4 (`:8766`, server `:25569`, instancia «Tienda 1.21.4»): Vegeta queda congelado.
- Las tareas `mc-abrir-apretundo` y `mc-abrir-vegeta` de la PC, y las copias de scripts en `C:\Games\_scripts`.
- Los accesos sueltos: queda **uno** por máquina, «Minecraft» (y una carpeta «Avanzado» con Prism y los servers).
- `jugar.ps1`, `preparar-prism.ps1`, `abrir-tienda*.bat`, `iniciar-server-*.bat`: su trabajo pasa al programa.
- Servers viejos: `juntada` (fase 1) y `bmc5` (25567) pasan a congelados en el registro.

## 6. Ideas mías (no las pediste; te las propongo)

1. **Minecraftómetro y dificultómetro en cada tarjeta.** Lo pidió Fran después, ampliado a siete aspectos: §6b.
2. **El concepto de un combo se prueba, no se promete.** «Full Minecrafty: nada que borre los biomas vanilla» se
   vuelve un ensayo: el server de prueba pide `/locate biome` de seis biomas de siempre (llanura, cerezos, desierto,
   pantano de manglar, taiga, jungla); si alguno no aparece, ese combo no se publica como Minecrafty.
3. **Volver al de ayer.** Antes de cada cambio de mods, la Casa respalda el mundo y la lista; un botón deja todo como
   estaba. Es lo que más independencia te da: probar sin miedo.
4. **Semáforo al agregar un mod** (verde/amarillo/rojo con el motivo), por la lectura de jars, antes de gastar una
   prueba.
5. **Presupuesto de tick.** El server de prueba carga un mundo, corre `spark` 60 s y rechaza el combo si el tick
   promedio pasa de 30 ms (TBR). Lo de Deeper Dark (2434 entidades recorridas ~69 veces por tick) se habría visto antes
   de jugar.
6. **RAM sin pensar.** Tres opciones (Liviano · Normal · A fondo) calculadas para cada máquina y cada mundo: lo que
   tiene la máquina, menos Windows, menos el server si es la note. El número exacto, en Avanzado.
7. **QR para invitados.** El programa de la note muestra un QR con la dirección del instalador; el amigo lo abre con el
   celular o lo tipea.

## 6c. Mundos sin límite (Fran, 2026-11-30)

La sesión había propuesto tener tres mundos vivos, porque hoy cada mundo suma pruebas y puestas al día a mano. Fran lo
corrigió: con el programa y la compatibilidad automática, armar o actualizar un server tiene que ser cosa suya, sin
techo. Tiene razón: el costo de un mundo era de **trabajo a mano**, y eso es justo lo que este concepto saca. Para
que un mundo más no cueste nada:

- **Se prueba y se pone al día sólo el mundo que se toca o que se va a jugar.** Cambiar Mundo conejito no re-prueba
  Apretundo; la PC baja lo del mundo que eligió Male, no los de todos.
- **La biblioteca guarda cada jar una sola vez**, aunque lo usen diez mundos (ya es así en `cache\`).
- **Cada server está apagado hasta que alguien lo elige** en Jugar. El único límite real es de memoria: **cuántos
  servers prendidos a la vez** entran en la note (24 GB), no cuántos existen. El programa lo calcula y avisa antes de
  prender uno que no entra.
- **Crear un mundo** es elegir un combo (o partir de otro mundo), ponerle nombre y Probar y publicar: el puerto, la
  carpeta y el server los arma el programa.

## 6b. Indicadores por aspecto (pedido de Fran, 2026-11-30)

Fran: «que se pueda agregar más o menos dificultad con mods de dificultad que muestren como un indicador del modpack
armado o en armado […] distintos puntajes de aspectos de cómo será, aventurero, dificultad […] agrega texture y
resource pack con la misma lógica». Nadie lo hace hecho (`12-investigacion-sistema.md` §3): se diseña acá. Absorbe la
idea 1 (minecraftómetro y dificultómetro).

**Los siete aspectos** (de 0 a 10 cada uno, en barras que se recalculan al tildar o destildar):

| Aspecto | Qué mide | Suben | Bajan |
|---|---|---|---|
| **Dificultad** | qué tan bravo es sobrevivir | mods de mobs más listos o más fuertes, jefes que aparecen solos, recursos más escasos | mods de comodidad que acortan el peligro (teletransporte, mochilas enormes) |
| **Aventura** | cuánto hay para explorar y pelear | estructuras, dimensiones, jefes, mobs nuevos (`adventure`, `worldgen`, `mobs`) | — |
| **Minecraftidad** | qué tan «Minecraft de siempre» se siente | texturas `vanilla-like`, mods que pulen lo que ya existe | dimensiones nuevas, biomas que reemplazan a los de siempre, máquinas complejas, estilos `realistic` o `cursed` |
| **Granja y vida tranqui** | cuánto hay para construir, cultivar, cocinar y criar | `food`, `decoration`, animales de granja, conejos | — |
| **Técnica y magia** | cuánto sistema hay que aprender | `technology`, `magic`, `storage`, `management` | — |
| **Visual** | cuánto cambia cómo se ve | shaders, texturas de más resolución, animaciones | texturas `vanilla-like` restan cambio |
| **Peso** | cuánto le pide a la máquina | megabytes y cantidad de mods; shaders por nivel (`potato` 1 … `high` 4); texturas por resolución (16x 0 … 512x 4); tiempo de carga medido cuando lo hay | mods de rendimiento (`optimization`) |

**Cómo se puntúa (el criterio, escrito antes de los números):**

1. Cada mod, shader y texture pack trae **aportes por aspecto** de −3 a +3. El aporte base sale de sus categorías de
   Modrinth por una tabla fija (`aspectos.json`: «`worldgen` → aventura +1, minecraftidad −1 si reemplaza biomas»…).
2. Lo que Modrinth no dice se **cura por carta** con su motivo, igual que `deps_faltan`: «Enhanced AI: dificultad +3,
   mobs que cavan y rompen bloques». La dificultad es casi toda curada.
3. El puntaje del pack en cada aspecto es la suma de aportes llevada a 0-10 con **rendimiento decreciente**
   (`10 × (1 − e^(−suma/k))`): el primer mod de dificultad se nota mucho y el décimo poco, y nada pasa de 10.
   Minecraftidad arranca en 10 y baja igual.
4. Cada barra dice **quién la mueve**: tocándola muestra los tres mods que más aportan, para arriba y para abajo.

**La perilla de dificultad.** En Armar, una perilla de cuatro escalones (Tranqui · Vanilla+ · Bravo · Muy bravo).
Cada escalón es un conjunto de mods de dificultad curados; moverla suma o saca esos mods y la barra lo muestra en el
momento. Tranqui además saca jefes que aparecen solos.

**Las texturas y los shaders entran al mismo armado.** Se tildan como cualquier carta, suman a Visual, Peso y
Minecraftidad, y viajan con el mundo (ya lo hace `sincronizar.ps1` con `tipo`).

**Cómo se sabe que los puntajes sirven** (calibración contra el concepto de cada combo): Tranqui para Male con
dificultad ≤ 3; Difícil con dificultad ≥ 7; Full Minecrafty con minecraftidad ≥ 8; Mega pack con aventura ≥ 8. Si un
combo no cae donde dice su concepto, el que está mal es el combo o la tabla, y se ve antes de jugar.

## 7. Los combos de entrada

Cada uno con su **concepto** (qué es y qué **no** tiene), escrito antes de elegir mods, y su **balance**.

| Combo | Qué es | Qué NO tiene | Balance | Se verifica |
|---|---|---|---|---|
| **Mega pack** | todas las dimensiones, espacio, jefes, accesorios | — | Vanilla+ | arranca; RAM recomendada medida |
| **Full Minecrafty** | mucho contenido con la esencia intacta: biomas y bloques de siempre | nada que borre o reemplace los biomas vanilla | Vanilla+ | `/locate biome` de los seis biomas (idea 2) |
| **Difícil** | mobs más bravos y listos (Enhanced AI y similares), recursos más escasos | nada que mate de un golpe con buena armadura | Difícil | dificultómetro alto; ensayo con un jugador con armadura de hierro |
| **Tranqui para Male** | granja, animales, conejos, decoración, cocina | poca pelea: nada de jefes que aparezcan solos ni mobs más fuertes | Vanilla+ | dificultómetro bajo |
| Apretundo (sigue) | el combo Todo | — | Vanilla+ | como hoy |
| Mundo conejito (sigue) | granja y bichos con espacio | — | Vanilla+ | como hoy |

**Vanilla+** (todos menos Difícil): minerales con la rareza de siempre, mobs algo más listos pero nada que mate de un
golpe con buena armadura, jefes opcionales.

## 8. Riesgos

| Riesgo | Disparador observable | Qué se hace |
|---|---|---|
| AutoModpack no anda con 240 mods o sin internet | el spike no llega al mundo en la note/PC, o falla con la red cortada | se queda la puesta al día propia (D3), que ya anda |
| La note no da para dos servers y un cliente | memoria libre < 2 GB con dos servers prendidos | máximo un server grande a la vez; RAM por mundo en el registro |
| La prueba de cliente automática da verde y el jugador falla | un fallo de cliente que la prueba no vio | se agrega la firma al chequeo y a `choques.json` |
| Un mod de rendimiento nuevo choca | la prueba falla al sumarlo | se mide antes y después; si choca, afuera |
| El programa se actualiza mal en una máquina | la versión que muestra no es la de la Casa | guarda la versión anterior y vuelve sola |

## 9. Cómo se verifica y se valida

- **Verificación**: cada requisito de [`10-requisitos.md`](10-requisitos.md) v0.4 con su método (cronómetro para los
  tiempos, sabotajes para las barreras: un choque conocido, una dependencia faltante, un mod que cuelga el cliente y un
  datapack pesado tienen que dar rojo por su motivo).
- **Validación** (contra este ConOps): Fran agrega un mod y arma un mundo **sin la sesión**; Male entra desde la PC
  con un solo doble clic; una notebook que no es de la casa se instala y entra; todo con el cable de internet sacado,
  salvo buscar mods nuevos.

## 10. Spikes antes de fabricar (lo que no se sabe se mide)

1. **AutoModpack** en una instancia de prueba de la note y la PC, con Mundo conejito (105 mods) y después Apretundo
   (240): cuánto tarda, cuántos reinicios, si cambia entre los dos mundos en la misma instancia, y con la red de
   internet cortada.
2. **Prueba de cliente sola**: Prism `--launch` + lectura de `debug.log`, contra el caso de Cosmicore (tiene que dar
   rojo) y el Todo actual (verde).
3. **Catálogo en lote**: `catalogar.py` y `armar_pack.py` reescritos con `/version_files/update` y `/projects?ids=`;
   tiene que dar el mismo catálogo que hoy (control) en menos de 60 s.

## 11. Orden de fabricación propuesto (después del sí)

1. Lo rápido que no cambia nada visible: catálogo en lote, descargas en paralelo, chequeo por lectura y
   `choques.json` (los spikes 2 y 3).
2. El registro de mundos y un server por mundo.
3. Minecraft.exe con Jugar · Armar · Al día, que se actualiza solo; se apartan los accesos, tareas y scripts viejos.
4. El instalador y los `.mrpack` (después del spike 1, que decide cómo se pone al día una notebook ajena).
5. Los combos de entrada con su concepto, medidos.
