// Minecraft.exe (Minecraft Casa, S3): la unica puerta de cada maquina (L0-18).
//   Cinco pestanas: Jugar, Mundo, Mods, Estilo y Maquinas (docs/28). Arriba, para todas, el mundo y quien juega. Las paginas son de
//   la Casa y van adentro de esta ventana (WebView2, L1-60); la mitad izquierda de Jugar la dibuja este programa y anda aunque no
//   haya pagina: el server (prender y apagar sin abrir el juego: L1-53, L1-54), la memoria del juego y JUGAR.
//   Lo de esta maquina (opciones, shader, texturas, skins, fotos) lo lee y lo escribe este programa, que la pagina llama por
//   mensajes (DeAjustes). Los textos de los globitos y los colores de cada mundo van adentro: web/opciones.json y web/caras.js.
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

// Los mismos botones de las paginas (web/casa.css): redondeados, con canto de tinta, y se hunden al apretarlos.
class Boton : Button
{
    bool sobre, abajo; static readonly Color Tinta = Color.FromArgb(0x12, 0x0e, 0x18);
    public Boton() { SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer, true); }
    protected override void OnMouseEnter(EventArgs e) { sobre = true; Invalidate(); base.OnMouseEnter(e); }
    protected override void OnMouseLeave(EventArgs e) { sobre = abajo = false; Invalidate(); base.OnMouseLeave(e); }
    protected override void OnMouseDown(MouseEventArgs e) { abajo = true; Invalidate(); base.OnMouseDown(e); }
    protected override void OnMouseUp(MouseEventArgs e) { abajo = false; Invalidate(); base.OnMouseUp(e); }
    static System.Drawing.Drawing2D.GraphicsPath Redondo(Rectangle r, int d)
    {
        System.Drawing.Drawing2D.GraphicsPath p = new System.Drawing.Drawing2D.GraphicsPath();
        p.AddArc(r.X, r.Y, d, d, 180, 90); p.AddArc(r.Right - d, r.Y, d, d, 270, 90); p.AddArc(r.Right - d, r.Bottom - d, d, d, 0, 90); p.AddArc(r.X, r.Bottom - d, d, d, 90, 90); p.CloseFigure(); return p;
    }
    protected override void OnPaint(PaintEventArgs e)
    {
        Graphics g = e.Graphics; g.Clear(Parent.BackColor); g.SmoothingMode = System.Drawing.Drawing2D.SmoothingMode.AntiAlias;
        int baja = abajo && Enabled ? 3 : 0; Rectangle r = new Rectangle(0, baja, Width - 1, Height - 4);
        using (System.Drawing.Drawing2D.GraphicsPath p = Redondo(new Rectangle(0, 3, Width - 1, Height - 4), 14)) using (SolidBrush b = new SolidBrush(Tinta)) g.FillPath(b, p);
        using (System.Drawing.Drawing2D.GraphicsPath p = Redondo(r, 14)) using (SolidBrush b = new SolidBrush(sobre && Enabled ? ControlPaint.Light(BackColor, .18f) : BackColor)) g.FillPath(b, p);
        TextRenderer.DrawText(g, Text, Font, r, Enabled ? ForeColor : Color.FromArgb(0x9a, 0x93, 0xa6), TextFormatFlags.HorizontalCenter | TextFormatFlags.VerticalCenter | TextFormatFlags.NoPrefix);
        PaintEventHandler foco = Foco; if (foco != null) foco(this, e);
    }
    public PaintEventHandler Foco;
}

// Un desplegable del color del mundo: el de Windows deja el borde y la flecha en blanco.
class Elegidor : ComboBox
{
    public Color Borde = Color.Gray;
    protected override void WndProc(ref Message m)
    {
        base.WndProc(ref m);
        if (m.Msg != 0xF) return;
        using (Graphics g = Graphics.FromHwnd(Handle))
        {
            using (SolidBrush b = new SolidBrush(BackColor)) g.FillRectangle(b, Width - 21, 0, 21, Height);
            using (Pen p = new Pen(Borde)) g.DrawRectangle(p, 0, 0, Width - 1, Height - 1);
            using (Pen p = new Pen(BackColor)) g.DrawRectangle(p, 1, 1, Width - 3, Height - 3);
            g.SmoothingMode = System.Drawing.Drawing2D.SmoothingMode.AntiAlias; int x = Width - 13, y = Height / 2;
            using (Pen p = new Pen(ForeColor, 2)) g.DrawLines(p, new Point[] { new Point(x - 4, y - 2), new Point(x, y + 2), new Point(x + 4, y - 2) });
        }
    }
}

// La tienda adentro de la ventana. Aparte de Lanzador para que los modos sin ventana no carguen WebView2.
class PaginaMods : Panel
{
    Microsoft.Web.WebView2.WinForms.WebView2 web;
    public Action<string> Fallo, Mensaje;
    public Func<string> Respaldo; bool enRespaldo;   // lo que se ve si la Casa que atiende no tiene esa pagina (la de la PC, sin actualizar)

