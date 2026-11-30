import java.io.*;
import java.lang.reflect.*;
import java.util.*;

// Mira adentro del cliente de Minecraft (NeoForge, nombres de Mojang): que overlay y que pantalla hay,
// y si es el LoadingOverlay, el estado de su recarga.
public class Mirar {
  static PrintWriter out;
  public static void agentmain(String args, java.lang.instrument.Instrumentation inst) {
    try {
      out = new PrintWriter(new FileWriter(args, true), true);
      out.println("== " + new Date());
      ClassLoader cl = null;
      for (Thread t : Thread.getAllStackTraces().keySet())
        if (t.getName().equals("Render thread")) cl = t.getContextClassLoader();
      Class<?> mc = Class.forName("net.minecraft.client.Minecraft", true, cl);
      Object m = mc.getMethod("getInstance").invoke(null);
      Object ov = campo(m, "overlay");
      Object sc = campo(m, "screen");
      out.println("overlay: " + (ov == null ? "null" : ov.getClass().getName()));
      out.println("screen: " + (sc == null ? "null" : sc.getClass().getName()));
      if (ov != null) volcar(ov);
      if (sc != null) volcar(sc);
    } catch (Throwable e) { if (out != null) e.printStackTrace(out); }
  }
  static Object campo(Object o, String n) throws Exception {
    for (Class<?> c = o.getClass(); c != null; c = c.getSuperclass())
      try { Field f = c.getDeclaredField(n); f.setAccessible(true); return f.get(o); } catch (NoSuchFieldException e) { }
    return null;
  }
  static void volcar(Object o) {
    for (Class<?> c = o.getClass(); c != null && c != Object.class; c = c.getSuperclass())
      for (Field f : c.getDeclaredFields()) {
        if (Modifier.isStatic(f.getModifiers())) continue;
        try {
          f.setAccessible(true); Object v = f.get(o);
          String s = v == null ? "null" : (v.getClass().getName() + " " + String.valueOf(v));
          if (s.length() > 160) s = s.substring(0, 160);
          out.println("  " + c.getSimpleName() + "." + f.getName() + " = " + s);
          if (f.getName().equals("reload") && v != null) {
            for (String mm : new String[] {"isDone", "getActualProgress"})
              try { Method x = v.getClass().getMethod(mm); x.setAccessible(true); out.println("    reload." + mm + "() = " + x.invoke(v)); } catch (Throwable e) { out.println("    reload." + mm + " ? " + e); }
          }
        } catch (Throwable e) { out.println("  " + f.getName() + " ? " + e); }
      }
  }
}
