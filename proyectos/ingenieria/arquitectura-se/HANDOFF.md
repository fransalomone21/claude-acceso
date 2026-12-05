# HANDOFF — reforma de la arquitectura con ingeniería de sistemas

> **2026-12-05, segunda tanda (misma lateral `c3f391c4`, con la ventana libre) — HECHO: la capa lenta corrió entera
> por primera vez desde octubre.** Se cortaba siempre en el saboteador de traer-perfil: `chequeo-completo.ps1` tiene
> `ErrorActionPreference = 'Stop'` y un aviso de git por stderr lo mataba (lección 291 repetida), así que el sello de la
> capa lenta nunca se escribía y el arranque decía «NUNCA se corrieron». Arreglado (`9372145`): ahora corre los ~45 y
> escribe el sello (hoy: EN ROJO, con fecha). **Destapó cuatro saboteadores podridos con el dato vivo adentro**
> (lección 326 repetida, subida a flujo): `auditar-sesion --autotest` D (pedía el tronco de antes de DA-104) y
> `probar-chequeo-lecciones` (exigía el registro en verde): arreglados acá y en el perfil; **`probar-settings.py`
> (casos 1 y 6) y `fase_activa.py --autotest` (BLACK en Pre-A) viven en `.claude/` y una lateral no los puede editar**
> (DA-159, nuevo): el cambio exacto, probado sobre copia (viejo rojo, nuevo verde, sabotaje visto), está en la nota
> `arreglos-claude-dir-saboteadores.md` de la carpeta compartida de la sesión de Minecraft. Lección 297 subida a
> herramienta: clave `encoding` del hook al paso (perfil `433b692`, saboteador 24/24 con 3 mutantes nuevos). Pasada
> de T18 (vuelve la viñeta del heredoc, salen 10). **QUEDAN EN ROJO:** (1) **saboteadores**: frenos (sólo
> `probar-settings`: 51 de 52 en verde, los frenos armados) y `fase_activa` hasta aplicar la nota; Drive (el Drive
> real está en rojo, es de Fran); **simulacro de la nube y `estado-nube --probar`**: el control de DA-099 marca que
> apunte-iise «pierde» Georgia, Times y Consolas en la nube, que son **respaldos** de una lista cuya primera fuente
> (Libertinus, DejaVu) viene con el compilador: `probable` falso positivo del detector, que vive en
> `.claude/nube/estado-nube.py` (tampoco editable desde una lateral); (2) **medidores**: 7 lecciones de diseño (#70,
> #230, #346, #348 es de Fran por `meta`, #416, #418, #452), Drive, fases de otros proyectos, lo sin commitear ajeno.
> **SIGUE:** la sesión dueña aplica la nota y corre `.\probar-hooks.ps1`; después, mirar si el detector de fuentes de
> DA-099 tiene que leer sólo la primera familia disponible de cada lista.

> **2026-12-05 (sesión lateral `c3f391c4`, pedida desde la de Minecraft) — HECHO: los rojos del arranque separados en
> reales y del medidor; de 8 rojos y 2 sin medir quedan 4, todos reales y ajenos a esta sesión** (ESTADO, arriba).
> **QUEDAN EN ROJO, con su causa:** (1) **triage de lecciones**: #70, #230, #297 (repetida hoy: un mutante armado con
> `Get-Content -Raw` sin `-Encoding`), #346, #348 (exige `meta`: es de Fran), #416, #418 y #452; cada una pide un arreglo
> de nivel herramienta o regla, que es diseño y no registro. Para #297 el candidato es una clave del hook al paso que
> avise `Get-Content`/`Set-Content` sin `-Encoding` en PowerShell: toca `perfil-global/hooks/` y espera (abajo);
> (2) **Drive** (`verificar-drive.ps1`, 2 bloques): 7 archivos personales sueltos en la raíz de Mi unidad, 7 objetos
> públicos por link en la carpeta del grupo del TP final de IISE y un acceso compartido sin declarar: **son de Fran**
> (mover o declarar); (3) **certificación de las fases**: los PDP de pc-casa-control y sparking-musica sin llenar y el
> de minecraft-amigos con «la fila 3.» como cierre (un puntero de 10 caracteres; el medidor pide 25 de criterio propio a
> propósito): de esas sesiones, nota dejada en la carpeta compartida de la sesión de Minecraft; (4) **listo para la
> nube**: 5 archivos sin commitear de otras sesiones (el PDF de apunte-iise, el vigía de BLACK, dos de
> minecraft-amigos). **Sin correr a propósito:** la capa lenta, `probar-hooks.ps1` y otro `install.ps1`: la sesión
> mc-v1-banco trabaja en vivo y los hooks se aplican a las dos (el `install.ps1` de hoy corrió antes de ese aviso); el
> arranque dice «saboteadores NUNCA se corrieron» (el sello no tiene la capa lenta). **SIGUE:** (1) cuando la otra
> termine, `.\chequeo-completo.ps1 -SoloSaboteadores`: el caso 13 de `probar-medir-inyeccion.ps1` caía por el núcleo
> viejo y tendría que dar verde (sin verificar); (2) las ocho lecciones, de a una por sesión de método; (3) evidencia
> nueva para DA-089 y DA-142 (rojos del arranque que se acumulan y dejan de discriminar): de los 8 de hoy, 3 eran del
> medidor y no del mundo, y nadie los había abierto. **Para el que siga:** en PS 5.1 el mensaje de commit con comillas
> va por archivo (`git commit -F`); un `Get-Content` sin `-Encoding` sobre un `.py` UTF-8 lo rompe (#297).

> **2026-11-21 (sesión `5fae7e60`) — HECHO: DA-145 y DA-146 arreglados** (ESTADO, arriba; diseño y V en
> [`docs/da145-sistemas-ajenos.md`](docs/da145-sistemas-ajenos.md)). **SIGUE:** (1) validarlos con 3 sesiones auditadas:
> la primera natural es **sparking-musica fase 0** (su HANDOFF dice por dónde empezar): tiene que escribir
> `docs/investigacion-previa.md` con sus links y su `## Conclusión`, y la primera acción sobre la PC tiene que pedir
> `-Sistema sparking-zero`; la auditoría lo ve en la caja negra; (2) DA-143 (la suelta sin techo) queda abierto: este
> freno lo neutraliza sólo para sistemas ajenos. **Para el que siga:** (a) una sesión de BLACK ahora declara `-Sistema
> pcsx2` con su documento de investigación antes de su primera acción sobre el emulador; (b) un comando que sólo NOMBRA
> un juego (un `python -c` con "PCSX2" adentro) se niega: escribirlo en un archivo o usar un registro del método; (c)
> `cascada.ps1` corrido con `powershell -File` desde un subproceso falla con «Path vacío» (también con `-Suelta`: es
> previo); se prueba con `& 'ruta\cascada.ps1'`.

> **2026-11-13 (tanda con Fable, sesión del replanteo) — HECHO: la revisión de rumbo, medida y escrita.**
> [`docs/replanteo-2026-11-13.md`](docs/replanteo-2026-11-13.md) es el dueño: los números (§1: se usa el 6 % de lo
> exigido en materias y el 13 % en ingeniería; 0 de 126 defectos validados), nueve principios (§3), seis familias que
> juntan ~50 de los 86 abiertos (§4), el diseño de cero divergencia entre máquinas (§5) y de la delegación (§6), la caja
> de herramientas (§7), el orden por tandas (§8), propuestas para lo demás (§9) y el retome para optimizar la notebook
> (§10). Herramienta nueva: [`medir-entrada.py`](medir-entrada.py). **Fran decidió** (§8, tabla): fuentes «al momento de
> escribir», lo sin uso «al paso» con piso, agentes «investigan, yo escribo». **DA-104 ARREGLADO** (`7456ed2`, `e422de3`;
> falta validar): el tronco pasó de 141 824 a 18 110 caracteres y una materia entra con 216 781 en vez de 340 495; las
> fuentes van en `al_escribir` del catálogo y la puerta las exige por título (L2-VER-07/13, L2-PTA-54/55); autotest 246
> de 246 con el catálogo en sus dos formas. La sesión se cortó con la ventana de 5 h al 90 %. **SIGUE, en este orden:**
> (1) `defectos.py arreglar DA-126 --nivel regla --repo claude-acceso --commit e422de3` con la misma prueba y saboteador
> que DA-104 (es el mismo arreglo; no se corrió por plan), `defectos.py vista` y las filas 49l, 49q y 49r del orden;
> (2) la decisión «al paso» sobre las **46 propuestas** que quedan (`uso-lecturas.py proponer`): aplicarla en el catálogo
> con el piso (contrato, estado, HANDOFF, cátedra, lecciones) y registrarla con `decidir`; meta: una materia ≤ ~120 K;
> (3) **el cuadro**: Fran pidió «mejorá el cuadro informativo a tu gusto, que sea útil». Propuesta sin construir: `Hice` y
> `Lo tuyo` arriba, `Fase` abajo en 2 renglones, un renglón nuevo `Guardado` (todo en GitHub, o qué falta), los rojos del
> arranque en `Contexto`; tope 14. Se toca `recordatorio-transversal.md`, `apertura-proyecto.md`,
> `cuadro-de-fase/SKILL.md` y la regla 10, después `install.ps1`; `medir-costo.py` reconoce el cuadro por «PARA VOS»;
> (4) F3 `sincronizar.py` (§5); F4 con la decisión de los agentes; F2 y F5. **Sin hacer por plan:** la auditoría de esta
> sesión; espejar la memoria nueva (`estado-nube.py --sincronizar-memoria`); traer malena (13 atrás, con `-Repo`);
> registrar la recurrencia de «un autotest con el dato vivo adentro» (el ayudante `leer_rama` leía el catálogo vivo y
> un mutante dejó de verse al cambiarlo; arreglado en `e422de3`). **Para el que siga:** el tema `defectos` cobra 115 K:
> declarar sólo los temas que se tocan; al cambiar el catálogo, el autotest se corre con las dos formas.

> **2026-11-12 (sesión de fisica-espacial) — RETOME PARA UNA TANDA CON FABLE, hasta el 16/11.** Fran suspendió la regla 8
> («Fable nunca») hasta el 16/11/2026 inclusive, sólo para arquitectura del método (perfil `f9ee1e0`). Se abre en un
> **chat nuevo** con Fable 5.2, esfuerzo alto, sin fan-out. **Primero:** `.\cascada.ps1 arquitectura-se -Necesidad
> metodo,diseno` y leer lo que exige; después `defectos.py listar --estado abierto` y las filas 13c, 15c, 15d, 44, 49l,
> 49p y 49q de `ORDEN-DE-ATAQUE.md`. **El orden:** (a) DA-104, el tronco que paga cada sesión de materia (333 907
> caracteres para editar un apunte, 2 de 28 lecturas usadas): armar la propuesta con números y **preguntarle a Fran
> antes de tocar `.claude/cascada.json`** (choca con su «en la duda, también»); (b) mientras decide, DA-123 (una
> pregunta de la auditoría sobre quién leyó el diff de cada agente, con sabotaje) y DA-122 (el costo medido por agente
> en la línea Motor antes de decidir; el viejo 110 K pasa a 150-205 K por agente que escribe); (c) DA-049 junto con
> DA-104; (d) DA-124 y DA-089 si queda. **El plan:** Fable tiene tope del 50 % de los límites; el «Restablecimiento de
> Fable» (vence el 17/11, 4:59) devuelve al semanal lo que consumió Fable y se usa al agotar la cuota; el
> «Restablecimiento completo» (vence el 10/12) **no se usa**: es para la semana del parcial del 26/11. **Ya hecho, no
> rehacer:** DA-122 a DA-124 registrados y ubicados, DA-049 y DA-104 a urgencia alta (perfil `bcc7f5c`), lección 486.
> El mensaje de retome completo es el último del chat de la sesión `33e37b6b`.

> **2026-11-05 (en la PC, regreso de la nube) — HECHO: integrado, publicado y medido** (ESTADO, arriba). **Sigue sin tocar, y
> es de Fran:** (1) 6 accesos compartidos sin declarar en
> Drive; (2) las decisiones de los informes (`.claude/nube/regreso/`). **Rojos del arranque que no son de esto:** las lecciones
> 70, 230, 297, 346 y 416, el presupuesto de inyección (`al-paso` sin muestras), T18 (42 viñetas vencidas). **Para el que siga:**
> para traer de la nube sirve `.\cascada.ps1 <p> -Repo "motivo"`: el aviso del arranque no lo dice (DA-115).

> **2026-11-05 (sesión `metodo`, en la nube, rama `claude/blissful-ramanujan-luifu7`) — HECHO: los 63 valorados,
> DA-099/101/106 arreglados, DA-108 nuevo y arreglado** (ESTADO, arriba; informe en
> `.claude/nube/regreso/2026-11-05-metodo.md`). **SIGUE, en la PC:** (1) traer la rama (`regreso.py --traer`): los
> commits `7d8f1d5` y `51143c5` viven ahí, y hasta integrarlos `defectos.py verificar` en la PC da «commit que no
> existe» para DA-099/101/106; (2) `install.ps1` (el núcleo quedó viejo por la viñeta nueva de la credencial); (3) la
> primera `--sincronizar-memoria` crea el manifiesto: si el espejo tiene algo que la memoria de la PC no, da ROJO y no
> toca nada (se decide a mano); (4) `estado-nube.py --simular` en la PC compila con el `typst` del PATH: ahí los
> recortes de la guía de física sí están, y su ausencia en el clon sale como límite de `.gitignore`, no como rojo;
> (5) validar DA-106 en la próxima sesión real de la nube (el verde del arranque tiene que decir la cuenta).
> **Para el que siga:** cada `defectos.py vista` obliga a releer ~330 líneas de la vista (DA-097): se agrupa todo y se
> regenera una vez por tanda, con el commit en la misma llamada.

> **2026-11-03 (sesión `dc910b33`, después de compactar) — DA-094 INSTALADO Y ARREGLADO** (`f2721de`, con el sí de
> Fran): `sin-guardar.py` es hook `Stop`; por su línea de comando real calla sin pendientes, avisa con uno y calla en la
> espera. Falta ver el aviso del harness en un turno real (no verificado: si el harness relee settings.json a mitad de
> sesión). **DA-098 nuevo** (orden 28e2): el `pull` que pide el AL DÍA en la raíz lo niega la puerta pidiendo el tronco;
> ni `-Excepcion` ni `-Repo` lo liberan. **SIGUE: (1) arreglar DA-098 junto con DA-086**; **(2) validar DA-092/093/094/095/096** con 3
> sesiones auditadas cada uno (la primera natural: una sesión en la notebook de Male que entre a malena con la cascada
> nueva y corra `fuentes.py subir malena`); **(3) el MOMENTO LLUVIA DE IDEAS** de arquitectura-se (13 de 10 sesiones).
> **Para el que siga:** (a) para sincronizar o mirar el git de un proyecto, `.\cascada.ps1 <p> -Repo "motivo"`: no paga
> tronco ni rama; editar sigue pidiendo `-Necesidad`; (b) el AL DÍA ahora trae el remoto: un «ATRAS N» en rojo se arregla
> con `git pull --ff-only` ANTES de leer; (c) un mensaje de commit que nombra la ruta de otro proyecto se niega (DA-083):
> el mensaje va en un archivo y `git commit -F`; (d) rojos del arranque que NO son de esta sesión: las lecciones 70, 230,
> 297, 346 (y 416, 418), el presupuesto de inyección, la nube y T18.

> **2026-10-30 (sesión lateral `266a0e9d`; plan: ventana 5 h al ~70 % al cerrar, compartida) — SIGUE: las seis
> lecciones en rojo de `aprender.py sin-triage`**, cada una arreglada de verdad a su nivel (regla 15), no rotulada.
> Hecho: el rojo de inyección (ESTADO, arriba). **Diagnóstico y diseño candidato** (todo `hipótesis` hasta medirlo):
> (1) **#70** (herramienta; el camino legítimo de un freno sin probar, `actualizar-informe.ps1`): que el corredor de
> saboteadores de `chequeo-completo` exija en la salida de cada uno al menos un CONTROL en verde, contado, o dé «sin
> control positivo»; el caso de la recurrencia vive fuera de la lista: medir antes cuántos frenos no están registrados.
> (2) **#230** (herramienta; una regla sin cotejar copiada a cuatro registros): mirar si el concepto `alcance` (DA-064,
> `faff47a`) ya cubre la clase o sólo el caso; si sólo el caso, falta lo que frene registrar como regla algo sin fuente.
> (3) **#297** (herramienta; Get/Set-Content de PS 5.1 sobre un archivo de otro): candidato, extender
> `.claude/hooks/medir-reescritura.py` o un guardia por ROL (un comando de consola que escribe un archivo de texto
> trackeado → usar Edit), con controles positivos. (4) **#346** (regla; la llamada antes que la definición, contenida por
> el lanzador, costo cero): la viñeta ya está y se leyó; decidir si el arreglo es una regla de orden en un solo Edit o
> si el nivel herramienta ya alcanza y la recurrencia sin costo se documenta. (5) **#416 y #418** (regla; trampas de
> Typst que volvieron en una forma que el lint no tenía): la clase es «la regla del lint se escribe por el caso visto»;
> candidato: toda regla de `lint-typst.py` se escribe por la gramática (cualquier expresión embebida seguida de `;`,
> cualquier tupla bajo `show ","`), su sabotaje lleva variantes no vistas y el arreglo barre el repo el mismo día. Exige
> el concepto `typst` (la skill `pdf-con-codigo` entera). **Para el que siga:** (a) el medidor de inyección ya se puede
> correr a mano (fija `CLAUDE_PROJECT_DIR`); un `[info]` de cancelación no es rojo; (b) un hook del repo arreglado deja de
> arrastrar su rojo viejo **cuando se commitea su script**; (c) **no reescrito**: el defecto del medidor nació el
> 2026-10-02, cuando T7 pasó los hooks a `$CLAUDE_PROJECT_DIR` sin barrer lo que corre esos comandos; `medir-costo.py`
> corre los hooks de los dos settings y no fija la variable (`probable`, por lectura; `verify-install.ps1` sólo corre
> los del perfil, que no la usan) — barrerlo es candidato a defecto de arquitectura; (d) rojos del arranque que NO son de esta sesión:
> sincronía con origin, T18 y lo de la nube por los SVG de fisica-espacial.

