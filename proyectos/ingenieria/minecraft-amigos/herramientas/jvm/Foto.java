import java.io.*;
import java.lang.reflect.*;
import java.util.*;

// Pide al cliente una captura propia (Screenshot.grab sobre su mainRenderTarget) en el hilo de render:
// si la captura muestra el menu, el juego dibuja y lo que falla es lo que llega a la ventana.
public class Foto {
  public static void agentmain(String args, java.lang.instrument.Instrumentation inst) {
    PrintWriter out = null;
    try {
      out = new PrintWriter(new FileWriter(args, true), true);
      final PrintWriter o = out;
      ClassLoader cl = null;
      for (Thread t : Thread.getAllStackTraces().keySet())
        if (t.getName().equals("Render thread")) cl = t.getContextClassLoader();
      final Class<?> mc = Class.forName("net.minecraft.client.Minecraft", true, cl);
      final Object m = mc.getMethod("getInstance").invoke(null);
      final Class<?> sh = Class.forName("net.minecraft.client.Screenshot", true, cl);
      final Object rt = mc.getMethod("getMainRenderTarget").invoke(m);
      final File dir = (File) mc.getField("gameDirectory").get(m);
      Method grab = null;
      for (Method x : sh.getMethods())
        if (x.getName().equals("grab") && x.getParameterCount() == 3) grab = x;
      final Method g = grab;
      o.println("grab: " + g + " rt=" + rt.getClass().getName());
      ((java.util.concurrent.Executor) m).execute(() -> {
        try {
          java.util.function.Consumer<Object> cb = c -> o.println("respuesta: " + c);
          g.invoke(null, dir, rt, cb);
          o.println("captura pedida " + new Date());
        } catch (Throwable e) { e.printStackTrace(o); }
      });
    } catch (Throwable e) { if (out != null) e.printStackTrace(out); }
  }
}
