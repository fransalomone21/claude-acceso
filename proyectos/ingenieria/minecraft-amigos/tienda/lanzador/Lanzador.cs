// Minecraft.exe (Minecraft Casa, S3): la unica puerta de cada maquina (L0-18).
//   Vista principal (L1-30): mundo, quien juega, memoria y JUGAR. Lo demas en Avanzado, cerrado al abrir (L1-31).
//   Los mundos salen de la Casa (GET /api/mundos, docs/14-mapa.md §2): nada fijo aca.
//   JUGAR: prende el server del mundo por la Casa (POST /api/server/<id>/prender; 409 = aviso de memoria, L1-52),
//   y mientras tanto deja la instancia igual a /pack/mundo-<id>.json por SHA-1 trayendo solo lo de ESE mundo
//   (L1-26, L1-50; lo que hacia sincronizar.ps1, ahora adentro), crea la instancia si el mundo es nuevo, y abre
//   Prism directo al server.
//   Al abrirse se iguala a la version publicada en la Casa (GET /api/programa, L1-36).
// El mismo .exe en la note y en la PC: en la note la Casa es 127.0.0.1 (y la prende si esta apagada).
// Lo compila compilar.ps1 con el csc del .NET Framework que trae Windows (C# 5: sin $"" ni ?.).
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Text;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;

class Lanzador : Form
{
    const string SERVERS = @"C:\Users\frans\MinecraftServer";
    const string REPO = @"C:\Users\frans\Desktop\claude-acceso\proyectos\ingenieria\minecraft-amigos";
    const int PUERTO_CASA = 8765;
    // la note por ZeroTier (fija) y por su nombre; la red de casa es DHCP (el 2026-11-30 era .7, no .2) y MSI sólo se
    // resuelve por ZeroTier (docs/18 §5): de respaldo van las IP de casa que la Casa publicó la última vez (casa-red.txt)
    static readonly string[] CASAS = { "10.147.20.2", "MSI" };
    const int WINDOWS_GB = 3;   // lo que se le deja a Windows al calcular la memoria (idea 6 del concepto)
    const string NEOFORGE = "21.1.267";

