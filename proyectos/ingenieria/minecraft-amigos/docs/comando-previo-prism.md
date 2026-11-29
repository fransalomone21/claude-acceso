# El comando previo de Prism y las comillas (2026-11-29)

**Síntoma, como lo vio Fran en la PC:** al abrir «Apretundo 1.21.1» la consola de Prism dijo que el archivo de
la tienda no tenía extensión `.ps1`, y el juego no abrió.

## Lo medido

| Qué | Evidencia |
|---|---|
| La línea en la PC **y en la notebook** era `-File $INST_DIR/sincronizar.ps1-Pack ...`: sin comillas y sin el espacio antes de `-Pack` | `instance.cfg` de las dos máquinas |
| `crear-instancia.ps1` escribía la línea con comillas crudas (`-File "$INST_DIR/sincronizar.ps1" -Pack ...`) | el script, línea 37 hasta el 2026-11-29 |
| El INI de Qt (PySide6 `QSettings`, el mismo motor que Prism 9.4, Qt6) lee esa línea cruda y devuelve, byte a byte, la línea rota de la PC; al guardar la escribe rota | `qt_ini.py` del scratchpad: «crudo ROTO \| escapado BIEN» |
| Prism 9.4 mismo, en dos instancias de prueba con un script de marca (que sale 1 para que el juego no abra): con la línea cruda el script **no se ejecutó** y Prism reescribió el cfg roto; con `\"` el script recibió `-Pack` y `-Mods` enteros y Prism la guardó igual | `prueba-prelaunch.ps1`, notebook, 2026-11-29 ~17:05 |

## Lo que dice afuera

- Qt no sigue la especificación INI y escapa los valores a su manera; no se puede apagar
  ([foro de Qt](https://forum.qt.io/topic/94947/qsettings-ini-format-special-chars-in-key),
  [lista Qt interest 2018](https://lists.qt-project.org/pipermail/interest/2018-August/030782.html)).
- Qt pone y saca comillas por su cuenta en los valores con comas, espacios o `=`
  ([lista Qt interest 2010](https://lists.qt-project.org/pipermail/qt-interest-old/2010-June/024633.html)).
- Prism guarda cada instancia en `instance.cfg` y ahí van los comandos previo/posterior
  ([arquitectura de Prism](https://www.mintlify.com/PrismLauncher/PrismLauncher/development/architecture/instance-management)).
  No se encontró un issue de Prism sobre este caso puntual: la conclusión sale de la medición, no de la web.

## Conclusión

Un valor de `instance.cfg` con comillas se escribe **como lo guarda Qt**: cada `"` como `\"` (y `\` como `\\`).
Escrito crudo, Prism se come las comillas y el espacio que sigue, y el comando previo nunca corre: la instancia
de la tienda no se sincroniza y el juego no abre. Arreglado en la herramienta (`tienda/crear-instancia.ps1`),
con reparación para las instancias que ya existen (`tienda/comando-previo.ps1`, que también corre
`preparar-prism.ps1`) y medido por `tienda/verificar-instancia.ps1`, que da rojo si la línea no es la escapada.
