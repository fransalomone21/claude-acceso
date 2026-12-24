// Minecraft.exe (Minecraft Casa, S3): la unica puerta de cada maquina (L0-18).
//   Tres pestanas: Jugar, Mods y Ajustes. Las dos ultimas son paginas de la Casa, adentro de esta ventana (WebView2, L1-60).
//   En Ajustes (docs/26) lo de todos lo guarda la Casa; lo de esta maquina (opciones, shader, texturas, skins) lo lee y lo
//   escribe este programa, que la pagina llama por mensajes (DeAjustes).
//   Vista principal (L1-30): mundo, quien juega, memoria, JUGAR y el server (prender y apagar sin abrir el juego: L1-53,
//   L1-54). Lo demas en Avanzado, cerrado al abrir (L1-31).
//   Puede haber dos Casas (la note y la PC, docs/25): habla con la que conteste y entra al server donde este (L1-59).
//   Los mundos salen de la Casa (GET /api/mundos, docs/14-mapa.md §2): nada fijo aca.
//   JUGAR: prende el server del mundo por la Casa (POST /api/server/<id>/prender; 409 = aviso de memoria, L1-52),
//   y mientras tanto deja la instancia igual a /pack/mundo-<id>.json por SHA-1 trayendo solo lo de ESE mundo
//   (L1-26, L1-50; lo que hacia sincronizar.ps1, ahora adentro), crea la instancia si el mundo es nuevo, y abre
//   Prism directo al server.
//   Al abrirse se iguala a la version publicada en la Casa (GET /api/programa, L1-36) y pone al dia los mods, shaders y
//   texturas del mundo elegido, sin esperar a JUGAR (AlDiaDeFondo). Con la ventana abierta se entera de lo nuevo en la vuelta
//   de cada 5 s. La version es un numero que solo sube (lo pone compilar.ps1): una Casa atrasada no lo baja de version.
// El mismo .exe en la note y en la PC: en la note la Casa es 127.0.0.1 (y la prende si esta apagada).
// Lo compila compilar.ps1 con el csc del .NET Framework que trae Windows (C# 5: sin $"" ni ?.).
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;

// La tienda adentro de la ventana. Aparte de Lanzador para que los modos sin ventana no carguen WebView2.
class PaginaMods : Panel
{
    Microsoft.Web.WebView2.WinForms.WebView2 web;
    public Action<string> Fallo, Mensaje;

    public async void Ir(string url)
    {
        try
        {
            if (web == null)
            {
                string dir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), @"MinecraftCasa\webview2");
                Directory.CreateDirectory(dir);
                string dll = Path.Combine(dir, "WebView2Loader.dll");
                byte[] b = Lanzador.Recurso("WebView2Loader.dll");
                if (!File.Exists(dll) || new FileInfo(dll).Length != b.Length) File.WriteAllBytes(dll, b);
                Microsoft.Web.WebView2.Core.CoreWebView2Environment.SetLoaderDllFolderPath(dir);
                Microsoft.Web.WebView2.WinForms.WebView2 w = new Microsoft.Web.WebView2.WinForms.WebView2();
                w.Dock = DockStyle.Fill; Controls.Add(w);
                Microsoft.Web.WebView2.Core.CoreWebView2Environment amb =
                    await Microsoft.Web.WebView2.Core.CoreWebView2Environment.CreateAsync(null, Path.Combine(dir, "datos"), null);
                await w.EnsureCoreWebView2Async(amb);
                w.CoreWebView2.Settings.AreDevToolsEnabled = false;
                w.CoreWebView2.Settings.IsStatusBarEnabled = false;
                // las fotos grandes de los mods van al navegador de siempre
                w.CoreWebView2.NewWindowRequested += delegate (object s, Microsoft.Web.WebView2.Core.CoreWebView2NewWindowRequestedEventArgs e)
                {
                    e.Handled = true;
                    if (e.Uri.StartsWith("https://") || e.Uri.StartsWith("http://")) try { Process.Start(e.Uri); } catch { }
                };
                w.CoreWebView2.WebMessageReceived += delegate (object s, Microsoft.Web.WebView2.Core.CoreWebView2WebMessageReceivedEventArgs e)
                {
                    string m = null; try { m = e.TryGetWebMessageAsString(); } catch { }
                    if (m != null && Mensaje != null) Mensaje(m);
                };
                web = w;
            }
            web.CoreWebView2.Navigate(url);
        }
        catch (Exception e) { Fallo(e.Message); }
    }

    public void Decir(string t) { if (web != null) web.CoreWebView2.PostWebMessageAsString(t); }
}

// Lo justo de NBT para tocar servers.dat (la lista de Multijugador) sin perder nada de lo que no se entiende.
class Nbt
{
    public byte Tipo, TipoHijos; public string Clave = ""; public byte[] Crudo; public List<Nbt> Hijos;
    static readonly Encoding L1 = Encoding.GetEncoding("iso-8859-1");

    static byte[] Tomar(byte[] b, ref int i, int n) { byte[] r = new byte[n]; Array.Copy(b, i, r, 0, n); i += n; return r; }
    static int Entero(byte[] b, int i, int n) { int v = 0; for (int k = 0; k < n; k++) v = (v << 8) | b[i + k]; return v; }
    static void Poner(MemoryStream s, int v, int n) { for (int k = n - 1; k >= 0; k--) s.WriteByte((byte)(v >> (8 * k))); }

    static void Carga(Nbt t, byte[] b, ref int i)
    {
        int[] fijo = { 0, 1, 2, 4, 8, 4, 8 };
        if (t.Tipo <= 6) t.Crudo = Tomar(b, ref i, fijo[t.Tipo]);
        else if (t.Tipo == 7) t.Crudo = Tomar(b, ref i, 4 + Entero(b, i, 4));
        else if (t.Tipo == 8) t.Crudo = Tomar(b, ref i, 2 + Entero(b, i, 2));
        else if (t.Tipo == 11) t.Crudo = Tomar(b, ref i, 4 + 4 * Entero(b, i, 4));
        else if (t.Tipo == 12) t.Crudo = Tomar(b, ref i, 4 + 8 * Entero(b, i, 4));
        else if (t.Tipo == 9)
        {
            t.TipoHijos = b[i++]; int n = Entero(b, i, 4); i += 4; t.Hijos = new List<Nbt>();
            for (int k = 0; k < n; k++) { Nbt h = new Nbt(); h.Tipo = t.TipoHijos; Carga(h, b, ref i); t.Hijos.Add(h); }
        }
        else if (t.Tipo == 10) { t.Hijos = new List<Nbt>(); while (b[i] != 0) t.Hijos.Add(Leer(b, ref i)); i++; }
        else throw new Exception("NBT " + t.Tipo);
    }
    public static Nbt Leer(byte[] b, ref int i)
    {
        Nbt t = new Nbt(); t.Tipo = b[i++]; int n = Entero(b, i, 2); i += 2; t.Clave = L1.GetString(Tomar(b, ref i, n)); Carga(t, b, ref i); return t;
    }
    void Contenido(MemoryStream s)
    {
        if (Tipo == 9) { s.WriteByte(TipoHijos); Poner(s, Hijos.Count, 4); foreach (Nbt h in Hijos) h.Contenido(s); }
        else if (Tipo == 10) { foreach (Nbt h in Hijos) h.Escribir(s); s.WriteByte(0); }
        else s.Write(Crudo, 0, Crudo.Length);
    }
    public void Escribir(MemoryStream s) { s.WriteByte(Tipo); byte[] k = L1.GetBytes(Clave); Poner(s, k.Length, 2); s.Write(k, 0, k.Length); Contenido(s); }
    public byte[] Bytes() { MemoryStream s = new MemoryStream(); Escribir(s); return s.ToArray(); }
    public Nbt Hijo(string k) { return Hijos.Find(delegate (Nbt h) { return h.Clave == k; }); }
    public string Texto() { return Encoding.UTF8.GetString(Crudo, 2, Crudo.Length - 2); }
    public static Nbt De(string clave, string texto)
    {
        byte[] u = Encoding.UTF8.GetBytes(texto); MemoryStream s = new MemoryStream(); Poner(s, u.Length, 2); s.Write(u, 0, u.Length);
        Nbt t = new Nbt(); t.Tipo = 8; t.Clave = clave; t.Crudo = s.ToArray(); return t;
    }
    public static Nbt De(string clave, byte v) { Nbt t = new Nbt(); t.Tipo = 1; t.Clave = clave; t.Crudo = new byte[] { v }; return t; }
    public static Nbt Grupo(byte tipo, string clave) { Nbt t = new Nbt(); t.Tipo = tipo; t.Clave = clave; t.TipoHijos = 10; t.Hijos = new List<Nbt>(); return t; }
}

class Lanzador : Form
{
    const string SERVERS = @"C:\Users\frans\MinecraftServer";
    const string REPO = @"C:\Users\frans\Desktop\claude-acceso\proyectos\ingenieria\minecraft-amigos";
    const int PUERTO_CASA = 8765;
    // la note por ZeroTier (fija) y por su nombre; la red de casa es DHCP (el 2026-11-30 era .7, no .2) y MSI sólo se
    // resuelve por ZeroTier (docs/18 §5): de respaldo van las IP de casa que la Casa publicó la última vez (casa-red.txt)
    static readonly string[] CASAS = { "10.147.20.2", "MSI" };
    const string PC_CASA = "10.147.20.3";   // la otra Casa (docs/25), por ZeroTier; sus IP de casa se aprenden (casas.txt)
    const int WINDOWS_GB = 3;   // lo que se le deja a Windows al calcular la memoria (idea 6 del concepto)
    const string NEOFORGE = "21.1.267";