> **2026-10-23 (sesión lateral de correcciones técnicas; plan: ventana 5 h al ~90 % al cerrar) — SIGUE: validar T19
> en sesiones reales** (lo de antes), y el **MOMENTO LLUVIA DE IDEAS** de arquitectura-se (11 de 10 sesiones: la
> cascada lo pide antes de seguir ejecutando). Hecho: **DA-079 y DA-080** (ESTADO, arriba). **Para el que siga:** (1)
> todo `typst compile` de una sesión pasa por `guardia-typst.py`: si niega, se arregla el fuente o se exime el renglón
> con `// lint-typst: ok Tn`; una trampa nueva entra como regla del lint con su caso, no como viñeta; (2) al entrar a un
> proyecto la cascada lista sus problemas abiertos (`PROBLEMAS.md`); (3) **posible recurrencia de la #147 sin
> registrar**: el lint por carpeta salió verde sobre 8 comas reales (T1 apagado por toda la carpeta) y lo vio la prueba
> que corría `defectos.py arreglar`, no un caso planeado; quedó arreglado con su caso, falta decidir si se cuenta
> (`aprender.py repite 147`, que exige subirla a regla); (4) rojos del arranque que NO son de esta sesión: lecciones
> **230** y **346**.

> **2026-10-19 (sesión lateral `1f168c8f`, noche; plan: ventana 5 h al ~65 %, semanal al ~27 %) — SIGUE: validar T19
> en sesiones reales de cada clase** (P10: una materia, un módulo de BLACK, el telescopio, una suelta), que es lo que
> cierra la fase 7. Hecho: **DA-077 y DA-078** (`09eda4d`, `aab7dd9`; V en
> [`docs/t11-cascada-obligatoria.md`](docs/t11-cascada-obligatoria.md) §8-9). **Para el que siga:** (1) la puerta ya no
> pide releer lo que una edición agrega al final de un archivo exigido; (2) **todo cálculo de «lo exigido a esta
> sesión» va por `exigido_de_sesion()`** de la puerta: la auditoría no arma llamadas propias (`probar-t19de.py` lo
> inspecciona y da MAL si aparece una), y `CASCADA_PUERTA` le da a la auditoría otra puerta para probarla; (3) **el
> MOMENTO LLUVIA DE IDEAS de arquitectura-se llegó a su umbral** (10 de 10 sesiones auditadas): la cascada lo pide antes
> de seguir ejecutando; (4) un «efecto a ver» de un retome tiene que ser uno que la versión vieja hubiera fallado (el de
> esta tanda no lo era: lección nueva, foldeada); (5) rojos del arranque que NO son de esta sesión: lecciones **70, 230,
> 346** (también dejan `install.ps1` en exit 1); DA-076 sigue.

> **2026-10-19 (sesión `4a1da036`, noche; plan: ventana 5 h al 31 %, semanal al 23 %) — SIGUE: DA-077** (arreglo de una
> línea en `post()` de la puerta: buscar el texto nuevo en el archivo CON su salto final; copia al lado, caso del
> autotest con un Edit que agrega al final, mutante, instalar de una vez) y **validar T19 en sesiones reales de cada
> clase** (P10: una materia, un módulo de BLACK, el telescopio, una suelta). Hecho: **E y D** (§8-9 de
> [`docs/t19-arbol-de-conocimiento.md`](docs/t19-arbol-de-conocimiento.md)). **Para el que siga:** (1) **la auditoría de
> cierre pide dos opciones nuevas** y sin ellas da ROJO: `--procedimiento "qué | qué tiene que producir | produce /
> corregido: qué / preguntado: qué"` (o `ninguno`) y `--uso "archivo[, archivo] | para qué decisión"` (o `ninguna`);
> lo dicen `apertura-proyecto.md` y el enrutador; (2) la cascada imprime al declarar una línea «LAZO DE USO» con las
> propuestas de retiro de esa clase: si hay alguna, va al cuadro como decisión de Fran, y se registra con `python
> uso-lecturas.py decidir ... --fran "<sus palabras>"`; (3) DA-078 pide una sola función de «lo exigido a esta sesión»
> para la puerta y la auditoría (hoy cada una arma su llamada); (4) rojos del arranque que NO son de esta sesión: las
> lecciones **70, 230** (herramienta) y **346** (regla), que también ponen en rojo `install.ps1`; DA-076 sigue (el
> extractor de enunciados sin acentos se escribió a mano por tercera vez: `scratchpad/extraer_de.py` de esta sesión).

> **2026-10-19 (sesión `125f02e6`, noche; plan: semanal al 87 % con 3 días por delante) — SIGUE: la pieza D del árbol
> (el lazo de uso, L1-27/28) y la E (la quinta pregunta del libro y la de la auditoría, L1-29), cada una con su L2
> escrito antes** ([`docs/t19-arbol-de-conocimiento.md`](docs/t19-arbol-de-conocimiento.md) §5). Hecho: **C** (§7,
> `062a263`, perfil `92998c4`). **Para el que siga:** (1) **toda sesión que declara un proyecto lee su RAMA antes de
> cualquier acción** (lo imprime la cascada; en arquitectura-se además **el tema: `-Tema t19`**, o el que toque; sin él
> la puerta niega con el mapa); (2) el documento de requisitos ahora sale en dos rangos que entran de a uno (1-249,
> 250-444); (3) BLACK y el telescopio **no tienen mapa de temas**: la primera sesión que entre a cada uno lo arma desde
> sus documentos (`"temas"` en su entrada de `.claude/cascada.json`, como arquitectura-se) y se lo muestra a Fran; (4)
> la ficha de lecciones de cada proyecto la regenera `aprender.py` (no se edita a mano); (5) rojos del arranque que NO
> son de esta sesión: lecciones **70, 230** (herramienta) y **346** (regla); la 235 se repitió acá (DA-075) y quedó subida
> a herramienta; (6) límite a medir: si leer la ficha de lecciones cuenta como uso de viñetas para T18 (§7, límites).

> **2026-10-19 (sesión `cfe21436`, tarde) — SIGUE: la pieza C del árbol (la rama: lo que compete al pedido en alto
> nivel, por naturaleza y tema)**, después D (el lazo de uso) y E (la quinta pregunta del libro y la de la auditoría),
> con el L2 de cada una escrito antes ([`docs/t19-arbol-de-conocimiento.md`](docs/t19-arbol-de-conocimiento.md) §5;
> L1-26..29 en [`docs/10-requisitos.md`](docs/10-requisitos.md) §13). Hecho: **A y B** (§6). **Para el que siga:**
> (1) **toda sesión clasifica el pedido antes de actuar** — `.\cascada.ps1 <proyecto> -Necesidad`, `-Ingenieria "qué
> es"` o `-Suelta "qué es"` —; hasta entonces la puerta niega Bash, PowerShell, Write y Edit, y cada pedido trae la línea
> que lo dice; (2) **una sesión de ingeniería o de materia lee el tronco** (`.\cascada.ps1 -Ingenieria` lo imprime con
> rangos; ~40 K tokens) antes de cualquier acción, toque o no el proyecto; (3) el freno se apaga con
> `"clasificacion": {"exigida": false}` en `.claude/cascada.json` y el arranque lo muestra en rojo; (4) **probar a mano
> la cascada desde una sesión viva registra la clase en esa sesión**: para probarla sin ensuciar, `& $variable -Suelta`
> (el hook no lo reconoce como invocación) o el autotest; (5) `verificar-requisito.py --glosario` no reconoce términos
> con acentos (da R4 VIOLA falso): pasarle el glosario sin acentos, como en esta sesión (registrado como defecto).

