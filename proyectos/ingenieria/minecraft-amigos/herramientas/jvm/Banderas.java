import java.io.*;
import java.lang.reflect.*;
import java.util.*;

// Vuelca los campos primitivos y String de Minecraft (noRender, fps, pause...) dos veces con 2 s de diferencia.
public class Banderas {
  public static void agentmain(String args, java.lang.instrument.Instrumentation inst) {
    PrintWriter out = null;
    try {
      out = new PrintWriter(new FileWriter(args, true), true);
      ClassLoader cl = null;
      for (Thread t : Thread.getAllStackTraces().keySet())
        if (t.getName().equals("Render thread")) cl = t.getContextClassLoader();
      Class<?> mc = Class.forName("net.minecraft.client.Minecraft", true, cl);
      Object m = mc.getMethod("getInstance").invoke(null);
      for (int vuelta = 0; vuelta < 2; vuelta++) {
        out.println("== vuelta " + vuelta + " " + new Date());
        for (Field f : mc.getDeclaredFields()) {
          if (Modifier.isStatic(f.getModifiers())) continue;
          Class<?> ty = f.getType();
          if (!(ty.isPrimitive() || ty == String.class)) continue;
          f.setAccessible(true);
          out.println("  " + f.getName() + " = " + f.get(m));
        }
        Thread.sleep(2000);
      }
    } catch (Throwable e) { if (out != null) e.printStackTrace(out); }
  }
}