    const string CASA_PC = @"C:\Games\MinecraftCasa";
    readonly bool enNote = Directory.Exists(SERVERS + @"\tienda"), esPC = File.Exists(@"C:\Games\_scripts\Minecraft.exe") && !Directory.Exists(SERVERS + @"\tienda");
    readonly string prismDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "PrismLauncher");
    readonly string ajustes, exe;
    string casa;   // host de la Casa que contesto
    string casaId; // cual es ("note", "pc"); null si la Casa es una sola
    List<Dictionary<string, object>> casas = new List<Dictionary<string, object>>();   // las Casas que conoce la que contesto
    List<Dictionary<string, object>> mundos = new List<Dictionary<string, object>>();
    readonly int totalGB = MemoriaTotalGB();

    ComboBox cMundo = new ComboBox(), cQuien = new ComboBox(), cRam = new ComboBox(), cDonde = new ComboBox();
    Label lDetalle = new Label(), lEstado = new Label(), lMsg = new Label(), lRam = new Label(), lAlDia = new Label();
    Panel barra = new Panel();
    Button bJugar = new Button(), bAvanzado = new Button(), bCrear = new Button(), bVolver = new Button(), bServer = new Button(),
           bEstilo = new Button(), bCasaPC = new Button(), bCarpeta = new Button(), bPrism = new Button(), bPasar = new Button(),
           tabJugar = new Button(), tabMods = new Button(), tabAjustes = new Button();
    Panel pAvanzado = new Panel(), pJugar = new Panel();
    PaginaMods pMods;
    string vista = "jugar";   // jugar, mods o ajustes
    bool enMods { get { return vista != "jugar"; } }
    Size tamJugar = new Size(520, 400), tamMods = new Size(1240, 800);
    const int ALTO_TABS = 40;
    System.Windows.Forms.Timer reloj = new System.Windows.Forms.Timer();
    volatile bool ocupado;
    int altoBase;

    // Las dos DLL de WebView2 van adentro del exe (compilar.ps1): un solo archivo para copiar y para actualizar.
    public static byte[] Recurso(string nombre)
    {
        using (Stream s = Assembly.GetExecutingAssembly().GetManifestResourceStream(nombre))
        {
            if (s == null) return null;
            MemoryStream m = new MemoryStream(); s.CopyTo(m); return m.ToArray();
        }
    }

    static long Version()
    {
        byte[] b = Recurso("version.txt"); long v;
        return b != null && long.TryParse(Encoding.ASCII.GetString(b).Replace("MCCASA-VERSION:", "").Trim(';', '\r', '\n', ' '), out v) ? v : 0;
    }

    [STAThread] static void Main(string[] args)
    {
        AppDomain.CurrentDomain.AssemblyResolve += delegate (object s, ResolveEventArgs e)
        {
            byte[] b = Recurso(new AssemblyName(e.Name).Name + ".dll");
            return b == null ? null : Assembly.Load(b);
        };
        // el .NET Framework de Windows arranca sin TLS 1.2 y Modrinth lo exige: sin esto no baja ningun mod (medido 2026-11-30)
        ServicePointManager.SecurityProtocol |= SecurityProtocolType.Tls12;
        // --semaforo: los chequeos sin ventana (el banco y el SSH a la PC los corren sin abrir nada delante de nadie)
        if (Array.IndexOf(args, "--semaforo") >= 0) { Environment.Exit(new Lanzador(true).SemaforoATexto()); return; }
        int ad = Array.IndexOf(args, "--al-dia");
        if (ad >= 0 && args.Length > ad + 2) { Environment.Exit(new Lanzador(true).AlDiaATexto(args[ad + 1], args[ad + 2])); return; }
        // El comando previo de Prism (L1-04): --previo lo corre Prism antes de abrir; --linea-previo es la UNICA fuente de esa
        // linea; --preparar deja la instancia del mundo lista (con la linea). Los tres sin ventana y sin auto-actualizarse.
        int pv = Array.IndexOf(args, "--previo");
        if (pv >= 0 && args.Length > pv + 2) { Environment.Exit(new Lanzador(true).PrevioATexto(args[pv + 1], args[pv + 2])); return; }
        int lp = Array.IndexOf(args, "--linea-previo");
        if (lp >= 0 && args.Length > lp + 1) { Environment.Exit(new Lanzador(true).LineaPrevioATexto(args[lp + 1])); return; }
        int pp = Array.IndexOf(args, "--preparar");
        if (pp >= 0 && args.Length > pp + 1) { Environment.Exit(new Lanzador(true).PrepararATexto(args[pp + 1])); return; }
        int vg = Array.IndexOf(args, "--vigia");
        if (vg >= 0 && args.Length > vg + 3) { Environment.Exit(new Lanzador(true).VigiaATexto(args[vg + 1], args[vg + 2], int.Parse(args[vg + 3]))); return; }
        int aj = Array.IndexOf(args, "--ajustes");
        if (aj >= 0 && args.Length > aj + 2) { Environment.Exit(new Lanzador(true).AjustesATexto(args[aj + 1], args[aj + 2])); return; }
        // uno solo por maquina (docs/16 §5.5): dos a la vez ponian al dia la misma instancia; el segundo trae al primero
        bool primero;
        using (Mutex mx = new Mutex(true, "MinecraftCasa-Lanzador", out primero))
        {
            if (!primero && Array.IndexOf(args, "--actualizado") >= 0)
                try { primero = mx.WaitOne(10000); } catch (AbandonedMutexException) { primero = true; }
            if (!primero) { TraerAlFrente(); return; }
            Application.EnableVisualStyles(); Application.Run(new Lanzador());
        }
    }

    [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr h);
    [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr h, int n);
    static void TraerAlFrente()
    {
        Process yo = Process.GetCurrentProcess();
        foreach (Process p in Process.GetProcessesByName(yo.ProcessName))
            if (p.Id != yo.Id && p.MainWindowHandle != IntPtr.Zero) { ShowWindow(p.MainWindowHandle, 9); SetForegroundWindow(p.MainWindowHandle); return; }
    }

    Lanzador(bool sinVentana)
    {
        exe = Application.ExecutablePath;
        ajustes = Path.Combine(Path.GetDirectoryName(exe), "lanzador.ini");
    }

    // ================= el semaforo (docs/16 §5.4): lo rapido antes de jugar, cada linea VERDE / AVISO / ROJO y que hacer
    int SemaforoATexto()
    {
        List<string> l = Semaforo();
        try { File.WriteAllLines(Path.Combine(Path.GetDirectoryName(exe), "semaforo.txt"), l.ToArray(), new UTF8Encoding(false)); } catch { }
        foreach (string s in l) if (s.StartsWith("ROJO")) return 1;
        return 0;
    }

    // --al-dia <mundo> <carpeta .minecraft>: la puesta al dia de JUGAR, sin ventana, sobre una carpeta dada (pruebas del
    // §5.5: en frio, jar a medias). Escribe al-dia.txt al lado del exe y sale 0 (al dia) o 1.
    int AlDiaATexto(string id, string mc)
    {
        string r;
        Stopwatch t = Stopwatch.StartNew();
        HayCasa();
        try { r = casa == null ? "no encuentro la Casa" : PonerAlDia(id, mc); } catch (Exception e) { r = e.Message; }
        string linea = (r == null ? "OK" : "ERROR " + r) + " | " + t.Elapsed.TotalSeconds.ToString("0.0") + " s | " + ultimoMsg;
        try { File.WriteAllText(Path.Combine(Path.GetDirectoryName(exe), "al-dia.txt"), linea, new UTF8Encoding(false)); } catch { }
        return r == null ? 0 : 1;
    }

    // ================= el comando previo de Prism: el exe es el unico dueno (L1-03, L1-04, L1-26, L1-50)
    bool HayCasa()
    {
        if (casa == null) casa = EncontrarCasa();
        return casa != null;
    }

    // Un archivo al lado del exe: el canal de los modos sin ventana (un exe de ventanas no siempre entrega stdout).
    void Anotar(string archivo, string texto)
    {
        try { File.WriteAllText(Path.Combine(Path.GetDirectoryName(exe), archivo), texto, new UTF8Encoding(false)); } catch { }
    }

    // La linea exacta, ya escapada para el INI de Qt (\\ y \"), con la ruta de ESTE exe (barras normales: Windows las
    // acepta y Prism no las confunde con escapes) y $INST_MC_DIR, que Prism reemplaza por la carpeta .minecraft.
    string LineaPrevio(string id)
    {
        string previo = "\"" + exe.Replace('\\', '/') + "\" --previo " + id + " \"$INST_MC_DIR\"";
        return "PreLaunchCommand=" + previo.Replace("\\", "\\\\").Replace("\"", "\\\"");
    }

    int LineaPrevioATexto(string id)
    {
        string l = LineaPrevio(id);
        Anotar("linea-previo.txt", l);
        try { Console.Out.Write(l); Console.Out.Flush(); } catch { }
        return 0;
    }

    // --previo <mundo> <carpeta .minecraft>: lo corre Prism antes de abrir el juego. Sin Casa (la note apagada) no hay server
    // al que entrar: sale 0 y se juega con lo que hay. Con Casa: la puesta al dia de siempre; si falla, sale 1 (Prism no abre).
    int PrevioATexto(string id, string mc)
    {
        Stopwatch t = Stopwatch.StartNew();
        string r = null; bool sinCasa = !HayCasa();
        if (!sinCasa) { try { r = PonerAlDia(id, mc); } catch (Exception e) { r = e.Message; } }
        Anotar("previo.txt", DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") + " " + id + " | " +
               (sinCasa ? "SIN CASA: se juega con lo que hay" : r == null ? "OK" : "ERROR " + r) + " | " + t.Elapsed.TotalSeconds.ToString("0.0") + " s | " + ultimoMsg);
        return r == null ? 0 : 1;
    }

    Dictionary<string, object> MundoPorId(string id)
    {
        try { foreach (object o in (object[])Json(Get(Url("/api/mundos"), 8000))["mundos"]) { Dictionary<string, object> m = (Dictionary<string, object>)o; if (S(m, "id") == id) return m; } } catch { }
        return null;
    }

    // --preparar <mundo>: PrepararInstancia sin ventana (memoria de lanzador.ini). Con Prism abierto no toca nada: al cerrarse
    // Prism pisa instance.cfg.
    int PrepararATexto(string id)
    {
        string r;
        try
        {
            Dictionary<string, object> m;
            if (!HayCasa()) r = "no encuentro la Casa";
            else if (Process.GetProcessesByName("prismlauncher").Length > 0) r = "Prism esta abierto: cerralo y volve a correr esto";
            else if ((m = MundoPorId(id)) == null) r = "la Casa no tiene un mundo '" + id + "'";
            else r = PrepararInstancia(m, Instancia(m), GbDe(m, Leer()[2]));
        }
        catch (Exception e) { r = e.Message; }
        Anotar("preparar.txt", DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") + " " + id + " | " + (r == null ? "OK" : "ERROR " + r));
        return r == null ? 0 : 1;
    }

    // La linea del comando previo de cada instancia de un mundo vivo que existe en ESTA maquina: la canonica o no. Si no y
    // Prism esta cerrado, se arregla (con copia instance.cfg.antes-<fecha>, solo si cambia). Devuelve lo que paso, por instancia.
    List<string> CurarPrevio(out int sinCurar)
    {
        List<string> dicho = new List<string>(); sinCurar = 0;
        if (!HayCasa()) return dicho;
        // una copia de prueba en la carpeta temporal no se pone de duena: la linea quedaria apuntando a un exe que se borra
        if (exe.StartsWith(Path.GetFullPath(Path.GetTempPath()), StringComparison.OrdinalIgnoreCase)) return dicho;
        bool prismAbierto = Process.GetProcessesByName("prismlauncher").Length > 0;
        object[] ms;
        try { ms = (object[])Json(Get(Url("/api/mundos"), 5000))["mundos"]; } catch { return dicho; }
        foreach (object o in ms)
        {
            Dictionary<string, object> m = (Dictionary<string, object>)o;
            if (S(m, "estado") != "vivo") continue;
            string inst = Instancia(m), cfg = Path.Combine(inst, "instance.cfg");
            if (!File.Exists(cfg)) continue;
            string canon = LineaPrevio(S(m, "id"));
            List<string> ls = new List<string>(File.ReadAllText(cfg).Replace("\r\n", "\n").Split('\n'));
            bool bien = ls.Contains(canon) && ls.Contains("OverrideCommands=true");
            if (bien) continue;
            if (prismAbierto) { sinCurar++; dicho.Add(Path.GetFileName(inst) + ": el comando previo no es el actual y Prism esta abierto: cerralo y abri de nuevo"); continue; }
            string arreglo = AplicarPrevio(cfg, canon);
            dicho.Add(Path.GetFileName(inst) + (arreglo == null ? ": tenia un comando previo viejo o no tenia; lo deje como va (copia instance.cfg.antes-*)" : ": no pude arreglar el comando previo: " + arreglo));
            if (arreglo != null) sinCurar++;
        }
        return dicho;
    }

    // Deja en instance.cfg OverrideCommands=true y la linea canonica, y nada mas. Copia el cfg viejo antes. null = bien.
    string AplicarPrevio(string cfg, string canon)
    {
        try
        {
            string viejo = File.ReadAllText(cfg);
            List<string> nuevas = new List<string>();
            foreach (string l in viejo.Replace("\r\n", "\n").Split('\n'))
                if (!l.StartsWith("PreLaunchCommand=") && !l.StartsWith("OverrideCommands=")) nuevas.Add(l);
            while (nuevas.Count > 0 && nuevas[nuevas.Count - 1] == "") nuevas.RemoveAt(nuevas.Count - 1);
            int g = nuevas.IndexOf("[General]"); if (g < 0) { nuevas.Insert(0, "[General]"); g = 0; }
            nuevas.Insert(++g, "OverrideCommands=true"); nuevas.Insert(++g, canon);
            string nuevo = string.Join("\n", nuevas.ToArray()) + "\n";
            if (nuevo == viejo.Replace("\r\n", "\n")) return null;
            File.Copy(cfg, cfg + ".antes-" + DateTime.Now.ToString("yyyyMMdd-HHmmss"), true);
            File.WriteAllText(cfg, nuevo, new UTF8Encoding(false));
            return null;
        }
        catch (Exception e) { return e.Message; }
    }

    List<string> Semaforo()
    {
        List<string> l = new List<string>();
        Stopwatch t = Stopwatch.StartNew();
        string[] aj = Leer();
        // 1. la Casa, y por que red (en el semaforo no se prende: se dice)
        if (!HayCasa())
            l.Add(enNote ? "ROJO: la Casa no esta prendida. Abri Minecraft: la prende sola."
                         : "ROJO: no encuentro la notebook. Prendela (la Casa arranca sola al iniciar sesion) y mira que ZeroTier este conectado.");
        else l.Add("VERDE: la Casa contesta " + PorQueRed(casa));
        // 2. el programa al dia (y de paso aprende las IP de la red de casa)
        Dictionary<string, object> v = null;
        if (casa != null) { try { v = Json(Get(Url("/api/programa"), 3000)); } catch { } }
        if (v != null) GuardarRedCasa(v);
        if (v != null && v.ContainsKey("sha1") && v["sha1"] != null)
            l.Add(Sha1(exe) == v["sha1"].ToString().ToUpperInvariant() ? "VERDE: el programa esta al dia"
                  : "AVISO: hay una version nueva del programa: se pone al dia sola al abrirlo.");
        // 3. Prism y Java 21
        string java = Path.Combine(prismDir, @"java\java-runtime-delta\bin\javaw.exe");
        if (!File.Exists(Prism())) l.Add("ROJO: falta Prism Launcher en esta maquina: instalalo y volve a abrir Minecraft.");
        else if (!File.Exists(java)) l.Add("ROJO: falta el Java 21 de Prism: abri Prism una vez (Ajustes, Java, Descargar) y volve.");
        else l.Add("VERDE: Prism y Java 21 estan");
        // 4. la cuenta, con la regla del server (probar_nombre.py), no con la de Mojang
        List<string> cuentas = Cuentas();
        string quien = aj[1].Length > 0 ? aj[1] : (cuentas.Count > 0 ? cuentas[0] : "");
        if (quien.Length == 0) l.Add("ROJO: no hay cuenta sin conexion en Prism: agregala en Prism (Cuentas) con tu nombre.");
        else
        {
            string mal = NombreInvalido(quien);
            l.Add(mal == null ? "VERDE: el server acepta la cuenta '" + quien + "'"
                  : "ROJO: el server no deja entrar a '" + quien + "': " + mal + ". En Prism (Cuentas) usa otro nombre: hasta 16 caracteres, sin espacios ni tildes.");
        }
        // 5. la memoria libre
        double libre = MemoriaLibreGB();
        l.Add(libre >= 3 ? "VERDE: " + libre.ToString("0.0") + " GB de memoria libre"
              : "ROJO: solo " + libre.ToString("0.0") + " GB de memoria libre: cerra programas antes de jugar.");
        // 5b. el disco donde viven las instancias (un mundo nuevo trae hasta 1,2 GB de mods)
        try
        {
            double disco = new DriveInfo(Path.GetPathRoot(prismDir)).AvailableFreeSpace / 1073741824.0;
            l.Add(disco >= 3 ? "VERDE: " + disco.ToString("0") + " GB libres en el disco"
                  : "ROJO: solo " + disco.ToString("0.0") + " GB libres en el disco: libera espacio antes de jugar.");
        }
        catch { }
        // 6. el puerto del mundo elegido, si esta prendido
        if (casa != null && aj[0].Length > 0)
        {
            Dictionary<string, object> m = null;
            try { Dictionary<string, object> r = Json(Get(Url("/api/mundos"), 3000)); GuardarCasas(r); foreach (object o in (object[])r["mundos"]) { Dictionary<string, object> x = (Dictionary<string, object>)o; if (S(x, "id") == aj[0]) m = x; } } catch { }
            if (m == null) l.Add("AVISO: el mundo de la ultima vez ('" + aj[0] + "') ya no esta: elegi otro.");
            else if (!B(m, "prendido")) l.Add("VERDE: " + S(m, "nombre") + " apagado: JUGAR lo prende");
            else if (Escucha(HostDe(m), I(m, "puerto", 0))) l.Add("VERDE: el server de " + S(m, "nombre") + " contesta");
            else l.Add("ROJO: el server de " + S(m, "nombre") + " esta prendido y no llego a su puerto: en la note, corre tienda\\firewall-privado.ps1.");
        }
        // 7. el comando previo de Prism de cada instancia (abrir Prism directo tambien deja el juego al dia): una linea vieja
        //    o faltante se arregla sola con Prism cerrado, y se dice
        if (casa != null)
        {
            int sinCurar; List<string> cur = CurarPrevio(out sinCurar);
            if (cur.Count == 0) l.Add("VERDE: el comando previo de Prism esta bien en las instancias de esta maquina");
            else foreach (string c in cur) l.Add("AVISO: " + c);
        }
        l.Add("tiempo: " + t.Elapsed.TotalSeconds.ToString("0.0") + " s");
        return l;
    }

    static string PorQueRed(string h)
    {
        if (h == "127.0.0.1") return "(es esta maquina)";
        if (h.StartsWith("10.147.")) return "por ZeroTier";
        return "por la red de casa (" + h + ")";
    }

    // La regla del server 1.21.1, medida con probar_nombre.py: hasta 16 caracteres, ninguno <= 32 ni >= 127
    static string NombreInvalido(string n)
    {
        if (n.Length > 16) return "tiene mas de 16 caracteres";
        foreach (char c in n)
        {
            if (c <= ' ') return "tiene un espacio";
            if (c >= (char)127) return "tiene '" + c + "' (tildes, enie y emojis no van)";
        }
        return null;
    }

    static double MemoriaLibreGB() { MEMORYSTATUSEX m = new MEMORYSTATUSEX(); return GlobalMemoryStatusEx(m) ? m.ullAvailPhys / 1073741824.0 : 8; }

    Lanzador()
    {
        exe = Application.ExecutablePath;
        ajustes = Path.Combine(Path.GetDirectoryName(exe), "lanzador.ini");
        BorrarViejos();

        Text = "Minecraft Casa";
        Font = new Font("Segoe UI", 10f); FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false;
        StartPosition = FormStartPosition.CenterScreen;
        try { Icon = Icon.ExtractAssociatedIcon(exe); } catch { }

        Pestana(tabJugar, "Jugar", 0); Pestana(tabMods, "Mods", 110); Pestana(tabAjustes, "Ajustes", 220);
        tabJugar.Click += delegate { Ver("jugar", null); };
        tabMods.Click += delegate { Ver("mods", null); };
        tabAjustes.Click += delegate { Ver("ajustes", null); };
        pJugar.SetBounds(0, ALTO_TABS, 520, 400); Controls.Add(pJugar);

        int y = 12;
        Rotulo(pJugar, "Mundo", y); Combo(pJugar, cMundo, y); y += 34;
        cMundo.DrawMode = DrawMode.OwnerDrawFixed; cMundo.ItemHeight = 26; cMundo.DrawItem += DibujarMundo;
        lDetalle.SetBounds(130, y, 370, 40); lDetalle.ForeColor = Color.DimGray; pJugar.Controls.Add(lDetalle); y += 44;
        Rotulo(pJugar, "Quien juega", y); Combo(pJugar, cQuien, y); y += 34;
        Rotulo(pJugar, "Memoria", y); Combo(pJugar, cRam, y); y += 40;
        lEstado.SetBounds(20, y, 326, 58); lEstado.TextAlign = ContentAlignment.MiddleLeft; pJugar.Controls.Add(lEstado);
        bServer.Text = "Prender server"; bServer.FlatStyle = FlatStyle.Flat; bServer.SetBounds(352, y + 11, 148, 36); pJugar.Controls.Add(bServer); y += 66;
        bJugar.Text = "JUGAR"; bJugar.Font = new Font("Segoe UI", 14f, FontStyle.Bold); bJugar.SetBounds(20, y, 480, 50);
        bJugar.BackColor = Color.FromArgb(76, 175, 80); bJugar.ForeColor = Color.White; bJugar.FlatStyle = FlatStyle.Flat;
        pJugar.Controls.Add(bJugar); y += 58;
        barra.SetBounds(20, y - 6, 0, 4); barra.BackColor = Color.FromArgb(76, 175, 80); pJugar.Controls.Add(barra);
        lAlDia.SetBounds(20, y, 480, 20); lAlDia.ForeColor = Color.DimGray; lAlDia.Font = new Font("Segoe UI", 9f); pJugar.Controls.Add(lAlDia); y += 24;
        lMsg.SetBounds(20, y, 480, 44); lMsg.ForeColor = Color.DarkBlue; pJugar.Controls.Add(lMsg); y += 48;
        bAvanzado.Text = "Avanzado  >"; bAvanzado.FlatStyle = FlatStyle.Flat; bAvanzado.SetBounds(20, y, 120, 28); pJugar.Controls.Add(bAvanzado); y += 34;
        altoBase = y;

        // ---- Avanzado (L1-31): cerrado al abrir
        int a = 0;
        lRam.SetBounds(0, a, 480, 24); lRam.ForeColor = Color.DimGray; pAvanzado.Controls.Add(lRam); a += 30;
        Label l = new Label(); l.Text = "Donde corre el server:"; l.SetBounds(0, a + 3, 156, 24); pAvanzado.Controls.Add(l);
        cDonde.SetBounds(162, a, 156, 28); cDonde.DropDownStyle = ComboBoxStyle.DropDownList; pAvanzado.Controls.Add(cDonde);
        Boton(bPasar, "Pasar el mundo ahi", 324, a - 3, 156); a += 38;
        Boton(bCrear, "Mundo nuevo", 0, a, 156); Boton(bVolver, "Volver al de ayer", 162, a, 156); Boton(bCarpeta, "Carpeta del juego", 324, a, 156); a += 38;
        Boton(bPrism, "Abrir Prism", 0, a, 156); Boton(bEstilo, "Compartir mis shaders y texturas", 162, a, 318); bEstilo.Visible = enNote;
        // la PC de casa se reconoce por su carpeta de juegos; el boton se va solo cuando ya tiene su Casa
        Boton(bCasaPC, "Que esta PC tambien abra los mundos", 162, a, 318); bCasaPC.Visible = esPC && !File.Exists(CASA_PC + @"\datos\casa.json"); a += 40;
        pAvanzado.SetBounds(20, altoBase, 480, a); pAvanzado.Visible = false; pJugar.Controls.Add(pAvanzado);
        foreach (Control c in pAvanzado.Controls) c.Tag = c.Top;   // posicion base: Acomodar() corre lo de abajo del texto
        lMsg.TextChanged += delegate { Acomodar(); };
        lRam.TextChanged += delegate { Acomodar(); };
        Acomodar();
        Marcar();

        foreach (string c in Cuentas()) cQuien.Items.Add(c);
        cMundo.SelectedIndexChanged += delegate { Mostrar(); ThreadPool.QueueUserWorkItem(delegate { AlDiaDeFondo(); }); };
        cRam.SelectedIndexChanged += delegate { Mostrar(); };
        bJugar.Click += delegate { Jugar(); };
        bAvanzado.Click += delegate
        {
            bAvanzado.Text = pAvanzado.Visible ? "Avanzado  >" : "Avanzado  v";
            pAvanzado.Visible = !pAvanzado.Visible;
            Acomodar();
        };
        bCrear.Click += delegate { Ver("mods", "nuevo"); };
        bVolver.Click += delegate { Volver(); };
        bServer.Click += delegate { if (B(Sel(), "prendido")) Apagar(); else PrenderServer(); };
        bPasar.Click += delegate { Pasar(); };
        bEstilo.Click += delegate { Estilo(); };
        bCasaPC.Click += delegate { InstalarCasaPC(); };
        bCarpeta.Click += delegate { if (Sel() != null) Abrir(Path.Combine(Instancia(Sel()), ".minecraft")); };
        bPrism.Click += delegate { Abrir(Prism()); };
        reloj.Interval = 5000; reloj.Tick += delegate { if (!ocupado && casa != null) ThreadPool.QueueUserWorkItem(delegate { Cargar(false); }); };

        Botones(false);
        Msg("Buscando la Casa (la notebook)...");
        new Thread(Arrancar).Start();
    }

    // El logo de cada mundo, al lado de su nombre (van adentro del exe: compilar.ps1).
    readonly Dictionary<string, Image> logos = new Dictionary<string, Image>();

    void DibujarMundo(object s, DrawItemEventArgs e)
    {
        e.DrawBackground();
        if (e.Index < 0) return;
        string texto = cMundo.Items[e.Index].ToString(), t = texto.ToLowerInvariant();
        string elegido = e.Index < mundos.Count ? S(mundos[e.Index], "icono") : null;   // el que se eligio al crear el mundo
        string logo = elegido == "gatito" || elegido == "conejitos" || elegido == "vegeta" ? elegido : t.Contains("vegeta") ? "vegeta" : t.Contains("conejit") ? "conejitos" : t.Contains("apretundo") ? "gatito" : null;
        if (logo != null)
        {
            if (!logos.ContainsKey(logo)) logos[logo] = Image.FromStream(GetType().Assembly.GetManifestResourceStream(logo + ".png"));
            e.Graphics.InterpolationMode = System.Drawing.Drawing2D.InterpolationMode.HighQualityBicubic;
            e.Graphics.DrawImage(logos[logo], e.Bounds.X + 2, e.Bounds.Y + 1, 24, 24);
        }
        TextRenderer.DrawText(e.Graphics, texto, e.Font, new Point(e.Bounds.X + 32, e.Bounds.Y + 3), e.ForeColor);
    }

    // ================= arranque: la Casa, la version del programa, los mundos
    void Arrancar()
    {
        try
        {
            casa = BuscarCasa();
            if (casa == null)
            {
                Msg(enNote ? "No pude prender la Casa (tienda.py). Mira que este Python instalado."
                           : "No encuentro ni la notebook ni la PC de casa: una de las dos tiene que estar prendida, y ZeroTier conectado aca. Sigo buscando...");
                // cualquiera de las dos que se prenda alcanza: se busca sola, sin cerrar y abrir el programa
                while (!enNote && casa == null) { Thread.Sleep(8000); if (IsDisposed) return; casa = EncontrarCasa(); }
                if (casa == null) return;
            }
            if (Actualizarme()) return;
            Cargar(true);
            UI(delegate { reloj.Start(); });
            string rojo = null;
            foreach (string s in Semaforo()) if (s.StartsWith("ROJO")) { Registro("semaforo: " + s); rojo = s.Substring(6); break; }
            // Fran, 2026-12-05: al abrir, que servers estan prendidos (para saber que cerrar o que no abrir otro)
            List<string> prendidos = new List<string>();
            try
            {
                foreach (object o in (object[])Json(Get(Url("/api/mundos"), 8000))["mundos"])
                {
                    Dictionary<string, object> m = (Dictionary<string, object>)o;
                    if (!B(m, "prendido")) continue;
                    List<string> js = new List<string>();
                    if (m.ContainsKey("jugadores") && m["jugadores"] is object[]) foreach (object j in (object[])m["jugadores"]) js.Add(j.ToString());
                    prendidos.Add(S(m, "nombre") + (js.Count > 0 ? " (adentro: " + string.Join(", ", js.ToArray()) + ")" : " (nadie adentro)"));
                }
            }
            catch { }
            string abiertos = prendidos.Count == 0 ? "No hay servers prendidos." : "Servers prendidos: " + string.Join("; ", prendidos.ToArray()) + ". Si no los usas, apagalos.";
            Msg(rojo != null ? rojo + "\n" + abiertos : abiertos);
        }
        catch (Exception e) { Msg("Error: " + e.Message); }
    }

    string BuscarCasa()
    {
        if (enNote)
        {
            if (Escucha("127.0.0.1", PUERTO_CASA)) return "127.0.0.1";
            Msg("Prendiendo la Casa...");
            ProcessStartInfo t = new ProcessStartInfo("python", "\"" + REPO + "\\tienda\\tienda.py\"");
            t.WorkingDirectory = REPO + "\\tienda"; t.UseShellExecute = false; t.CreateNoWindow = true;
            Process.Start(t);
            for (int i = 0; i < 30; i++) { Thread.Sleep(500); if (Escucha("127.0.0.1", PUERTO_CASA)) return "127.0.0.1"; }
            return null;
        }
        string h = EncontrarCasa();
        if (h != null) Registro("Casa en " + h);
        return h;
    }

    // Todas las direcciones a la vez y gana la primera de la lista que conteste: con la note apagada, encontrar la PC no
    // cuesta una espera por cada direccion de la note.
    string EncontrarCasa()
    {
        if (enNote) return Escucha("127.0.0.1", PUERTO_CASA) ? "127.0.0.1" : null;
        List<string> cs = new List<string>(Candidatas());
        bool[] si = new bool[cs.Count]; Thread[] hs = new Thread[cs.Count];
        for (int i = 0; i < cs.Count; i++) { int k = i; hs[k] = new Thread(delegate () { si[k] = Escucha(cs[k], PUERTO_CASA); }); hs[k].IsBackground = true; hs[k].Start(); }
        for (int i = 0; i < cs.Count; i++) { hs[i].Join(2500); if (si[i]) return cs[i]; }
        return null;
    }

    string OtrasCasas() { return Path.Combine(Path.GetDirectoryName(exe), "casas.txt"); }
    string RedCasa() { return Path.Combine(Path.GetDirectoryName(exe), "casa-red.txt"); }

    // ZeroTier, el nombre de la note y las IP de la red de casa que publicó la Casa la última vez que la alcancé
    IEnumerable<string> Candidatas()
    {
        List<string> dadas = new List<string>();
        foreach (string c in CASAS) foreach (string ip in Ipv4(c)) if (!dadas.Contains(ip)) { dadas.Add(ip); yield return ip; }
        string[] red = new string[0];
        try { red = File.ReadAllLines(RedCasa()); } catch { }
        foreach (string s in red) { string t = s.Trim(); if (t.Length > 0 && !dadas.Contains(t)) { dadas.Add(t); yield return t; } }
        // despues de la note, la PC: tambien prende los mundos que se comparten (docs/25)
        if (!dadas.Contains(PC_CASA)) { dadas.Add(PC_CASA); yield return PC_CASA; }
        string[] otras = new string[0];
        try { otras = File.ReadAllLines(OtrasCasas()); } catch { }
        foreach (string s in otras) { string t = s.Trim(); if (t.Length > 0 && !dadas.Contains(t)) { dadas.Add(t); yield return t; } }
    }

    // Un nombre se usa por sus IPv4, nunca tal cual: la Casa solo atiende en IPv4, y con IPv6 en la red (la notebook de Male,
    // 2026-12-23) "MSI" da primero dos IPv6 y .NET espera 21 s por cada una: 42 s, mas que cualquier tope de Get.
    static List<string> Ipv4(string h)
    {
        List<string> l = new List<string>(); IPAddress fija;
        if (IPAddress.TryParse(h, out fija)) { l.Add(h); return l; }
        try
        {
            IAsyncResult ar = Dns.BeginGetHostAddresses(h, null, null);
            if (ar.AsyncWaitHandle.WaitOne(1500))
                foreach (IPAddress a in Dns.EndGetHostAddresses(ar)) if (a.AddressFamily == AddressFamily.InterNetwork) l.Add(a.ToString());
        }
        catch { }
        return l;
    }

    void GuardarRedCasa(Dictionary<string, object> v)
    {
        // red_casa es de la note: la otra Casa no publica programa (sha1 null) y sus direcciones van a casas.txt
        if (enNote || S(v, "sha1") == null || !v.ContainsKey("red_casa") || v["red_casa"] is string) return;
        System.Collections.IEnumerable ips = v["red_casa"] as System.Collections.IEnumerable;
        if (ips == null) return;
        List<string> l = new List<string>();
        foreach (object o in ips) if (o != null) l.Add(o.ToString());
        if (l.Count > 0) try { File.WriteAllLines(RedCasa(), l.ToArray()); } catch { }
    }

    string Url(string p) { return "http://" + casa + ":" + PUERTO_CASA + p; }

    // L1-36: si la Casa publica otro Minecraft.exe, lo bajo, me reemplazo y me vuelvo a abrir.
    bool Actualizarme()
    {
        Dictionary<string, object> v;
        try { v = Json(Get(Url("/api/programa"), 5000)); } catch { return false; }   // Casa vieja sin /api/programa: sigo
        if (v == null) return false;
        GuardarRedCasa(v);
        if (!v.ContainsKey("sha1") || v["sha1"] == null) return false;
        string quiero = v["sha1"].ToString().ToUpperInvariant();
        if (Sha1(exe) == quiero) return false;
        long ofrece = L(v, "version");
        if (ofrece > 0 && ofrece < Version()) return false;   // la Casa que me atiende (la PC, con la note apagada) tiene uno mas viejo
        Msg("Hay una version nueva del programa: actualizando...");
        string nuevo = exe + ".nuevo";
        try
        {
            using (WebClient wc = new WebClient()) wc.DownloadFile(Url("/programa/Minecraft.exe"), nuevo);
            if (Sha1(nuevo) != quiero) { File.Delete(nuevo); Msg("La version nueva llego rota: sigo con esta."); return false; }
            BorrarViejos();
            // Windows deja renombrar un .exe abierto, no pisarlo; nombre unico por si un .viejo sigue tomado
            File.Move(exe, exe + ".viejo-" + DateTime.Now.Ticks);
            File.Move(nuevo, exe);
            if (mundos.Count > 0) Guardar();   // con la ventana en uso: el nuevo abre con lo mismo elegido
            Registro("programa " + Version() + " -> " + ofrece);
            Process.Start(exe, "--actualizado");   // el nuevo espera a que este suelte el mutex (Main)
            Environment.Exit(0);   // Close() dejaba vivo este proceso (hilos de fondo) y trababa la actualizacion siguiente
            return true;
        }
        catch (Exception e) { Msg("No pude actualizar el programa (" + e.Message + "): sigo con esta version."); return false; }
    }

    // Lee /api/mundos. Al primer llamado llena la lista; despues solo refresca el estado del elegido.
    void Cargar(bool primero)
    {
        Dictionary<string, object> r;
        try { r = Json(Get(Url("/api/mundos"), 8000)); }
        catch
        {
            string h = EncontrarCasa();   // se apago la que me atendia: puede contestar la otra
            if (h != null && h != casa) { casa = h; Registro("la Casa ahora es " + h); }
            UI(delegate { lEstado.Text = h == null ? "La Casa no contesta." : "Cambiando de Casa..."; lEstado.ForeColor = Color.Firebrick; });
            return;
        }
        GuardarCasas(r);
        // atendido por la que no publica mods y la otra ya contesta: vuelvo a la note (ahi estan todos los mundos y la tienda)
        if (!enNote && !Publica() && casas.Exists(delegate (Dictionary<string, object> k) { return B(k, "publica") && B(k, "contesta"); }))
        {
            string h = EncontrarCasa();
            if (h != null && h != casa) { casa = h; return; }
        }
        List<Dictionary<string, object>> ms = new List<Dictionary<string, object>>();
        foreach (object o in (object[])r["mundos"])
        {
            Dictionary<string, object> m = (Dictionary<string, object>)o;
            // se juegan los vivos y los congelados que tienen instancia (Vegeta); bmc5 y la juntada no tienen
            if (S(m, "estado") == "vivo" || S(m, "instancia") != null) ms.Add(m);
        }
        UI(delegate
        {
            string antes = Sel() != null ? S(Sel(), "id") : null;
            mundos = ms;
            if (primero || ms.Count != cMundo.Items.Count)
            {
                cMundo.Items.Clear();
                foreach (Dictionary<string, object> m in ms) cMundo.Items.Add(S(m, "nombre"));
                string[] ult = Leer();
                string quiero = primero ? ult[0] : antes;
                int i = ms.FindIndex(delegate (Dictionary<string, object> m) { return S(m, "id") == quiero; });
                if (cMundo.Items.Count > 0) cMundo.SelectedIndex = Math.Max(0, i);
                if (primero)
                {
                    int iq = IndiceDe(cQuien, ult[1]);
                    if (iq < 0) iq = IndiceDe(cQuien, enNote ? "fran" : "deadshot1234");   // PC: Agus por defecto (Fran, 2026-11-29)
                    if (cQuien.Items.Count > 0) cQuien.SelectedIndex = Math.Max(0, iq);
                    Opciones(ult[2]);
                    Donde(ult[3]);
                    Botones(true);
                    Msg(cQuien.Items.Count == 0 ? "No hay cuentas sin conexion en Prism: agregala en Prism (Cuentas) y volve a abrir esto." : "");
                }
            }
            Donde(cDonde.SelectedItem == null ? Leer()[3] : ((Item)cDonde.SelectedItem).Id);
            Mostrar();
        });
        if (primero) return;
        // Fran publico un programa nuevo con esta ventana abierta: si nadie la esta usando, se cambia solo
        if (L(r, "programa") > Version() && Version() > 0 && !ocupado && !fondo && !vigilando && !enMods && !JuegoAbierto()) { Actualizarme(); return; }
        AlDiaDeFondo();
    }

    // ================= al dia sin tocar nada: al abrir, al cambiar de mundo y cuando Fran publica (L1-03, docs/26)
    // De a una (unaAlaVez): JUGAR espera a la de fondo y no la repite. Con el juego abierto no se toca nada: se hace al cerrarlo.
    readonly object unaAlaVez = new object();
    readonly Dictionary<string, string> hechos = new Dictionary<string, string>();   // mundo -> el sello de lo publicado con que quedo al dia
    volatile bool fondo, vigilando;
    DateTime reintento = DateTime.MinValue;

    void AlDiaDeFondo()
    {
        Dictionary<string, object> m = null;
        try { if (IsHandleCreated) m = (Dictionary<string, object>)Invoke((Func<object>)delegate { return Sel(); }); } catch { }
        if (m == null || casa == null || !B(m, "lista")) { PonerPie("", 0); return; }
        string id = S(m, "id"), sello = S(m, "sello") ?? "", ya, mc = Path.Combine(Instancia(m), ".minecraft");
        lock (hechos) if (hechos.TryGetValue(id, out ya) && ya == sello) { if (!fondo) PonerPie("Esta maquina esta al dia", 0); return; }
        if (!Directory.Exists(mc)) { PonerPie("La primera vez se baja al tocar JUGAR", 0); return; }
        if (fondo || ocupado || DateTime.Now < reintento) return;
        if (JuegoAbierto()) { PonerPie("Hay cambios en este mundo: se ponen al cerrar el juego", 0); return; }
        lock (hechos) { if (fondo) return; fondo = true; }
        try
        {
            PonerPie("Mirando que cambio...", 0.02);
            string r;
            lock (unaAlaVez) r = PonerAlDia(id, mc, PonerPie);
            if (r == null) { lock (hechos) hechos[id] = sello; PonerPie("Esta maquina esta al dia", 0); }
            else { reintento = DateTime.Now.AddSeconds(60); PonerPie("No pude bajar todo: pruebo de nuevo solo", 0); Registro("de fondo, " + id + ": " + r); }
        }
        catch (Exception e) { reintento = DateTime.Now.AddSeconds(60); PonerPie("No pude mirar los cambios: pruebo de nuevo solo", 0); Registro("de fondo, " + id + ": " + e.Message); }
        finally { fondo = false; }
    }

    void PonerPie(string t, double cuanto) { UI(delegate { if (lAlDia.Text != t) lAlDia.Text = t; barra.Width = (int)(480 * Math.Min(1, cuanto)); }); }

    // ================= las Casas: donde puede correr el server (docs/25)
    void GuardarCasas(Dictionary<string, object> r)
    {
        List<Dictionary<string, object>> cs = new List<Dictionary<string, object>>();
        object[] l = r != null && r.ContainsKey("casas") ? r["casas"] as object[] : null;
        if (l != null) foreach (object o in l) cs.Add((Dictionary<string, object>)o);
        casas = cs; casaId = S(r, "casa");
        List<string> hs = new List<string>();
        foreach (Dictionary<string, object> k in cs) if (!B(k, "publica")) hs.AddRange(Hosts(k));
        if (!enNote && hs.Count > 0) try { File.WriteAllLines(OtrasCasas(), hs.ToArray()); } catch { }
    }

    static List<string> Hosts(Dictionary<string, object> k)
    {
        List<string> l = new List<string>();
        object[] hs = k.ContainsKey("hosts") ? k["hosts"] as object[] : null;
        if (hs != null) foreach (object h in hs) l.Add(h.ToString());
        return l;
    }

    Dictionary<string, object> CasaDe(string id) { return casas.Find(delegate (Dictionary<string, object> k) { return S(k, "casa") == id; }); }
    string NombreCasa(string id) { Dictionary<string, object> k = CasaDe(id); return k != null ? S(k, "nombre") : id; }
    bool Publica() { Dictionary<string, object> k = CasaDe(casaId); return k == null || B(k, "publica"); }

    // La direccion del server de un mundo prendido: la de la Casa que me atiende, o la primera de la otra que conteste (L1-59)
    string HostDe(Dictionary<string, object> m)
    {
        string en = S(m, "en"), aca = enNote ? "127.0.0.1" : casa;
        if (en == null || en == casaId || CasaDe(en) == null) return aca;
        List<string> hs = Hosts(CasaDe(en));
        foreach (string h in hs) if (Escucha(h, I(m, "puerto", 0))) return h;
        return hs.Count > 0 ? hs[0] : aca;
    }

    void Donde(string elegida)
    {
        List<string> ids = new List<string>(); ids.Add("auto");
        foreach (Dictionary<string, object> k in casas) ids.Add(S(k, "casa"));
        if (cDonde.Items.Count != ids.Count)
        {
            cDonde.Items.Clear();
            cDonde.Items.Add(new Item("auto", "Automatico"));
            foreach (Dictionary<string, object> k in casas) cDonde.Items.Add(new Item(S(k, "casa"), S(k, "nombre")));
        }
        cDonde.SelectedIndex = Math.Max(0, ids.IndexOf(elegida));
    }
    string DondeElegido() { string d = "auto"; try { d = (string)Invoke((Func<string>)delegate { return cDonde.SelectedItem == null ? "auto" : ((Item)cDonde.SelectedItem).Id; }); } catch { } return d; }

    // ================= las dos pestanas
    void Pestana(Button b, string t, int x)
    {
        b.Text = t; b.FlatStyle = FlatStyle.Flat; b.FlatAppearance.BorderSize = 0; b.SetBounds(x, 0, 110, ALTO_TABS - 4); Controls.Add(b);
    }
    void Marcar()
    {
        foreach (Button b in new Button[] { tabJugar, tabMods, tabAjustes })
        {
            bool si = b == (vista == "mods" ? tabMods : vista == "ajustes" ? tabAjustes : tabJugar);
            b.Font = new Font("Segoe UI", 10.5f, si ? FontStyle.Bold : FontStyle.Regular); b.BackColor = si ? SystemColors.Window : SystemColors.ControlLight;
        }
    }

    void Ver(string cual, string mundo)
    {
        bool pagina = cual != "jugar", estaba = enMods;
        if (pagina && casa == null) { Msg("Todavia no encuentro la Casa: los mods y los ajustes estan ahi."); return; }
        if (cual == "mods" && !Publica()) { Ver("jugar", null); Msg("Los mods se cambian con la notebook prendida. Desde aca podes prender el server y jugar."); return; }
        if (cual == vista && mundo == null) return;
        if (estaba && !pagina) tamMods = ClientSize;
        vista = cual;
        Marcar();
        pJugar.Visible = !pagina;
        if (pMods == null && pagina)
        {
            pMods = new PaginaMods();
            pMods.Anchor = AnchorStyles.Left | AnchorStyles.Top | AnchorStyles.Right | AnchorStyles.Bottom;
            pMods.Fallo = delegate (string e)
            {
                bool mods = vista == "mods";
                Registro("webview2: " + e); Ver("jugar", null);
                Msg("No pude mostrar la pagina aca adentro (" + e + ")" + (mods ? ": la abri aparte." : "."));
                if (mods) AbrirTienda();
            };
            pMods.Mensaje = DeLaTienda;
            pMods.SetBounds(0, ALTO_TABS, ClientSize.Width, ClientSize.Height - ALTO_TABS);
            Controls.Add(pMods);
        }
        if (pMods != null) pMods.Visible = pagina;
        if (pagina != estaba)
        {
            FormBorderStyle = pagina ? FormBorderStyle.Sizable : FormBorderStyle.FixedSingle; MaximizeBox = pagina;
            if (!pagina) WindowState = FormWindowState.Normal;
            Rectangle pantalla = Screen.FromControl(this).WorkingArea;
            ClientSize = pagina ? new Size(Math.Min(tamMods.Width, pantalla.Width - 40), Math.Min(tamMods.Height, pantalla.Height - 60)) : tamJugar;
            if (Right > pantalla.Right || Bottom > pantalla.Bottom)
                Location = new Point(Math.Max(pantalla.Left, pantalla.Right - Width - 10), Math.Max(pantalla.Top, pantalla.Bottom - Height - 10));
        }
        if (pagina) pMods.Ir(Url(cual == "mods" ? "/" : "/ajustes.html") + "?dentro=1&mundo=" + Uri.EscapeDataString(mundo ?? (Sel() != null ? S(Sel(), "id") : "")));
    }

    // La tienda avisa: 'jugar:<mundo>' (el boton del final) vuelve a Jugar con ese mundo elegido
    void DeLaTienda(string m)
    {
        // BeginInvoke: un cuadro (elegir la skin) abierto adentro del aviso de WebView2 lo traba
        if (m.StartsWith("ajustes:")) { string p = m.Substring(8); BeginInvoke((MethodInvoker)delegate { DeAjustes(p); }); return; }
        if (!m.StartsWith("jugar:")) return;
        string id = m.Substring(6);
        Ver("jugar", null);
        ThreadPool.QueueUserWorkItem(delegate
        {
            Cargar(false);
            UI(delegate { int i = mundos.FindIndex(delegate (Dictionary<string, object> x) { return S(x, "id") == id; }); if (i >= 0 && i < cMundo.Items.Count) cMundo.SelectedIndex = i; });
        });
    }

    // ================= Ajustes: lo de esta maquina (docs/26; L1-65 a L1-68). Los archivos de la instancia, con el juego cerrado
    static readonly Dictionary<string, string> OPCIONES = new Dictionary<string, string> {   // lo que la pagina puede tocar, y con que forma
        { "lang", "^[a-z]{2,3}_[a-z]{2,4}$" }, { "renderDistance", "^([2-9]|[12][0-9]|3[0-2])$" }, { "maxFps", "^[1-9][0-9]{1,2}$" }, { "graphicsMode", "^[0-2]$" },
        { "guiScale", "^[0-6]$" }, { "gamma", "^(0([.][0-9]+)?|1([.]0)?)$" }, { "fullscreen", "^(true|false)$" },
        { "soundCategory_master", "^(0([.][0-9]+)?|1([.]0)?)$" }, { "soundCategory_music", "^(0([.][0-9]+)?|1([.]0)?)$" } };

    void DeAjustes(string json)
    {
        Dictionary<string, object> p = Json(json); if (p == null) return;
        Dictionary<string, object> r = new Dictionary<string, object>();
        r["n"] = p["n"]; r["ok"] = true;
        try
        {
            string id = S(p, "mundo"), que = S(p, "que");
            Dictionary<string, object> m = mundos.Find(delegate (Dictionary<string, object> x) { return S(x, "id") == id; });
            if (m == null) throw new Exception("Ese mundo no esta en la lista.");
            Atender(Path.Combine(Instancia(m), ".minecraft"), que, p, r);
            if (que == "guardar") Registro("ajustes " + id + ": " + json);
        }
        catch (Exception e) { r["ok"] = false; r["motivo"] = e.Message; }
        pMods.Decir(new JavaScriptSerializer().Serialize(r));
    }

    void Atender(string mc, string que, Dictionary<string, object> p, Dictionary<string, object> r)
    {
        if (!File.Exists(Path.Combine(mc, "options.txt"))) throw new Exception("Este mundo todavia no se abrio en esta maquina: toca JUGAR una vez y volve.");
        if (que == "leer") LeerJuego(mc, r);
        else if (que == "guardar") { GuardarJuego(mc, p); r["motivo"] = "guardado."; }
        else if (que == "skin") r["motivo"] = SumarSkin(mc);
    }

    // --ajustes <carpeta .minecraft> <pedido.json>: lo mismo que pide la pagina, sin ventana (probar_ajustes.py). La respuesta, en ajustes.txt
    int AjustesATexto(string mc, string pedido)
    {
        Dictionary<string, object> r = new Dictionary<string, object>(); r["ok"] = true;
        try { Dictionary<string, object> p = Json(File.ReadAllText(pedido)); Atender(mc, S(p, "que"), p, r); }
        catch (Exception e) { r["ok"] = false; r["motivo"] = e.Message; }
        Anotar("ajustes.txt", new JavaScriptSerializer().Serialize(r));
        return (bool)r["ok"] ? 0 : 1;
    }

    static bool JuegoAbierto() { return Process.GetProcessesByName("javaw").Length > 0; }

    static List<string> Zips(string dir)
    {
        List<string> l = new List<string>();
        if (Directory.Exists(dir)) foreach (string f in Directory.GetFiles(dir, "*.zip")) l.Add(Path.GetFileName(f));
        return l;
    }

    static List<object> PacksPrendidos(string[] ls)
    {
        foreach (string l in ls) if (l.StartsWith("resourcePacks:")) try { return new List<object>((object[])new JavaScriptSerializer().DeserializeObject(l.Substring(14))); } catch { }
        return new List<object>();
    }

    void LeerJuego(string mc, Dictionary<string, object> r)
    {
        string[] ls = File.ReadAllLines(Path.Combine(mc, "options.txt"));
        Dictionary<string, object> op = new Dictionary<string, object>();
        foreach (string l in ls) { int i = l.IndexOf(':'); if (i > 0 && OPCIONES.ContainsKey(l.Substring(0, i))) op[l.Substring(0, i)] = l.Substring(i + 1); }
        r["opciones"] = op; r["abierto"] = JuegoAbierto();
        string shader = "", iris = Path.Combine(mc, @"config\iris.properties"); bool si = false;
        if (File.Exists(iris)) foreach (string l in File.ReadAllLines(iris)) { if (l.StartsWith("shaderPack=")) shader = DeProperties(l.Substring(11)); if (l == "enableShaders=true") si = true; }
        r["shaders"] = Zips(Path.Combine(mc, "shaderpacks")); r["shader"] = si ? shader : "";
        List<object> prendidos = PacksPrendidos(ls), texturas = new List<object>();
        foreach (string z in Zips(Path.Combine(mc, "resourcepacks")))
        {
            Dictionary<string, object> x = new Dictionary<string, object>(); x["archivo"] = z; x["si"] = prendidos.Contains("file/" + z); texturas.Add(x);
        }
        r["texturas"] = texturas;
        string skins = Path.Combine(mc, @"quickskin\uploads\skins");
        r["skins"] = Directory.Exists(Path.Combine(mc, "quickskin")) ? (object)(Directory.Exists(skins) ? Directory.GetFiles(skins, "*.png").Length : 0) : null;
    }

    // Cambia solo las lineas pedidas y deja las demas como estan; la primera vez guarda el archivo de antes al lado.
    static void PonerLineas(string f, char sep, Dictionary<string, string> pon)
    {
        List<string> ls = new List<string>(File.Exists(f) ? File.ReadAllLines(f) : new string[0]);
        if (File.Exists(f) && !File.Exists(f + ".antes-ajustes")) File.Copy(f, f + ".antes-ajustes");
        foreach (KeyValuePair<string, string> kv in pon)
        {
            int i = ls.FindIndex(delegate (string l) { return l.StartsWith(kv.Key + sep); });
            if (i >= 0) ls[i] = kv.Key + sep + kv.Value; else ls.Add(kv.Key + sep + kv.Value);
        }
        Directory.CreateDirectory(Path.GetDirectoryName(f));
        File.WriteAllLines(f + ".nuevo", ls.ToArray()); File.Copy(f + ".nuevo", f, true); File.Delete(f + ".nuevo");
    }

    void GuardarJuego(string mc, Dictionary<string, object> p)
    {
        if (JuegoAbierto()) throw new Exception("el juego esta abierto: cerralo y toca Guardar de nuevo.");
        string opciones = Path.Combine(mc, "options.txt");
        Dictionary<string, string> pon = new Dictionary<string, string>();
        Dictionary<string, object> op = p.ContainsKey("opciones") ? p["opciones"] as Dictionary<string, object> : null;
        if (op != null) foreach (KeyValuePair<string, object> kv in op)
        {
            string v = kv.Value.ToString();
            if (!OPCIONES.ContainsKey(kv.Key) || !System.Text.RegularExpressions.Regex.IsMatch(v, OPCIONES[kv.Key])) throw new Exception("no entiendo " + kv.Key + " = " + v);
            pon[kv.Key] = v;
        }
        object[] tx = p.ContainsKey("texturas") ? p["texturas"] as object[] : null;
        if (tx != null)
        {
            List<string> quiero = new List<string>(), hay = Zips(Path.Combine(mc, "resourcepacks"));
            foreach (object o in tx) if (hay.Contains(o.ToString())) quiero.Add("file/" + o);
            List<object> l = PacksPrendidos(File.ReadAllLines(opciones));
            l.RemoveAll(delegate (object o) { return hay.Contains(o.ToString().Replace("file/", "")) && !quiero.Contains(o.ToString()); });
            foreach (string q in quiero) if (!l.Contains(q)) l.Add(q);
            pon["resourcePacks"] = new JavaScriptSerializer().Serialize(l);
        }
        if (pon.Count > 0) PonerLineas(opciones, ':', pon);
        string shader = p.ContainsKey("shader") ? S(p, "shader") : null;
        if (shader == null) return;
        if (shader != "" && !Zips(Path.Combine(mc, "shaderpacks")).Contains(shader)) throw new Exception("no esta el shader " + shader);
        Dictionary<string, string> ir = new Dictionary<string, string>();
        ir["enableShaders"] = shader == "" ? "false" : "true"; if (shader != "") ir["shaderPack"] = AProperties(shader);
        PonerLineas(Path.Combine(mc, @"config\iris.properties"), '=', ir);
    }

    // Un .properties de Java se lee en latin-1: lo que no es ASCII va como \\u00f1, y los simbolos pueden venir con una barra adelante
    static string AProperties(string v)
    {
        StringBuilder b = new StringBuilder();
        foreach (char c in v) if (c == '\\' || c == ':' || c == '=' || c == '#' || c == '!') b.Append('\\').Append(c); else if (c > '~') b.Append("\\u" + ((int)c).ToString("x4")); else b.Append(c);
        return b.ToString();
    }
    static string DeProperties(string v)
    {
        v = System.Text.RegularExpressions.Regex.Replace(v, @"\\u([0-9a-fA-F]{4})", delegate (System.Text.RegularExpressions.Match m) { return ((char)Convert.ToInt32(m.Groups[1].Value, 16)).ToString(); });
        return System.Text.RegularExpressions.Regex.Replace(v, @"\\(.)", "$1");
    }

    string SumarSkin(string mc)
    {
        using (OpenFileDialog f = new OpenFileDialog())
        {
            f.Title = "Elegi la imagen de la skin"; f.Filter = "Skin de Minecraft (*.png)|*.png";
            if (f.ShowDialog(this) != DialogResult.OK) throw new Exception("No sume nada.");
            using (Image i = Image.FromFile(f.FileName))
                if (i.Width != 64 || (i.Height != 64 && i.Height != 32)) throw new Exception("Eso no es una skin: tiene que ser una imagen de 64 x 64 (esa es de " + i.Width + " x " + i.Height + ").");
            string dir = Path.Combine(mc, @"quickskin\uploads\skins"), nombre = Path.GetFileNameWithoutExtension(f.FileName), d = Path.Combine(dir, nombre + ".png");
            Directory.CreateDirectory(dir);
            for (int k = 2; File.Exists(d); k++) d = Path.Combine(dir, nombre + " " + k + ".png");
            File.Copy(f.FileName, d);
            return "Skin sumada: " + Path.GetFileNameWithoutExtension(d) + ". La elegis adentro del juego.";
        }
    }

    class Item { public string Id, Texto; public Item(string i, string t) { Id = i; Texto = t; } public override string ToString() { return Texto; } }

    Dictionary<string, object> Sel() { int i = cMundo.SelectedIndex; return i >= 0 && i < mundos.Count ? mundos[i] : null; }

    void Mostrar()
    {
        Dictionary<string, object> m = Sel();
        if (m == null) return;
        lDetalle.Text = S(m, "concepto") + (S(m, "estado") == "congelado" ? " (congelado: se juega como esta)" : "") +
                        (S(m, "ultimo_respaldo") != null ? "\nUltimo respaldo: " + S(m, "ultimo_respaldo") : "");
        if (cRam.Tag as string != S(m, "id")) Opciones(cRam.SelectedItem == null ? Leer()[2] : ((Item)cRam.SelectedItem).Id);
        bool prendido = B(m, "prendido");
        List<string> js = Jugadores(m);
        Dictionary<string, object> tg = m.ContainsKey("testigo") ? m["testigo"] as Dictionary<string, object> : null;
        string queCasa = casas.Count > 1 && tg != null ? S(m, "en") : null;
        if (prendido) lEstado.Text = "Server PRENDIDO" + (queCasa != null ? " en " + NombreCasa(queCasa) : "") + (js.Count > 0 ? "\nAdentro: " + string.Join(", ", js.ToArray()) : "\nNadie adentro");
        // Drive (docs/25 §5): la Casa dice si la maquina que tiene el mundo ya se puede apagar
        Dictionary<string, object> nube = m.ContainsKey("nube") ? m["nube"] as Dictionary<string, object> : null;
        if (!prendido)
        {
            Dictionary<string, object> k = tg != null ? CasaDe(S(tg, "casa")) : null;
            lEstado.Text = "Server apagado" + (nube != null ? "\n" + S(nube, "texto")
                : casas.Count > 1 && k != null ? "\nEl mundo esta en " + S(k, "nombre") + (B(k, "contesta") ? "" : ", que esta apagada") : "\nJUGAR lo prende solo");
        }
        string fase = prendido ? null : S(nube, "fase");
        lEstado.ForeColor = prendido ? Color.DarkGreen : fase == "subiendo" || fase == "pendiente" || fase == "partido" ? Color.FromArgb(190, 90, 0) : Color.DimGray;
        bServer.Text = prendido ? "Apagar server" : "Prender server";
        bServer.ForeColor = prendido ? Color.Firebrick : Color.DarkGreen;
        cDonde.Enabled = bPasar.Enabled = !ocupado && casas.Count > 1 && tg != null;
        int gb = RamElegida();
        lRam.Text = "Memoria para el juego: " + gb + " GB (esta maquina tiene " + totalGB + " GB" +
                    (enNote ? "; el server de este mundo usa " + I(m, "ram_gb", 8) + " GB" : "") + ").";
    }

    // ================= memoria en tres opciones (idea 6): lo de la maquina, menos Windows, menos el server si es la note
    // liviano, normal y a fondo de un mundo en ESTA maquina (una sola cuenta: la usan la ventana y --preparar)
    int[] TresGb(Dictionary<string, object> m)
    {
        int rec = I(m, "ram_gb", 8);
        int libre = totalGB - WINDOWS_GB - (enNote ? rec : 0);
        int normal = Math.Max(4, Math.Min(rec, libre));
        int liviano = Math.Max(4, normal - 2);
        int fondo = Math.Max(normal, Math.Min(libre, rec + 4));
        return new int[] { liviano, normal, fondo };
    }

    int GbDe(Dictionary<string, object> m, string eleccion)
    {
        int[] t = TresGb(m);
        return eleccion == "liviano" ? t[0] : eleccion == "fondo" ? t[2] : t[1];
    }

    void Opciones(string elegida)
    {
        Dictionary<string, object> m = Sel();
        if (m == null) return;
        int[] tres = TresGb(m); int liviano = tres[0], normal = tres[1], fondo = tres[2];
        cRam.Tag = S(m, "id");
        cRam.Items.Clear();
        cRam.Items.Add(new Item("liviano", "Liviano (" + liviano + " GB)"));
        cRam.Items.Add(new Item("normal", "Normal (" + normal + " GB)"));
        cRam.Items.Add(new Item("fondo", "A fondo (" + fondo + " GB)"));
        cRam.SelectedIndex = elegida == "liviano" ? 0 : elegida == "fondo" ? 2 : 1;
    }

    int RamElegida()
    {
        if (cRam.SelectedItem == null) return 8;
        string t = cRam.SelectedItem.ToString();
        int a = t.IndexOf('('), b = t.IndexOf(" GB");
        int gb; return a >= 0 && b > a && int.TryParse(t.Substring(a + 1, b - a - 1), out gb) ? gb : 8;
    }

    static List<string> Jugadores(Dictionary<string, object> m)
    {
        List<string> js = new List<string>();
        if (m != null && m.ContainsKey("jugadores") && m["jugadores"] is object[]) foreach (object o in (object[])m["jugadores"]) js.Add(o.ToString());
        return js;
    }

    // ================= el server, sin abrir el juego (L1-53, L1-54)
    // Le pide a la Casa que lo prenda (ella decide en cual maquina, o en la elegida). null = prendido; si no, el motivo.
    // 15 min de tope: el primer pase de un mundo a la otra maquina son 2 GB.
    string PrenderPorLaCasa(string id, string donde)
    {
        try
        {
            string extra = "";
            for (int vez = 0; ; vez++)
            {
                int code; string cuerpo = Post(Url("/api/server/" + id + "/prender"), "{\"en\":\"" + donde + "\"" + extra + "}", 900000, out code);
                Dictionary<string, object> r = Json(cuerpo);
                if (code == 200 && B(r, "ok")) return null;
                string motivo = S(r, "motivo") ?? ("la Casa contesto " + code), que = S(r, "confirmar");
                if (que == null || vez > 1) return motivo;
                // lo que ninguna maquina puede saber sola lo dice la persona (docs/25 §5)
                donde = S(r, "en") ?? donde;
                string aca = NombreCasa(donde);
                if (que == "ciegas")
                {
                    if (Elegir("No hay como preguntar", Mayuscula(motivo) + ".\n\nSi alguien jugo ahi despues de esa hora y lo abris aca, quedan dos mundos distintos.",
                               "Nadie lo abrio: abrirlo en " + aca, "No estoy seguro: no abrir") != 0) return "no lo abri: cuando vuelva internet se arregla solo";
                    extra = ",\"a_ciegas\":true";
                }
                else
                {
                    int con = Elegir("Hay dos versiones del mundo", "Se jugo en las dos maquinas mientras no habia internet. Elegi con cual seguir: la otra se guarda, no se borra.",
                                     "Seguir con la de " + aca, "Seguir con la de la otra maquina", "Despues");
                    if (con > 1) return "hay dos versiones del mundo: falta elegir con cual seguir";
                    string host = casa;
                    Dictionary<string, object> k = CasaDe(donde);
                    if (donde != casaId && k != null) foreach (string h in Hosts(k)) if (Escucha(h, PUERTO_CASA)) { host = h; break; }
                    Dictionary<string, object> r2 = Json(Post("http://" + host + ":" + PUERTO_CASA + "/api/relevo/" + id + "/resolver", "{\"con\":\"" + (con == 0 ? "aca" : "alla") + "\"}", 600000, out code));
                    if (code != 200 || !B(r2, "ok")) return S(r2, "motivo") ?? ("la Casa contesto " + code);
                    Registro("mundo " + id + " partido: " + S(r2, "motivo"));
                }
            }
        }
        catch (Exception e) { return e.Message; }
    }

    static string Mayuscula(string t) { return t.Length > 0 ? char.ToUpper(t[0]) + t.Substring(1) : t; }

    // Una pregunta con botones que dicen lo que hacen. Devuelve cual (el ultimo si se cierra). Se puede llamar de cualquier hilo.
    int Elegir(string titulo, string texto, params string[] botones)
    {
        if (InvokeRequired) return (int)Invoke((Func<int>)delegate { return Elegir(titulo, texto, botones); });
        int elegido = botones.Length - 1;
        using (Form f = new Form())
        {
            f.Text = titulo; f.Font = Font; f.Icon = Icon; f.FormBorderStyle = FormBorderStyle.FixedDialog; f.MaximizeBox = f.MinimizeBox = f.ShowInTaskbar = false;
            f.StartPosition = FormStartPosition.CenterParent;
            Label l = new Label(); l.Text = texto; l.SetBounds(20, 16, 420, TextRenderer.MeasureText(texto, Font, new Size(420, 2000), TextFormatFlags.WordBreak).Height + 6); f.Controls.Add(l);
            int y = l.Bottom + 12;
            for (int i = 0; i < botones.Length; i++)
            {
                Button b = new Button(); b.Text = botones[i]; b.FlatStyle = FlatStyle.Flat; b.SetBounds(20, y, 420, 38); y += 44; int k = i;
                b.Click += delegate { elegido = k; f.Close(); };
                f.Controls.Add(b);
            }
            f.ClientSize = new Size(460, y + 6);
            f.ShowDialog(this);
        }
        return elegido;
    }

    // El Doctor v1 (doctor.py en la Casa): si fue un mod, cual; si fue otra cosa (memoria, la otra maquina apagada), el motivo
    string PorQueNoPrendio(string id, string error)
    {
        if (error.Contains("no escucho en"))
            try { string dx = S(Json(Get(Url("/api/doctor/" + Uri.EscapeDataString(id)), 60000)), "resumen"); if (dx != null) { Registro("doctor: " + dx); return dx; } } catch { }
        return error;
    }

    void PrenderServer()
    {
        Dictionary<string, object> m = Sel();
        if (m == null || casa == null) return;
        Guardar();
        EnFondo(delegate
        {
            string id = S(m, "id");
            Msg("Prendiendo el server de " + S(m, "nombre") + " (1 a 3 minutos). El juego no se abre.");
            string error = PrenderPorLaCasa(id, DondeElegido());
            if (error != null) { Registro("server " + id + " no prendio: " + error); Msg("El server no prendio: " + PorQueNoPrendio(id, error)); return; }
            Dictionary<string, object> ya = MundoPorId(id);
            string en = casas.Count > 1 ? S(ya, "en") : null;
            Registro("server " + id + " prendido" + (en != null ? " en " + en : ""));
            Msg("Server de " + S(m, "nombre") + " prendido" + (en != null ? " en " + NombreCasa(en) : "") + ": ya pueden entrar. Queda prendido aunque cierres esto.");
        });
    }

    void Pasar()
    {
        Dictionary<string, object> m = Sel(); string a = DondeElegido();
        if (m == null) return;
        if (a == "auto") { Msg("Elegi al lado a cual maquina pasarlo."); return; }
        EnFondo(delegate
        {
            Msg("Pasando " + S(m, "nombre") + " a " + NombreCasa(a) + " (la primera vez son unos 2 GB)...");
            int code; Dictionary<string, object> r = Json(Post(Url("/api/relevo/" + S(m, "id") + "/pasar"), "{\"a\":\"" + a + "\"}", 900000, out code));
            Msg(code == 200 && B(r, "ok") ? S(r, "motivo") + ". Ya la podes prender desde ahi con la otra apagada." : "No se paso: " + (S(r, "motivo") ?? ("la Casa contesto " + code)));
        });
    }

    // La PC arma su propia Casa (docs/25): el script sale de la note; Windows pide permiso una vez, por el firewall
    void InstalarCasaPC()
    {
        if (MessageBox.Show("Preparar esta PC para que tambien pueda abrir los mundos compartidos cuando la notebook esta apagada? Baja unos 15 MB y Windows te va a pedir permiso una vez, para dejar entrar a los demas.", "Minecraft", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
        EnFondo(delegate
        {
            string ps = Path.Combine(Path.GetTempPath(), "instalar-casa-pc.ps1");
            Msg("Preparando la Casa de esta PC...");
            using (WebClient wc = new WebClient()) { wc.Proxy = null; wc.DownloadFile(Url("/casa/instalar-casa-pc.ps1"), ps); }
            ProcessStartInfo i = new ProcessStartInfo("powershell.exe", "-NoProfile -ExecutionPolicy Bypass -File \"" + ps + "\" -Casa " + casa);
            i.Verb = "runas"; i.UseShellExecute = true;
            Process p;
            try { p = Process.Start(i); } catch (Exception e) { Msg("Windows no dio el permiso: no cambie nada (" + e.Message + ")."); return; }
            p.WaitForExit();
            Registro("casa de la PC: salida " + p.ExitCode);
            bool listo = File.Exists(CASA_PC + @"\datos\casa.json") && Escucha("127.0.0.1", PUERTO_CASA);
            Msg(listo ? "Listo: esta PC ya puede abrir los mundos compartidos. En Avanzado, Donde corre el server, elegi la PC." : "No quedo andando: volve a tocar el boton o avisale a la sesion.");
            UI(delegate { bCasaPC.Visible = !listo; });
        });
    }

    void Estilo()
    {
        Dictionary<string, object> m = Sel(); if (m == null) return;
        AccionCasa("/api/mundos/" + S(m, "id") + "/estilo", "Publicando tus shaders y texturas de " + S(m, "nombre") + "...", "Listo: a los demas les llegan al tocar JUGAR.");
    }

    // La lista de Multijugador: el mundo visible, primero y con la direccion de donde esta prendido hoy. Entrar con --server lo
    // guarda oculto (medido 2026-12-23). Si la vuelta no da los mismos bytes, no se escribe.
    static string PonerEnLista(string dat, string nombre, string ip)
    {
        try
        {
            Nbt raiz = Nbt.Grupo(10, "");
            if (File.Exists(dat))
            {
                byte[] viejo = File.ReadAllBytes(dat); int i = 0;
                raiz = Nbt.Leer(viejo, ref i);
                if (i != viejo.Length || Convert.ToBase64String(raiz.Bytes()) != Convert.ToBase64String(viejo)) return "no entiendo " + dat;
            }
            Nbt lista = raiz.Hijo("servers");
            if (lista == null) { lista = Nbt.Grupo(9, "servers"); raiz.Hijos.Add(lista); }
            lista.TipoHijos = 10;
            lista.Hijos.RemoveAll(delegate (Nbt s) { Nbt n = s.Hijo("name"), d = s.Hijo("ip"); return (n != null && n.Texto() == nombre) || (d != null && d.Texto() == ip); });
            Nbt nuevo = Nbt.Grupo(10, ""); nuevo.Hijos.Add(Nbt.De("name", nombre)); nuevo.Hijos.Add(Nbt.De("ip", ip)); nuevo.Hijos.Add(Nbt.De("hidden", 0));
            lista.Hijos.Insert(0, nuevo);
            if (File.Exists(dat) && !File.Exists(dat + ".antes-lista")) File.Copy(dat, dat + ".antes-lista");
            File.WriteAllBytes(dat, raiz.Bytes());
            return null;
        }
        catch (Exception e) { return e.Message; }
    }

    // ================= JUGAR
    void Jugar()
    {
        Dictionary<string, object> m = Sel();
        if (m == null || casa == null) return;
        if (cQuien.SelectedItem == null) { Msg("Elegi quien juega (si no hay nadie, agregalo en Prism > Cuentas)."); return; }
        string quien = cQuien.Text; int gb = RamElegida();
        string nombreMal = NombreInvalido(quien);   // el caso 'Malita :3' de V1: se dice antes, no lo corta el server
        if (nombreMal != null) { Msg("El server no deja entrar a '" + quien + "': " + nombreMal + ". Elegi otra cuenta o cambiala en Prism."); return; }
        Guardar();
        if (Process.GetProcessesByName("javaw").Length > 0 &&
            MessageBox.Show("Ya hay un Minecraft abierto en esta maquina. Cerrarlo y abrir el nuevo?", "Minecraft", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
        EnFondo(delegate
        {
            string id = S(m, "id");
            // 1. el server, por la Casa, en paralelo con la puesta al dia
            string errorServer = null;
            string donde = DondeElegido();
            Thread server = new Thread(delegate () { if (!EstaPrendido(id)) errorServer = PrenderPorLaCasa(id, donde); });
            server.Start();
            Msg("Prendiendo el server de " + S(m, "nombre") + " y poniendo al dia esta maquina...");
            // 2. Prism cerrado antes de tocar la instancia (al cerrarse pisa instance.cfg)
            foreach (Process p in Process.GetProcessesByName("javaw")) try { p.CloseMainWindow(); p.WaitForExit(10000); if (!p.HasExited) p.Kill(); } catch { }
            foreach (Process p in Process.GetProcessesByName("prismlauncher")) try { p.Kill(); p.WaitForExit(5000); } catch { }
            Stopwatch reloj = Stopwatch.StartNew();
            string inst = Instancia(m);
            string error = PrepararInstancia(m, inst, gb);
            if (error == null && (S(m, "estado") == "vivo" || B(m, "lista")))
            {
                lock (unaAlaVez) error = PonerAlDia(id, Path.Combine(inst, ".minecraft"), null);
                if (error == null) lock (hechos) hechos[id] = S(m, "sello") ?? "";
            }
            double alDia = reloj.Elapsed.TotalSeconds;
            if (error != null) { Registro("NO al dia " + id + ": " + error); Msg("No se pudo poner al dia: " + error); return; }
            Registro("al dia " + id + " " + alDia.ToString("0.0") + " s");
            if (server.IsAlive) Msg("Al dia en " + alDia.ToString("0") + " s. Esperando el server (tarda 1 a 3 minutos)...");
            server.Join();
            if (errorServer != null)
            {
                Registro("server " + id + " no prendio: " + errorServer);
                Msg("El server no prendio: " + PorQueNoPrendio(id, errorServer)); return;
            }
            Msg("Abriendo " + S(m, "nombre") + " como " + quien + "... (al dia en " + alDia.ToString("0") + " s)");
            string ip = HostDe(MundoPorId(id) ?? m);   // donde quedo prendido: esta Casa o la otra
            string enLista = PonerEnLista(Path.Combine(inst, @".minecraft\servers.dat"), S(m, "nombre"), ip + ":" + I(m, "puerto", 0));
            if (enLista != null) Registro("lista de Multijugador: " + enLista);
            Process.Start(Prism(), "--launch \"" + Path.GetFileName(inst) + "\" --server " + ip + ":" + I(m, "puerto", 0) + " --profile \"" + quien + "\"");
            string mc = Path.Combine(inst, ".minecraft");
            Thread vigia = new Thread(delegate ()
            {
                string dx = null;
                vigilando = true;
                try { dx = VigilarJuego(id, mc, 600, 5000); } catch (Exception e) { Registro("vigia " + id + ": " + e.Message); }
                finally { vigilando = false; }
                if (dx == null) return;
                Msg("El juego se cerro con un error: " + dx);
                UI(delegate { WindowState = FormWindowState.Normal; Activate(); MessageBox.Show(this, "El juego se cerro con un error.\n\n" + dx, "Minecraft"); });
            });
            vigia.IsBackground = true; vigia.Start();
        });
    }

    // El Doctor del cliente (16 §5.5): mira la instancia 'seg' segundos despues de abrir el juego. Si revienta (crash
    // report nuevo, o una marca de falla en el debug.log de esta partida y el juego cerrado), la Casa nombra el mod
    // (POST /api/doctor/<mundo>) y se devuelve su resumen; null si no revento. Minecraft rota el debug.log al arrancar:
    // el viejo (de otra partida) no se lee, se espera a que cambie su primera linea.
    static readonly string[] MARCAS = { "Caught exception during event", "---- Minecraft Crash Report ----", "Game crashed",
                                        "/FATAL]", "Mixin apply for mod", "-- Mod loading issue for:" };
    string VigilarJuego(string id, string mc, int seg, int pausa)
    {
        string dbg = Path.Combine(mc, @"logs\debug.log"), crs = Path.Combine(mc, "crash-reports");
        DateTime desde = DateTime.Now;
        string cabeza0 = Cabeza(dbg);
        bool nuevo = cabeza0 == null;
        long pos = 0; StringBuilder cola = new StringBuilder(); int avisos = 0;
        Stopwatch reloj = Stopwatch.StartNew();
        while (reloj.Elapsed.TotalSeconds < seg)
        {
            Thread.Sleep(pausa);
            string crash = null;
            if (Directory.Exists(crs))
                foreach (string f in Directory.GetFiles(crs, "*.txt")) if (File.GetLastWriteTime(f) > desde) { crash = f; break; }
            if (!nuevo) { string c = Cabeza(dbg); if (c != null && c != cabeza0) nuevo = true; }
            bool marca = false;
            if (nuevo)
            {
                string t = LeerDesde(dbg, ref pos);
                string borde = cola.Length > 300 ? cola.ToString(cola.Length - 300, 300) : cola.ToString();
                cola.Append(t); if (cola.Length > 400000) cola.Remove(0, cola.Length - 400000);
                foreach (string mk in MARCAS) if ((borde + t).Contains(mk)) marca = true;
            }
            if (crash == null && !marca) continue;
            // que termine de escribir el stack; si sigue abierto 20 s despues y no hay crash report, no revento
            for (int i = 0; i < 4 && crash == null && Process.GetProcessesByName("javaw").Length > 0; i++) Thread.Sleep(5000);
            bool cerrado = crash != null || Process.GetProcessesByName("javaw").Length == 0;
            if (nuevo) cola.Append(LeerDesde(dbg, ref pos));
            string texto = cola.ToString() + (crash != null ? "\n" + LeerCompartido(crash) : "");
            string dx; int code;
            try { dx = S(Json(Post(Url("/api/doctor/" + Uri.EscapeDataString(id)), texto, 60000, out code)), "resumen") ?? ("la Casa contesto " + code); }
            catch (Exception e) { dx = "la Casa no contesto al Doctor: " + e.Message; }
            Registro("juego " + id + (cerrado ? " revento" : " tuvo un error y sigue abierto") + " | doctor: " + dx);
            if (cerrado) return dx;
            if (++avisos >= 3) return null;
        }
        return null;
    }

    static string Cabeza(string f)
    {
        try { using (FileStream s = new FileStream(f, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete)) { byte[] b = new byte[200]; int n = s.Read(b, 0, b.Length); return Encoding.UTF8.GetString(b, 0, n); } }
        catch { return null; }
    }

    static string LeerDesde(string f, ref long pos)
    {
        try
        {
            using (FileStream s = new FileStream(f, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete))
            {
                if (s.Length < pos) pos = 0;
                s.Seek(pos, SeekOrigin.Begin);
                using (StreamReader r = new StreamReader(s, Encoding.UTF8)) { string t = r.ReadToEnd(); pos = s.Length; return t; }
            }
        }
        catch { return ""; }
    }

    static string LeerCompartido(string f)
    {
        long p = 0; return LeerDesde(f, ref p);
    }

    // --vigia <mundo> <carpeta .minecraft> <segundos>: el vigia sin ventana, para probarlo (probar_vigia.py)
    int VigiaATexto(string id, string mc, int seg)
    {
        HayCasa();
        string dx = VigilarJuego(id, mc, seg, 1000);
        File.WriteAllText(Path.Combine(Path.GetDirectoryName(exe), "vigia.txt"), dx == null ? "NADA" : "REVENTO | " + dx, new UTF8Encoding(false));
        return 0;
    }

    bool EstaPrendido(string id)
    {
        try
        {
            Dictionary<string, object> r = Json(Get(Url("/api/mundos"), 8000));
            foreach (object o in (object[])r["mundos"]) { Dictionary<string, object> m = (Dictionary<string, object>)o; if (S(m, "id") == id) return B(m, "prendido"); }
        }
        catch { }
        return false;
    }

    // La instancia del mundo: la que dice mundos.json; si el mundo es nuevo (instancia null), una con su nombre.
    string Instancia(Dictionary<string, object> m)
    {
        return Path.Combine(prismDir, @"instances\" + (S(m, "instancia") ?? S(m, "nombre")));
    }

    // Crea la instancia si falta (mundos nuevos, 1.21.1 NeoForge: R-04) y deja la memoria elegida y el comando previo de
    // Prism: la linea canonica (LineaPrevio), que llama a este programa (--previo), asi abrir Prism directo tambien deja el
    // juego al dia contra /pack/mundo-<id>.json (los 'legado' ya no se leen). Antes se borraba; el viejo (sincronizar.ps1
    // contra el pack generico) es lo que le deshizo el mundo a Joaqui el 2026-12-05.
    string PrepararInstancia(Dictionary<string, object> m, string inst, int gb)
    {
        string cfg = Path.Combine(inst, "instance.cfg");
        if (!File.Exists(cfg))
        {
            if (S(m, "version") != "1.21.1-neoforge") return "no existe la instancia " + Path.GetFileName(inst);
            Msg("Creando la instancia de " + S(m, "nombre") + "...");
            Directory.CreateDirectory(Path.Combine(inst, @".minecraft\mods"));
            File.WriteAllText(Path.Combine(inst, "mmc-pack.json"),
                "{\"components\":[{\"important\":true,\"uid\":\"net.minecraft\",\"version\":\"1.21.1\"},{\"uid\":\"net.neoforged\",\"version\":\"" + NEOFORGE + "\"}],\"formatVersion\":1}",
                new UTF8Encoding(false));
            File.WriteAllText(cfg, "[General]\nConfigVersion=1.2\nInstanceType=OneSix\niconKey=default\nname=" + S(m, "nombre") + "\n", new UTF8Encoding(false));
        }
        if (S(m, "estado") != "vivo") return null;   // un congelado (Vegeta) queda como esta
        List<string> ls = new List<string>(File.ReadAllText(cfg).Replace("\r\n", "\n").Split('\n'));
        Dictionary<string, string> poner = new Dictionary<string, string>();
        poner["OverrideMemory"] = "true"; poner["MinMemAlloc"] = "2048"; poner["MaxMemAlloc"] = (gb * 1024).ToString();
        poner["OverrideCommands"] = "true"; poner["PreLaunchCommand"] = LineaPrevio(S(m, "id")).Substring("PreLaunchCommand=".Length); poner["JoinServerOnLaunch"] = "false";
        List<string> nuevas = new List<string>();
        foreach (string l in ls)
        {
            int e = l.IndexOf('=');
            string k = e > 0 ? l.Substring(0, e) : null;
            if (k != null && poner.ContainsKey(k)) continue;
            nuevas.Add(l);
        }
        while (nuevas.Count > 0 && nuevas[nuevas.Count - 1] == "") nuevas.RemoveAt(nuevas.Count - 1);
        int g = nuevas.IndexOf("[General]"); if (g < 0) { nuevas.Insert(0, "[General]"); g = 0; }
        foreach (KeyValuePair<string, string> kv in poner) if (kv.Value != null) nuevas.Insert(++g, kv.Key + "=" + kv.Value);
        File.WriteAllText(cfg, string.Join("\n", nuevas.ToArray()) + "\n", new UTF8Encoding(false));
        return null;
    }

    // ================= puesta al dia (L1-03, L1-26, L1-50): la instancia igual a /pack/mundo-<id>.json, por SHA-1
    //  mods/: baja lo que falta o cambio (verifica el SHA-1), lo que sobra va a mods_fuera_de_pack (no se borra) y
    //  vuelve de ahi sin bajarlo; shaderpacks/ y resourcepacks/: baja lo que falta y no saca nada; la primera vez
    //  prende el shader por defecto y los packs de texturas. Los SHA-1 se recuerdan por nombre, tamano y fecha.
    string PonerAlDia(string id, string mc) { return PonerAlDia(id, mc, null); }

    string PonerAlDia(string id, string mc, Action<string, double> pie)
    {
        Dictionary<string, object> lista = Json(Get(Url("/pack/mundo-" + id + ".json"), 15000));
        // un congelado (Vegeta, Fran 2026-12-05): solo shaders y texturas; mods/ ni se mira y no se prende nada (cada uno
        // elige shader y texturas en las Opciones del juego)
        bool soloEstilo = B(lista, "solo_estilo");
        string mods = Path.Combine(mc, "mods"), fuera = Path.Combine(mc, "mods_fuera_de_pack");
        Dictionary<string, string> carpeta = new Dictionary<string, string>();
        carpeta["mod"] = mods; carpeta["shader"] = Path.Combine(mc, "shaderpacks"); carpeta["resourcepack"] = Path.Combine(mc, "resourcepacks");
        foreach (string c in carpeta.Values) Directory.CreateDirectory(c);
        Dictionary<string, Dictionary<string, object>> quiero = new Dictionary<string, Dictionary<string, object>>(StringComparer.OrdinalIgnoreCase);
        List<Dictionary<string, object>> extras = new List<Dictionary<string, object>>();
        foreach (object o in (object[])lista["mods"])
        {
            Dictionary<string, object> e = (Dictionary<string, object>)o;
            if (S(e, "lado") == "server") continue;
            if ((S(e, "tipo") ?? "mod") == "mod") { if (!soloEstilo) quiero[S(e, "archivo")] = e; } else extras.Add(e);
        }
        Cache cache = new Cache(Path.Combine(mc, "casa-sha1.txt"));
        int movidos = 0;
        if (!soloEstilo) foreach (string f in Directory.GetFiles(mods))
            if (!quiero.ContainsKey(Path.GetFileName(f)))
            {
                Directory.CreateDirectory(fuera);
                string d = Path.Combine(fuera, Path.GetFileName(f));
                if (File.Exists(d)) File.Delete(d);
                File.Move(f, d); movidos++;
            }
        List<Dictionary<string, object>> bajar = new List<Dictionary<string, object>>();
        List<Dictionary<string, object>> todos = new List<Dictionary<string, object>>(quiero.Values); todos.AddRange(extras);
        foreach (Dictionary<string, object> e in todos)
        {
            string t = S(e, "tipo") ?? "mod", sha = S(e, "sha1").ToUpperInvariant();
            string dst = Path.Combine(carpeta[t], S(e, "archivo"));
            if (File.Exists(dst) && cache.Sha(dst) == sha) continue;
            string viejo = Path.Combine(fuera, S(e, "archivo"));
            if (t == "mod" && File.Exists(viejo) && cache.Sha(viejo) == sha) { if (File.Exists(dst)) File.Delete(dst); File.Move(viejo, dst); continue; }
            bajar.Add(e);
        }
        List<string> mal = new List<string>();
        int bajados = 0, siguiente = -1;
        string basePack = Url("/pack/");
        Thread[] hilos = new Thread[Math.Min(6, bajar.Count)];
        for (int h = 0; h < hilos.Length; h++)
        {
            hilos[h] = new Thread(delegate ()
            {
                using (WebClient wc = new WebClient())
                {
                    wc.Headers.Add("User-Agent", "minecraft-casa");
                    while (true)
                    {
                        int i = Interlocked.Increment(ref siguiente);
                        if (i >= bajar.Count) break;
                        Dictionary<string, object> e = bajar[i];
                        string dst = Path.Combine(carpeta[S(e, "tipo") ?? "mod"], S(e, "archivo"));
                        string url = S(e, "url"); if (!url.StartsWith("http")) url = basePack + url;
                        try
                        {
                            wc.DownloadFile(url, dst + ".part");
                            if (Sha1(dst + ".part") != S(e, "sha1").ToUpperInvariant()) { File.Delete(dst + ".part"); lock (mal) mal.Add(S(e, "archivo") + " (SHA-1 distinto)"); continue; }
                            if (File.Exists(dst)) File.Delete(dst);
                            File.Move(dst + ".part", dst);
                            Interlocked.Increment(ref bajados);
                            if (pie == null) Msg("Bajando mods: " + bajados + " de " + bajar.Count + "...");
                            else pie("Poniendo al dia esta maquina: " + bajados + " de " + bajar.Count, (double)bajados / bajar.Count);
                        }
                        catch (Exception x) { lock (mal) mal.Add(S(e, "archivo") + " (" + x.Message + ")"); }
                    }
                }
            });
            hilos[h].Start();
        }
        foreach (Thread h in hilos) h.Join();
        movidos += SacarEstilo(mc, carpeta, extras, cache);
        cache.Guardar();
        if (!soloEstilo) Prender(mc, lista, extras);
        Registro("pack " + S(lista, "nombre") + ": " + quiero.Count + " mods, " + extras.Count + " shaders/texturas, " + bajados + " bajados, " + movidos + " apartados");
        return mal.Count > 0 ? "faltan " + mal.Count + ": " + string.Join(" | ", mal.ToArray()) : null;
    }

    // Los shaders y texturas que puso este programa y ya no estan en la lista se apartan (no se borran). Los que puso el jugador, o
    // los que cambio, no se tocan: solo se conoce lo anotado en casa-estilo.txt, con su SHA-1.
    int SacarEstilo(string mc, Dictionary<string, string> carpeta, List<Dictionary<string, object>> extras, Cache cache)
    {
        string reg = Path.Combine(mc, "casa-estilo.txt"), fuera = Path.Combine(mc, "estilo_fuera_de_pack");
        Dictionary<string, string> quiero = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase), quedan = new Dictionary<string, string>();
        foreach (Dictionary<string, object> e in extras) quiero[S(e, "tipo") + "\t" + S(e, "archivo")] = S(e, "sha1").ToUpperInvariant();
        int sacados = 0;
        if (File.Exists(reg)) foreach (string l in File.ReadAllLines(reg))
        {
            int i = l.LastIndexOf('\t'); if (i < 0) continue;
            string k = l.Substring(0, i), sha = l.Substring(i + 1); string[] p = k.Split('\t');
            if (quiero.ContainsKey(k) || p.Length != 2 || !carpeta.ContainsKey(p[0]) || p[1].IndexOfAny(Path.GetInvalidFileNameChars()) >= 0) continue;
            string f = Path.Combine(carpeta[p[0]], p[1]);
            if (!File.Exists(f) || cache.Sha(f) != sha) continue;
            Directory.CreateDirectory(fuera);
            string d = Path.Combine(fuera, p[1]);
            try { if (File.Exists(d)) File.Delete(d); File.Move(f, d); sacados++; } catch { quedan[k] = sha; }   // en uso: la proxima
        }
        foreach (KeyValuePair<string, string> q in quiero)
        {
            string[] p = q.Key.Split('\t'); string f = Path.Combine(carpeta[p[0]], p[1]);
            if (File.Exists(f) && cache.Sha(f) == q.Value) quedan[q.Key] = q.Value;
        }
        List<string> ls = new List<string>(); foreach (KeyValuePair<string, string> kv in quedan) ls.Add(kv.Key + "\t" + kv.Value);
        File.WriteAllLines(reg, ls.ToArray());
        return sacados;
    }

    void Prender(string mc, Dictionary<string, object> lista, List<Dictionary<string, object>> extras)
    {
        string iris = Path.Combine(mc, @"config\iris.properties");
        if (S(lista, "shader_defecto") != null && !File.Exists(iris))
        {
            Directory.CreateDirectory(Path.GetDirectoryName(iris));
            File.WriteAllText(iris, "enableShaders=true\r\nshaderPack=" + S(lista, "shader_defecto") + "\r\n");
        }
        string hechos = Path.Combine(mc, "tienda-texturas-prendidas.txt");
        List<string> prendidos = File.Exists(hechos) ? new List<string>(File.ReadAllLines(hechos)) : new List<string>();
        List<string> nuevos = new List<string>();
        foreach (Dictionary<string, object> e in extras) if (S(e, "tipo") == "resourcepack" && !B(e, "opcional") && !prendidos.Contains(S(e, "archivo"))) nuevos.Add(S(e, "archivo"));
        string opciones = Path.Combine(mc, "options.txt");
        if (!File.Exists(opciones))
        {
            // Instancia nueva: sin esto la primera vez frena en la pantalla de accesibilidad y no entra sola al server (S3).
            Directory.CreateDirectory(mc);
            File.WriteAllText(opciones, "onboardAccessibility:false\r\nskipMultiplayerWarning:true\r\njoinedFirstServer:true\r\n");
            return;
        }
        if (nuevos.Count == 0) return;
        string[] ls = File.ReadAllLines(opciones);
        JavaScriptSerializer js = new JavaScriptSerializer();
        for (int i = 0; i < ls.Length; i++)
            if (ls[i].StartsWith("resourcePacks:"))
            {
                List<object> lst = new List<object>((object[])js.DeserializeObject(ls[i].Substring(14)));
                foreach (string n in nuevos) if (!lst.Contains("file/" + n)) lst.Add("file/" + n);
                ls[i] = "resourcePacks:" + js.Serialize(lst);
            }
        File.WriteAllLines(opciones, ls);
        File.AppendAllLines(hechos, nuevos);
    }

    class Cache
    {
        readonly string ruta; readonly Dictionary<string, string> d = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        public Cache(string r)
        {
            ruta = r;
            try { foreach (string l in File.ReadAllLines(r)) { int t = l.LastIndexOf('\t'); if (t > 0) d[l.Substring(0, t)] = l.Substring(t + 1); } } catch { }
        }
        static string Clave(string f) { FileInfo i = new FileInfo(f); return i.Name + "\t" + i.Length + "\t" + i.LastWriteTimeUtc.Ticks; }
        public string Sha(string f)
        {
            string k = Clave(f), s;
            if (d.TryGetValue(k, out s)) return s;
            s = Sha1(f); d[k] = s; return s;
        }
        public void Guardar()
        {
            List<string> ls = new List<string>();
            foreach (KeyValuePair<string, string> kv in d) ls.Add(kv.Key + "\t" + kv.Value);
            try { File.WriteAllLines(ruta, ls.ToArray()); } catch { }
        }
    }

    // ================= Avanzado
    void Volver()
    {
        Dictionary<string, object> m = Sel(); if (m == null) return;
        if (MessageBox.Show("Volver " + S(m, "nombre") + " al de ayer? El mundo y los mods quedan como antes del ultimo cambio de mods (lo de ahora se aparta, no se borra).", "Minecraft", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
        AccionCasa("/api/mundos/" + S(m, "id") + "/volver", "Volviendo al de ayer...", S(m, "nombre") + " volvio al de ayer.");
    }

    void Apagar()
    {
        Dictionary<string, object> m = Sel(); if (m == null) return;
        List<string> js = Jugadores(m);
        if (MessageBox.Show("Apagar el server de " + S(m, "nombre") + "? " + (js.Count > 0 ? "Estan adentro " + string.Join(", ", js.ToArray()) + ": se los saca. " : "No hay nadie adentro. ") + "El mundo se guarda.", "Minecraft", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
        AccionCasa("/api/server/" + S(m, "id") + "/apagar", "Guardando y apagando...", "Server apagado, mundo guardado.");
    }

    void AccionCasa(string ruta, string mientras, string listo)
    {
        EnFondo(delegate
        {
            Msg(mientras);
            int code; string cuerpo = Post(Url(ruta), "{}", 330000, out code);
            Dictionary<string, object> r = Json(cuerpo);
            string motivo = S(r, "motivo");
            // ok con motivo: lo que paso distinto (ya estaba apagado, se trabo y se forzo el guardado) se dice tal cual
            Msg(code == 200 && B(r, "ok") ? (string.IsNullOrEmpty(motivo) ? listo : motivo) : "No: " + (motivo ?? cuerpo));
        });
    }

    // ================= utilidades
    void EnFondo(ThreadStart t)
    {
        if (ocupado) return;
        ocupado = true; Botones(false);
        new Thread(delegate ()
        {
            try { t(); } catch (Exception e) { Msg("Error: " + e.Message); }
            finally { ocupado = false; UI(delegate { Botones(true); }); ThreadPool.QueueUserWorkItem(delegate { Cargar(false); }); }
        }).Start();
    }
    void Botones(bool on)
    {
        foreach (Control c in pJugar.Controls) if (c is Button || c is ComboBox) c.Enabled = on;
        foreach (Control c in pAvanzado.Controls) if (c is Button || c is ComboBox) c.Enabled = on;
        bAvanzado.Enabled = true;
        if (on) Mostrar();   // 'Donde corre' solo vale con dos Casas
    }
    void UI(MethodInvoker f) { try { if (InvokeRequired) BeginInvoke(f); else f(); } catch { } }
    string ultimoMsg = "";
    void Msg(string t) { ultimoMsg = t; UI(delegate { lMsg.Text = t; }); }
    void Rotulo(Control p, string t, int y) { Label l = new Label(); l.Text = t; l.SetBounds(20, y + 3, 110, 24); p.Controls.Add(l); }
    void Combo(Control p, ComboBox c, int y) { c.SetBounds(130, y, 370, 28); c.DropDownStyle = ComboBoxStyle.DropDownList; p.Controls.Add(c); }
    void BorrarViejos()
    {
        foreach (string v in Directory.GetFiles(Path.GetDirectoryName(exe), Path.GetFileName(exe) + ".viejo*"))
            try { File.Delete(v); } catch { }
    }

    // El alto de cada texto sigue al texto (medido con su fuente y su ancho): nada se pisa y no quedan huecos fijos.
    int AltoTexto(Label l)
    {
        if (string.IsNullOrEmpty(l.Text)) return 0;
        return TextRenderer.MeasureText(l.Text, l.Font, new Size(l.Width, 1000), TextFormatFlags.WordBreak).Height + 4;
    }

    void Acomodar()
    {
        int hMsg = AltoTexto(lMsg);
        lMsg.Height = Math.Max(hMsg, 1); lMsg.Visible = hMsg > 0;
        bAvanzado.Top = lMsg.Top + (hMsg > 0 ? hMsg + 6 : 0);
        int y = bAvanzado.Bottom + 6;

        int hRam = Math.Max(AltoTexto(lRam), 24);
        lRam.Height = hRam;
        int dy = hRam - 24, alto = 0;
        foreach (Control c in pAvanzado.Controls)
        {
            if (c != lRam && c.Tag is int) c.Top = (int)c.Tag + dy;
            alto = Math.Max(alto, c.Bottom);
        }
        pAvanzado.SetBounds(20, y, 480, alto + 4);
        bool abierto = bAvanzado.Text.EndsWith("v");   // pAvanzado.Visible da false si la pestana esta oculta
        pJugar.Height = abierto ? pAvanzado.Bottom + 10 : y + 4;
        tamJugar = new Size(520, ALTO_TABS + pJugar.Height);
        if (!enMods) ClientSize = tamJugar;
    }

    void Boton(Button b, string t, int x, int y, int w) { b.Text = t; b.SetBounds(x, y, w, 34); pAvanzado.Controls.Add(b); }
    static int IndiceDe(ComboBox c, string t) { for (int i = 0; i < c.Items.Count; i++) if (c.Items[i].ToString() == t) return i; return -1; }
    static string S(Dictionary<string, object> d, string k) { return d != null && d.ContainsKey(k) && d[k] != null ? d[k].ToString() : null; }
    static bool B(Dictionary<string, object> d, string k) { return d != null && d.ContainsKey(k) && d[k] is bool && (bool)d[k]; }
    static long L(Dictionary<string, object> d, string k) { long v; return d != null && d.ContainsKey(k) && d[k] != null && long.TryParse(d[k].ToString(), out v) ? v : 0; }
    static int I(Dictionary<string, object> d, string k, int def) { int v; return d != null && d.ContainsKey(k) && d[k] != null && int.TryParse(d[k].ToString(), out v) ? v : def; }

    string[] Leer()
    {
        string[] r = { "", "", "normal", "auto" };   // mundo, quien, memoria, donde corre
        try { string[] l = File.ReadAllLines(ajustes); for (int i = 0; i < l.Length && i < 4; i++) r[i] = l[i]; } catch { }
        return r;
    }
    void Guardar() { Dictionary<string, object> m = Sel(); Guardar(m != null ? S(m, "id") : ""); }
    void Guardar(string id)
    {
        string q = "", r = "normal";
        try { q = (string)Invoke((Func<string>)delegate { return cQuien.Text; }); r = (string)Invoke((Func<string>)delegate { return cRam.SelectedItem == null ? "normal" : ((Item)cRam.SelectedItem).Id; }); } catch { }
        string d = DondeElegido();
        if (casas.Count < 2) d = Leer()[3];   // con una sola Casa a la vista no se pisa lo elegido
        try { File.WriteAllLines(ajustes, new string[] { id, q, r, d }); } catch { }
    }
    void Registro(string t) { try { File.AppendAllText(Path.Combine(Path.GetDirectoryName(exe), "lanzador.log"), DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss") + " " + t + "\r\n"); } catch { } }

    string Prism()
    {
        string[] c = { Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), @"Programs\PrismLauncher\prismlauncher.exe"),
                       @"C:\Program Files\PrismLauncher\prismlauncher.exe" };
        foreach (string p in c) if (File.Exists(p)) return p;
        return c[0];
    }

    List<string> Cuentas()
    {
        List<string> r = new List<string>();
        try
        {
            Dictionary<string, object> raiz = Json(File.ReadAllText(Path.Combine(prismDir, "accounts.json")));
            foreach (object o in (object[])raiz["accounts"])
            {
                Dictionary<string, object> a = (Dictionary<string, object>)o;
                if (!a.ContainsKey("profile")) continue;
                string n = S((Dictionary<string, object>)a["profile"], "name");
                if (!string.IsNullOrEmpty(n)) r.Add(n);
            }
        }
        catch { }
        return r;
    }

    static Dictionary<string, object> Json(string s)
    {
        JavaScriptSerializer js = new JavaScriptSerializer(); js.MaxJsonLength = int.MaxValue;
        try { return js.DeserializeObject(s) as Dictionary<string, object>; } catch { return null; }
    }

    static string Get(string url, int ms)
    {
        HttpWebRequest q = (HttpWebRequest)WebRequest.Create(url); q.Timeout = ms; q.ReadWriteTimeout = ms; q.Proxy = null;
        using (WebResponse r = q.GetResponse()) using (StreamReader sr = new StreamReader(r.GetResponseStream(), Encoding.UTF8)) return sr.ReadToEnd();
    }

    static string Post(string url, string cuerpo, int ms, out int code)
    {
        HttpWebRequest q = (HttpWebRequest)WebRequest.Create(url); q.Method = "POST"; q.Timeout = ms; q.ReadWriteTimeout = ms; q.Proxy = null;
        q.ContentType = "application/json"; byte[] b = Encoding.UTF8.GetBytes(cuerpo); q.ContentLength = b.Length;
        using (Stream s = q.GetRequestStream()) s.Write(b, 0, b.Length);
        HttpWebResponse r;
        try { r = (HttpWebResponse)q.GetResponse(); }
        catch (WebException e) { r = e.Response as HttpWebResponse; if (r == null) throw; }
        using (r) using (StreamReader sr = new StreamReader(r.GetResponseStream(), Encoding.UTF8)) { code = (int)r.StatusCode; return sr.ReadToEnd(); }
    }

    static bool Escucha(string ip, int port)
    {
        try { using (TcpClient c = new TcpClient()) { IAsyncResult ar = c.BeginConnect(ip, port, null, null); if (!ar.AsyncWaitHandle.WaitOne(1500)) return false; c.EndConnect(ar); return true; } }
        catch { return false; }
    }

    static string Sha1(string f)
    {
        using (SHA1 h = SHA1.Create()) using (FileStream s = File.OpenRead(f)) return BitConverter.ToString(h.ComputeHash(s)).Replace("-", "");
    }

    // Si WebView2 no anda en esta maquina: la tienda en Edge, en modo app (sin pestanas ni barra), con el mundo elegido ya puesto.
    void AbrirTienda()
    {
        string url = Url("/") + (Sel() != null ? "?mundo=" + Uri.EscapeDataString(S(Sel(), "id")) : "");
        foreach (string pf in new string[] { Environment.GetEnvironmentVariable("ProgramFiles(x86)"), Environment.GetEnvironmentVariable("ProgramFiles") })
        {
            string edge = pf == null ? null : Path.Combine(pf, @"Microsoft\Edge\Application\msedge.exe");
            if (edge != null && File.Exists(edge))
            {
                try { Process.Start(edge, "--app=\"" + url + "\" --window-size=1280,900"); return; } catch { }
            }
        }
        Abrir(url);
    }

    void Abrir(string que) { try { Process.Start(que); } catch (Exception e) { Msg("No se pudo abrir " + que + ": " + e.Message); } }

    [StructLayout(LayoutKind.Sequential)]
    class MEMORYSTATUSEX { public uint dwLength = 64, dwMemoryLoad; public ulong ullTotalPhys, ullAvailPhys, ullTotalPageFile, ullAvailPageFile, ullTotalVirtual, ullAvailVirtual, ullAvailExtendedVirtual; }
    [DllImport("kernel32.dll")] static extern bool GlobalMemoryStatusEx([In, Out] MEMORYSTATUSEX m);
    static int MemoriaTotalGB() { MEMORYSTATUSEX m = new MEMORYSTATUSEX(); return GlobalMemoryStatusEx(m) ? (int)Math.Round(m.ullTotalPhys / 1073741824.0) : 8; }
}