> **2026-10-19 (sesión `cfe21436`, abierta esperando a Fran) — SIGUE: el OK final de Fran sobre la propuesta v2 del
> árbol** ([`docs/t19-arbol-de-conocimiento.md`](docs/t19-arbol-de-conocimiento.md) §5), y con eso los requisitos de T19
> (una necesidad nueva, L1-01/L1-07 a TBR, L1-08 reescrito; con el concepto `requisitos` leído) y la construcción en el
> orden A, B, E, C, D. **Para el que siga:** (1) la medición se repite con `python medir-arbol.py` y `python
> medir-costo.py --ultimas 3`, pero el costo ya no decide (§3: desempeño y riesgo primero); (2) las decisiones de Fran
> están en §4 (la de «preguntar en cada sesión suelta» quedó reemplazada); (3) **DA-071 sigue mordiendo**: el tramo 1-329 de `10-requisitos.md` es el
> mismo caso de 25 949 tokens y el Read lo rechaza; se lee en dos mitades (1-165, 166-329) y la puerta lo acepta; (4)
> **DA-074** nuevo: si la salida de la cascada sale cortada, la lista entera llega en la negación de la puerta, no se
> vuelve a correr la cascada; (5) rojos que quedan del arranque, ninguno de esta sesión: las lecciones **70 y 230**
> (nivel herramienta) y **346** (nivel regla), con diseño candidato en los bloques de abajo; (6) el plan de esta cuenta:
> 25 % de la ventana y 9 % del semanal al escribir esto.

> **2026-10-19 (sesión lateral `94d0be8b`, CERRADA; plan al 97 % de la ventana) — SIGUE: el diseño del «árbol de
> conocimiento» que pidió Fran** (tronco fijo: requisitos y handbook siempre; ramas por proyecto, necesidad y
> complejidad; nada de lecciones de BLACK en un TP de IISE), y por el orden de ataque **DA-073** (conceptos por rol para
> ConOps, trade, riesgos, V&V y revisión: medir los títulos antes, como DA-064). Hecho: DA-013/065/066/067/070
> ([`docs/da013-libro-contra-fuente.md`](docs/da013-libro-contra-fuente.md)). **Para el que siga:** (1) escribir bajo
> un título «Requerimientos» en CUALQUIER documento pide el concepto `requisitos` (~90 K caracteres: candidato a partir
> por nivel); bajo «Misión», «Restricciones» o «Autoridad», el `alcance`; (2) **un comando que nombra dos proyectos
> pide declarar los dos**; (3) una cita en cursiva del libro sin destilado, o una cláusula de escape sin quién, da rojo
> en el arranque (`verificar-libro.py`); una sección nueva de un destilado sobre requisitos o alcance que ningún
> concepto lee, también (`mapa-lecturas.py`: se engancha en `cascada.json` o se declara en `temas_fuera`); (4) este
> documento de requisitos ya no entra en una lectura: la puerta lo exige en dos rangos (DA-071); (5) rojos del arranque
> que NO son de esta sesión: el mail de prueba en `.claude/hooks/medir-reescritura.py` (estructura), las lecciones 70 y
> 230, T18 (`retiro.py pasar`); y de esta: la lección **346** (exige nivel regla; se repitió con la viñeta leída).
> **La auditoría dio 1 ROJO P7, dicho y no maquillado:** `4659a58` «cita» `L2-PLT-01`, que es el ID de EJEMPLO del
> libro (el formato de IDs, del telescopio) copiado en la tabla de `docs/da013-libro-contra-fuente.md`; la auditoría
> lee IDs del diff, no sólo del mensaje. No se reescribe historia pusheada; P2 y P5 amarillos por la mención y la
> excepción de apunte-iise (leer los PDF de NASA copiados en la carpeta del TP).

> **2026-10-19 (sesión `8cb387c7`, CERRADA) — SIGUE: las lecciones 70 y 230 a nivel herramienta** (sin-triage da 2
> rojos), después lo que diga la lluvia §6. Hecho: **DA-064** arreglado (`faff47a`, perfil `8fa435d`; falta validarlo
> con 3 sesiones auditadas) y la **lección 293** subida (`b22560e`). **Para el que siga:** (1) escribir un título de
> alcance (`## Necesidad`, `== Objetivos`, PDP §1-2) pide el concepto `alcance`: la cascada lo imprime al declarar
> `diseno`, `materia` o `lluvia-de-ideas`; la primera edición, sola; (2) **un comando de consola que reescribe un archivo
> trackeado con otro encoding** recibe el aviso de `medir-reescritura.py`: restaurar con `git checkout` y rehacer con
> Edit; (3) **diseño candidato de la 70** (el freno probado sólo por su rojo; recurrencia: `actualizar-informe.ps1` del TP
> falló en su primer uso legítimo): que `chequeo-completo` exija en la salida de cada saboteador registrado al menos una
> línea de control positivo, y medir antes cuántos hoy no la tienen; el caso del TP pide además su camino legítimo contra
> un destino de prueba (es del repo del TP); (4) **diseño candidato de la 230** (una regla sin cotejar escrita como hecho
> en cuatro lugares): detector de copias de una afirmación nueva en dos o más capas (libro, memoria, apunte) en la misma
> sesión, por solapamiento de frases, en la auditoría; medir primero si habría visto el caso del 2026-10-19 (perfil
> `0460293` contra la memoria `alcance-como-se-escribe.md`); (5) Fran mandó a esta sesión tres pedidos del TP (la meta,
> Santi, la carpeta de versiones): se reenviaron textuales a la sesión del TP y no se tocó el TP; (6) `catedras` tiene 1
> commit sin pushear que no es de esta sesión; (7) T18 retiró 10 viñetas del núcleo (quedan 57 vencidas;
> `retiro.py listar`).

> **2026-10-17 (sesión `ecd2332b`, CERRADA) — SIGUE: lo que diga la lluvia §6** (T18 era la fila 5; quedan la 6 costo
> del fan-out, la 7 subagentes y la puerta, la 8 interfaces, y **P10, que cierra la fase 7**). Hecho: **T18**
> (`594583b` requisitos, `c4c8246` diseño, `881feab` + perfil `1c104c4`/`7fed3ed` construcción;
> [`docs/t18-el-metodo-retira.md`](docs/t18-el-metodo-retira.md)) y **DA-060** (perfil `1d51a2d`). **Para el que siga:**
> (1) **si el arranque da ROJO «el método retira (T18)»**, correr `python perfil-global/herramientas/retiro.py pasar`,
> copiar el aviso (las claves retiradas y su comando de vuelta) en la línea «Hice» del cuadro, correr
> `perfil-global\install.ps1` y commitear `perfil-global/aprendizaje/retiradas.jsonl`; devolver una a mano:
> `retiro.py volver "<clave>"`; (2) la ventana está en 18 de 20 sesiones medibles: el primer retiro real cae en la
> sesión auditada 20 (ese es el efecto que falta ver); (3) **la app borra los transcripts de las sesiones eliminadas**
> (DA-063): `retiro.py` lo resuelve con `~/.claude/aprendizaje/usos.json`, que corre en cada arranque; `medir-costo.py` y
> `medir-inyeccion.py` siguen midiendo sobre lo que la app dejó; (4) DA-062 y DA-060 arreglados, DA-042/044/047/050/058
> de antes: falta validarlos con 3 sesiones auditadas; DA-041 sigue abierto (la clase: memoria, hooks, medidores); (5) el
> spike contó contaminación propia: sus impresiones de 80-90 caracteres cuentan como uso de unas 20 viñetas el
> 2026-10-17 (lo conservador: tardan 20 sesiones más en vencer).

> **2026-10-16 (sesión `fc3d285a`, CERRADA) — SIGUE: lo que diga la lluvia §6** (T15 era la fila 3). Hecho: **T15**
> (`7f502d4` requisitos, `cb61cd1` diseño, `c23b545` + perfil `20a0697` construcción;
> [`docs/t15-el-aprendizaje-se-cierra.md`](docs/t15-el-aprendizaje-se-cierra.md)). **Para el que siga:** (1) **registrar
> una lección `propia` o `foldeada` pide `--renglon`**: primero se escribe la viñeta en `chequeo-de-trabajo.md`, después
> la lección cita su comienzo (25+ caracteres); (2) **si un error ya tenía lección, no se registra otra**: `aprender.py
> repite N --evidencia ... --costo ...`; el medidor queda en ROJO hasta `subir N --nivel <exigido o más> --arreglo
> <commit>`; `agregar` avisa las parecidas; (3) la caja negra está en `~/.claude/caja-negra/` (la vieja de %TEMP% se
> copia sola); en la **nube** muere con el contenedor: persiste el informe de la auditoría, y **Fran decidió el 2026-10-17 que
> alcanza** (límite declarado, no se construye nada para guardarla);
> (4) 125 lecciones heredadas sin renglón (`TOPE_HEREDADAS` en `aprender.py`): bajarlo cada vez que se anclen más;
> (5) `install.ps1` tiene su propia copia del chequeo de triage (sólo mira el triage, no el renglón): divergencia
> menor, registrada como **DA-060**; y **DA-061**: `defectos.py arreglar/agregar` no
> regeneran la vista (correr `defectos.py vista` después) y `verificar` no la compara con la fuente; (6) DA-042/044/047/050/058 arreglados, falta validarlos con 3 sesiones auditadas; (7) el PDP sigue
> sin §7 (plan de V&V).

> **2026-10-16 (sesión `f475a5d5`, CERRADA) — SIGUE: lo que diga la lluvia §6** (T17 era la fila 2; lo próximo por la
> tabla es T15, el aprendizaje que se cierra). Hecho: **T17** (`5856671` requisitos, `180821c` construcción;
> [`docs/t17-conectores-bajo-la-puerta.md`](docs/t17-conectores-bajo-la-puerta.md)). **Para el que siga:** (1) **si Fran
> pide compartir algo por el conector de Drive**, la puerta lo niega hasta declararlo: agregar en `compartido-con-nombre`
> de `.claude/estructura-drive.json` el `id` del objeto, el hash del mail (sha256 en minúsculas, 16 cifras, nunca el
> mail) y el rol, y reintentar; (2) **crear o mudar en una carpeta nueva** pide su id en `destinos-del-conector`, después
> de medir su permiso (`get_file_permissions`); la carpeta pública nunca: lo público sale por `publicar-apuntes.ps1`;
> (3) **un conector nuevo** (Gmail, Notion) entra frenado: se clasifica cada herramienta en `.claude/conectores.json`
> mirando su esquema; (4) las subcarpetas de GRUPOS (TP4, Cohete, TdC) no tienen `id` declarado todavía: el primer pedido
> de Fran sobre ellas lo pide; (5) **DA-059** (nuevo): la terminal del app corre comandos sin puerta; (6) DA-046
> arreglado, falta validarlo con 3 sesiones auditadas; (7) DA-058 se repitió acá (editar `chequeo-completo.ps1` pidió el
> concepto freno, que la cascada no imprime al declarar); (8) el PDP sigue sin §7 (plan de V&V): no entró por plan (5 h
> al 74 % con otra sesión en paralelo). Archivo de prueba de Drive en la papelera: «prueba T17 - borrar».

> **2026-10-16 (sesión de T16, CERRADA) — SIGUE: lo que diga la lluvia §6** (T16 era la fila 1c-c; lo próximo por la
> tabla es T17, conectores bajo la puerta, salvo que Fran priorice el telescopio o BLACK). Hecho: **T16** (`66eb66b`
> requisitos, `4b3f88d` construcción; [`docs/t16-estado-verificable.md`](docs/t16-estado-verificable.md)).
> **Para el que siga:** (1) **cambiar el modelo o un requisito del telescopio pide regenerar su matriz**
> (`python matriz-verificacion.py escribir telescopio` y commitear): si no, `chequeo-completo` da rojo «matriz escrita
> desactualizada»; es a propósito (la copia que difiere de su fuente, T20); (2) una **FALLA de diseño no es rojo**, se
> imprime al entrar; (3) lo que mide Fran entra con `matriz-verificacion.py registrar telescopio <ID> pasa|falla
> --evidencia "<puntero>"`, sólo con la evidencia en la mano; (4) arquitectura-se y black no tienen prueba de
> requisitos: la cascada lo dice en una línea; para arquitectura-se es un follow-up chico (sus autotests ya prueban
> cada L2: que emitan líneas REQ); (5) el rationale de L1-21 del telescopio quedó viejo (24,6 cm contra 26,5 del
> v10.5): lo arregla la próxima sesión del telescopio; (6) DA-039 y DA-053 **arreglados** (falta validarlos con 3
> sesiones auditadas); (7) **DA-058** (nuevo): la cascada imprime lo que la puerta exige al tocar los archivos del proyecto
> (concepto requisitos) pero no los del método con freno (`chequeo-completo.ps1`): dos ediciones en paralelo se negaron
> en esta sesión, recurrencia de la lección «una acción sobre un archivo con freno, con UNA llamada».
> **La auditoría dio 2 ROJOS P7, dichos y no maquillados:** el commit `4b3f88d` tocó dos proyectos (método y
> telescopio) y cada uno lee los IDs del otro como inexistentes (L1-13 sólo existe en el telescopio; L2-MVR-01, sólo
> acá). No se reescribe historia pusheada. Arreglado a nivel flujo: la línea de herramientas de diseño de la cascada
> exige ahora un proyecto por commit (`.claude/cascada.json`; lección registrada).

