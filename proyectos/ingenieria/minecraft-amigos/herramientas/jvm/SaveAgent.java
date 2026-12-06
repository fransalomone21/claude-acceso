import java.io.*;
import java.lang.reflect.*;
import java.util.*;

// Se carga en el JVM de un server de Minecraft trabado en el apagado (lo usa tienda/mundos.py al forzar; a mano, ver
// LEEME.md). Encola en el hilo del server un guardado de todos los chunks sin esperar a los que no terminaron de
// generarse: save(suppressLog=false, flush=false, force=true), que el lazo de apagado ejecuta porque sigue corriendo
// tareas mientras espera. Sirve en Fabric 1.21.4 (Vegeta: method_3723) y en NeoForge 1.21.1 (Apretundo: saveAllChunks).
// Argumento: "<modo>;<archivo de salida>". modo: list (muestra los metodos (ZZZ)Z), auto, o el nombre de uno.
public class SaveAgent {
  static PrintWriter out;
  public static void agentmain(String args, java.lang.instrument.Instrumentation inst) {
    try {
      String[] a = args.split(";", 2);
      out = new PrintWriter(new FileWriter(a[1], true), true);
      out.println("agente: " + new Date() + " modo=" + a[0]);
      ClassLoader cl = ClassLoader.getSystemClassLoader();
      for (Thread t : Thread.getAllStackTraces().keySet())
        if (t.getName().equals("Server thread") && t.getContextClassLoader() != null) cl = t.getContextClassLoader();
      Object server = null;
      try {
        Class<?> fl = Class.forName("net.fabricmc.loader.api.FabricLoader", true, cl);
        server = fl.getMethod("getGameInstance").invoke(fl.getMethod("getInstance").invoke(null));
      } catch (Throwable e) { out.println("fabric: no (" + e + ")"); }
      if (server == null) {
        try {
          Class<?> h = Class.forName("net.neoforged.neoforge.server.ServerLifecycleHooks", true, cl);
          server = h.getMethod("getCurrentServer").invoke(null);
        } catch (Throwable e) { out.println("neoforge: no (" + e + ")"); }
      }
      if (server == null) { out.println("no encontre el server"); return; }
      final Object srv = server;
      out.println("server: " + srv.getClass().getName());
      List<Method> cand = new ArrayList<>();
      for (Class<?> c = srv.getClass(); c != null; c = c.getSuperclass())
        for (Method m : c.getDeclaredMethods()) {
          Class<?>[] p = m.getParameterTypes();
          if (m.getReturnType() == boolean.class && p.length == 3
              && p[0] == boolean.class && p[1] == boolean.class && p[2] == boolean.class) {
            cand.add(m);
            out.println("candidato: " + c.getName() + "." + m.getName());
          }
        }
      if (a[0].equals("list")) return;
      List<String> nombres = a[0].equals("auto") ? List.of("saveAllChunks", "method_3723") : List.of(a[0]);
      Method elegido = null;
      for (String n : nombres) {
        for (Method m : cand) if (m.getName().equals(n)) { elegido = m; break; }
        if (elegido != null) break;
      }
      if (elegido == null) { out.println("no existe " + nombres); return; }
      elegido.setAccessible(true);
      final Method mm = elegido;
      out.println("elegido: " + mm.getName());
      ((java.util.concurrent.Executor) srv).execute(() -> {
        try {
          Object r = mm.invoke(srv, false, false, true);
          out.println("guardado en el hilo del server: " + r + " " + new Date());
        } catch (Throwable e) { e.printStackTrace(out); }
      });
      out.println("tarea encolada");
    } catch (Throwable e) { if (out != null) e.printStackTrace(out); }
  }
}