    public async void Ir(string url, Color fondo)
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
                w.CoreWebView2.NavigationCompleted += delegate (object s, Microsoft.Web.WebView2.Core.CoreWebView2NavigationCompletedEventArgs e)
                {
                    if (enRespaldo || e.IsSuccess || e.WebErrorStatus == Microsoft.Web.WebView2.Core.CoreWebView2WebErrorStatus.OperationCanceled) return;
                    enRespaldo = true; w.CoreWebView2.NavigateToString(Respaldo());
                };
                web = w;
            }
            web.DefaultBackgroundColor = fondo;   // sin el fogonazo blanco entre pagina y pagina
            enRespaldo = false; web.CoreWebView2.Navigate(url);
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

    Elegidor cMundo = new Elegidor(), cQuien = new Elegidor();
    Label lNombre = new Label(), lEstado = new Label(), lMsg = new Label(), lRam = new Label(), lAlDia = new Label();
    Panel pCab = new Panel(), pJugar = new Panel(), riel = new Panel(), barra = new Panel();
    Boton bJugar = new Boton(), bServer = new Boton();
    Boton[] bRam = { new Boton(), new Boton(), new Boton() };
    static readonly string[] RAM = { "liviano", "normal", "fondo" }, RAM_T = { "Liviano", "Normal", "A fondo" };
    static readonly string[] PESTANAS = { "jugar", "Jugar", "mundo", "Mundo", "mods", "Mods", "estilo", "Estilo", "maquinas", "Máquinas" };
    readonly List<Button> tabs = new List<Button>();
    PaginaMods pMods;
    string vista = "jugar", ram = "normal", donde = "auto", quienVe = "";
    volatile bool avisar = true, llenando; bool sinPagina, duenio;
    const int ALTO_CAB = 58, ANCHO_JUGAR = 372;
    System.Windows.Forms.Timer reloj = new System.Windows.Forms.Timer();
    volatile bool ocupado;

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
        Stopwatch t = Stopwatch.StartNew(); List<string> l = new List<string>(); int rojos = 0;
        foreach (Dictionary<string, object> x in Semaforo()) { l.Add(S(x, "luz").ToUpperInvariant() + ": " + S(x, "texto")); if (S(x, "luz") == "rojo") rojos++; }
        l.Add("tiempo: " + t.Elapsed.TotalSeconds.ToString("0.0") + " s");
        try { File.WriteAllLines(Path.Combine(Path.GetDirectoryName(exe), "semaforo.txt"), l.ToArray(), new UTF8Encoding(false)); } catch { }
        return rojos > 0 ? 1 : 0;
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
            if (prismAbierto) { sinCurar++; dicho.Add(Path.GetFileName(inst) + ": no se pone al día sola, y con el juego abierto no la puedo arreglar. Cerralo y volvé a abrir esta app."); continue; }
            string arreglo = AplicarPrevio(cfg, canon);
            dicho.Add(Path.GetFileName(inst) + (arreglo == null ? ": no se ponía al día sola al abrirla. Ya la arreglé." : ": no se pone al día sola y no la pude arreglar (" + arreglo + ")."));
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

    // Cada chequeo: {id, luz: verde|aviso|rojo, texto, boton}. El boton es la accion que lo pone en verde (Arreglar; L1-75)
    static void Luz(List<Dictionary<string, object>> l, string id, string luz, string texto, string boton = null)
    {
        Dictionary<string, object> x = new Dictionary<string, object>(); x["id"] = id; x["luz"] = luz; x["texto"] = texto; x["boton"] = boton; l.Add(x);
    }

    List<Dictionary<string, object>> Semaforo()
    {
        List<Dictionary<string, object>> l = new List<Dictionary<string, object>>();
        string[] aj = Leer();
        // 1. quien maneja los mundos, y por que red (aca no se prende: se dice)
        if (casa != null && !Escucha(casa, PUERTO_CASA)) casa = null;
        if (!HayCasa())
            Luz(l, "casa", "rojo", enNote ? "La parte que maneja los mundos está apagada en esta notebook."
                : "No encuentro ni la notebook ni la PC de casa. Una de las dos tiene que estar prendida, y ZeroTier conectado en esta compu.", enNote ? "Prenderla" : "Buscar de nuevo");
        else Luz(l, "casa", "verde", casa == "127.0.0.1" ? "Los mundos se manejan desde esta compu, y contesta." : "Llego a " + (EsLaPC(casa) ? "la PC de casa " : "la notebook ") + PorQueRed(casa) + ".");
        // 2. el programa al dia (y de paso aprende las IP de la red de casa)
        Dictionary<string, object> v = null;
        if (casa != null) { try { v = Json(Get(Url("/api/programa"), 3000)); } catch { } }
        if (v != null) GuardarRedCasa(v);
        if (v != null && v.ContainsKey("sha1") && v["sha1"] != null)
        {
            if (Sha1(exe) == v["sha1"].ToString().ToUpperInvariant() || L(v, "version") > 0 && L(v, "version") <= Version()) Luz(l, "programa", "verde", "Esta app está al día.");
            else Luz(l, "programa", "aviso", "Hay una versión nueva de esta app. Se pone sola al abrirla.", "Ponerla ahora");
        }
        // 3. lo que abre el juego, y su Java 21
        string java = Path.Combine(prismDir, @"java\java-runtime-delta\bin\javaw.exe");
        if (!File.Exists(Prism())) Luz(l, "motor", "rojo", "Falta el programa que abre el juego. Se baja de su página y se instala como cualquiera.", "Ir a bajarlo");
        else if (!File.Exists(java)) Luz(l, "motor", "rojo", "Falta Java 21, que es con lo que anda el juego. Se baja desde el programa que lo abre: Ajustes, Java, Descargar.", "Abrirlo");
        else Luz(l, "motor", "verde", "Está todo lo que hace falta para abrir el juego.");
        // 4. la cuenta, con la regla del server (probar_nombre.py), no con la de Mojang
        List<string> cuentas = Cuentas();
        string quien = aj[1].Length > 0 ? aj[1] : (cuentas.Count > 0 ? cuentas[0] : "");
        if (quien.Length == 0) Luz(l, "cuenta", "rojo", "Todavía no tenés un nombre para jugar en esta compu. Se crea una sola vez.", "Crearlo");
        else
        {
            string mal = NombreInvalido(quien);
            if (mal == null) Luz(l, "cuenta", "verde", "El server te deja entrar como «" + quien + "».");
            else Luz(l, "cuenta", "rojo", "El server no deja entrar a «" + quien + "»: " + mal + ". Usá otro nombre, de hasta 16 letras, sin espacios ni tildes.", "Cambiarlo");
        }
        // 5. la memoria libre
        double libre = MemoriaLibreGB();
        if (libre >= 3) Luz(l, "memoria", "verde", "Quedan " + Uno(libre) + " GB de memoria libre.");
        else Luz(l, "memoria", "rojo", "Quedan sólo " + Uno(libre) + " GB de memoria libre: cerrá programas antes de jugar.", "Ver qué la ocupa");
        // 5b. el disco donde viven las instancias (un mundo nuevo trae hasta 1,2 GB de mods)
        try
        {
            double disco = DiscoLibreGB();
            if (disco >= 3) Luz(l, "disco", "verde", "Quedan " + disco.ToString("0") + " GB libres en el disco.");
            else Luz(l, "disco", "rojo", "Quedan sólo " + Uno(disco) + " GB libres en el disco: hacé lugar antes de jugar.", "Hacer lugar");
        }
        catch { }
        // 6. el puerto del mundo elegido, si esta prendido
        if (casa != null && aj[0].Length > 0)
        {
            Dictionary<string, object> m = null;
            try { Dictionary<string, object> r = Json(Get(Url("/api/mundos"), 3000)); GuardarCasas(r); foreach (object o in (object[])r["mundos"]) { Dictionary<string, object> x = (Dictionary<string, object>)o; if (S(x, "id") == aj[0]) m = x; } } catch { }
            if (m == null) Luz(l, "server", "aviso", "El mundo de la última vez («" + aj[0] + "») ya no está: elegí otro arriba.");
            else if (!B(m, "prendido")) Luz(l, "server", "verde", S(m, "nombre") + " está apagado: JUGAR lo prende.");
            else if (Escucha(HostDe(m), I(m, "puerto", 0))) Luz(l, "server", "verde", "El server de " + S(m, "nombre") + " contesta.");
            else Luz(l, "server", "rojo", "El server de " + S(m, "nombre") + " está prendido y desde acá no llego. Suele ser el firewall de la compu donde está prendido.", "Probar de nuevo");
        }
        // 7. el comando previo de Prism de cada instancia (abrir Prism directo tambien deja el juego al dia): una linea vieja
        //    o faltante se arregla sola con Prism cerrado, y se dice
        if (casa != null)
        {
            int sinCurar; List<string> cur = CurarPrevio(out sinCurar);
            if (cur.Count == 0) Luz(l, "previo", "verde", "El juego se pone al día solo cada vez que lo abrís.");
            else foreach (string c in cur) Luz(l, "previo", "aviso", c);
        }
        return l;
    }

    bool EsLaPC(string h)
    {
        if (h == PC_CASA) return true;
        try { return Array.IndexOf(File.ReadAllLines(OtrasCasas()), h) >= 0; } catch { return false; }
    }
    static string Uno(double n) { return n.ToString("0.0").Replace('.', ','); }
    double DiscoLibreGB() { return new DriveInfo(Path.GetPathRoot(prismDir)).AvailableFreeSpace / 1073741824.0; }

    // El boton de cada chequeo que no esta en verde
    string Arreglar(string id)
    {
        if (id == "casa")
        {
            string h = enNote ? BuscarCasa() : EncontrarCasa();
            if (h == null) throw new Exception(enNote ? "No la pude prender. Reiniciá la notebook; si sigue igual, avisale a una sesión." : "Sigo sin encontrar a ninguna de las dos.");
            casa = h; return "Listo: ya contesta.";
        }
        if (id == "programa") { Actualizarme(); return "No la pude poner ahora: " + ultimoMsg; }   // si anduvo, esta app ya se cerro y se volvio a abrir
        if (id == "motor" && !File.Exists(Prism())) { Abrir("https://prismlauncher.org/download/windows/"); return "Se abrió su página. Bajalo, instalalo y volvé a abrir esta app."; }
        if (id == "motor") { Abrir(Prism()); return "Se abrió. Andá a Ajustes, Java, Descargar, elegí el 21 y después cerralo."; }
        if (id == "cuenta") return AbrirCuentas();
        if (id == "memoria") { Abrir("taskmgr.exe"); return "Se abrió el Administrador de tareas. Tocá la columna Memoria: lo que más ocupa queda arriba."; }
        if (id == "disco") { Abrir("ms-settings:storagesense"); return "Se abrió la parte de Windows que hace lugar."; }
        return "Miré de nuevo.";
    }
    string AbrirCuentas() { Abrir(Prism()); return "Se abrió Prism. Arriba a la derecha, en Cuentas, se agrega tu nombre sin conexión. Después cerralo y volvé a abrir esta app."; }

    // Que esta PC tambien abra los mundos (docs/25): el script sale de la note; Windows pide permiso una vez, por el firewall
    string InstalarCasaPC()
    {
        Bajado("instalar-casa-pc.ps1", "-Casa " + casa, true);
        if (!CasaPcLista()) throw new Exception("No quedó andando. Probá de nuevo; si sigue igual, avisale a una sesión.");
        return "Listo: esta PC ya puede abrir los mundos con la notebook apagada.";
    }
    string ConectarDrive()
    {
        if (Bajado("conectar-drive-pc.ps1", "", false) != 0) throw new Exception("Todavía no entra a Drive. Probá de nuevo y elegí la cuenta de Fran.");
        return "Listo: esta PC ya busca y guarda los mundos en Drive.";
    }
    int Bajado(string script, string args, bool admin)   // un script de la note, corrido aca con la ventana a la vista
    {
        if (!Publica()) throw new Exception("Hace falta la notebook prendida: lo que se instala sale de ahí.");
        string ps = Path.Combine(Path.GetTempPath(), script);
        using (WebClient wc = new WebClient()) { wc.Proxy = null; wc.DownloadFile(Url("/casa/" + script), ps); }
        ProcessStartInfo i = new ProcessStartInfo("powershell.exe", "-NoProfile -ExecutionPolicy Bypass -File \"" + ps + "\" " + args); i.UseShellExecute = true; if (admin) i.Verb = "runas";
        Process p;
        try { p = Process.Start(i); } catch { throw new Exception("Windows no dio el permiso: no cambié nada."); }
        p.WaitForExit(); Registro(script + ": salida " + p.ExitCode); return p.ExitCode;
    }
    static bool CasaPcLista() { return File.Exists(CASA_PC + @"\datos\casa.json"); }
    static bool DriveListo() { try { return File.ReadAllText(CASA_PC + @"\datos\casa.json").Contains("\"nube\""); } catch { return false; } }

    // Lo que muestra la pestana Maquinas de esta compu
    void Maquina(string mc, string id, Dictionary<string, object> r)
    {
        List<Dictionary<string, object>> l = Semaforo();
        Dictionary<string, object> m = mundos.Find(delegate (Dictionary<string, object> x) { return S(x, "id") == id; });
        if (m != null && B(m, "lista"))
        {
            string ya; bool listo; lock (hechos) listo = hechos.TryGetValue(id, out ya) && ya == (S(m, "sello") ?? "");
            if (!Directory.Exists(mc)) Luz(l, "mods", "aviso", "Este mundo todavía no está en esta compu: se baja solo la primera vez que toques JUGAR.");
            else if (listo) Luz(l, "mods", "verde", "Los mods de " + S(m, "nombre") + " están al día en esta compu.");
            else Luz(l, "mods", "aviso", JuegoAbierto() ? "Hay cambios en los mods: se ponen solos al cerrar el juego." : "Estoy poniendo al día los mods de " + S(m, "nombre") + ".");
        }
        r["chequeos"] = l; r["placa"] = Placa(); r["compu"] = Environment.MachineName; r["version"] = Version();
        r["memoria"] = totalGB; r["memoria_libre"] = Math.Round(MemoriaLibreGB(), 1); try { r["disco_libre"] = Math.Round(DiscoLibreGB()); } catch { }
        r["avisar"] = avisar; r["donde"] = donde; r["falta_casa"] = esPC && !CasaPcLista(); r["falta_drive"] = esPC && CasaPcLista() && !DriveListo();
    }

    static string PorQueRed(string h)
    {
                if (h.StartsWith("10.147.")) return "por ZeroTier";
        return "por el wifi de casa";
    }

    // La regla del server 1.21.1, medida con probar_nombre.py: hasta 16 caracteres, ninguno <= 32 ni >= 127
    static string NombreInvalido(string n)
    {
        if (n.Length > 16) return "tiene más de 16 letras";
        foreach (char c in n)
        {
            if (c <= ' ') return "tiene un espacio";
            if (c >= (char)127) return "tiene «" + c + "» (las tildes, la eñe y los dibujitos no van)";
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
        AutoScaleMode = AutoScaleMode.None; Font = new Font("Segoe UI", 14f, GraphicsUnit.Pixel); ForeColor = Claro; StartPosition = FormStartPosition.CenterScreen; KeyPreview = true;
        try { Icon = Icon.ExtractAssociatedIcon(exe); } catch { }
        Rectangle pantalla = Screen.PrimaryScreen.WorkingArea;
        ClientSize = new Size(Math.Min(1040, pantalla.Width - 40), Math.Min(700, pantalla.Height - 60)); MinimumSize = new Size(916, 600);
        string[] aj = Leer(); ram = Array.IndexOf(RAM, aj[2]) >= 0 ? aj[2] : "normal"; donde = aj[3]; avisar = aj[4] != "no";

        // ---- arriba: las cinco pestanas, y el mundo y el jugador que valen para todas (docs/28 §1.1)
        pCab.SetBounds(0, 0, ClientSize.Width, ALTO_CAB); pCab.Anchor = AnchorStyles.Left | AnchorStyles.Top | AnchorStyles.Right; Controls.Add(pCab);
        for (int i = 0; i < PESTANAS.Length; i += 2)
        {
            Button b = new Button(); string cual = PESTANAS[i]; b.Text = PESTANAS[i + 1]; b.Tag = cual; Plano(b); b.SetBounds(10 + i / 2 * 92, 0, 90, ALTO_CAB);
            b.Click += delegate { Ver(cual, null); }; pCab.Controls.Add(b); tabs.Add(b);
        }
        Globo(tabs[0], "pestana-jugar"); Globo(tabs[1], "pestana-mundo"); Globo(tabs[2], "pestana-mods"); Globo(tabs[3], "pestana-estilo"); Globo(tabs[4], "pestana-maquinas");
        Elector(cQuien, "Quién juega", pCab.Width - 166, 150); Elector(cMundo, "Mundo", pCab.Width - 372, 196);
        Globo(cQuien, "elegir-quien"); Globo(cMundo, "elegir-mundo");

        // ---- Jugar, a la izquierda: lo hace el programa, asi anda aunque no haya pagina
        pJugar.SetBounds(0, ALTO_CAB, ANCHO_JUGAR, ClientSize.Height - ALTO_CAB); pJugar.Anchor = AnchorStyles.Left | AnchorStyles.Top | AnchorStyles.Bottom; Controls.Add(pJugar);
        const int X = 22, W = ANCHO_JUGAR - 2 * X;
        Texto(lNombre, X, 20, W, 34, 25, true); lNombre.AutoEllipsis = true;
        Texto(lEstado, X, 58, W, 62, 14, false);
        Plano(bServer); bServer.SetBounds(X, 126, W, 42); pJugar.Controls.Add(bServer);
        Texto(lRam, X, 192, W, 22, 14, true); lRam.Text = "Memoria de tu juego";
        for (int i = 0; i < 3; i++) { int k = i; Plano(bRam[i]); bRam[i].SetBounds(X + i * ((W + 8) / 3), 218, (W - 16) / 3, 50); bRam[i].Click += delegate { ram = RAM[k]; Mostrar(); Guardar(); }; pJugar.Controls.Add(bRam[i]); }
        Globo(bRam[0], "memoria-liviano"); Globo(bRam[1], "memoria-normal"); Globo(bRam[2], "memoria-fondo");
        Plano(bJugar); bJugar.Text = "JUGAR"; bJugar.Font = new Font(Titulos, 27f, FontStyle.Bold, GraphicsUnit.Pixel); bJugar.SetBounds(X, 292, W, 68); bJugar.BackColor = Verde; pJugar.Controls.Add(bJugar);
        Globo(bJugar, "jugar");
        riel.SetBounds(X, 370, W, 5); barra.SetBounds(0, 0, 0, 5); riel.Controls.Add(barra); pJugar.Controls.Add(riel);
        Texto(lAlDia, X, 380, W, 38, 13, false);
        Texto(lMsg, X, 422, W, pJugar.Height - 434, 14, false); lMsg.Anchor = AnchorStyles.Left | AnchorStyles.Top | AnchorStyles.Bottom;
        Pintar();

        foreach (string q in Cuentas()) cQuien.Items.Add(q);
        cMundo.SelectedIndexChanged += delegate
        {
            if (llenando) return;
            if (cMundo.SelectedIndex >= mundos.Count) { llenando = true; cMundo.SelectedIndex = Math.Max(0, mundos.FindIndex(delegate (Dictionary<string, object> x) { return S(x, "id") == elegido; })); llenando = false; Ver("mods", "nuevo"); return; }
            elegido = S(Sel(), "id"); Pintar(); Mostrar(); Guardar(); Ver(vista, null); ThreadPool.QueueUserWorkItem(delegate { AlDiaDeFondo(); });
        };
        cQuien.SelectedIndexChanged += delegate { quienVe = cQuien.Text; if (llenando) return; Guardar(); LlenarMundos(elegido); Ver(vista, null); };
        bJugar.Click += delegate { Jugar(); };
        bServer.Click += delegate { if (B(Sel(), "prendido")) Apagar(); else PrenderServer(); };
        reloj.Interval = 5000; reloj.Tick += delegate { if (!ocupado && casa != null) ThreadPool.QueueUserWorkItem(delegate { Cargar(false); }); };
        FormClosed += delegate { if (bandeja != null) bandeja.Dispose(); };

        Botones(false);
        Msg("Buscando la notebook…");
        new Thread(Arrancar).Start();
    }

    // ================= la cara de cada mundo: los mismos colores y la misma mezcla que web/casa.css
    static readonly Color Claro = Color.FromArgb(0xf5, 0xf2, 0xee), Suave = Color.FromArgb(0xbd, 0xb6, 0xc6), Verde = Color.FromArgb(0x3f, 0x8f, 0x3a), Tinta = Color.FromArgb(0x12, 0x0e, 0x18), Oro = Color.FromArgb(0xff, 0xcf, 0x3f);
    static readonly string Titulos = Array.Exists(FontFamily.Families, delegate (FontFamily f) { return f.Name == "Bahnschrift"; }) ? "Bahnschrift" : "Segoe UI Semibold";
    Color mundo1 = Color.FromArgb(0xc3, 0xdd, 0x62), mundo2 = Color.FromArgb(0x2c, 0x47, 0x26);
    string elegido = "";
    static Color Mezcla(Color a, double p, int b) { Color z = Color.FromArgb(b); return Color.FromArgb((int)(a.R * p + z.R * (1 - p)), (int)(a.G * p + z.G * (1 - p)), (int)(a.B * p + z.B * (1 - p))); }
    Color Fondo { get { return Mezcla(mundo2, .34, 0x15131b); } }
    Color CPanel { get { return Mezcla(mundo2, .46, 0x211e2a); } }
    Color Hueco { get { return Mezcla(mundo2, .24, 0x100e15); } }
    Color CBoton { get { return Mezcla(mundo1, .16, 0x4a4558); } }
    Dictionary<string, Color[]> caras;

    static string Adentro(string recurso) { byte[] b = Recurso(recurso); return b == null ? "" : Encoding.UTF8.GetString(b).TrimStart('\uFEFF'); }

    string CaraDe(Dictionary<string, object> m)   // la misma regla que caraDe() de web/caras.js
    {
        if (caras == null)
        {
            caras = new Dictionary<string, Color[]>();
            foreach (System.Text.RegularExpressions.Match x in System.Text.RegularExpressions.Regex.Matches(Adentro("caras.js"), @"(\w+): \{ t: '[^']+', mundo: '(#\w{6})', mundo2: '(#\w{6})' \}"))
                caras[x.Groups[1].Value] = new Color[] { ColorTranslator.FromHtml(x.Groups[2].Value), ColorTranslator.FromHtml(x.Groups[3].Value) };
        }
        string i = S(m, "icono"), n = (S(m, "id") + " " + S(m, "nombre")).ToLowerInvariant();
        return i != null && caras.ContainsKey(i) ? i : n.Contains("conejit") ? "conejitos" : n.Contains("apretundo") ? "gatito" : n.Contains("vegeta") ? "vegeta" : "granja";
    }

    [DllImport("dwmapi.dll")] static extern int DwmSetWindowAttribute(IntPtr h, int cual, ref int v, int n);
    static int ColorDwm(Color c) { return c.R | c.G << 8 | c.B << 16; }
    void Barra(Form f)   // 20: oscura; 35 y 36: su color y el del texto (Windows 11; en uno mas viejo no hace nada)
    {
        try { int si = 1, fondo = ColorDwm(Hueco), letra = ColorDwm(Claro); DwmSetWindowAttribute(f.Handle, 20, ref si, 4); DwmSetWindowAttribute(f.Handle, 35, ref fondo, 4); DwmSetWindowAttribute(f.Handle, 36, ref letra, 4); } catch { }
    }
    protected override void OnHandleCreated(EventArgs e) { base.OnHandleCreated(e); Barra(this); }

    void Pintar()
    {
        Color[] par; if (Sel() != null && (CaraDe(Sel()) ?? "") != "" && caras.TryGetValue(CaraDe(Sel()), out par)) { mundo1 = par[0]; mundo2 = par[1]; }
        BackColor = Fondo; pCab.BackColor = Hueco; pJugar.BackColor = CPanel; riel.BackColor = Hueco; barra.BackColor = mundo1;
        foreach (Elegidor k in new Elegidor[] { cMundo, cQuien }) { k.BackColor = CPanel; k.ForeColor = Claro; k.Borde = Mezcla(mundo1, .2, 0x3a3646); k.Invalidate(); }
        lEstado.ForeColor = lAlDia.ForeColor = Suave; lMsg.ForeColor = Claro; lNombre.ForeColor = Claro;
        Marcar(); if (IsHandleCreated) Barra(this);
    }

    void Plano(Button b)
    {
        b.FlatStyle = FlatStyle.Flat; b.FlatAppearance.BorderSize = 0; b.ForeColor = Claro; b.Cursor = Cursors.Hand; b.Font = new Font("Segoe UI Semibold", 15f, GraphicsUnit.Pixel);
        PaintEventHandler foco = delegate (object s, PaintEventArgs e) { if (b.Focused && teclado) using (Pen p = new Pen(Oro, 3)) e.Graphics.DrawRectangle(p, 2, 2, b.Width - 5, b.Height - 6); };
        if (b is Boton) ((Boton)b).Foco = foco; else b.Paint += foco;
        b.GotFocus += delegate { b.Invalidate(); }; b.LostFocus += delegate { b.Invalidate(); };
    }
    void Texto(Label l, int x, int y, int w, int h, float px, bool titulo) { l.SetBounds(x, y, w, h); l.Font = titulo ? new Font(Titulos, px, FontStyle.Bold, GraphicsUnit.Pixel) : new Font("Segoe UI", px, GraphicsUnit.Pixel); l.UseMnemonic = false; pJugar.Controls.Add(l); }
    void Elector(ComboBox k, string t, int x, int w)
    {
        Label l = new Label(); l.Text = t; l.Font = new Font("Segoe UI", 12f, GraphicsUnit.Pixel); l.ForeColor = Suave; l.SetBounds(x, 4, w, 17); l.Anchor = AnchorStyles.Top | AnchorStyles.Right; pCab.Controls.Add(l);
        k.DropDownStyle = ComboBoxStyle.DropDownList; k.FlatStyle = FlatStyle.Flat; k.DrawMode = DrawMode.OwnerDrawFixed; k.ItemHeight = 24; k.SetBounds(x, 22, w, 30); k.DropDownWidth = Math.Max(w, 220); k.AccessibleName = t;
        k.Anchor = AnchorStyles.Top | AnchorStyles.Right; k.DrawItem += Dibujar; pCab.Controls.Add(k);
    }

    // El logo de cada mundo, al lado de su nombre (van adentro del exe: compilar.ps1); el que no tiene, un cuadrado de su color
    readonly Dictionary<string, Image> logos = new Dictionary<string, Image>();
    void Dibujar(object s, DrawItemEventArgs e)
    {
        if (e.Index < 0) return;
        ComboBox k = (ComboBox)s; bool sobre = (e.State & DrawItemState.Selected) != 0 && (e.State & DrawItemState.ComboBoxEdit) == 0; int x = e.Bounds.X + 6;
        using (SolidBrush b = new SolidBrush(sobre ? mundo1 : CPanel)) e.Graphics.FillRectangle(b, e.Bounds);
        if (k == cMundo && e.Index < mundos.Count)
        {
            string logo = CaraDe(mundos[e.Index]);
            if (!logos.ContainsKey(logo)) using (Stream r = GetType().Assembly.GetManifestResourceStream(logo + ".png")) logos[logo] = r == null ? null : new Bitmap(Image.FromStream(r));
            Rectangle q = new Rectangle(e.Bounds.X + 3, e.Bounds.Y + 1, 22, 22);
            e.Graphics.InterpolationMode = System.Drawing.Drawing2D.InterpolationMode.HighQualityBicubic;
            if (logos[logo] != null) e.Graphics.DrawImage(logos[logo], q); else using (SolidBrush b = new SolidBrush(caras[logo][0])) { q.Inflate(-3, -3); e.Graphics.FillRectangle(b, q); }
            x += 25;
        }
        TextRenderer.DrawText(e.Graphics, k.Items[e.Index].ToString(), e.Font, new Rectangle(x, e.Bounds.Y, e.Bounds.Right - x, e.Bounds.Height), sobre ? Tinta : Claro, TextFormatFlags.VerticalCenter | TextFormatFlags.EndEllipsis | TextFormatFlags.NoPrefix);
    }

    // ================= el globito de lo que dibuja el programa: los textos son los de web/opciones.json, como en las paginas
    ToolTip globo; Dictionary<string, object> cosas; bool teclado;
    readonly Dictionary<Control, string> globos = new Dictionary<Control, string>();
    void Globo(Control k, string id)
    {
        if (globo == null)
        {
            cosas = (Json(Adentro("opciones.json")) ?? new Dictionary<string, object>()).ContainsKey("cosas") ? (Dictionary<string, object>)Json(Adentro("opciones.json"))["cosas"] : new Dictionary<string, object>();
            globo = new ToolTip(); globo.OwnerDraw = true; globo.InitialDelay = 350; globo.ReshowDelay = 100; globo.AutoPopDelay = 30000;
            globo.Popup += delegate (object s, PopupEventArgs e) { e.ToolTipSize = Globito(null, e.AssociatedControl); };
            globo.Draw += delegate (object s, DrawToolTipEventArgs e) { Globito(e.Graphics, e.AssociatedControl); };
            KeyDown += delegate (object s, KeyEventArgs e) { teclado = true; if (e.KeyCode == Keys.Escape) foreach (Control x in globos.Keys) globo.Hide(x); };
            MouseDown += delegate { teclado = false; };
        }
        bool nuevo = !globos.ContainsKey(k); globos[k] = id;
        Dictionary<string, object> d = cosas.ContainsKey(id) ? (Dictionary<string, object>)cosas[id] : null;
        k.AccessibleDescription = d == null ? "" : S(d, "que") + " Tené en cuenta: " + S(d, "ojo");
        if (d != null && globo.GetToolTip(k) != k.AccessibleDescription) globo.SetToolTip(k, k.AccessibleDescription);
        if (!nuevo) return;
        k.GotFocus += delegate { if (teclado) globo.Show(k.AccessibleDescription, k, 0, k.Height + 6, 30000); }; k.LostFocus += delegate { globo.Hide(k); }; k.MouseDown += delegate { teclado = false; };
    }
    Size Globito(Graphics g, Control k)   // sin g, solo mide
    {
        Dictionary<string, object> d = globos.ContainsKey(k) && cosas.ContainsKey(globos[k]) ? (Dictionary<string, object>)cosas[globos[k]] : null; if (d == null) return Size.Empty;
        const int W = 330, M = 13; TextFormatFlags f = TextFormatFlags.WordBreak | TextFormatFlags.NoPrefix; int y = 10;
        using (Font ft = new Font(Titulos, 16f, FontStyle.Bold, GraphicsUnit.Pixel)) using (Font fx = new Font("Segoe UI", 13f, GraphicsUnit.Pixel)) using (Font fn = new Font("Segoe UI Semibold", 13f, GraphicsUnit.Pixel))
        {
            string[] r = { null, S(d, "t"), "Qué hace:", S(d, "que"), "Tené en cuenta:", S(d, "ojo") };
            int alto = 0;
            for (int vez = g == null ? 1 : 0; vez < 2; vez++)
            {
                y = 10;
                if (vez == 1 && g != null) { using (SolidBrush b = new SolidBrush(Color.FromArgb(0x0d, 0x0a, 0x13))) g.FillRectangle(b, 0, 0, W, alto); using (Pen p = new Pen(mundo1, 2)) g.DrawRectangle(p, 1, 1, W - 2, alto - 2); }
                for (int i = 0; i < 6; i += 2)
                {
                    if (r[i] != null) { if (vez == 1 && g != null) TextRenderer.DrawText(g, r[i], fn, new Point(M, y), i == 4 ? Oro : mundo1); y += 18; }
                    int h = TextRenderer.MeasureText(r[i + 1], i == 0 ? ft : fx, new Size(W - 2 * M, 1000), f).Height;
                    if (vez == 1 && g != null) TextRenderer.DrawText(g, r[i + 1], i == 0 ? ft : fx, new Rectangle(M, y, W - 2 * M, h), Claro, f);
                    y += h + 6;
                }
                alto = y + 5;
            }
            return new Size(W, alto);
        }
    }

    // ================= arranque: la Casa, la version del programa, los mundos
    void Arrancar()
    {
        try
        {
            casa = BuscarCasa();
            if (casa == null)
            {
                Msg(enNote ? "No pude arrancar la parte que maneja los mundos. Reiniciá la notebook; si sigue, avisale a una sesión."
                           : "No encuentro ni la notebook ni la PC de casa: una de las dos tiene que estar prendida, y ZeroTier conectado acá. Sigo buscando…");
                // cualquiera de las dos que se prenda alcanza: se busca sola, sin cerrar y abrir el programa
                while (!enNote && casa == null) { Thread.Sleep(8000); if (IsDisposed) return; casa = EncontrarCasa(); }
                if (casa == null) return;
            }
            if (Actualizarme()) return;
            Cargar(true);
            UI(delegate { reloj.Start(); });
            string rojo = null;
            foreach (Dictionary<string, object> x in Semaforo()) if (S(x, "luz") == "rojo") { rojo = S(x, "texto"); Registro("semaforo: " + rojo); rojo += " Se arregla en Máquinas."; break; }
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
            string abiertos = prendidos.Count == 0 ? "" : "Prendido ahora: " + string.Join("; ", prendidos.ToArray()) + ". Si no lo usan, apagalo.";
            Msg(rojo != null ? rojo + "\n" + abiertos : abiertos);
        }
        catch (Exception e) { Msg("Error: " + e.Message); }
    }

    string BuscarCasa()
    {
        if (enNote)
        {
            if (Escucha("127.0.0.1", PUERTO_CASA)) return "127.0.0.1";
            Msg("Un segundo: estoy arrancando…");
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
        Msg("Hay una versión nueva de esta app: la estoy poniendo…");
        string nuevo = exe + ".nuevo";
        try
        {
            using (WebClient wc = new WebClient()) wc.DownloadFile(Url("/programa/Minecraft.exe"), nuevo);
            if (Sha1(nuevo) != quiero) { File.Delete(nuevo); Msg("La versión nueva llegó rota: sigo con ésta."); return false; }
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
        catch (Exception e) { Msg("No pude poner la versión nueva (" + e.Message + "): sigo con ésta."); return false; }
    }

    // Lee /api/mundos. Al primer llamado llena la lista; despues solo refresca el estado del elegido.
    void Cargar(bool primero)
    {
        Dictionary<string, object> r;
        try { r = Json(Get(Url("/api/mundos") + Latido(), 8000)); }
        catch
        {
            string h = EncontrarCasa();   // se apago la que me atendia: puede contestar la otra
            if (h != null && h != casa) { casa = h; Registro("la Casa ahora es " + h); UI(delegate { Ver(vista, null); }); }
            UI(delegate { lEstado.Text = h == null ? "No contesta ni la notebook ni la PC." : "Cambiando de compu…"; lEstado.ForeColor = Oro; });
            return;
        }
        GuardarCasas(r);
        // atendido por la que no publica mods y la otra ya contesta: vuelvo a la note (ahi estan todos los mundos y la tienda)
        if (!enNote && !Publica() && casas.Exists(delegate (Dictionary<string, object> k) { return B(k, "publica") && B(k, "contesta"); }))
        {
            string h = EncontrarCasa();
            if (h != null && h != casa) { casa = h; UI(delegate { Ver(vista, null); }); return; }
        }
        List<Dictionary<string, object>> ms = new List<Dictionary<string, object>>();
        foreach (object o in (object[])r["mundos"])
        {
            Dictionary<string, object> m = (Dictionary<string, object>)o;
            // se juegan los vivos y los congelados que tienen instancia (Vegeta); bmc5 y la juntada no tienen
            if (S(m, "estado") == "vivo" || S(m, "instancia") != null) ms.Add(m);
        }
        Avisar(r, ms, primero);
        UI(delegate
        {
            mundos = ms; duenio = EsDuenio(r);
            if (primero)
            {
                llenando = true;
                int iq = IndiceDe(cQuien, Leer()[1]);
                if (iq < 0) iq = IndiceDe(cQuien, enNote ? "fran" : "deadshot1234");   // PC: Agus por defecto (Fran, 2026-11-29)
                if (cQuien.Items.Count > 0) cQuien.SelectedIndex = Math.Max(0, iq);
                llenando = false; quienVe = cQuien.Text; duenio = EsDuenio(r);
                LlenarMundos(Leer()[0]); Botones(true); Ver("jugar", null);
                Msg(cQuien.Items.Count == 0 ? "Falta tu nombre para jugar: se crea una sola vez, en Máquinas, en «Cuentas»." : "");
            }
            else if (cMundo.Items.Count != ms.Count + (PuedeCrear ? 1 : 0) || !NombresIguales()) LlenarMundos(elegido);
            Mostrar();
        });
        if (primero) return;
        // Fran publico un programa nuevo con esta ventana abierta: si nadie la esta usando, se cambia solo
        if (L(r, "programa") > Version() && Version() > 0 && !ocupado && !fondo && !vigilando && vista == "jugar" && !JuegoAbierto()) { Actualizarme(); return; }
        AlDiaDeFondo();
    }

    bool EsDuenio(Dictionary<string, object> r)
    {
        object[] d = r.ContainsKey("duenios") ? r["duenios"] as object[] : null; if (d == null) return true;   // una Casa de antes: no distingue
        return Array.Exists(d, delegate (object o) { return string.Equals(o.ToString(), quienVe, StringComparison.OrdinalIgnoreCase); });
    }
    bool PuedeCrear { get { return duenio && Publica(); } }
    bool NombresIguales() { for (int i = 0; i < mundos.Count; i++) if (cMundo.Items[i].ToString() != S(mundos[i], "nombre")) return false; return true; }
    void LlenarMundos(string quiero)
    {
        llenando = true; cMundo.Items.Clear();
        foreach (Dictionary<string, object> m in mundos) cMundo.Items.Add(S(m, "nombre"));
        if (PuedeCrear) cMundo.Items.Add("+ Mundo nuevo…");
        if (mundos.Count > 0) { cMundo.SelectedIndex = Math.Max(0, mundos.FindIndex(delegate (Dictionary<string, object> m) { return S(m, "id") == quiero; })); elegido = S(Sel(), "id"); }
        llenando = false; Pintar(); Mostrar();
    }

    // ================= los carteles de Windows (docs/28 §6): quien entro, y quien invita
    NotifyIcon bandeja; Action alTocar; long ultimoAviso;
    readonly Dictionary<string, List<string>> estaban = new Dictionary<string, List<string>>();
    void Avisar(Dictionary<string, object> r, List<Dictionary<string, object>> ms, bool primero)
    {
        foreach (Dictionary<string, object> m in ms)
        {
            string id = S(m, "id"), nombre = S(m, "nombre"); List<string> ahora = Jugadores(m), antes;
            if (estaban.TryGetValue(id, out antes) && avisar && !JuegoAbierto())   // nunca por uno mismo ni jugando
                foreach (string j in ahora) if (!antes.Contains(j) && !string.Equals(j, quienVe, StringComparison.OrdinalIgnoreCase)) Cartel(j + " entró a " + nombre, "Tocá para ir a Jugar.", id);
            estaban[id] = ahora;
        }
        object[] av = r.ContainsKey("avisos") ? r["avisos"] as object[] : null;
        if (av != null) foreach (object o in av)
        {
            Dictionary<string, object> a = (Dictionary<string, object>)o; if (L(a, "n") <= ultimoAviso) continue;
            ultimoAviso = L(a, "n"); Cartel(S(a, "de") + " te invita a " + S(a, "nombre"), "Tocá para ir a Jugar.", S(a, "mundo"));
        }
    }
    void Cartel(string titulo, string texto, string mundo)
    {
        Registro("cartel: " + titulo);
        UI(delegate
        {
            if (bandeja == null) { bandeja = new NotifyIcon(); bandeja.Icon = Icon; bandeja.Text = "Minecraft Casa"; bandeja.BalloonTipClicked += delegate { if (alTocar != null) alTocar(); }; bandeja.Click += delegate { AlFrente(); }; }
            bandeja.Visible = true; alTocar = delegate { AlFrente(); Elegir(mundo); }; bandeja.ShowBalloonTip(8000, titulo, texto, ToolTipIcon.None);
        });
    }
    void AlFrente() { if (WindowState == FormWindowState.Minimized) WindowState = FormWindowState.Normal; Activate(); }
    void Elegir(string id) { int i = mundos.FindIndex(delegate (Dictionary<string, object> x) { return S(x, "id") == id; }); vista = "jugar"; if (i >= 0 && i != cMundo.SelectedIndex) cMundo.SelectedIndex = i; else Ver("jugar", null); }

    // Lo que esta compu le cuenta a la Casa en cada vuelta: quien es y si esta al dia
    string Latido()
    {
        string ya, id = elegido, al = ""; Dictionary<string, object> m = mundos.Find(delegate (Dictionary<string, object> x) { return S(x, "id") == id; });
        lock (hechos) if (m != null && B(m, "lista")) al = hechos.TryGetValue(id, out ya) && ya == (S(m, "sello") ?? "") ? "si" : "no";
        return "?compu=" + Uri.EscapeDataString(Environment.MachineName) + "&quien=" + Uri.EscapeDataString(quienVe) + "&version=" + Version() + "&aldia=" + al + "&mundo=" + Uri.EscapeDataString(id) + "&avisos=" + ultimoAviso;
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
        lock (hechos) if (hechos.TryGetValue(id, out ya) && ya == sello) { if (!fondo) PonerPie("Esta compu está al día.", 0); return; }
        if (!Directory.Exists(mc)) { PonerPie("La primera vez se baja al tocar JUGAR.", 0); return; }
        if (fondo || ocupado || DateTime.Now < reintento) return;
        if (JuegoAbierto()) { PonerPie("Hay cambios en este mundo: se ponen al cerrar el juego.", 0); return; }
        lock (hechos) { if (fondo) return; fondo = true; }
        try
        {
            PonerPie("Mirando qué cambió…", 0.02);
            string r;
            lock (unaAlaVez) r = PonerAlDia(id, mc, PonerPie);
            if (r == null) { lock (hechos) hechos[id] = sello; PonerPie("Esta compu está al día.", 0); }
            else { reintento = DateTime.Now.AddSeconds(60); PonerPie("No pude bajar todo: pruebo de nuevo solo.", 0); Registro("de fondo, " + id + ": " + r); }
        }
        catch (Exception e) { reintento = DateTime.Now.AddSeconds(60); PonerPie("No pude mirar los cambios: pruebo de nuevo solo.", 0); Registro("de fondo, " + id + ": " + e.Message); }
        finally { fondo = false; }
    }

    void PonerPie(string t, double cuanto) { UI(delegate { if (lAlDia.Text != t) lAlDia.Text = t; barra.Width = (int)(riel.Width * Math.Min(1, cuanto)); }); }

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

    string DondeElegido() { return donde; }   // auto, note o pc: se elige en Maquinas

    // ================= las cinco pestanas
    void Marcar()
    {
        foreach (Button b in tabs)
        {
            bool si = (string)b.Tag == vista;
            b.BackColor = si ? mundo1 : Hueco; b.ForeColor = si ? Tinta : Suave; b.FlatAppearance.MouseOverBackColor = si ? mundo1 : CPanel; b.FlatAppearance.MouseDownBackColor = mundo1;
        }
    }

    void Ver(string cual, string mundo)
    {
        if (cual != "jugar" && casa == null) { Msg("Todavía no encuentro la notebook ni la PC: esa parte está ahí."); return; }
        if (cual != "jugar" && sinPagina) { Msg("En esta compu no puedo mostrar esa parte: falta WebView2 de Microsoft. Jugar anda igual."); return; }
        vista = cual; Marcar(); pJugar.Visible = cual == "jugar"; Acomodar();
        if (casa == null || sinPagina) return;
        if (pMods == null)
        {
            pMods = new PaginaMods(); pMods.BackColor = Fondo; pMods.Anchor = AnchorStyles.Left | AnchorStyles.Top | AnchorStyles.Right | AnchorStyles.Bottom;
            pMods.Fallo = delegate (string e) { Registro("webview2: " + e); sinPagina = true; pMods.Visible = false; Ver("jugar", null); Msg("No puedo mostrar las demás pestañas en esta compu (" + e + "). Jugar anda igual."); };
            pMods.Mensaje = DeLaTienda; pMods.Respaldo = SinPagina; Controls.Add(pMods); Acomodar();
        }
        pMods.Ir(Url("/" + cual + ".html") + "?mundo=" + Uri.EscapeDataString(mundo ?? elegido) + "&quien=" + Uri.EscapeDataString(quienVe), Fondo);
    }
    // La mitad de Jugar anda igual con una Casa vieja: donde iria la pagina se dice por que no esta, con la cara del mundo
    string SinPagina()
    {
        Dictionary<string, object> m = Sel(), d = new Dictionary<string, object>(); foreach (string k in new string[] { "id", "nombre", "icono", "concepto" }) d[k] = S(m, k) ?? "";
        string t = Array.Find(PESTANAS, delegate (string x) { return char.IsUpper(x[0]) && Array.IndexOf(PESTANAS, x) == Array.IndexOf(PESTANAS, vista) + 1; });
        return "<!doctype html><html lang='es'><meta charset='utf-8'><style>" + Adentro("casa.css") + " .cara { height:min(38vh, 260px); min-height:196px; } main { padding:18px 24px; } main p { max-width:62ch; margin-top:6px; }</style><body><div class='cara' id='cara'></div><main><h2>"
            + (vista == "jugar" ? "Podés jugar igual" : t + " se ve con la notebook prendida") + "</h2><p class='de'>"
            + (vista == "jugar" ? "La notebook está apagada y te atiende la PC. Quién está, las novedades y lo demás vuelven solos cuando se prenda la notebook. Prender el mundo y JUGAR andan como siempre, a la izquierda."
                                : "Ahora te atiende la PC, que alcanza para prender el mundo y jugar. Esta parte vuelve sola cuando se prenda la notebook.")
            + "</p></main><script>" + Adentro("caras.js") + "</script><script>const m = " + new JavaScriptSerializer().Serialize(d) + "; pintarCara(caraDe(m)); const c = document.getElementById('cara'); c.innerHTML = dibujo(caraDe(m)) + '<h1></h1><p></p>'; c.querySelector('h1').textContent = m.nombre; c.querySelector('p').textContent = m.concepto;</script>";
    }
    void Acomodar() { int x = vista == "jugar" ? ANCHO_JUGAR : 0; if (pMods != null) pMods.SetBounds(x, ALTO_CAB, ClientSize.Width - x, ClientSize.Height - ALTO_CAB); }

    // La tienda avisa: 'jugar:<mundo>' (el boton del final) vuelve a Jugar con ese mundo elegido
    void DeLaTienda(string m)
    {
        // BeginInvoke: un cuadro (elegir la skin) abierto adentro del aviso de WebView2 lo traba
        if (m.StartsWith("ajustes:")) { string p = m.Substring(8); BeginInvoke((MethodInvoker)delegate { DeAjustes(p); }); return; }
        if (m == "mundos:") { ThreadPool.QueueUserWorkItem(delegate { Cargar(false); UI(Pintar); }); return; }   // cambio el nombre o la cara
        if (m.StartsWith("ir:")) { string[] p = m.Split(':'); BeginInvoke((MethodInvoker)delegate { ThreadPool.QueueUserWorkItem(delegate { Cargar(false); UI(delegate { if (p[2] != "" && p[2] != elegido) { vista = p[1]; int i = mundos.FindIndex(delegate (Dictionary<string, object> x) { return S(x, "id") == p[2]; }); if (i >= 0) { cMundo.SelectedIndex = i; return; } } Ver(p[1], null); }); }); }); return; }
        if (m.StartsWith("jugar:")) { string id = m.Substring(6); ThreadPool.QueueUserWorkItem(delegate { Cargar(false); UI(delegate { Elegir(id); }); }); }
    }

    // ================= Ajustes: lo de esta maquina (docs/26; L1-65 a L1-68). Los archivos de la instancia, con el juego cerrado
    static readonly Dictionary<string, string> OPCIONES = new Dictionary<string, string> {   // lo que la pagina puede tocar, y con que forma
        { "lang", "^[a-z]{2,3}_[a-z]{2,4}$" }, { "renderDistance", "^([2-9]|[12][0-9]|3[0-2])$" }, { "maxFps", "^[1-9][0-9]{1,2}$" }, { "enableVsync", SINO }, { "graphicsMode", "^[0-2]$" },
        { "renderClouds", "^\"(true|false|fast)\"$" }, { "particles", "^[0-2]$" }, { "fov", "^-?" + CERO_UNO.Substring(1) }, { "guiScale", "^[0-6]$" }, { "gamma", CERO_UNO }, { "fullscreen", SINO },
        { "entityShadows", SINO }, { "biomeBlendRadius", "^[0-7]$" }, { "entityDistanceScaling", "^[0-5][.][0-9]{1,3}$" }, { "bobView", SINO }, { "showSubtitles", SINO }, { "mouseSensitivity", CERO_UNO },
        { "autoJump", SINO }, { "toggleCrouch", SINO }, { "toggleSprint", SINO }, { "soundCategory_master", CERO_UNO }, { "soundCategory_music", CERO_UNO }, { "soundCategory_hostile", CERO_UNO },
        { "soundCategory_neutral", CERO_UNO }, { "soundCategory_ambient", CERO_UNO }, { "soundCategory_weather", CERO_UNO } };
    const string SINO = "^(true|false)$", CERO_UNO = "^(0([.][0-9]+)?|1([.]0+)?)$";

    void DeAjustes(string json)
    {
        Dictionary<string, object> p = Json(json); if (p == null) return;
        Dictionary<string, object> r = new Dictionary<string, object>();
        r["n"] = p["n"]; r["ok"] = true;
        ThreadPool.QueueUserWorkItem(delegate   // fuera de la ventana: bajar o subir algo no la traba
        {
            try
            {
                string id = S(p, "mundo"), que = S(p, "que");
                Dictionary<string, object> m = mundos.Find(delegate (Dictionary<string, object> x) { return S(x, "id") == id; });
                if (m == null) throw new Exception("Ese mundo no está en la lista.");
                Atender(Path.Combine(Instancia(m), ".minecraft"), que, p, r);
                if (que == "guardar") Registro("ajustes " + id + ": " + json);
            }
            catch (Exception e) { r["ok"] = false; r["motivo"] = e.Message; }
            UI(delegate { pMods.Decir(new JavaScriptSerializer().Serialize(r)); });
        });
    }

    void Atender(string mc, string que, Dictionary<string, object> p, Dictionary<string, object> r)
    {
        if (que == "fotos") { r["nuevas"] = FotosNuevas(mc, DateTime.MinValue).Count; return; }
        if (que == "sumar-fotos") { r["motivo"] = SumarFotos(mc, S(p, "mundo"), FotosNuevas(mc, DateTime.MinValue)); return; }
        if (que == "sumar-estilo") { r["motivo"] = SumarEstilo(S(p, "mundo"), S(p, "tipo")); return; }
        if (que == "avisos") { avisar = B(p, "si"); Guardar(); r["motivo"] = avisar ? "Te aviso cuando entre alguien." : "No te aviso más."; return; }
        if (que == "donde") { donde = S(p, "en") ?? "auto"; Guardar(); r["motivo"] = "Guardado."; return; }
        if (que == "maquina") { Maquina(mc, S(p, "mundo"), r); return; }
        if (que == "arreglar") { r["motivo"] = Arreglar(S(p, "id")); return; }
        if (que == "casa-pc") { r["motivo"] = InstalarCasaPC(); return; }
        if (que == "drive") { r["motivo"] = ConectarDrive(); return; }
        if (que == "cuentas") { r["motivo"] = AbrirCuentas(); return; }
        if (que == "carpeta") { if (!Directory.Exists(mc)) throw new Exception("Este mundo todavía no se abrió en esta compu."); Abrir(mc); r["motivo"] = "La abrí."; return; }
        if (!File.Exists(Path.Combine(mc, "options.txt"))) throw new Exception("Este mundo todavía no se abrió en esta compu: tocá JUGAR una vez y volvé.");
        if (que == "leer") { LeerJuego(mc, r); r["placa"] = Placa(); }
        else if (que == "guardar") { GuardarJuego(mc, p); r["motivo"] = "Guardado."; }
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
        if (JuegoAbierto()) throw new Exception("El juego está abierto: cerralo y tocá Guardar de nuevo.");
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
            foreach (string q in quiero) { l.Remove(q); l.Add(q); }   // en el orden que llegan: la última queda arriba, y los agregados van arriba de lo que agregan
            pon["resourcePacks"] = new JavaScriptSerializer().Serialize(l);
        }
        if (pon.Count > 0) PonerLineas(opciones, ':', pon);
        string shader = p.ContainsKey("shader") ? S(p, "shader") : null;
        if (shader == null) return;
        if (shader != "" && !Zips(Path.Combine(mc, "shaderpacks")).Contains(shader)) throw new Exception("No está el shader " + shader + ".");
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

    // La placa de video que mas puede de las que hay: una notebook tiene dos
    static string Placa()
    {
        string mejor = null; int puntos = -1;
        try
        {
            using (Microsoft.Win32.RegistryKey k = Microsoft.Win32.Registry.LocalMachine.OpenSubKey(@"SYSTEM\CurrentControlSet\Control\Class\{4d36e968-e325-11ce-bfc1-08002be10318}"))
                foreach (string s in k.GetSubKeyNames())
                    try
                    {
                        using (Microsoft.Win32.RegistryKey d = k.OpenSubKey(s))
                        {
                            string n = d.GetValue("DriverDesc") as string; if (n == null || n.Contains("Basic") || n.Contains("Virtual") || n.Contains("Remote")) continue;
                            int v = n.Contains("RTX") || n.Contains(" RX ") ? 3 : n.Contains("GTX") || n.Contains("NVIDIA") ? 2 : 1;
                            if (v > puntos) { puntos = v; mejor = n; }
                        }
                    }
                    catch { }
        }
        catch { }
        return mejor;
    }

    // ================= el album (docs/28 §6): las fotos de F2 que todavia no se ofrecieron, y nunca sin el si del que juega
    static List<string> FotosNuevas(string mc, DateTime desde)
    {
        List<string> l = new List<string>(); string d = Path.Combine(mc, "screenshots"), reg = Path.Combine(mc, "casa-fotos.txt");
        List<string> ya = File.Exists(reg) ? new List<string>(File.ReadAllLines(reg)) : new List<string>();
        if (Directory.Exists(d)) foreach (string f in Directory.GetFiles(d, "*.png")) if (!ya.Contains(Path.GetFileName(f)) && File.GetLastWriteTime(f) > desde) l.Add(f);
        return l;
    }
    string SumarFotos(string mc, string id, List<string> fs)
    {
        int n = 0;
        foreach (string f in fs)
        {
            int code; Dictionary<string, object> r = Json(PostArchivo(Url("/api/app/" + id + "/foto?quien=" + Uri.EscapeDataString(quienVe) + "&nombre=" + Uri.EscapeDataString(Path.GetFileName(f))), f, out code));
            if (code != 200) throw new Exception((n > 0 ? "Sumé " + n + " y la siguiente no pude: " : "No pude: ") + (S(r, "motivo") ?? "contestó " + code));
            File.AppendAllText(Path.Combine(mc, "casa-fotos.txt"), Path.GetFileName(f) + "\r\n"); n++;
        }
        return n == 0 ? "No había fotos sin sumar." : n == 1 ? "Sumé una foto al álbum." : "Sumé " + n + " fotos al álbum.";
    }
    // Al cerrar el juego: si saco fotos en esa partida, se ofrece
    void OfrecerFotos(string id, string mc, string nombre)
    {
        DateTime desde = DateTime.Now; Stopwatch t = Stopwatch.StartNew();
        while (!JuegoAbierto()) { if (t.Elapsed.TotalMinutes > 15) return; Thread.Sleep(3000); }
        while (JuegoAbierto()) Thread.Sleep(3000);
        List<string> fs = FotosNuevas(mc, desde); if (fs.Count == 0) return;
        UI(AlFrente);
        if (Elegir("Fotos nuevas", (fs.Count == 1 ? "Sacaste una foto." : "Sacaste " + fs.Count + " fotos.") + " ¿" + (fs.Count == 1 ? "La sumo" : "Las sumo") + " al álbum de " + nombre + "? Las ven todos.", "Sí, sumar al álbum", "No, quedan sólo acá") != 0)
        { foreach (string f in fs) File.AppendAllText(Path.Combine(mc, "casa-fotos.txt"), Path.GetFileName(f) + "\r\n"); return; }
        try { Msg(SumarFotos(mc, id, fs)); } catch (Exception e) { Msg(e.Message); }
    }

    string SumarEstilo(string id, string tipo)
    {
        string f = null;
        Invoke((MethodInvoker)delegate { using (OpenFileDialog o = new OpenFileDialog()) { o.Title = tipo == "shader" ? "Elegí el shader" : "Elegí el paquete de texturas"; o.Filter = "Archivo .zip (*.zip)|*.zip"; if (o.ShowDialog(this) == DialogResult.OK) f = o.FileName; } });
        if (f == null) throw new Exception("No sumé nada.");
        int code; Dictionary<string, object> r = Json(PostArchivo(Url("/api/app/" + id + "/estilo?tipo=" + tipo + "&quien=" + Uri.EscapeDataString(quienVe) + "&nombre=" + Uri.EscapeDataString(Path.GetFileName(f))), f, out code));
        if (code != 200) throw new Exception(S(r, "motivo") ?? "contestó " + code);
        return S(r, "motivo");
    }

    string SumarSkin(string mc)
    {
        if (InvokeRequired) return (string)Invoke((Func<string>)delegate { return SumarSkin(mc); });
        using (OpenFileDialog f = new OpenFileDialog())
        {
            f.Title = "Elegí la imagen de la skin"; f.Filter = "Skin de Minecraft (*.png)|*.png";
            if (f.ShowDialog(this) != DialogResult.OK) throw new Exception("No sumé nada.");
            using (Image i = Image.FromFile(f.FileName))
                if (i.Width != 64 || (i.Height != 64 && i.Height != 32)) throw new Exception("Eso no es una skin: tiene que ser una imagen de 64 x 64 (esa es de " + i.Width + " x " + i.Height + ").");
            string dir = Path.Combine(mc, @"quickskin\uploads\skins"), nombre = Path.GetFileNameWithoutExtension(f.FileName), d = Path.Combine(dir, nombre + ".png");
            Directory.CreateDirectory(dir);
            for (int k = 2; File.Exists(d); k++) d = Path.Combine(dir, nombre + " " + k + ".png");
            File.Copy(f.FileName, d);
            return "Skin sumada: " + Path.GetFileNameWithoutExtension(d) + ". La elegís adentro del juego.";
        }
    }

    class Item { public string Id, Texto; public Item(string i, string t) { Id = i; Texto = t; } public override string ToString() { return Texto; } }

    Dictionary<string, object> Sel() { int i = cMundo.SelectedIndex; return i >= 0 && i < mundos.Count ? mundos[i] : null; }

    void Mostrar()
    {
        Dictionary<string, object> m = Sel();
        if (m == null) return;
        lNombre.Text = S(m, "nombre");
        bool prendido = B(m, "prendido"); List<string> js = Jugadores(m);
        Dictionary<string, object> tg = m.ContainsKey("testigo") ? m["testigo"] as Dictionary<string, object> : null;
        string queCasa = casas.Count > 1 && tg != null ? S(m, "en") : null;
        // Drive (docs/25 §5): la Casa dice si la maquina que tiene el mundo ya se puede apagar
        Dictionary<string, object> nube = m.ContainsKey("nube") ? m["nube"] as Dictionary<string, object> : null, k = tg != null ? CasaDe(S(tg, "casa")) : null;
        lEstado.Text = prendido ? "Prendido" + (queCasa != null ? " en " + NombreCasa(queCasa) : "") + (js.Count > 0 ? ".\nAdentro: " + string.Join(", ", js.ToArray()) + "." : ".\nNo hay nadie adentro.")
            : "Apagado." + (nube != null ? "\n" + S(nube, "texto") : casas.Count > 1 && k != null ? "\nEl mundo está en " + S(k, "nombre") + (B(k, "contesta") ? "." : ", que está apagada.") : "\nJUGAR lo prende solo.");
        string fase = prendido ? null : S(nube, "fase");
        lEstado.ForeColor = prendido ? Color.FromArgb(0xa9, 0xec, 0x9f) : fase == "subiendo" || fase == "pendiente" || fase == "partido" ? Oro : Suave;
        bServer.Text = prendido ? "Apagar server" : "Prender server"; bServer.BackColor = prendido ? Color.FromArgb(0xa8, 0x3c, 0x38) : CBoton;
        Globo(bServer, prendido ? "apagar" : "prender");
        int[] gb = TresGb(m);
        for (int i = 0; i < 3; i++) { bool si = RAM[i] == ram; bRam[i].Text = RAM_T[i] + "\n" + gb[i] + " GB"; bRam[i].BackColor = si ? mundo1 : Hueco; bRam[i].ForeColor = si ? Tinta : Suave; }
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

    int RamElegida() { return Sel() == null ? 8 : GbDe(Sel(), ram); }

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
                string motivo = S(r, "motivo") ?? ("contestó " + code), que = S(r, "confirmar");
                if (que == null || vez > 1) return motivo;
                // lo que ninguna maquina puede saber sola lo dice la persona (docs/25 §5)
                donde = S(r, "en") ?? donde;
                string aca = NombreCasa(donde);
                if (que == "ciegas")
                {
                    if (Elegir("No hay cómo preguntar", Mayuscula(motivo) + ".\n\nSi alguien jugó ahí después de esa hora y lo abrís acá, quedan dos mundos distintos.",
                               "Nadie lo abrió: abrirlo en " + aca, "No estoy seguro: no abrir") != 0) return "no lo abrí: cuando vuelva internet se arregla solo";
                    extra = ",\"a_ciegas\":true";
                }
                else
                {
                    int con = Elegir("Hay dos versiones del mundo", "Se jugó en las dos compus mientras no había internet. Elegí con cuál seguir: la otra se guarda, no se borra.",
                                     "Seguir con la de " + aca, "Seguir con la de la otra compu", "Después");
                    if (con > 1) return "hay dos versiones del mundo: falta elegir con cuál seguir";
                    string host = casa;
                    Dictionary<string, object> k = CasaDe(donde);
                    if (donde != casaId && k != null) foreach (string h in Hosts(k)) if (Escucha(h, PUERTO_CASA)) { host = h; break; }
                    Dictionary<string, object> r2 = Json(Post("http://" + host + ":" + PUERTO_CASA + "/api/relevo/" + id + "/resolver", "{\"con\":\"" + (con == 0 ? "aca" : "alla") + "\"}", 600000, out code));
                    if (code != 200 || !B(r2, "ok")) return S(r2, "motivo") ?? ("contestó " + code);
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
            f.StartPosition = FormStartPosition.CenterParent; f.BackColor = CPanel; f.ForeColor = Claro; Barra(f);
            Label l = new Label(); l.Text = texto; l.SetBounds(20, 16, 420, TextRenderer.MeasureText(texto, Font, new Size(420, 2000), TextFormatFlags.WordBreak).Height + 6); f.Controls.Add(l);
            int y = l.Bottom + 12;
            for (int i = 0; i < botones.Length; i++)
            {
                Boton b = new Boton(); b.Text = botones[i]; Plano(b); b.BackColor = i == 0 ? Verde : CBoton; b.SetBounds(20, y, 420, 40); y += 46; int k = i;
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
            Msg("Prendiendo el server de " + S(m, "nombre") + ": tarda de 1 a 3 minutos. El juego no se abre.");
            string error = PrenderPorLaCasa(id, DondeElegido());
            if (error != null) { Registro("server " + id + " no prendio: " + error); Msg("El server no prendió: " + PorQueNoPrendio(id, error)); return; }
            Dictionary<string, object> ya = MundoPorId(id);
            string en = casas.Count > 1 ? S(ya, "en") : null;
            Registro("server " + id + " prendido" + (en != null ? " en " + en : ""));
            Msg("Server de " + S(m, "nombre") + " prendido" + (en != null ? " en " + NombreCasa(en) : "") + ": ya pueden entrar. Queda prendido aunque cierres esto.");
        });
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
        if (cQuien.SelectedItem == null) { Msg("Falta tu nombre para jugar: se crea en Máquinas, en «Cuentas»."); return; }
        string quien = cQuien.Text; int gb = RamElegida();
        string nombreMal = NombreInvalido(quien);   // el caso 'Malita :3' de V1: se dice antes, no lo corta el server
        if (nombreMal != null) { Msg("El server no deja entrar a «" + quien + "»: " + nombreMal + ". Elegí otro arriba, o creá uno en Máquinas, en «Cuentas»."); return; }
        Guardar();
        if (Process.GetProcessesByName("javaw").Length > 0 &&
            MessageBox.Show("Ya hay un Minecraft abierto en esta compu. ¿Lo cierro y abro éste?", "Minecraft", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
        EnFondo(delegate
        {
            string id = S(m, "id");
            // 1. el server, por la Casa, en paralelo con la puesta al dia
            string errorServer = null;
            string donde = DondeElegido();
            Thread server = new Thread(delegate () { if (!EstaPrendido(id)) errorServer = PrenderPorLaCasa(id, donde); });
            server.Start();
            Msg("Prendiendo el server de " + S(m, "nombre") + " y poniendo al día esta compu…");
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
            if (error != null) { Registro("NO al dia " + id + ": " + error); Msg("No pude poner al día esta compu: " + error); return; }
            Registro("al dia " + id + " " + alDia.ToString("0.0") + " s");
            if (server.IsAlive) Msg("Esta compu ya está al día. Falta el server: tarda de 1 a 3 minutos…");
            server.Join();
            if (errorServer != null)
            {
                Registro("server " + id + " no prendio: " + errorServer);
                Msg("El server no prendió: " + PorQueNoPrendio(id, errorServer)); return;
            }
            Msg("Abriendo " + S(m, "nombre") + " como " + quien + "…");
            string ip = HostDe(MundoPorId(id) ?? m);   // donde quedo prendido: esta Casa o la otra
            string enLista = PonerEnLista(Path.Combine(inst, @".minecraft\servers.dat"), S(m, "nombre"), ip + ":" + I(m, "puerto", 0));
            if (enLista != null) Registro("lista de Multijugador: " + enLista);
            Process.Start(Prism(), "--launch \"" + Path.GetFileName(inst) + "\" --server " + ip + ":" + I(m, "puerto", 0) + " --profile \"" + quien + "\"");
            string mc = Path.Combine(inst, ".minecraft");
            string nombreMundo = S(m, "nombre");
            Thread fotos = new Thread(delegate () { try { OfrecerFotos(id, mc, nombreMundo); } catch (Exception e) { Registro("fotos: " + e.Message); } }); fotos.IsBackground = true; fotos.Start();
            Thread vigia = new Thread(delegate ()
            {
                string dx = null;
                vigilando = true;
                try { dx = VigilarJuego(id, mc, 600, 5000); } catch (Exception e) { Registro("vigia " + id + ": " + e.Message); }
                finally { vigilando = false; }
                if (dx == null) return;
                Msg("El juego se cerró con un error: " + dx);
                UI(delegate { WindowState = FormWindowState.Normal; Activate(); MessageBox.Show(this, "El juego se cerró con un error.\n\n" + dx, "Minecraft"); });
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
            try { dx = S(Json(Post(Url("/api/doctor/" + Uri.EscapeDataString(id)), texto, 60000, out code)), "resumen") ?? ("contestó " + code); }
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
            Msg("Preparando " + S(m, "nombre") + " en esta compu por primera vez…");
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
        // en casa, de la notebook (por el cable o el wifi, y anda sin internet: L1-27, L1-34); de lejos, de Modrinth. El que falla se le pide al otro
        bool cerca = bajar.Count > 0 && Cerca(), sinInternet = false;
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
                        string url = S(e, "url"), aca = basePack + "sha1/" + S(e, "sha1").ToLowerInvariant(), no = null; bool llego = false;
                        foreach (string de in !url.StartsWith("http") ? new string[] { basePack + url } : cerca ? new string[] { aca, url } : new string[] { url, aca })
                        {
                            if (de == url && sinInternet) continue;
                            try
                            {
                                wc.DownloadFile(de, dst + ".part");
                                if (Sha1(dst + ".part") == S(e, "sha1").ToUpperInvariant()) { llego = true; break; }
                                File.Delete(dst + ".part"); no = "SHA-1 distinto";
                            }
                            catch (WebException x) { no = x.Message; if (de == url && x.Response == null) sinInternet = true; }   // nadie contestó: no se insiste con cada mod
                        }
                        try
                        {
                            if (!llego) throw new Exception(no ?? "no hay internet y la notebook no lo tiene");
                            if (File.Exists(dst)) File.Delete(dst);
                            File.Move(dst + ".part", dst);
                            Interlocked.Increment(ref bajados);
                            if (pie == null) Msg("Bajando mods: " + bajados + " de " + bajar.Count + "…");
                            else pie("Poniendo al día esta compu: " + bajados + " de " + bajar.Count, (double)bajados / bajar.Count);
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

    // La notebook está en esta misma casa: atiende en menos de 10 ms (adentro de casa, también por ZeroTier, 1 a 5).
    bool Cerca()
    {
        for (int i = 0; i < 3; i++)
            try
            {
                Stopwatch t = Stopwatch.StartNew();
                using (System.Net.Sockets.TcpClient c = new System.Net.Sockets.TcpClient())
                    if (c.BeginConnect(casa, PUERTO_CASA, null, null).AsyncWaitHandle.WaitOne(300) && c.Connected && t.ElapsedMilliseconds < 10) return true;
            }
            catch { }
        return false;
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

    void Apagar()
    {
        Dictionary<string, object> m = Sel(); if (m == null) return;
        List<string> js = Jugadores(m);
        if (js.Count > 0 && MessageBox.Show("¿Apagar " + S(m, "nombre") + "? Está adentro " + string.Join(", ", js.ToArray()) + ": se desconecta. El mundo se guarda.", "Minecraft", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
        AccionCasa("/api/server/" + S(m, "id") + "/apagar", "Guardando y apagando…", "Apagado, con el mundo guardado.");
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
        foreach (Control k in new Control[] { bJugar, bServer, bRam[0], bRam[1], bRam[2], cMundo, cQuien }) k.Enabled = on;
        bJugar.BackColor = on ? Verde : Mezcla(Verde, .4, 0x211e2a);
        if (on) Mostrar();
    }
    void UI(MethodInvoker f) { try { if (InvokeRequired) BeginInvoke(f); else f(); } catch { } }
    string ultimoMsg = "";
    void Msg(string t) { ultimoMsg = t; UI(delegate { lMsg.Text = t; }); }
    void BorrarViejos()
    {
        foreach (string v in Directory.GetFiles(Path.GetDirectoryName(exe), Path.GetFileName(exe) + ".viejo*"))
            try { File.Delete(v); } catch { }
    }

    static int IndiceDe(ComboBox c, string t) { for (int i = 0; i < c.Items.Count; i++) if (c.Items[i].ToString() == t) return i; return -1; }
    static string S(Dictionary<string, object> d, string k) { return d != null && d.ContainsKey(k) && d[k] != null ? d[k].ToString() : null; }
    static bool B(Dictionary<string, object> d, string k) { return d != null && d.ContainsKey(k) && d[k] is bool && (bool)d[k]; }
    static long L(Dictionary<string, object> d, string k) { long v; return d != null && d.ContainsKey(k) && d[k] != null && long.TryParse(d[k].ToString(), out v) ? v : 0; }
    static int I(Dictionary<string, object> d, string k, int def) { int v; return d != null && d.ContainsKey(k) && d[k] != null && int.TryParse(d[k].ToString(), out v) ? v : def; }

    string[] Leer()
    {
        string[] r = { "", "", "normal", "auto", "si" };   // mundo, quien, memoria, donde corre, avisar cuando entran
        try { string[] l = File.ReadAllLines(ajustes); for (int i = 0; i < l.Length && i < 5; i++) r[i] = l[i]; } catch { }
        return r;
    }
    void Guardar() { if (mundos.Count > 0) try { File.WriteAllLines(ajustes, new string[] { elegido, quienVe, ram, donde, avisar ? "si" : "no" }); } catch { } }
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

    static string PostArchivo(string url, string f, out int code)
    {
        HttpWebRequest q = (HttpWebRequest)WebRequest.Create(url); q.Method = "POST"; q.Timeout = q.ReadWriteTimeout = 300000; q.Proxy = null; q.ContentType = "application/octet-stream";
        using (FileStream a = File.OpenRead(f)) { q.ContentLength = a.Length; using (Stream s = q.GetRequestStream()) a.CopyTo(s); }
        HttpWebResponse r; try { r = (HttpWebResponse)q.GetResponse(); } catch (WebException e) { r = e.Response as HttpWebResponse; if (r == null) throw; }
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

    void Abrir(string que) { try { Process.Start(que); } catch (Exception e) { Msg("No se pudo abrir " + que + ": " + e.Message); } }

    [StructLayout(LayoutKind.Sequential)]
    class MEMORYSTATUSEX { public uint dwLength = 64, dwMemoryLoad; public ulong ullTotalPhys, ullAvailPhys, ullTotalPageFile, ullAvailPageFile, ullTotalVirtual, ullAvailVirtual, ullAvailExtendedVirtual; }
    [DllImport("kernel32.dll")] static extern bool GlobalMemoryStatusEx([In, Out] MEMORYSTATUSEX m);
    static int MemoriaTotalGB() { MEMORYSTATUSEX m = new MEMORYSTATUSEX(); return GlobalMemoryStatusEx(m) ? (int)Math.Round(m.ullTotalPhys / 1073741824.0) : 8; }
}