> **2026-10-16 (sesión `4aab65ae`, CERRADA) — SIGUE: T16 pensado para el telescopio** (lluvia §6, fila 1c-c:
> requisitos con columna pasa/falla y la prueba que la sesión corre al entrar; la V de NASA por nivel). Hecho: **T14b**
> (`429e2c6` requisitos, `dade03b` construcción; [`docs/t14b-mencionar-no-es-pedir.md`](docs/t14b-mencionar-no-es-pedir.md)).
> **Para el que siga:** (1) si Fran nombra un proyecto **sin pedirlo**, la salida es `-Mencion "motivo"`, no
> `-Excepcion`: la Excepción queda para lo que de verdad saltea la cascada, y es la única que pinta la auditoría;
> (2) la Mención **no abre la carpeta** del mencionado: tocarla pide la necesidad (es a propósito, L2-PTA-06);
> (3) falta medir el efecto en una sesión real (que la sesión elija la Mención y P5 salga verde con la Mención
> nombrada): mirar las próximas auditorías; (4) la lección de `1622e692` sobre esto quedó registrada con nivel
> `parche` y ahora está resuelta a nivel herramienta; (5) el PDP de este proyecto no tiene §7 (plan de V&V) y la
> compuerta lo marca vacío: es un producto que falta de una fase anterior (nucleo-ise §2b), barato de escribir.
> Plan al cerrar: 5 h y semanal bajos (al abrir, 3 % y 4 %).

> **2026-10-12 noche (sesión `1622e692`, CERRADA) — SIGUE: lo que diga la lluvia §6, elegido por lo que destraba a
> BLACK y al telescopio (§7, N-09).** Hecho: **T19a** (los proyectos de materia no se frenan por la fase NASA;
> [`docs/t19a-materia-sin-freno-nasa.md`](docs/t19a-materia-sin-freno-nasa.md)). **Para el que siga:** (1) el
> presupuesto manda: Fran necesita plan para los parcialitos de Física Espacial e IISE; una sesión de método por vez y
> sin fan-out; (2) BLACK sigue frenado al entrar por T13 (Fase C sin requisitos): es correcto, y su delta SRR
> (escribir sus requisitos) es lo primero que lo destraba; (3) sacar `nucleo-ise.md` de la base de los proyectos de
> materia (11 K por entrada) quedó para el resto de T19: toca la regla 16, el enrutador y P3 de la auditoría;
> (4) **DA-054 arreglado** a pedido de Fran (`3714573`; saboteador `probar-da054.py`): falta validarlo con 3
> sesiones auditadas. **Lo que sigue lo dice la lluvia §6** (filas 1c-b T14b y 1c-c T16 pensado para el telescopio,
> por la encuesta de Fran en §7); **los parcialitos son esta semana**: hasta que pasen, el plan va a los apuntes. Esta sesión
> entró con tres excepciones por menciones (software-de-vuelo por «puntero» del retome pegado; física espacial y
> telescopio nombrados como contexto). Pendiente de diseño (T14b): que la puerta distinga un proyecto **pedido** de
> uno **mencionado** en lo que tipea Fran; la señal fuerte hoy no lo distingue (lección registrada, nivel parche).

> **2026-10-12 (sesión `26479d81`, CERRADA) — SIGUE: lo que diga la lluvia §6** (retome en [`RETOME.md`](RETOME.md)).
> Hecho: **T20 construido** (`ec080cc`, `c01ba9e`, `2d0d296`; perfil `f07cf05`): requisitos a su dueño (cierra el ROJO
> P7 de `92520da`), copias sacadas, `divergencias.py` + `.claude/datos.json` + `probar-divergencias.py` (14 casos, 5
> mutantes) en `chequeo-completo`, efecto real medido (copia sembrada: ROJO con dato, dueño y copia; verde al sacarla).
> **Para el que siga:** (1) **un dato nuevo se registra en `.claude/datos.json`**, no se copia; un ROJO de
> `cero divergencias` se arregla volviendo la copia puntero o fechándola si es historia, nunca tocando el medidor;
> (2) DA-017/012/036 **abiertos a propósito**: el medidor cubre 3 datos de este proyecto; catedras, software de vuelo y
> coaching tienen la fase del ESTADO distinta de la del PDP (t20 §3, sin mirar fechas: puede ser historia);
> (3) **DA-055**: `verificar-requisito.py` sobre `docs/10-requisitos.md` entero da 186 VIOLA; el 0 VIOLA sale de
> extraer la columna Requisito (hasta que se arregle, decir cómo se midió); (4) la auditoría puede dar un ROJO P3
> falso por DA-038: esta sesión editó `chequeo-de-trabajo.md` (la lección del mutante). **Sigue esperando a Fran
> (regla 6):** la señal fuerte de arquitectura-se en el catálogo (DA-054).

> **2026-10-12 (sesión `814911bc`, CERRADA) — SIGUE: construir T20 en sesión nueva** (retome en [`RETOME.md`](RETOME.md)).
> Hecho: **T14 construido** (`e6d58bb`, L2-PTA-04): la puerta saca los bloques pegados, las notificaciones y los
> recordatorios antes de inferir; `fase_activa.py <ruta>` es lectura pura. Verificado por autotest (caso 17),
> [`probar-t14.py`](probar-t14.py) y el **efecto real** (una notificación con «telescopio» no lo dejó inferido; el mismo
> texto sin recortar sí). DA-045 arreglado sin validar (`f684f73`). **T20 diseñado**
> ([`docs/t20-cero-divergencias.md`](docs/t20-cero-divergencias.md), L2-DIV-01..05 con 0 VIOLA). **Divergencia viva
> encontrada y corregida:** el ESTADO copiaba el orden viejo de la lluvia §6; ahora la refiere. **Registrado:** DA-054
> (arquitectura-se no tiene señal fuerte en el catálogo, así que una débil de otro proyecto no cede: esta sesión entró
> frenada por la palabra de la materia de C en el retome) y la lección 382 (foldeada; perfil `4090cc3`).
> **Para Fran (regla 6, un freno):** ¿se le da a arquitectura-se una señal fuerte (p. ej. `arquitectura-se`) en
> `.claude/cascada.json`? Sin eso, cada retome de método que use ese vocabulario entra frenado. El retome nuevo lo esquiva
> sin la palabra (medido: no dispara nada; el viejo sí). `chequeo-completo`: un solo rojo, el legítimo de lo sin commitear.
> **La auditoría dio 1 ROJO, dicho y no maquillado:** P7 de `92520da` — el diseño de T20 escribe los L2-DIV-01..05 con
> su ID en `docs/t20-cero-divergencias.md` §5, fuera del dueño (`docs/10-requisitos.md`), y la auditoría los lee como
> citas a requisitos que no existen. Es la falla de T13 cometida por el método sobre sí mismo (y una copia de
> requisitos en dos lugares, que es T20). Se arregla con el paso (a) del retome: pasarlos al dueño leyendo el concepto
> «requisitos», y dejar en t20 §5 sólo la referencia. No se renombraron para callar al auditor.

> **2026-10-12 17:00 (sesión `de44da9d`, CERRADA) — SIGUE: T14 en sesión nueva** (el retome está al final de la
> respuesta de cierre y en [`RETOME.md`](RETOME.md)). Hecho: requisitos del método ([`docs/10-requisitos.md`](docs/10-requisitos.md)),
> **T13 construido** (`70871b2`; DA-027/028/029/033 arreglados), el mapa ([`docs/mapa-metodo-2026-10-12.md`](docs/mapa-metodo-2026-10-12.md)),
> la búsqueda (DA-039..DA-053, [`docs/hallazgos-2026-10-12.md`](docs/hallazgos-2026-10-12.md)), T14 diseñado
> ([`docs/t14-lo-que-pide-fran.md`](docs/t14-lo-que-pide-fran.md)) y el orden con las decisiones de Fran (lluvia §6).
> **Trampas que dejó:** (1) un proyecto en fase A–D sin requisitos queda frenado al entrar: es T13 andando, no un
> bug; (2) la puerta todavía infiere proyectos de texto pegado y de notificaciones (3 falsos frenos hoy): hasta T14,
> `-Excepcion` con motivo; (3) `encontrar-defectos.js` ya no cuenta un agente fallado como ronda seca; (4) el rojo de
> `puerta-afuera --autotest` dentro de `chequeo-completo` apareció una vez y no se reprodujo (corrido solo y en la
> limpieza, verde): intermitente, sin causa todavía (DA-020). **La auditoría de esta sesión dio 4 ROJOS, dichos y no
> maquillados:** P7 de tres commits de arquitectura-se hechos ANTES de que existieran sus requisitos (`f72a161`,
> `9377523`, `cb2aa5d`: no podían citar IDs; es la falla que T13 ataca, cometida por el método sobre sí mismo), y P7 de
> black, porque correr la compuerta de fase sobre su carpeta (`python .claude/hooks/fase_activa.py <ruta>`, sólo
> lectura) cuenta como acción —la puerta no la reconoce como lectura pura— y black está de verdad en Fase C sin
> requisitos. Sumar `fase_activa.py <ruta>` a las lecturas puras de la puerta entra en la sesión de T14.
> **Criterio de Fran para estas sesiones** (memoria
> `feedback_arquitectura-en-ultracode`): desempeño > costo > plazo; workflows diseñados y estimados por ronda.
>
> **2026-10-12 03:15 (sesión `de44da9d`) — sesión de arquitectura creativa en ultracode.** Producto y
> checkpoint: [`docs/lluvia-de-ideas-2026-10-12.md`](docs/lluvia-de-ideas-2026-10-12.md). **LÍNEA DE BASE**, medida al entrar (detalle y fuentes en el §0 del documento):
> efectividad — BLACK pieza 2 = 13 sesiones; 0 de 38 defectos validados; 6 de 22 proyectos en A–D sin requisitos;
> 2 de 21 sesiones auditadas con ROJO. Costo — `ses.met` mediana **87 712** (con T12 validada, 78 070: +12 % en 10
> días); entrada exigida por la puerta 105 697 (esta) a 448 352 (d7be1e49); recordatorio + cuadro ~2,3–2,9 K por turno;
> plan 65 % de la ventana de 5 h, 34 % semanal. Plazo — arranque con 12 medidores que suman 109,7 s; frenos 46 negadas
> en 2 115 decisiones (2,2 %), mediana 1 por sesión; esta sesión entró con 1 negada falsa (la palabra «BLACK» del retome).

> **2026-10-12 (cierre de (129)) — SIGUE: la sesión de arquitectura creativa en ultracode** ([`RETOME.md`](RETOME.md)).
> Fran: sesiones dedicadas sólo a encontrar y arreglar los errores conceptuales del método, no mecánicas sino creativas,
> para optimizar su desempeño al máximo (modificar, eliminar, agregar o evolucionar), en ultracode. El retome define la
> línea de base del triángulo (efectividad, costo, plazo), los workflows por fase (mapa → encontrar con lentes y
> escépticos → priorizar → diseñar) y la guarda de presupuesto. **T13 pasa a ser la primera implementación** que salga de
> esa sesión (su retome sigue en el insumo §5). Medido al cerrar: ventana de 5 h al 58 %, semanal al 33 %; este chat al
> 74 % de contexto, por eso el fan-out quedó para la sesión dedicada.

> **2026-10-12 (notebook, desde la sesión 129 de BLACK) — T13 diseñada, sin construir: «la fase manda».** Fran: «no
> quisiera que no se ejecute una arquitectura de NASA por un bobo error de no leer un hook o de esperar la palabra
> mágica». **Medido** con [`medir-fases.py`](medir-fases.py) (sale 1; control positivo telescopio OK; 0 reventados —
> la primera versión dio un cero falso por una tupla): 6 de 22 proyectos en fases A–D sin requisitos (apunte-iise B,
> arquitectura-se D, black C, cohete-de-agua A, minecraft-amigos D, software-de-vuelo D) y 8 fases sin tipo NASA.
> Las siete grietas (opt-in del catálogo, aviso sólo con `diseno`, P7 «NO APLICA», compuerta que informa sin
> verificar, PDP sin productos NASA, alcance y V&V inexistentes como artefacto, «el default es en frío») y los
> requisitos M-01 a M-06 en [`docs/insumo-2026-10-12-nasa-por-etiqueta.md`](docs/insumo-2026-10-12-nasa-por-etiqueta.md).
> **Hecho en (129):** M-06 (`.claude/arranque.md`: «leer en frío, descubrir con spikes»), `nucleo-ise` §2b «NASA con
> ágil», regla 11 del perfil, lecciones 377-379, la necesidad `lluvia-de-ideas` con su disparador medido, y **el
> registro de defectos de arquitectura** (pedido de Fran: «todos, en el archivo de mayor nivel, y que no se validen
> fácilmente»): `perfil-global/DEFECTOS-ARQUITECTURA.md`, vista de `perfil-global/arquitectura/defectos.jsonl`, que
> sólo escribe `perfil-global/herramientas/defectos.py` (cerrar exige commit + prueba + saboteador que la herramienta
> corre, y 3 sesiones auditadas después; autotest de 12 casos y sabotaje del verificador en rojo). Cargados **37**:
> D1-D14 de `docs/arquitectura.md`, A1-A12 del diagnóstico y los 11 de (129); DA-034 arreglado. **La auditoría de la
> sesión dio 1 ROJO (P3) y es del auditor, no de la sesión:** comparó el libro leído al empezar (185 líneas) con el de
> ahora (199, por la §2b agregada) — registrado como **DA-038** (38 en total, 37 abiertos); no se «arregló» releyendo. **Sigue
> (T13, próxima sesión de método):** M-01 a M-05 en `cascada_puerta.py --verificar`, `auditar-sesion.py` (P7),
> `fase_activa.py` y la puerta, cada uno con su saboteador y su control positivo parecido al real; el despliegue (qué
> proyectos quedan en rojo y desde cuándo) lo aprueba Fran. El retome está al final de la respuesta de esa sesión y en
> `proyectos/ingenieria/black/sesiones/RETOME-LOCAL.md` (el de BLACK, que va después).