    readonly bool enNote = Directory.Exists(SERVERS + @"\tienda");
    readonly string prismDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "PrismLauncher");
    readonly string ajustes, exe;
    string casa;   // host de la Casa que contesto
    List<Dictionary<string, object>> mundos = new List<Dictionary<string, object>>();
    readonly int totalGB = MemoriaTotalGB();

    ComboBox cMundo = new ComboBox(), cQuien = new ComboBox(), cRam = new ComboBox(), cCombo = new ComboBox();
    Label lDetalle = new Label(), lEstado = new Label(), lMsg = new Label(), lRam = new Label();
    Button bJugar = new Button(), bAvanzado = new Button(), bCrear = new Button(), bVolver = new Button(), bApagar = new Button(),
           bTienda = new Button(), bCarpeta = new Button(), bPrism = new Button();
    TextBox tNombre = new TextBox();
    Panel pAvanzado = new Panel();
    System.Windows.Forms.Timer reloj = new System.Windows.Forms.Timer();
    volatile bool ocupado;
    int altoBase;

    [STAThread] static void Main(string[] args)
    {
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
        if (enNote) { if (Escucha("127.0.0.1", PUERTO_CASA)) casa = "127.0.0.1"; }
        else foreach (string ip in Candidatas()) if (Escucha(ip, PUERTO_CASA)) { casa = ip; break; }
        try { r = casa == null ? "no encuentro la Casa" : PonerAlDia(id, mc); } catch (Exception e) { r = e.Message; }
        string linea = (r == null ? "OK" : "ERROR " + r) + " | " + t.Elapsed.TotalSeconds.ToString("0.0") + " s | " + ultimoMsg;
        try { File.WriteAllText(Path.Combine(Path.GetDirectoryName(exe), "al-dia.txt"), linea, new UTF8Encoding(false)); } catch { }
        return r == null ? 0 : 1;
    }

    // ================= el comando previo de Prism: el exe es el unico dueno (L1-03, L1-04, L1-26, L1-50)
    bool HayCasa()
    {
        if (casa != null) return true;
        if (enNote) { if (Escucha("127.0.0.1", PUERTO_CASA)) casa = "127.0.0.1"; }
        else foreach (string ip in Candidatas()) if (Escucha(ip, PUERTO_CASA)) { casa = ip; break; }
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
        if (casa == null)
        {
            if (enNote) { if (Escucha("127.0.0.1", PUERTO_CASA)) casa = "127.0.0.1"; }
            else foreach (string ip in Candidatas()) if (Escucha(ip, PUERTO_CASA)) { casa = ip; break; }
        }
        if (casa == null)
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
            try { foreach (object o in (object[])Json(Get(Url("/api/mundos"), 3000))["mundos"]) { Dictionary<string, object> x = (Dictionary<string, object>)o; if (S(x, "id") == aj[0]) m = x; } } catch { }
            if (m == null) l.Add("AVISO: el mundo de la ultima vez ('" + aj[0] + "') ya no esta: elegi otro.");
            else if (!B(m, "prendido")) l.Add("VERDE: " + S(m, "nombre") + " apagado: JUGAR lo prende");
            else if (Escucha(enNote ? "127.0.0.1" : casa, I(m, "puerto", 0))) l.Add("VERDE: el server de " + S(m, "nombre") + " contesta");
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

        Text = "Minecraft - " + (enNote ? "notebook" : "PC");
        Font = new Font("Segoe UI", 10f); FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false;
        StartPosition = FormStartPosition.CenterScreen;
        try { Icon = Icon.ExtractAssociatedIcon(exe); } catch { }

        int y = 14;
        Rotulo(this, "Mundo", y); Combo(this, cMundo, y); y += 34;
        cMundo.DrawMode = DrawMode.OwnerDrawFixed; cMundo.ItemHeight = 26; cMundo.DrawItem += DibujarMundo;
        lDetalle.SetBounds(130, y, 370, 40); lDetalle.ForeColor = Color.DimGray; Controls.Add(lDetalle); y += 44;
        Rotulo(this, "Quien juega", y); Combo(this, cQuien, y); y += 34;
        Rotulo(this, "Memoria", y); Combo(this, cRam, y); y += 38;
        lEstado.SetBounds(20, y, 480, 24); Controls.Add(lEstado); y += 28;
        bJugar.Text = "JUGAR"; bJugar.Font = new Font("Segoe UI", 14f, FontStyle.Bold); bJugar.SetBounds(20, y, 480, 50);
        bJugar.BackColor = Color.FromArgb(76, 175, 80); bJugar.ForeColor = Color.White; bJugar.FlatStyle = FlatStyle.Flat;
        Controls.Add(bJugar); y += 58;
        lMsg.SetBounds(20, y, 480, 44); lMsg.ForeColor = Color.DarkBlue; Controls.Add(lMsg); y += 48;
        bAvanzado.Text = "Avanzado  >"; bAvanzado.FlatStyle = FlatStyle.Flat; bAvanzado.SetBounds(20, y, 120, 28); Controls.Add(bAvanzado); y += 34;
        altoBase = y;

        // ---- Avanzado (L1-31): cerrado al abrir
        int a = 0;
        lRam.SetBounds(0, a, 480, 24); lRam.ForeColor = Color.DimGray; pAvanzado.Controls.Add(lRam); a += 30;
        Label l = new Label(); l.Text = "Mundo nuevo:"; l.SetBounds(0, a + 3, 110, 24); pAvanzado.Controls.Add(l);
        tNombre.SetBounds(110, a, 150, 26); pAvanzado.Controls.Add(tNombre);
        cCombo.SetBounds(266, a, 214, 28); cCombo.DropDownStyle = ComboBoxStyle.DropDownList; pAvanzado.Controls.Add(cCombo); a += 32;
        Boton(bCrear, "Crear mundo (prueba y publica, unos 5 min)", 0, a, 480); a += 38;
        Boton(bVolver, "Volver al de ayer", 0, a, 156); Boton(bApagar, "Apagar server", 162, a, 156); Boton(bTienda, "Mods de este mundo", 324, a, 156); a += 38;
        Boton(bCarpeta, "Carpeta del juego", 0, a, 156); Boton(bPrism, "Abrir Prism", 162, a, 156); a += 40;
        pAvanzado.SetBounds(20, altoBase, 480, a); pAvanzado.Visible = false; Controls.Add(pAvanzado);
        foreach (Control c in pAvanzado.Controls) c.Tag = c.Top;   // posicion base: Acomodar() corre lo de abajo del texto
        lMsg.TextChanged += delegate { Acomodar(); };
        lRam.TextChanged += delegate { Acomodar(); };
        Acomodar();

        foreach (string c in Cuentas()) cQuien.Items.Add(c);
        cMundo.SelectedIndexChanged += delegate { Mostrar(); };
        cRam.SelectedIndexChanged += delegate { Mostrar(); };
        bJugar.Click += delegate { Jugar(); };
        bAvanzado.Click += delegate
        {
            pAvanzado.Visible = !pAvanzado.Visible;
            bAvanzado.Text = pAvanzado.Visible ? "Avanzado  v" : "Avanzado  >";
            Acomodar();
        };
        bCrear.Click += delegate { Crear(); };
        bVolver.Click += delegate { Volver(); };
        bApagar.Click += delegate { Apagar(); };
        bTienda.Click += delegate { if (casa != null) AbrirTienda(); };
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
        string logo = t.Contains("vegeta") ? "vegeta" : t.Contains("conejit") ? "conejitos" : t.Contains("apretundo") ? "gatito" : null;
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
                           : "No encuentro la notebook: tiene que estar prendida, con la Casa abierta (en la note, abri Minecraft).");
                return;
            }
            if (Actualizarme()) return;
            Cargar(true);
            UI(delegate { CargarCombos(); reloj.Start(); });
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
            string abiertos = prendidos.Count == 0 ? "No hay servers prendidos." : "Servers prendidos: " + string.Join("; ", prendidos.ToArray()) + ". Si no los usas, apagalos en Avanzado.";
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
        foreach (string ip in Candidatas()) if (Escucha(ip, PUERTO_CASA)) { Registro("Casa en " + ip); return ip; }
        return null;
    }

    string RedCasa() { return Path.Combine(Path.GetDirectoryName(exe), "casa-red.txt"); }

    // ZeroTier, el nombre de la note y las IP de la red de casa que publicó la Casa la última vez que la alcancé
    IEnumerable<string> Candidatas()
    {
        List<string> dadas = new List<string>();
        foreach (string c in CASAS) foreach (string ip in Ipv4(c)) if (!dadas.Contains(ip)) { dadas.Add(ip); yield return ip; }
        string[] red = new string[0];
        try { red = File.ReadAllLines(RedCasa()); } catch { }
        foreach (string s in red) { string t = s.Trim(); if (t.Length > 0 && !dadas.Contains(t)) { dadas.Add(t); yield return t; } }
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
        if (enNote || !v.ContainsKey("red_casa") || v["red_casa"] is string) return;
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
        catch { UI(delegate { lEstado.Text = "La Casa no contesta."; lEstado.ForeColor = Color.Firebrick; }); return; }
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
                    Botones(true);
                    Msg(cQuien.Items.Count == 0 ? "No hay cuentas sin conexion en Prism: agregala en Prism (Cuentas) y volve a abrir esto." : "");
                }
            }
            Mostrar();
        });
    }

    void CargarCombos()
    {
        ThreadPool.QueueUserWorkItem(delegate
        {
            try
            {
                Dictionary<string, object> c = Json(Get(Url("/api/catalogo"), 15000));
                UI(delegate
                {
                    cCombo.Items.Clear();
                    foreach (object o in (object[])c["combos"])
                    {
                        Dictionary<string, object> k = (Dictionary<string, object>)o;
                        cCombo.Items.Add(new Item(S(k, "id"), S(k, "nombre")));
                    }
                    if (cCombo.Items.Count > 0) cCombo.SelectedIndex = 0;
                });
            }
            catch { }
        });
    }

    class Item { public string Id, Texto; public Item(string i, string t) { Id = i; Texto = t; } public override string ToString() { return Texto; } }

    Dictionary<string, object> Sel() { int i = cMundo.SelectedIndex; return i >= 0 && i < mundos.Count ? mundos[i] : null; }

    void Mostrar()
    {
        Dictionary<string, object> m = Sel();
        if (m == null) return;
        lDetalle.Text = S(m, "concepto") + (S(m, "estado") == "congelado" ? " (congelado: se juega como esta)" : "");
        if (cRam.Tag as string != S(m, "id")) Opciones(cRam.SelectedItem == null ? Leer()[2] : ((Item)cRam.SelectedItem).Id);
        bool prendido = B(m, "prendido");
        List<string> js = new List<string>();
        if (m.ContainsKey("jugadores") && m["jugadores"] is object[]) foreach (object o in (object[])m["jugadores"]) js.Add(o.ToString());
        lEstado.Text = prendido ? "Server PRENDIDO" + (js.Count > 0 ? " - adentro: " + string.Join(", ", js.ToArray()) : " - nadie adentro")
                                : "Server apagado: se prende solo al tocar JUGAR";
        lEstado.ForeColor = prendido ? Color.DarkGreen : Color.DimGray;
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
            Thread server = new Thread(delegate ()
            {
                if (EstaPrendido(id)) return;
                try
                {
                    int code; string cuerpo = Post(Url("/api/server/" + id + "/prender"), "{}", 330000, out code);
                    Dictionary<string, object> r = Json(cuerpo);
                    if (code != 200 || !B(r, "ok")) errorServer = S(r, "motivo") ?? ("la Casa contesto " + code);
                }
                catch (Exception e) { errorServer = e.Message; }
            });
            server.Start();
            Msg("Prendiendo el server de " + S(m, "nombre") + " y poniendo al dia esta maquina...");
            // 2. Prism cerrado antes de tocar la instancia (al cerrarse pisa instance.cfg)
            foreach (Process p in Process.GetProcessesByName("javaw")) try { p.CloseMainWindow(); p.WaitForExit(10000); if (!p.HasExited) p.Kill(); } catch { }
            foreach (Process p in Process.GetProcessesByName("prismlauncher")) try { p.Kill(); p.WaitForExit(5000); } catch { }
            Stopwatch reloj = Stopwatch.StartNew();
            string inst = Instancia(m);
            string error = PrepararInstancia(m, inst, gb);
            if (error == null && (S(m, "estado") == "vivo" || B(m, "lista"))) error = PonerAlDia(id, Path.Combine(inst, ".minecraft"));
            double alDia = reloj.Elapsed.TotalSeconds;
            if (error != null) { Registro("NO al dia " + id + ": " + error); Msg("No se pudo poner al dia: " + error); return; }
            Registro("al dia " + id + " " + alDia.ToString("0.0") + " s");
            if (server.IsAlive) Msg("Al dia en " + alDia.ToString("0") + " s. Esperando el server (tarda 1 a 3 minutos)...");
            server.Join();
            if (errorServer != null)
            {
                // el Doctor v1 (doctor.py en la Casa): el mod que lo trabo, en una linea
                string dx = null;
                try { dx = S(Json(Get(Url("/api/doctor/" + Uri.EscapeDataString(id)), 60000)), "resumen"); } catch { }
                Registro("server " + id + " no prendio: " + errorServer + (dx != null ? " | doctor: " + dx : ""));
                Msg("El server no prendio" + (dx != null ? ": " + dx : ": " + errorServer)); return;
            }
            Msg("Abriendo " + S(m, "nombre") + " como " + quien + "... (al dia en " + alDia.ToString("0") + " s)");
            string ip = enNote ? "127.0.0.1" : casa;
            Process.Start(Prism(), "--launch \"" + Path.GetFileName(inst) + "\" --server " + ip + ":" + I(m, "puerto", 0) + " --profile \"" + quien + "\"");
            string mc = Path.Combine(inst, ".minecraft");
            Thread vigia = new Thread(delegate ()
            {
                string dx = null;
                try { dx = VigilarJuego(id, mc, 600, 5000); } catch (Exception e) { Registro("vigia " + id + ": " + e.Message); }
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
        if (enNote) { if (Escucha("127.0.0.1", PUERTO_CASA)) casa = "127.0.0.1"; }
        else foreach (string ip in Candidatas()) if (Escucha(ip, PUERTO_CASA)) { casa = ip; break; }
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
    string PonerAlDia(string id, string mc)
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
                            Msg("Bajando mods: " + bajados + " de " + bajar.Count + "...");
                        }
                        catch (Exception x) { lock (mal) mal.Add(S(e, "archivo") + " (" + x.Message + ")"); }
                    }
                }
            });
            hilos[h].Start();
        }
        foreach (Thread h in hilos) h.Join();
        cache.Guardar();
        if (!soloEstilo) Prender(mc, lista, extras);
        Registro("pack " + S(lista, "nombre") + ": " + quiero.Count + " mods, " + extras.Count + " shaders/texturas, " + bajados + " bajados, " + movidos + " apartados");
        return mal.Count > 0 ? "faltan " + mal.Count + ": " + string.Join(" | ", mal.ToArray()) : null;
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
        foreach (Dictionary<string, object> e in extras) if (S(e, "tipo") == "resourcepack" && !prendidos.Contains(S(e, "archivo"))) nuevos.Add(S(e, "archivo"));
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
    void Crear()
    {
        string nombre = tNombre.Text.Trim();
        if (nombre == "" || cCombo.SelectedItem == null) { Msg("Pone el nombre del mundo y elegi con que combo arranca."); return; }
        string combo = ((Item)cCombo.SelectedItem).Id;
        if (MessageBox.Show("Crear el mundo \"" + nombre + "\" con el combo " + cCombo.Text + "? La Casa lo prueba (server y cliente) y lo publica: unos 5 minutos.", "Minecraft", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
        EnFondo(delegate
        {
            JavaScriptSerializer js = new JavaScriptSerializer();
            Dictionary<string, object> p = new Dictionary<string, object>();
            p["nuevo"] = true; p["nombre"] = nombre; p["combo"] = combo;
            int code; string cuerpo = Post(Url("/api/armar"), js.Serialize(p), 15000, out code);
            if (code != 202) { Msg("La Casa no lo empezo: " + (S(Json(cuerpo), "error") ?? cuerpo)); return; }
            Dictionary<string, object> r = Esperar("Creando " + nombre);
            if (r == null || !B(r, "ok")) { Msg("No se creo: " + (r == null ? "sin respuesta" : S(r, "motivo"))); return; }
            string id = S(r, "mundo");
            Guardar(id);
            Cargar(true);
            Msg("Listo: " + nombre + " creado y probado. Elegilo y toca JUGAR.");
        });
    }

    Dictionary<string, object> Esperar(string que)
    {
        DateTime t0 = DateTime.Now;
        while ((DateTime.Now - t0).TotalMinutes < 20)
        {
            Thread.Sleep(3000);
            Dictionary<string, object> e;
            try { e = Json(Get(Url("/api/estado"), 8000)); } catch { continue; }
            if (e.ContainsKey("resultado") && e["resultado"] != null) return (Dictionary<string, object>)e["resultado"];
            object[] log = e.ContainsKey("log") ? e["log"] as object[] : null;
            string ultimo = log != null && log.Length > 0 ? log[log.Length - 1].ToString() : "";
            Msg(que + " (" + (int)(DateTime.Now - t0).TotalSeconds + " s): " + ultimo);
        }
        return null;
    }

    void Volver()
    {
        Dictionary<string, object> m = Sel(); if (m == null) return;
        if (MessageBox.Show("Volver " + S(m, "nombre") + " al de ayer? El mundo y los mods quedan como antes del ultimo cambio de mods (lo de ahora se aparta, no se borra).", "Minecraft", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
        AccionCasa("/api/mundos/" + S(m, "id") + "/volver", "Volviendo al de ayer...", S(m, "nombre") + " volvio al de ayer.");
    }

    void Apagar()
    {
        Dictionary<string, object> m = Sel(); if (m == null) return;
        if (MessageBox.Show("Apagar el server de " + S(m, "nombre") + "? Guarda el mundo y saca a todos.", "Minecraft", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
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
        foreach (Control c in Controls) if (c is Button || c is ComboBox) c.Enabled = on;
        foreach (Control c in pAvanzado.Controls) if (c is Button || c is ComboBox || c is TextBox) c.Enabled = on;
        bAvanzado.Enabled = true;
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
        ClientSize = new Size(520, pAvanzado.Visible ? pAvanzado.Bottom + 10 : y + 4);
    }

    void Boton(Button b, string t, int x, int y, int w) { b.Text = t; b.SetBounds(x, y, w, 34); pAvanzado.Controls.Add(b); }
    static int IndiceDe(ComboBox c, string t) { for (int i = 0; i < c.Items.Count; i++) if (c.Items[i].ToString() == t) return i; return -1; }
    static string S(Dictionary<string, object> d, string k) { return d != null && d.ContainsKey(k) && d[k] != null ? d[k].ToString() : null; }
    static bool B(Dictionary<string, object> d, string k) { return d != null && d.ContainsKey(k) && d[k] is bool && (bool)d[k]; }
    static int I(Dictionary<string, object> d, string k, int def) { int v; return d != null && d.ContainsKey(k) && d[k] != null && int.TryParse(d[k].ToString(), out v) ? v : def; }

    string[] Leer()
    {
        string[] r = { "", "", "normal" };
        try { string[] l = File.ReadAllLines(ajustes); for (int i = 0; i < l.Length && i < 3; i++) r[i] = l[i]; } catch { }
        return r;
    }
    void Guardar() { Dictionary<string, object> m = Sel(); Guardar(m != null ? S(m, "id") : ""); }
    void Guardar(string id)
    {
        string q = "", r = "normal";
        try { q = (string)Invoke((Func<string>)delegate { return cQuien.Text; }); r = (string)Invoke((Func<string>)delegate { return cRam.SelectedItem == null ? "normal" : ((Item)cRam.SelectedItem).Id; }); } catch { }
        try { File.WriteAllLines(ajustes, new string[] { id, q, r }); } catch { }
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

    // La tienda como ventana propia del programa (Edge en modo app: sin pestanas ni barra), con el mundo elegido ya puesto.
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
