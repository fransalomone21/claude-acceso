# Agentes para mirar adentro de un Minecraft que está corriendo

Se cargan en el java que ya corre (Attach API del JDK 21), sin reiniciarlo. Nacieron el 2026-11-29.

```powershell
$J = 'C:\Program Files\Java\jdk-21\bin'
& "$J\javac.exe" --release 21 SaveAgent.java
Set-Content man.txt "Agent-Class: SaveAgent" -Encoding ascii
& "$J\jar.exe" cfm agente.jar man.txt SaveAgent*.class
& "$J\java.exe" Attach.java <pid del java> "<ruta>\agente.jar" "<argumento del agente>"
```

| Agente | Para qué | Argumento |
|---|---|---|
| `SaveAgent` | **Server colgado al apagar** («Saving worlds» y no sigue): guarda los chunks sin matarlo. Primero `list;<salida.txt>` (muestra los métodos `(ZZZ)Z`), después `method_3723;<salida.txt>` (= saveAllChunks en 1.21.4 Fabric). Efecto: «Saving chunks for level» en el log de cada dimensión. Recién ahí se cierra el proceso. **Desde el 2026-12-05 lo hace solo `tienda/mundos.py` al apretar «Apagar server»** (`auto`: Fabric o NeoForge; respaldo antes, cierre después; el jar se compila en `MinecraftServer\tienda\jvm\`) | `modo;archivo` (`modo` = `list`, `auto` o el nombre del método) |
| `Mirar` | Cliente NeoForge: qué overlay y qué pantalla tiene activos | archivo de salida |
| `Banderas` | Cliente NeoForge: `gameLoadFinished`, `noRender`, fps, dos veces | archivo de salida |
| `Foto` | Cliente NeoForge: captura del propio juego (lo que dibuja, no lo que muestra la ventana) | archivo de salida |

Lo que encontraron el 29/11:

- **Server de Vegeta colgado al apagar:** un chunk cuya generación reventó (CorgiLib SNAPSHOT vs BWG) deja la
  tarea pendiente para siempre, y el apagado espera a que no haya tareas antes de guardar. Con `SaveAgent` se
  guardó y se cerró sin perder nada.
- **Apretundo en la pantalla de Mojang:** `gameLoadFinished = false` con la pantalla de título ya activa: un mod
  revienta al final de la carga (en `debug.log`, no en `latest.log`: «Caught exception during event»). Era
  Galosphere chocando con el caballo traslúcido de Cosmicore.