> **2026-10-09 (PC) — la señal `punteros` dejó de frenar BLACK (lección 372).** El retome de esta sesión la reprodujo: el pedido decía «punteros» y «BLACK», y la puerta negó el primer comando por software-de-vuelo (se declararon dos excepciones con motivo). Leído el impacto original (lección 331, commit `1a1722a`: un ejercicio de punteros a función guardado en Documentos porque el pedido no nombraba la materia), Fran aprobó: `.claude/cascada.json` parte las señales en `senales` (fuertes) y `senales_debiles` (`punteros`, `programación` de software-de-vuelo); `inferidos_de` en `.claude/hooks/cascada_puerta.py` hace ceder la débil si el pedido nombra otro proyecto con una fuerte o la sesión ya está en otro (declarado o inferido por fuerte; un proyecto con excepción NO cuenta), y deja un aviso de una línea sin freno. `--verificar` valida también las regex débiles. **Verificación:** caso 15 del autotest (331 en rojo; 372 y el turno siguiente pasan; la excepción no es contexto; regex débil rota → `--verificar` en rojo) y dos mutantes, cada uno visto en SU caso; con el catálogo real, tres pedidos reales: el 331 frena por software-de-vuelo, el retome de BLACK sólo por black (+ aviso), «programación … AED» por clases-aed (+ aviso). Diseño en [docs/t11-cascada-obligatoria.md](docs/t11-cascada-obligatoria.md) §4.6. **Descubierto, declarado:** un pedido que mezcla BLACK con un ejercicio de la materia no frena por la materia (lo atajan el aviso y la carpeta local). **Sin tocar, visto:** el `ESTADO_ACTUAL.md` de software-de-vuelo figura atrasado desde `1a1722a` (tocó su HANDOFF y no su ESTADO). **Lección 373** (perfil-global `herramientas`, foldeada en «que decida por el rol»): el nombre es exclusivo, el vocabulario no. **Barrido del catálogo:** candidatas a débil, **sin falso positivo medido** y por eso sin tocar (regla 6, y nada para hipotéticos): `asincrónica` (clase-asincronica-3; choca con «comunicación asincrónica» de UART) y `entrenamiento` (coaching). Si una frena de más, se pasa a `senales_debiles` con el sí de Fran; el caso 15 del autotest ya cubre el mecanismo. **Sigue:** T2 (un dueño por dato), camino crítico.

> **2026-10-06 (PC) — T7 bis: el verificador de la nube.** Fran pidió poder seguir **cualquier** proyecto desde la nube. Medido antes de construir: el libro y la puerta llegaban (T7), pero había **cinco rojos que nadie veía**: `catedras` y `clases-aed` con un commit sin pushear, el núcleo de `perfil-global` regenerado y sin commitear, y **la memoria de la PC no estaba en ningún repo** — la puerta exige 7 memorias (6 de `materia`, 1 de `diseno`, 1 de `nueva`), así que en la nube **toda sesión de materia quedaba trabada** (confirmado por el simulacro: 8 faltas × 22 proyectos). Construido: `.claude/nube/estado-nube.py` — capa rápida en el arranque (cada repo de MAPA §2 commiteado y pusheado; memoria espejada por MD5 sin `\r`), `--simular` (clona todo desde `origin/*` a un temporal, instala el perfil con `traer-perfil.sh` en un HOME falso y le pide a la puerta lo exigido para cada proyecto × necesidad), `--traer <p>` para la nube, `--sincronizar-memoria`, y `--probar` (saboteador; su última mitad corre el simulacro **sin** la memoria y exige el rojo, y **con** ella exige que no falte ninguna — dio MAL una vez con razón: `traer-perfil.sh` nuevo sin pushear). Espejo en `perfil-global/memoria` (privado). `traer-perfil.sh` instala la memoria en `~/.claude/projects/<slug>/memory`. **Ojo para `metodo-agustin`:** `perfil-global/memoria/` es personal; el exportador del núcleo tiene que excluirla. **Límite declarado:** una memoria escrita EN la nube no vuelve sola (se anota en el HANDOFF del proyecto).

> **2026-10-02 (PC, cierre) — T7 CERRADA.** La rama de la nube (`850431c`) entró a `main` por fast-forward. Detalle en [docs/t7-paridad-nube.md](docs/t7-paridad-nube.md) §4 quinquies, «Cierre». **(1)** El exigido inexistente que dejaba pasar era una clase: en la nube **todo** `perfil-global/...` y las **skills** daban NO EXISTE y la puerta los salteaba (una `diseno` no pedía NASA). Arreglado en tres lados: la puerta niega y nombra `traer-perfil.sh`; `perfil-global/` resuelve al lado del árbol (o `$PERFIL_DIR`); `traer-perfil.sh` instala y mide las skills. Autotest de la puerta en verde con 6 casos nuevos, y los 2 de la clase **MAL con un mutante**; `traer-perfil.sh --probar` **FALLA con el viejo**. **(2)** `cascada.ps1 <p>` sin `-Necesidad` reventaba (variable que tapaba `entrada()`) y `-Necesidad ninguna` decía «sin declarar»: arreglados (decisión (1) de la validación de T11, cerrada). **(3)** Decidido: el Read previo a declarar cuenta (**confirmado** por caso); el Bash de sólo lectura pasa salvo encadenado (`cd && grep` frena, a propósito); no hay necesidad liviana para anotar (decisión (2) de T11: `-Excepcion` es la salida barata). **(4)** Retome (`perfil-global/apertura-proyecto.md`): punto 1 no recorta lo que exige la puerta; punto 7 nuevo, medir **efectos**. Lecciones 328-329 foldeadas, perfil instalado. **Sigue:** T2 (un dueño por dato), camino crítico; R6 vive ahora en T5. **Queda de antes:** software-de-vuelo (otra sesión, `materia`); autotests de `black/herramientas/` fuera de suite (sesión de BLACK).

> **2026-10-02 (nube real) — T7: la puerta medida en la nube, las cinco en verde; R2 cerrado.** Detalle y evidencia citada en [docs/t7-paridad-nube.md](docs/t7-paridad-nube.md) §4 quinquies, «Medido en la nube real». **(1)** sin PowerShell (rc 1), con `python` y `python3` (3.11.15); `CLAUDE_PROJECT_DIR` está **vacía en el shell del tool Bash** pero puesta en el de los hooks (tres scripts emitieron su propio texto con rutas `$CLAUDE_PROJECT_DIR/...`): el `echo` del retome medía el actor equivocado. **(2)** el ROJO de `traer-perfil.sh` llegó al contexto al abrir; `add_repo` + clone y dio `[OK]`. **(3)** la puerta negó el Edit sin declarar y nombró `bash .claude/cascada.sh` (también frenó un `grep` por Bash). **(4)** `cascada.sh arquitectura-se -Necesidad metodo` listó 6 rangos (46 K caracteres), leídos, y el mismo Edit pasó. **(5)** `fase_activa` inyectó la compuerta (Phase D) en el primer Read del proyecto. Nada construido, nada emparchado. **Observaciones, no rojos:** el retome pedía leer dos tramos y la puerta exigió 46 K (la observación (2) de T11, ahora en la nube); el Bash de sólo lectura también se frena; un Read previo a declarar cuenta (`probable`). **Sigue en T7:** §5, puntos 1-2 (el perfil ya no necesita copia, §4 quater), y decidir el exigido inexistente que deja pasar (fila del hallazgo). **Queda de antes:** software-de-vuelo (otra sesión, `materia`).

> **2026-10-02 (PC, 2.ª de retome) — T7 punto 4 HECHO: la puerta anda en la nube.** Detalle en [docs/t7-paridad-nube.md](docs/t7-paridad-nube.md) §4 quinquies. **(1)** `.claude/cascada.sh` (envoltorio de `--exige` con `-Necesidad`/`-Excepcion`, `python` o `python3`); la puerta lo reconoce y su deny nombra el comando de esa máquina; autotest +3 casos, 2 MAL con el reconocimiento viejo; probado en WSL con sólo `python3`. **(2)** `settings.json`: la puerta **sin gate** en sus tres entradas, con respaldo `python3` y rc 2 si no hay intérprete; `probar-settings.py` casos 6 reescritos (3 FAIL con el viejo, verde con el nuevo); en la sesión viva la puerta siguió frenando. **(3)** `fase_activa` en Linux **sí habla** con rutas POSIX: hipótesis refutada. Su autotest estaba rojo en los dos sistemas (esperaba BLACK en Fase B) y nadie lo corría: caso sintético + estructura sobre el real, y enganchado en `chequeo-completo` (entero en verde: 10 medidores, 17 saboteadores). Lecciones 326 y 327 (foldeadas, perfil instalado). **Hallazgo sin arreglar (fase D):** un archivo exigido que no existe hace que la puerta pase en silencio (en la nube sin perfil, `typst`); decisión de diseño anotada en el doc. **Ruido conocido:** dos renglones `prueba` de arquitectura-se en `~/.claude/hooks/cascada-excepciones.log` (19:04, sesión `a0bb32c6`) son una prueba a mano, no excepciones reales (lección 327); y cada excepción se anota dos veces (Pre y Post), `probable` desde antes. **Queda:** (4) para Fran, una sesión real en la nube con `perfil-global` agregado; (5) software-de-vuelo, otra sesión (`materia`). Los autotests de `black/herramientas/` (`v4_registro`, `censo_ab`, `parpadeo_escala`) tampoco están en ninguna suite general: mirarlo en una sesión de BLACK.

> **2026-10-02 (PC, retome con el libro nuevo) — T7: R3 medido, `settings.json` trackeado, el libro se trae solo.** Cuatro de los seis puntos del retome hechos, cada uno con su saboteador visto en rojo (detalle en [docs/t7-paridad-nube.md](docs/t7-paridad-nube.md) §4 quinquies): **(1)** `PYTHONUTF8=1` vive en `bootstrap.ps1` (paso 0 bis, medido por efecto) y `MAQUINA-NUEVA.md`; **(2)** R3 **confirmado**: el harness de Windows corre los hooks por Git Bash y expande `$CLAUDE_PROJECT_DIR`; `.claude/settings.json` pasó a trackeado con esa variable (opción a), gate por capacidad (`command -v powershell`), y la puerta siguió frenando en la sesión viva; saboteador nuevo `.claude/probar-settings.py` (16 casos) dentro de `probar-hooks.ps1` (53 en verde); **(3)** en la nube `SessionStart` corre `traer-perfil.sh` solo (probado simulando la nube; en la nube real, `hipótesis`); **(4)** `nuevo-proyecto.ps1` escribe la fila de `cascada.json` (`probar-nuevo-proyecto.ps1`, 11 casos, 11/11 rojos con la versión vieja, en `chequeo-completo`). `claude -p` no sirve para probar hooks desde la app (no hereda el login): lección 325, `fuera`. **Quedan:** (5) software-de-vuelo (otra sesión, necesidad `materia`; lo de la placa lo hace Fran); (6) la App de GitHub: **cerrado**, Fran la miró: «Todos los repositorios», ya ve los repos privados (con `gh` da 403, no se puede medir desde la sesión). **Sigue en la T7:** `cascada.sh` (§3 punto 4) para sacarle el gate a la puerta en la nube, y una sesión real en la nube que mida las tres `hipótesis` del §4 quinquies.

> **2026-10-02 (cierre de la tanda en la nube) — `cierre-desde-la-nube.ps1` corrido ENTERO en la PC, todo en verde** (pasos 0 a 6: `PYTHONUTF8=1` fijado, estructura, `perfil-global` al día, 6 repos privados, saboteadores en Windows, publicación por MD5, `_Min_Stack_Size` medido). **Lo que queda de la T7, en orden:** (1) en la PC, `perfil-global\install.ps1` para que la regla 16 y el núcleo nuevo lleguen a `~/.claude` local (el pull no los instala); (2) sumar `PYTHONUTF8=1` a `bootstrap.ps1` / `MAQUINA-NUEVA.md`, que es su dueño (hoy sólo lo fija el script de cierre); (3) R3 en Windows y la opción (a) del §4 bis: `settings.json` trackeado con `$CLAUDE_PROJECT_DIR`, para que los hooks corran en la nube; (4) que la sesión de la nube corra `traer-perfil.sh` sola (hoy depende de leer el aviso del `CLAUDE.md`).

> **2026-10-02 (nube, 7.ª) — REGLA 16, EL LIBRO PRIMERO (la lección que Fran llamó la más importante).** Esta sesión trabajó toda la tanda **sin el perfil**: el retome decía «no existe en la nube, no pelear» y nadie lo midió; `perfil-global` se suma con `add_repo` en un minuto. Seis de sus errores ya eran lecciones del núcleo. Arreglo en tres capas: **(1)** el `CLAUDE.md` de `claude-acceso` (lo único que llega solo a cualquier clon) abre con el bloque «EL LIBRO PRIMERO»; **(2)** `.claude/nube/traer-perfil.sh` lo trae, lo instala en `~/.claude`, mide el efecto y lista qué leer; sin perfil da rojo y dice cómo (saboteador `--probar`: TODO BIEN, 3 casos); **(3)** en `perfil-global` (`a03a500`): regla 16, paso 0 del retome, primera sección del núcleo, 7 viñetas foldeadas, y 8 lecciones con su nivel (324 en total). Además, regla 15 aplicada a lo que había quedado emparchado: encabezados de `template.c` leídos de la fuente por el verificador (saboteador nuevo, 9 casos), y `PYTHONUTF8=1` como paso 0 del cierre para toda la clase del encoding. **Para la T7:** R1 queda cubierto *sin copia generada* (el perfil se trae del repo con `add_repo`, así que no hay copia que envejezca, y R4 deja de hacer falta para el perfil); lo que sigue faltando en la nube son los **hooks** (la puerta, `fase_activa`), §4 bis punto 1.

