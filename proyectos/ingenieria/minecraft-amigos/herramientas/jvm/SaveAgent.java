import java.io.*;
import java.lang.reflect.*;
import java.util.*;

// Se carga en el JVM del server trabado en el apagado. Encola en el hilo del server
// un guardado de chunks (save(suppressLog=false, flush=false, force=true)), que el
// lazo de apagado ejecuta porque sigue corriendo tareas mientras espera.
public class SaveAgent {
  static PrintWriter out;
  public static void agentmain(String args, java.lang.instrument.Instrumentation inst) {
    try {
      String[] a = args.split(";", 2);
      out = new PrintWriter(new FileWriter(a[1], true), true);
      out.println("agente: " + new Date() + " modo=" + a[0]);
      ClassLoader cl = null;
      for (Thread t : Thread.getAllStackTraces().keySet())
        if (t.getName().equals("Server thread")) cl = t.getContextClassLoader();
      Class<?> fl = Class.forName("net.fabricmc.loader.api.FabricLoader", true,
          cl != null ? cl : ClassLoader.getSystemClassLoader());
      Object loader = fl.getMethod("getInstance").invoke(null);
      final Object server = fl.getMethod("getGameInstance").invoke(loader);
      out.println("server: " + server.getClass().getName());
      List<Method> cand = new ArrayList<>();
      for (Class<?> c = server.getClass(); c != null; c = c.getSuperclass())
        for (Method m : c.getDeclaredMethods()) {
          Class<?>[] p = m.getParameterTypes();
          if (m.getReturnType() == boolean.class && p.length == 3
              && p[0] == boolean.class && p[1] == boolean.class && p[2] == boolean.class) {
            cand.add(m);
            out.println("candidato: " + c.getName() + "." + m.getName());
          }
        }
      if (a[0].equals("list")) return;
      Method elegido = null;
      for (Method m : cand) if (m.getName().equals(a[0])) elegido = m;
      if (elegido == null) { out.println("no existe " + a[0]); return; }
      elegido.setAccessible(true);
      final Method mm = elegido;
      ((java.util.concurrent.Executor) server).execute(() -> {
        try {
          Object r = mm.invoke(server, false, false, true);
          out.println("guardado en el hilo del server: " + r + " " + new Date());
        } catch (Throwable e) { e.printStackTrace(out); }
      });
      out.println("tarea encolada");
    } catch (Throwable e) { if (out != null) e.printStackTrace(out); }
  }
}