> **2026-10-02 (nube, 6.ª) — `cierre-desde-la-nube.ps1` corrido en la PC: pasos 1, 2 y 3 en verde** (los 5 repos propios que faltaban, creados **privados** en GitHub; verificador del apunte 49 en verde en WSL). **Frenó en el 4:** `probar-verificar-ejemplos.py` reventaba en Windows porque el subproceso escribía en cp1252 (las comillas `‘ ’` de gcc como `0x91`) y se leía como UTF-8. Arreglado (`PYTHONIOENCODING=utf-8` al hijo, `errors="replace"`) y probado reproduciendo el fallo con `PYTHONIOENCODING=cp1252`: antes revienta, ahora TODO BIEN. `claude-acceso` queda **público** (decidido). `MAPA.md` §2 al día. **Lección para `aprender.py`**: *un script que lee la salida de otro Python fija el encoding de los dos lados.* Síntoma: TODO BIEN en Linux, `UnicodeDecodeError 0x91` en Windows, en el mismo commit. Regla: `PYTHONIOENCODING=utf-8` en el `env` del hijo, y probar el saboteador con `PYTHONIOENCODING=cp1252` antes de darlo por portable. Opuesto: suponer que «anda en la nube» quiere decir «anda en la PC».

> **2026-10-02 (nube, 5.ª) — corrido en la PC: pasos 1 y 2 en verde (regla 8 ya en verde), frenó en el 3** por `catedras/fisica-espacial/iluminacion-final.pdf`. Fran decidió: todo lo privado a GitHub privado (T7 §4). El paso 3 ahora crea **privados todos** los repos propios sin remote, instala `gh` si falta, y frena sólo si un remote es público o hay un archivo de más de 95 MB. **Probado en Linux** con pwsh 7.4, `gh` simulado y remotos locales: crea y sube el que no tiene remote, `pull`/`push` del que tiene, y con un remote PUBLIC frena antes de cualquier push. Sin probar todavía: `winget` y `gh auth login` reales (sólo existen en Windows).

> **2026-10-02 (nube, 4.ª) — `herramientas/cierre-desde-la-nube.ps1`: lo que vuelve de la nube a la PC, en un comando.** Pull + `verificar-estructura`, commit/pull/push de `perfil-global`, crea `catedras` privado en GitHub con `gh` (se frena si hay PDF/PPT/ZIP trackeados), verificador y saboteadores del apunte de C, `publicar-apuntes` y `-Verificar`, y mide `_Min_Stack_Size` en los `.ld` del workspace de STM32. Se frena en el primer rojo; log en `%TEMP%\cierre-desde-la-nube.log`. **Sin correr en Windows todavía**: sólo se verificó que parsea (pwsh 7.4 en Linux). `ErrorActionPreference` en `Continue` a propósito (PS 5.1 convierte el stderr de git en error). Es el embrión del R6 de la T7 al revés; no toca nada vivo (regla 4).

> **2026-10-02 (nube, 3.ª) — regla 8 en rojo, arreglada.** Este HANDOFF tenía un BEL (0x07) desde el commit `d2b090b`: «`C:\`… `aprender.py`» pasó por una capa que interpretó `\a` como escape, y quedó «prender.py» con un carácter invisible delante; en el mismo renglón se había perdido `$CLAUDE_PROJECT_DIR` (quedaba «expanden \ (si no…»). `verificar-estructura.ps1` lo vio (regla 8) en la PC. Barrido de todo lo trackeado: el único otro caso es el `.txt` ya declarado en `controles-permitidos.json`. **Lección para `aprender.py`** (la registra la PC): *texto con barras invertidas se escribe sin capa de escapes.* Síntoma: «prender.py» y un FAIL de regla 8 en un HANDOFF recién escrito. Regla: lo que lleva `\` (rutas de Windows, regex) se escribe con la herramienta de archivos o con un *heredoc* entre comillas (`<<'EOF'`), nunca dentro de un string que el shell o Python interpretan. Opuesto: pasar rutas `C:\...` por `echo`, `-c "..."` o un string normal de Python.

> **2026-10-02 (nube, 2.ª sesión) — T7 con evidencia nueva y las dos decisiones de Fran.** La causa raíz de que no corran hooks en la nube es que `.claude/settings.json` **no está en el clon** (gitignored, lo genera `instalar-hooks.ps1`): el punto 3 del diseño no alcanza tal cual. Fran dijo **sí** a las dos preguntas del §4 (método público sin lecciones; criterios de Leandro en resumen público, ya hecho a mano). Todo en [docs/t7-paridad-nube.md](docs/t7-paridad-nube.md) §1, §4 y §4 bis. Sigue sin construirse nada: R3 primero, en la PC.

> **2026-10-02 (noche, plan al 97 %) — T7 ADELANTADA: paridad nube/local.** Fran pidió un método general para pasar a la nube sin pensar el «cómo». Medido: en la nube no corre ningún hook (rutas C:\), el perfil es repo privado, aprender.py no está. Diseño y requisitos R1-R7 en [docs/t7-paridad-nube.md](docs/t7-paridad-nube.md); **nada construido todavía**. Primero R3: probar en Windows que los hooks expanden `$CLAUDE_PROJECT_DIR` (si no, la puerta local falla abierta). Rojo abierto: carrera sin entrada en .claude/cascada.json.

> **2026-10-02 (tarde) — VALIDACIÓN 5 DE 5 de T11/T12: la sesión de BLACK (114)**, `eb1dd110` (caliente, con Fran
> jugando; cerró la Fase B de BLACK y abrió la C). **CIERRA la validación de T11 y T12.**
> **T11** (`medir-cascada.py`): las **dos** filas de esta sesión cumplen (BLACK y el cierre en arquitectura-se, que
> declaró `metodo` y leyó los seis rangos). La puerta frenó 3 veces, las tres legítimas: el concepto `pcsx2` (una
> memoria), **un rango de `chequeo-de-trabajo.md` que se corrió de línea** porque la misma sesión agregó una lección y
> corrió `install.ps1` (la puerta pidió releerlo: anda como debe, el rango sigue al archivo), y la necesidad sin
> declarar en arquitectura-se. Período: **7 de 9, «NO cumple (2 sin leer)»**, las mismas dos filas de cierre de (111)
> y (112). **Balance de las cinco validaciones:** las filas de PROYECTO (BLACK) cumplieron **5 de 5**; las de CIERRE
> en arquitectura-se, **3 de 5** (las dos que no, de antes de que el retome pidiera leer). Contra la línea de base
> (1 de 113), T11 **funciona** para lo que fue hecho: entrar a un proyecto leyendo lo que hace falta. Lo que la
> validación deja para decidir: (1) `-Necesidad ninguna` sigue imprimiendo «NECESIDAD SIN DECLARAR» (**2 de 2**,
> `probable`: `ninguna` no registra; con `metodo` sí); (2) el cierre de una validación cuesta ~36 K caracteres de
> lectura para anotar un párrafo: conviene una necesidad liviana para «anotar en HANDOFF» en vez de que la sesión
> declare `metodo`.
> **T12** (`medir-costo.py --ultimas 3`): esta sesión **ses.met 78 070**, cuadro/turno 1111, al-paso 8143, **nested 0**;
> mediana de las tres 78 070 contra **131 889** antes de T12: la baja de −41 % **se sostiene en sesiones reales**. La
> entrada de ésta (200 203) suma dos declaraciones de BLACK (la segunda por el rango corrido) y la de cierre.
> **Sigue:** T2 (un dueño por dato) del camino crítico; y decidir (1) y (2) de arriba en T11.

> **2026-10-02 (mediodía) — VALIDACIÓN 4 DE 5 de T11/T12: la sesión de BLACK (113)**, `f885a69f` (caliente, pantalla
> libre; V1–V3 confirmadas con control). **T11** (`medir-cascada.py`): las **dos** filas de esta sesión cumplen —BLACK
> y también arquitectura-se: esta vez el cierre declaró `metodo` y leyó los seis rangos (~35 K caracteres) antes de
> anotar acá—; la puerta frenó una vez en cada proyecto (BLACK por `abrir-sesion.ps1` y por el concepto `pcsx2`;
> arquitectura-se por la necesidad sin declarar). El período da **5 de 7, «NO cumple (2 sin leer)»**: las dos son las
> filas de cierre de (111) y (112), que no se pueden arreglar después. **Observación para T11:** cumplir el ritual de
> cierre cuesta ~10 K tokens para anotar un párrafo — el protocolo de validación pide más lectura que la tarea; si se
> quiere que el cierre cuente, conviene una necesidad liviana (p. ej. `ninguna` que exija sólo HANDOFF), no saltearlo.
> Y `-Necesidad ninguna` desde PowerShell imprimió «NECESIDAD SIN DECLARAR» (`hipótesis`: `ninguna` no registra como
> declaración en este camino; con `metodo` sí). **T12** (`medir-costo.py --ultimas 3`): esta sesión todavía no sale en
> el listado (salen `18728731`, `a97df594`, `ba7b0eec`; mediana ses.met 78 813, entrada 128 457, al-paso 8795,
> nested 7204). Falta: la validación 5 (el retome de BLACK la pide).

> **2026-10-02 (mañana) — VALIDACIÓN 3 DE 5 de T11/T12: la sesión de BLACK (112)**, `18728731` (frío + una sonda en
> vivo; cortada una vez por el límite de uso y retomada en el mismo chat). **T11** (`medir-cascada.py`): la fila de
> BLACK leyó las cuatro piezas antes de actuar y declaró la necesidad (sí); la puerta frenó una vez por concepto
> (`pcsx2`) y se leyó lo pedido. El total del período da **3 de 5, «NO cumple (2 sin leer)»**, y los dos «sin leer»
> son las filas de **arquitectura-se** de (111) y (112): el ritual de cierre de la validación (anotar acá sin leer
> el proyecto, como pide el retome). **Observación para T11:** el medidor cuenta ese cierre como incumplimiento — el
> protocolo de validación choca con su propio medidor; y dio «excepciones usadas: 0» con una `-Excepcion` corrida
> antes de medir (`hipótesis`: no la cuenta, o la cuenta por otra fuente). **T12** (`medir-costo.py --ultimas 3`):
> esta sesión todavía no aparece en el listado (salen `a97df594` y `ba7b0eec`; mediana ses.met 78 813, entrada
> 128 457, al-paso 8795); la entrada que exigió la puerta acá fue ~128 K caracteres. Falta: validaciones 4 y 5 (el
> retome de BLACK pide la 4).

> **2026-10-02 (madrugada del 3) — VALIDACIÓN 2 DE 5 de T11/T12: la sesión de BLACK (111)**, `a97df594`, de
> noche y sin Fran. **T11** (`medir-cascada.py`): leyó las cuatro piezas antes de actuar y declaró la necesidad,
> **2 de 2** sesiones del período → **100 %, cumple**; la puerta frenó una vez por concepto (`pcsx2`, una memoria) y se
> leyó lo que pedía; 1 excepción usada, registrada, para anotar esto sin leer el proyecto. **T12**
> (`medir-costo.py --ultimas 3`): esta sesión ses.met **77 901** (mediana de las 3: 124 829), cuadro/turno 1079,
> entrada 110 868, al-paso 16 339, **nested 0** (se leyó y editó en `perfil-global/`: cumple). Observación: al-paso
> es el más alto de las tres (16 339 contra 8795 de mediana) por una sesión larga con muchas herramientas distintas.
> Falta: validaciones 3 a 5 (el retome de BLACK ya pide la 3).

> **2026-10-02 (noche) — LO ÚLTIMO. T12 CONSTRUIDA y T11b cerrado en lo que
> sobrevivió.** Medido con `medir-costo.py --simular`: sesión −41 %, turno
> −68 %, entrada −64 % (`docs/t12-simplificar.md` §9). Fran pidió el cuadro con
> la fase por su nombre NASA y los subtítulos fusionados: ahora es **un solo
> bloque de 14 líneas** (molde y spec en `perfil-global/apertura-proyecto.md`;
> los nombres NASA y su criollo los da `fase_activa`). El enrutador es vista
> corta (la fila ya no copia el estado; `cascada.ps1` sólo vigila por fecha a
> la fila que nombra una fase). La fuente del perfil es
> `perfil-global/CLAUDE-global.md`. `chequeo-completo` entero en verde.
> **Sigue:** BLACK en chat nuevo (`proyectos/ingenieria/black/sesiones/RETOME-LOCAL.md`),
> que es además la sesión 2 de 5 de la validación de T11 y T12; en ella mirar
> con `python proyectos\ingenieria\arquitectura-se\medir-costo.py` que la
> columna *nested* dé 0 al leer en `perfil-global/`. Después de BLACK, T2 (un
> dueño por dato) del camino crítico. **Fran:** apagar los plugins de SEO y
> Adobe en su cuenta de claude.ai.

> **2026-10-02 (tarde, 2.ª) — LO ÚLTIMO. T12 paso 2 escrito: la matriz de
> todo el método** (`docs/t12-simplificar.md` §7: 25 piezas, 5 recortadas con
> su resta, 1 sale, T11b partido en entra/diferida). **Sigue el paso 3, la
> poda, en el orden de §7.5**: (1) catálogo de la puerta, (2) enrutador corto
> —las dos vivas al guardar, sin install—; después (3)-(5) en el perfil, con
> `install.ps1` + `verify-install`. Falta escribir §8 (las dos preguntas a
> Fran: si lee los dos cuadros en una pregunta suelta; si usa los plugins de
> SEO y Adobe). Se cortó por el límite del plan, con todo commiteado.

> **2026-10-02 (tarde) — T12, paso 1 de 5: el costo ANTES está
> medido** (`docs/t12-simplificar.md` §6; instrumento `medir-costo.py`, semilla
> de P10). Lo que cambia el orden de la poda: el **enrutador** (`CLAUDE.md`
> raíz, 54,6 K) es el 43 % del costo fijo; la spec de los cuadros se paga en
> cuatro lugares; leer en `perfil-global/` recarga su `CLAUDE.md` (18 K
> duplicados); `al-paso` reinyecta lo que la puerta ya hizo leer. **Sigue el
> paso 2: la matriz de cumplimiento de TODO el método** (pieza, impacto
> original, costo medido, veredicto), después podar con saboteador. **De
> paso:** la puerta perdía lecturas hechas en paralelo (append de Windows no
> atómico entre procesos): candado del SO en `cascada_puerta.py`, caso nuevo
> (1057/1200 sin candado, 1200/1200 con), autotest 23/23; lección registrada y
> foldeada en `chequeo-de-trabajo.md` del perfil, **sin `install.ps1`
> todavía** (se dejó para después de la renovación del plan, que estaba al
> 88 %: un install cortado a la mitad es lo único que deja la máquina sucia).
> Validación de T11: esta sesión es la 1 de 5 (declaró `metodo,diseno`, leyó
> 17 rangos, la puerta frenó una vez de más por el defecto del append).

> **2026-10-02 (01:05) — LO ÚLTIMO, y REORDENA lo de abajo. Fran aceptó las
> críticas y pidió simplificar.** Le dije que el método crece por acumulación
> (cada falla suma una capa y no se saca nada; hoy, para editar un párrafo,
> hubo que releer ~37 K tokens), que los requisitos absolutos empujan a más
> maquinaria y que el método se come la ventana de 5 h. Respondió: «ingeniá
> vos la simplificación, con los libros; yo aporto intuición; sensatez antes
> que orgullo». **Por eso la próxima sesión NO arranca por T11b** (sumaría
> cuatro piezas más): arranca por **T12, simplificar**, y de T11b entra sólo
> lo que sobreviva a esa poda (candidato firme: el `--nivel` de la regla 15,
> que es barato). Plan de T12 en el mensaje de retome de esta fecha.

> **2026-10-02 (00:40–01:00) — LO ÚLTIMO. Fran respondió y abrió T11b.** Dijo:
> las necesidades son abiertas (si una no encaja, clase nueva o requisitos);
> buscar las herramientas y el respaldo de cada tarea; ser ingeniero aunque la
> tarea sea de albañilería; validar con **más de 3** sesiones (quedó en 5); y
> **regla 15**: un error evitable frena la tarea y se arregla uno o n niveles
> más arriba, no con un parche. **Hecho (escrito y en el catálogo):** clase
> `nueva` (requisitos), campo `herramientas` con respaldo en cada clase (lo
> imprime `cascada.ps1`), reglas 14 ampliada y 15 en el perfil, dos memorias.
> **Falta diseñar e implementar (T11b, la próxima sesión):** (1) que la regla
> 15 tenga freno —`aprender.py agregar --nivel parche|herramienta|regla|flujo|meta`
> obligatorio, `parche` solo rechazado sin `--por-que-no-mas-arriba`, con su
> caso en `probar-chequeo-lecciones.ps1`—; (2) `--verificar` exige que cada
> clase tenga herramientas y una de respaldo; (3) la puerta, ante una
> necesidad desconocida, dice «creá la clase o declarala `nueva`», y
> `medir-cascada` cuenta los `nueva` repetidos (señal de clase que falta);
> (4) **medir** cuántas sesiones actúan fuera de todo proyecto (la puerta no
> las ve) antes de decidir si la «albañilería» necesita puerta propia.

> **2026-10-02 (00:00–00:35) — LO ÚLTIMO. T11 CONSTRUIDA: la puerta de la
> cascada.** Pedido de Fran al cerrar BLACK (110), con prioridad máxima.
> Medido antes (censo, `perfil-global/herramientas/medir-cascada.py --desde
> 2026-09-01`): **1 de ~110** entradas sesión × proyecto leía ESTADO + HANDOFF
> + PDP + contrato antes de su 1.ª acción; BLACK abría 7 de 28. Construido:
> `.claude/cascada.json` (catálogo: base, 7 necesidades, 3 conceptos, 20
> proyectos), `.claude/hooks/cascada_puerta.py` (PreToolUse deny + registro +
> CLI `--exige/--verificar/--autotest`), `cascada.ps1 -Necesidad/-Excepcion`,
> instalado por `.claude\instalar-hooks.ps1`, medidor `--verificar` en la capa
> rápida y `--autotest` (22 casos, con mutante) en los saboteadores;
> `probar-cascada` y `probar-hooks` en verde con la puerta instalada. Diseño:
> [`docs/t11-cascada-obligatoria.md`](docs/t11-cascada-obligatoria.md); A12 en
> el diagnóstico. **Validación 1 de 4, esta sesión** (es de transición: empezó
> antes de la puerta, así que `medir-cascada` no la cuenta): frenó, se declaró
> `metodo,diseno`, se leyeron 16 rangos (~37 K tokens) y pasó; encontró **cuatro
> defectos de frontera real** que el autotest no veía, todos arreglados con
> caso. La salida explícita se usó una vez (nota en el retome de BLACK) y quedó
> en `~/.claude/hooks/cascada-excepciones.log`. **De paso, pedidos de Fran:**
> reglas 13 (al chat lo que cambia, en su idioma; lo técnico al repo) y 14
> (pregunta de marco y preguntarle para aprender) en el perfil global, y tres
> memorias de feedback. **Sigue:** las 3 sesiones reales que validan T11 (la
> primera es BLACK, ya anotado en su `sesiones/RETOME-LOCAL.md`); después, T2.

> **2026-09-29 (00:30–00:50) — LO ÚLTIMO. T1 CERRADA: el paso 6 validó en 3
> sesiones reales limpias.** Contadas desde los saboteadores (28/09 21:42:33),
> como fijó la corrección de abajo: `53e404af`, `e5fa731f` (Escritorio) y
> `b3a19cc1` (ésta); `medir-inyeccion --solo despues` sobre esa ventana = 3
> sesiones, 0 cortados, 0 cancelados; `disparos.log` sin ERROR. **El medidor
> tal cual anclaba en 23:44:41 y daba 2:** esa escritura la hizo **la app** al
> enviarse el primer mensaje de la sesión del Escritorio (al segundo, sin
> herramienta corrida; ningún hook cambió después de 21:43; `probable`). Se
> midió con una copia fechada (`--settings <copia con mtime 21:42:33>`).
> Lección 298 (`fuera`) y `perfil-global/PENDIENTES.md` §11 (anclar por
> contenido, no por mtime). **Validación cerrada, así que se corrió
> `install.ps1`:** PENDIENTES §10 cerrado (líneas de 295 y 296 escritas; núcleo
> 201 reglas; `verify-install` verde). **De paso:** `install.ps1` leía
> `settings.json` sin `-Encoding` y le agregaba una capa de mojibake cada vez
> que la app lo dejaba sin BOM (la raya de `autoMode`, desde las 20:50 del
> 28/09): seis lectores arreglados en cuatro scripts, probado en réplica
> (viejo 1 capa / nuevo limpio), 9 rayas reparadas con `autoMode` igual al
> respaldo limpio, `probar-guardia-fanout` 5/5. Lección 297 (foldeada).
> **Sigue T2 «un dueño por dato»**, con el alcance fijado en `ESTADO_ACTUAL.md`
> (entran las rutas locales a mano y `fuera-del-sistema.txt`; el censo fuera
> del Escritorio y el contenedor que oculta a sus hijos van a P10). T2 es
> diseño: Opus, esfuerzo alto, un hilo. Primer paso: la tabla dato → archivo
> dueño, medida sobre el disco (qué datos se repiten y dónde), no de memoria.
> **Fran pidió que la próxima sesión real de prueba sea la guía de IDEs de
> `software-de-vuelo`** (STM32 con VS Code y Wokwi): sirve de dato para P10.
> **Hecha en esta misma sesión, y ya es dato:**
> [`docs/insumo-2026-09-29-sesion-ides.md`](docs/insumo-2026-09-29-sesion-ides.md)
> — Fran corrigió tres veces en vivo cosas que ya pide en otros proyectos
> (método del profe primero, formato de los apuntes, público ≠ personal) y
> ninguna capa se las trajo a la sesión; el detector de «sin declarar» sólo ve
> `apunte.pdf`; y el núcleo pierde la regla cuando la viñeta abre con un
> anuncio. Entra al alcance de T2/T10 junto con el insumo del Escritorio.

> **CORRECCIÓN 23:35 — la cuenta del paso 6 es 1 de 3–5, no 2.** Los
> saboteadores reescriben `~/.claude/settings.json` (21:42:33) y el medidor
> cuenta desde ese cambio: hoy da «1 sesión posterior». No correr
> `-SoloSaboteadores` durante la validación. Próxima sesión: «2 de 3–5».
>
> **2026-09-28 (noche, 6.ª) — Paso 6 de T1: sesión 2 de 3–5 [ANULADA, ver arriba]
> LIMPIA** (`--solo despues`: 2 sesiones, 0 cortados, 0 cancelados;
> `disparos.log` sin ERROR). No se construyó nada. **ACTUALIZACIÓN 23:31: la
> clave real `rclone` YA disparó en uso real (7 viñetas, archivo de estado de la
> sesión creado); el pendiente de abajo quedó cerrado.** (Antes: ninguna clave real de
> `al-paso` disparó todavía** desde el cambio de settings de las 21:17
> (`al-paso-estado/` sólo tiene el archivo de las 21:11; las líneas de las
> 21:35 son muestras del medidor): en la próxima sesión, usar una clave real
> (`rclone`, un Edit, `typst`) y ver que aparezca su archivo de estado.
> `chequeo-completo -SoloSaboteadores`: **14/14 + 9 medidores de limpieza en
> verde** (el rojo del 28/09 no se reprodujo; el de estructura tardó 257 s).
> Próxima: mismo comando, anotar «3 de 3–5»; si es la 3.ª–5.ª y limpia, cerrar
> el paso 6 y elegir T2 (`docs/diagnostico-2026-09-28.md`, sólo su sección).

> **2026-09-28 (noche, 5.ª) — LO ÚLTIMO. Paso 6 de T1: sesión 1 de 3–5
> LIMPIA** con el hook al paso instalado (`--solo despues`: 1 sesión, 0
> cortados, 0 cancelados; `disparos.log` sin ERROR). No se construyó nada. No
> es la 3.ª–5.ª, así que **T2 no se elige todavía**. Ojo al leer el log: las
> líneas `al-paso` de 21:31:59 son las muestras sintéticas que corre el
> medidor, no disparos reales. Próxima sesión: mismo comando, anotar «2 de
> 3–5»; mirar además que `~/.claude/hooks/al-paso-estado/<session_id>.txt`
> exista si se usó alguna clave real.

> **2026-09-28 (noche, 4.ª) — LO ÚLTIMO. T1 paso 5 CONSTRUIDO: el hook al paso.**
> (0) Validado: la primera sesión con pilares y núcleo partidos dio `--solo
> despues` = 0 cortados y 0 cancelados. (5) `perfil-global/hooks/al-paso.py`
> (PreToolUse, Python; lo registra `install.ps1` desde `Get-Guardias` con los
> campos nuevos `Interprete`/`Decide='contexto'`/`Timeout`; se desinstala
> sacando su entrada de `~/.claude/settings.json`): por clave inyecta las
> viñetas **enteras** de `chequeo-de-trabajo.md` una vez por sesión (estado en
> `~/.claude/hooks/al-paso-estado/<session_id>.txt`). Seis claves que
> discriminan: `freno`, `fanout`, `gui`, `rclone`, `typst`, `pcsx2` (ghidra y gh
> quedan fuera: la sonda no midió si discriminan). 8 441 / 3 799 / 1 532 /
> 5 242 / 7 029 / 7 350, tope 9 000 sobre **stdout** (los escapes del JSON
> cuentan). **`freno` no entra entero** (31 viñetas, salen 16, el pie lo dice);
> entregar el resto en la 2.ª llamada sería cambio de diseño y no se hizo.
> Saboteador `perfil-global/probar-al-paso.ps1` **20/20** (en
> `chequeo-completo`); `medir-inyeccion` corre una muestra por clave;
> `verify-install` mide registro y efecto. **Confirmado en sesión real:** el
> `settings.json` se recargó en caliente y el primer `rclone` trajo sus 7
> viñetas; el segundo, nada; un Edit a `medir-inyeccion.py` disparó `freno`.
> **Sigue el paso 6:** instalar movió `settings.json`, así que la cuenta de
> 3–5 sesiones reales arranca de nuevo con la próxima; en cada una
> `python perfil-global\herramientas\medir-inyeccion.py --solo despues` tiene
> que dar 0 cortados y 0 cancelados. Después, T2 del diagnóstico. Aviso: el
> hook usa `python` del PATH bajo el shell del harness (igual que
> `fase_activa.py`); si una máquina no lo tiene, falla abierto y sólo lo dice
> `~/.claude/hooks/disparos.log`.

> **2026-09-28 (noche, 3.ª) — LO ÚLTIMO. T1 pasos 3 y 4 CONSTRUIDOS; la capa
> rápida entera en VERDE** (9 medidores, primera vez desde que existe el de
> inyección). (0) **Paso 2 validado en su primera sesión real**: `--solo
> despues` sin `hook_cancelled` (1 de 3-5). (3) `pilares.md` en **dos hooks**
> (7 940 + 4 791): lo corta el lanzador `perfil-global/hooks/emitir-contexto.ps1`
> (`archivo parte de`, frontera de sección, empaque a 9 000; si pide más partes
> que hooks, la última se lleva el resto y el medidor da rojo). `install.ps1`
> ahora es dueño de toda entrada que invoca el lanzador y **retira** lo que sale
> del manifiesto. (4) **El núcleo**: `perfil-global/herramientas/nucleo-chequeo.py`
> genera `chequeo-nucleo.md` (la primera oración de cada una de las 200
> viñetas, tope 160; 25 914 caracteres) y va en **cuatro hooks**
> (6 831 / 3 732 / 7 790 / 7 764), no dos: el corte es por momento y «antes de
> confiar en una herramienta» sola ocupa 7 800 (nota de construcción en el doc
> §7). La fuente se sigue instalando en `~/.claude/` para leer la viñeta
> entera. `install.ps1` lo regenera; `verify-install` exige que esté al día;
> saboteador de T1 **14/14**. Las frases «se lee solo» (aprender.py,
> install.ps1, los dos CLAUDE.md, README, skill) corregidas. Los PDF de Física
> Espacial, **subidos** (MD5 al día). **Sigue el paso 5 (hook al paso)** y
> juntar sesiones reales para el 6: `medir-inyeccion.py --solo despues` en
> cada una; la próxima es la **primera con pilares y núcleo partidos**, y
> tiene que dar 0 cortados.
>
> **Antes (2026-09-28, noche, 2.ª) — T1 pasos 1 y 2 CONSTRUIDOS.**
> (1) `perfil-global/herramientas/medir-inyeccion.py` en los medidores de
> `chequeo-completo.ps1`, **en rojo sobre el estado de hoy** (pilares 12 863,
> chequeo 133 973, cortes y cancelaciones en los transcripts) y amarillo en la
> apertura (9 592); saboteador `perfil-global/probar-medir-inyeccion.ps1` 10/10
> y saboteado él mismo. `verify-install` ya no imprime el tamaño. (2) Arranque
> partido: `.claude/hooks/arranque-proyecto.ps1` sólo texto (timeout 15) +
> `.claude/hooks/arranque-medicion.ps1` (capa rápida en paralelo,
> `-FechaLimite 40`, matcher `startup|resume|clear`), instalados en
> `.claude/settings.json`; 41 s de pared contra 56 en serie; `probar-hooks`
> 51 OK. **Sigue el paso 3: pilares en dos hooks** (la fuente sigue siendo un
> archivo; corte en frontera de sección, 2 × ~6 400). El medidor va a pasar
> `pilares` a verde y dejar `chequeo` en rojo hasta el paso 4. **La primera
> sesión nueva ya valida el paso 2**: `python perfil-global\herramientas\
> medir-inyeccion.py --solo despues` tiene que dar 0 `hook_cancelled` para
> `arranque-medicion.ps1`. Corrige a S3: `publicar-apuntes -Verificar` es
> bimodal SOLO (10 o 45 s). Rojo ajeno al arrancar: los PDF de Física Espacial
> recompilados a las 19:32 y sin subir (otra sesión).
>
> **Antes (2026-09-28, noche) — T1 DISEÑADA, sin construir:
> [`docs/t1-presupuesto-inyeccion.md`](docs/t1-presupuesto-inyeccion.md).**
> Umbral del harness **10 000 caracteres por hook** (`confirmado`: constante
> `1e4` en `claude.exe` 2.1.284 + censo de 1 235 salidas). El arranque del repo
> se pierde entero en **13 de 30** sesiones (58 s contra 60 de timeout). Lo que
> sigue es el §7 del doc, **en orden**: (1) `perfil-global/herramientas/
> medir-inyeccion.py` + `probar-medir-inyeccion.ps1`, que tienen que dar
> **rojo sobre el estado de hoy**; (2) arranque partido (texto / medición con
> fecha límite 40 s); (3) pilares en dos hooks; (4) núcleo generado de
> `chequeo` en dos hooks; (5) hook al paso. Nada de eso está hecho. De paso:
> la línea `Fase en curso` del PDP ya dice 7, tipo D, verificado sobre lo que
> inyecta el hook. Dos lecciones nuevas (`propia`), con su línea en
> `chequeo-de-trabajo.md` e instaladas. El doc de T1 ya está en el índice del
> contrato, y el título del ESTADO dice «Fase 7 ABIERTA».
>
> **Antes (2026-09-28, tarde): el diagnóstico medido del método entero está en
> [`docs/diagnostico-2026-09-28.md`](docs/diagnostico-2026-09-28.md)**: once
> problemas (A1–A11) con su evidencia, el N² de quién le entrega qué a quién y
> el camino crítico de la reforma (T1 → T2 → T3 → T4 → T7 → T9, ~9-16
> sesiones a ojo). Lo pidió Fran para dedicar sesiones a reformar y dejarlo
> sostenible. **El primero es A1**: `chequeo-de-trabajo.md` (129 KB) y
> `pilares.md` llegan a la sesión como **2 KB de vista previa**: lo que el
> método dice que «se lee solo» no se lee. Salió de una sesión de BLACK (109),
> no de una sesión de este proyecto; la fase 7 sigue abierta y el diagnóstico
> es su insumo. De paso: la fila 6 del PDP quedó marcada CERRADA (el hook
> inyectaba «fase 6» como activa). **Al cerrar se vio A11 en vivo:** otra
> sesión de Claude trabajaba en `fisica-espacial` en este mismo árbol mientras
> corrían los saboteadores, y su recompilación puso en rojo la limpieza.

Sesión 7 de N. **2026-09-17.** Opus, esfuerzo alto, **inline, sin un solo
subagente** — la sexta fase seguida así. **Cero PDF extraídos.**

## OBJETIVO
Rehacer la arquitectura del método (cascada, PDP, naturalezas, fases) sobre
NASA SE Handbook + INCOSE + Rechtin & Maier. Fran: "mínima ambigüedad
posible", y las necesidades que generaron la arquitectura actual **siguen
valiendo**.

## ESTADO — fase 6 CERRADA, abre la fase 7

La fase 6 cerraba por tres cosas y cerró por las tres, medidas:

```
Chequeo OK. Ningun rojo.     7 medidores + 10 saboteadores + 7 de limpieza
38 filas: 33 cumple, 2 no aplica, 3 recortado   (todas con su resta)
8 PDP: 1 en verde, 0 en rojo, 7 sin migrar
```

**Es la primera fase que tocó archivos vivos**, y el rigor pleno se respetó:
saboteador corrido **antes** de dar por puesta cada pieza, repo commiteado y
pusheado entre piezas.

**Instalado:** P2 (matriz), P3 (rigor por aspecto), P4 (molde de fase), P6
(criterio de entrada) y P7 (System 2/3) en `cumple`; P5 **recortado con la
mitad puesta**; P1 diferido con su resta; P10 es de la fase 7.

**Los tres defectos vivos, cerrados:** D12, D14 y el medidor de desuso.

## LO QUE SE APRENDIÓ, Y CAMBIA CÓMO SE TRABAJA

**1. Un saboteador escrito por el autor del freno hereda su punto ciego, y
esta vez se midió.** El freno de D12 **ya existía** en `install.ps1`, con su
caso de sabotaje, en verde desde el 2026-08-28. El patrón miraba la **primera
línea**; el saboteador rompía el archivo **en la primera línea**; el `186` real
vivía en la **línea 19**. El test probaba que el patrón matchea su propio
ejemplo. **Es el argumento más fuerte para que P8 siga declarada como hueco sin
respuesta** en vez de darse por cubierta con los saboteadores.

**2. La inyección dejó de ser entrega, y hay número.** La lección de los
escapes de C estaba escrita desde el 13/09, con triage `propia`, e **inyectada
en `chequeo-de-trabajo.md` línea 553**. Estuvo en el contexto desde el arranque
y el mismo error corrompió **cinco archivos vivos** en esta sesión —uno de
ellos el .md que se inyecta en cada sesión, y dos datos técnicos de BLACK
medidos contra el ELF—. A **95 KB, 1347 líneas, 154 viñetas**, es exactamente
lo que Rechtin p. 35 llama hojear una ferretería. Eso decidió qué mitad de P5
construir: el guardia que entrega **en el paso**, no la partición del archivo.

**3. Un chequeo que valida un rango tiene que validar las dos puntas.** El de
ASCII miraba `>127` y era ciego a los controles `<32`. La pregunta correcta no
es *qué valores malos conozco* sino *cuál es el conjunto de los legítimos*.

**4. "Nada que medir" y "todo bien" son opuestos, y el segundo crece solo.**
Apareció **dos veces**: en `medir-matriz.py` y en `medir-fase.py`, la segunda
ya con la lección escrita. Verde por vacío es el único verde que **aumenta** a
medida que la disciplina se abandona, porque abandonarla borra justo lo que el
medidor buscaba.

**5. Se reescribieron los requisitos, no el chequeo.** Los 4 VIOLA que
quedaron en español eran defectos reales (`su`, una negación), los mismos que
el chequeo marca en inglés sobre `its` y `not`. Ablandar las listas para que
pasaran habría sido calibrar el medidor contra el resultado buscado.

**6. Un saboteador sin `exit 0` hereda el código del comando que TENÍA que
fallar.** Dos saboteadores sanos reportados en rojo por el orquestador, en
0,9 s — y el tiempo corto hizo pensar que morían al arrancar.

## ENTRADAS A LA FASE 7, YA ESCRITAS

1. **P10, el medidor de validación** — *timely / affordable / predictable /
   comprehensive* (SEH p. 165-166). **Tiene con qué medirse**: el costo por
   fase está registrado fase por fase en `ESTADO_ACTUAL.md`, desde los 2,07 M
   tokens de la fase 0 hasta los ~31 puntos de la 6.
2. **La otra mitad de P5**: partir `chequeo-de-trabajo.md`, que sigue pesando
   95 KB. Criterio ya escrito: lo que se inyecta pesa menos, **y** la lección
   del paso en curso está adentro.
3. **P1, el catálogo derivado**, con su resta ya escrita en la matriz.
4. **Migrar los otros 7 PDP.** `medir-fase.py` cuenta 1 en verde y 7 sin
   migrar; ese número tiene que bajar, y el medidor lo muestra solo.
5. **`ingenieria-de-sistemas.md`** con las 4 correcciones de
   `docs/arquitectura.md` §8, y la pregunta abierta sobre si sigue haciendo
   falta.

## LO QUE SE TOCÓ

Archivos vivos, **todos con su saboteador corrido**: `install.ps1`,
`chequeo-de-trabajo.md`, `herramientas/aprender.py`, `verify-install.ps1`,
`manifiesto.ps1`, `CLAUDE.md` del perfil, `README.md` del perfil,
`verificar-requisito.py` y sus casos, `verificar-estructura.ps1`,
`probar-verificador.ps1`, `probar-chequeo-lecciones.ps1`,
`chequeo-completo.ps1`, `plantillas/PDP.md`, `MAQUINA-NUEVA.md`, el `CLAUDE.md`
de la raíz, y el `PDP.md` y `docs/` de este proyecto. Más BLACK:
`ESTADO_ACTUAL.md` y `sesiones/HANDOFF.md`, por los caracteres de control.

**Nuevos:** `herramientas/medir-matriz.py`, `herramientas/medir-fase.py`,
`hooks/guardia-escapes.ps1`, `probar-medidor-matriz.ps1`,
`probar-medidor-fase.ps1`, `probar-chequeo-ascii.ps1`,
`probar-guardia-escapes.ps1`, `casos/sanos-es.txt`, `casos/rotos-es.txt`,
`.claude/controles-permitidos.json`.

## PRIMER COMANDO DE LA PRÓXIMA SESIÓN

```powershell
.\chequeo-completo.ps1 -SoloMedidores
```

Tiene que dar **7 verdes y ningún rojo**. Si da otra cosa, eso es lo primero
que se mira: la fase 6 cerró con todo en verde, así que un rojo ahí es algo
que pasó **después**.
