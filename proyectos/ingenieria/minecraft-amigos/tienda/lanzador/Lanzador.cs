// Minecraft.exe: elegir mundo y quien juega, ver si el server esta prendido y quien esta adentro, y entrar.
// El mismo .exe en la note y en la PC: se da cuenta solo de en cual esta (la note tiene MinecraftServer).
// Lo compila compilar.ps1 con el csc del .NET Framework que trae Windows (C# 5: sin $"" ni ?.).
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net.Sockets;
using System.Text;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Forms;

class Mundo
{
    public string Version, Nombre, Detalle, Instancia, ServerDir, Arranque, Tienda, Combo; public int Puerto;
    // combo: la combinacion de la tienda que sirve este mundo (nivel mundo-<combo>); null = server de un solo mundo
    public Mundo(string v, string n, string d, string i, int p, string sd, string a, string t, string combo)
    { Version = v; Nombre = n; Detalle = d; Instancia = i; Puerto = p; ServerDir = sd; Arranque = a; Tienda = t; Combo = combo; }
    public override string ToString() { return Nombre; }
}

class Lanzador : Form
{
    const string SERVERS = @"C:\Users\frans\MinecraftServer";
    const string REPO = @"C:\Users\frans\Desktop\claude-acceso\proyectos\ingenieria\minecraft-amigos";
    static readonly string[] IPS_NOTE = { "192.168.1.2", "10.147.20.2" };   // red de casa, ZeroTier
    readonly bool enNote = Directory.Exists(SERVERS);
    readonly string prismDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "PrismLauncher");
    readonly string ajustes;
    readonly List<Mundo> mundos = new List<Mundo>();
    ComboBox cVersion = new ComboBox(), cMundo = new ComboBox(), cQuien = new ComboBox();
    Label lDetalle = new Label(), lEstado = new Label(), lMsg = new Label();
    Button bJugar = new Button(), bPrender = new Button(), bApagar = new Button(), bRespaldo = new Button(),
           bTienda = new Button(), bCarpeta = new Button(), bPrism = new Button();
    System.Windows.Forms.Timer reloj = new System.Windows.Forms.Timer();
    volatile bool ocupado;
    string ipServer;   // donde contesto el server la ultima vez

    [STAThread] static void Main() { Application.EnableVisualStyles(); Application.Run(new Lanzador()); }

    Lanzador()
    {
        ajustes = Path.Combine(Path.GetDirectoryName(Application.ExecutablePath), "lanzador.ini");
        mundos.Add(new Mundo("1.21.4", "Vegeta (el mundo con Agus)", "Fabric 1.21.4, 148 mods. El server vive en la notebook.",
            "Nuevo 1.21.4", 25566, SERVERS + @"\agus-1.21.4", SERVERS + @"\agus-1.21.4\start.bat", "8766", null));
        mundos.Add(new Mundo("1.21.1", "Apretundo", "NeoForge 1.21.1, el combo Todo de la tienda (con espacio). Tarda unos 3 minutos en abrir.",
            "Tienda 1.21.1", 25568, SERVERS + @"\tienda\server", REPO + @"\tienda\iniciar-server-tienda.bat", "8765", "todo"));
        mundos.Add(new Mundo("1.21.1", "Mundo conejito", "NeoForge 1.21.1, granja, bichos, conejos y espacio. Tiene su propio server.",
            "Conejito 1.21.1", 25570, SERVERS + @"\tienda\server-conejito", REPO + @"\tienda\iniciar-server-conejito.bat", "8765", null));

        Text = "Minecraft - " + (enNote ? "notebook" : "PC");
        Font = new Font("Segoe UI", 10f); FormBorderStyle = FormBorderStyle.FixedSingle; MaximizeBox = false;
        ClientSize = new Size(520, 434); StartPosition = FormStartPosition.CenterScreen;
        try { Icon = Icon.ExtractAssociatedIcon(Prism()); } catch { }

        int y = 14;
        Rotulo("Version", y); cVersion.SetBounds(130, y, 370, 28); cVersion.DropDownStyle = ComboBoxStyle.DropDownList; Controls.Add(cVersion); y += 34;
        Rotulo("Mundo", y); cMundo.SetBounds(130, y, 370, 28); cMundo.DropDownStyle = ComboBoxStyle.DropDownList; Controls.Add(cMundo); y += 34;
        lDetalle.SetBounds(130, y, 370, 40); lDetalle.ForeColor = Color.DimGray; Controls.Add(lDetalle); y += 44;
        Rotulo("Quien juega", y); cQuien.SetBounds(130, y, 370, 28); cQuien.DropDownStyle = ComboBoxStyle.DropDownList; Controls.Add(cQuien); y += 38;
        Rotulo("Server", y); lEstado.SetBounds(130, y, 370, 44); Controls.Add(lEstado); y += 50;
        bJugar.Text = "JUGAR"; bJugar.Font = new Font("Segoe UI", 14f, FontStyle.Bold); bJugar.SetBounds(20, y, 480, 50);
        bJugar.BackColor = Color.FromArgb(76, 175, 80); bJugar.ForeColor = Color.White; bJugar.FlatStyle = FlatStyle.Flat;
        Controls.Add(bJugar); y += 60;
        Boton(bPrender, "Prender server", 20, y); Boton(bApagar, "Apagar server", 182, y); Boton(bRespaldo, "Respaldar mundo", 344, y); y += 40;
        Boton(bTienda, "Tienda de mods", 20, y); Boton(bCarpeta, "Carpeta del juego", 182, y); Boton(bPrism, "Abrir Prism", 344, y); y += 44;
        lMsg.SetBounds(20, y, 480, 44); lMsg.ForeColor = Color.DarkBlue; Controls.Add(lMsg);

        if (!enNote) { bPrender.Enabled = false; bApagar.Enabled = false; bRespaldo.Enabled = false; }

        foreach (Mundo m in mundos) if (!cVersion.Items.Contains(m.Version)) cVersion.Items.Add(m.Version);
        foreach (string c in Cuentas()) cQuien.Items.Add(c);
        string[] ult = Leer();
        Mundo previo = mundos.Find(delegate(Mundo x) { return x.Nombre == ult[0]; }) ?? mundos[0];
        cVersion.SelectedItem = previo.Version; Listar(); cMundo.SelectedItem = previo;
        int iq = IndiceDe(cQuien, ult[1]);
        if (iq < 0) iq = IndiceDe(cQuien, enNote ? "fran" : "deadshot1234");   // PC: Agus por defecto (Fran, 2026-11-29)
        if (cQuien.Items.Count > 0) cQuien.SelectedIndex = Math.Max(0, iq);
        else lMsg.Text = "No hay cuentas sin conexion en Prism: agregala en Prism (Cuentas) y volve a abrir esto.";

        cVersion.SelectedIndexChanged += delegate { Listar(); };
        cMundo.SelectedIndexChanged += delegate { lDetalle.Text = Sel().Detalle; Refrescar(); };
        lDetalle.Text = Sel().Detalle;
        bJugar.Click += delegate { Jugar(); };
        bPrender.Click += delegate { EnFondo(delegate { PrenderYEsperar(); }); };
        bApagar.Click += delegate { Apagar(); };
        bRespaldo.Click += delegate { Respaldar(); };
        bTienda.Click += delegate { Abrir("http://" + (enNote ? "127.0.0.1" : IPS_NOTE[1]) + ":" + Sel().Tienda); };
        bCarpeta.Click += delegate { Abrir(Path.Combine(prismDir, @"instances\" + Sel().Instancia + @"\.minecraft")); };
        bPrism.Click += delegate { Abrir(Prism()); };
        reloj.Interval = 5000; reloj.Tick += delegate { Refrescar(); }; reloj.Start();
        Refrescar();
    }

    void Listar() { cMundo.Items.Clear(); foreach (Mundo m in mundos) if (m.Version == cVersion.Text) cMundo.Items.Add(m); cMundo.SelectedIndex = 0; }
    void Rotulo(string t, int y) { Label l = new Label(); l.Text = t; l.SetBounds(20, y + 3, 110, 24); Controls.Add(l); }
    void Boton(Button b, string t, int x, int y) { b.Text = t; b.SetBounds(x, y, 156, 34); Controls.Add(b); }
    Mundo Sel() { return (Mundo)cMundo.SelectedItem; }
    static int IndiceDe(ComboBox c, string t) { for (int i = 0; i < c.Items.Count; i++) if (c.Items[i].ToString() == t) return i; return -1; }
    void Msg(string t) { if (InvokeRequired) BeginInvoke((Action)delegate { lMsg.Text = t; }); else lMsg.Text = t; }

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
            var js = new JavaScriptSerializer();
            var raiz = (Dictionary<string, object>)js.DeserializeObject(File.ReadAllText(Path.Combine(prismDir, "accounts.json")));
            foreach (object o in (object[])raiz["accounts"])
            {
                var a = (Dictionary<string, object>)o;
                if (!a.ContainsKey("profile")) continue;
                var p = (Dictionary<string, object>)a["profile"];
                if (p.ContainsKey("name") && p["name"] != null && p["name"].ToString() != "") r.Add(p["name"].ToString());
            }
        }
        catch { }
        return r;
    }

    string[] Leer() { try { string[] l = File.ReadAllLines(ajustes); if (l.Length >= 2) return l; } catch { } return new string[] { "", "" }; }
    void Guardar() { try { File.WriteAllLines(ajustes, new string[] { Sel().Nombre, cQuien.Text }); } catch { } }

    // ---- estado del server: Server List Ping (lo mismo que muestra la lista de servers del juego)
    void Refrescar()
    {
        if (ocupado) return;
        Mundo m = Sel();
        ThreadPool.QueueUserWorkItem(delegate
        {
            string t = "apagado"; ipServer = null;
            foreach (string ip in (enNote ? new string[] { "127.0.0.1" } : IPS_NOTE))
            {
                string motd; string r = Ping(ip, m.Puerto, out motd);
                if (r != null) { t = (EsEste(m, motd) ? "PRENDIDO - " : "Prendido con OTRO mundo - ") + r; ipServer = ip; break; }
            }
            if (!enNote && ipServer == null) t = "apagado (o la notebook apagada / sin ZeroTier). Se prende desde la notebook.";
            BeginInvoke((Action)delegate { if (Sel() == m) { lEstado.Text = t; lEstado.ForeColor = ipServer != null ? Color.DarkGreen : Color.Firebrick; } });
        });
    }

    static bool EsEste(Mundo m, string motd) { return m.Combo == null || motd.Contains("mundo-" + m.Combo + "\""); }

    static string Ping(string host, int port, out string motd)
    {
        motd = "";
        try
        {
            using (TcpClient c = new TcpClient())
            {
                IAsyncResult ar = c.BeginConnect(host, port, null, null);
                if (!ar.AsyncWaitHandle.WaitOne(1500)) return null;
                c.EndConnect(ar);
                NetworkStream s = c.GetStream(); s.ReadTimeout = 3000;
                MemoryStream b = new MemoryStream();
                VarInt(b, 0); VarInt(b, 769); byte[] h = Encoding.UTF8.GetBytes(host); VarInt(b, h.Length); b.Write(h, 0, h.Length);
                b.WriteByte((byte)(port >> 8)); b.WriteByte((byte)port); VarInt(b, 1);
                Enviar(s, b.ToArray()); Enviar(s, new byte[] { 0 });
                LeerVarInt(s); LeerVarInt(s); int n = LeerVarInt(s);
                byte[] buf = new byte[n]; int lei = 0; while (lei < n) { int k = s.Read(buf, lei, n - lei); if (k <= 0) break; lei += k; }
                var js = new JavaScriptSerializer(); js.MaxJsonLength = int.MaxValue;
                var d = (Dictionary<string, object>)js.DeserializeObject(Encoding.UTF8.GetString(buf, 0, lei));
                if (d.ContainsKey("description")) motd = js.Serialize(d["description"]);
                var pl = (Dictionary<string, object>)d["players"];
                string t = pl["online"] + " de " + pl["max"] + " adentro";
                if (pl.ContainsKey("sample"))
                {
                    List<string> ns = new List<string>();
                    foreach (object o in (object[])pl["sample"]) ns.Add(((Dictionary<string, object>)o)["name"].ToString());
                    if (ns.Count > 0) t += ": " + string.Join(", ", ns.ToArray());
                }
                return t;
            }
        }
        catch { return null; }
    }
    static void VarInt(Stream s, int v) { do { byte t = (byte)(v & 0x7F); v = (int)((uint)v >> 7); if (v != 0) t |= 0x80; s.WriteByte(t); } while (v != 0); }
    static int LeerVarInt(Stream s) { int r = 0, i = 0; while (true) { int b = s.ReadByte(); if (b < 0) throw new IOException(); r |= (b & 0x7F) << (7 * i++); if ((b & 0x80) == 0) return r; if (i > 5) throw new IOException(); } }
    static void Enviar(Stream s, byte[] p) { MemoryStream m = new MemoryStream(); VarInt(m, p.Length); m.Write(p, 0, p.Length); byte[] a = m.ToArray(); s.Write(a, 0, a.Length); }

    static bool Escucha(string ip, int port)
    {
        try { using (TcpClient c = new TcpClient()) { IAsyncResult ar = c.BeginConnect(ip, port, null, null); if (!ar.AsyncWaitHandle.WaitOne(1500)) return false; c.EndConnect(ar); return true; } }
        catch { return false; }
    }

    // ---- acciones
    void EnFondo(ThreadStart t)
    {
        if (ocupado) return;
        ocupado = true; Botones(false);
        new Thread(delegate () { try { t(); } catch (Exception e) { Msg("Error: " + e.Message); } finally { ocupado = false; BeginInvoke((Action)delegate { Botones(true); Refrescar(); }); } }).Start();
    }
    void Botones(bool on) { foreach (Control c in Controls) if (c is Button || c is ComboBox) c.Enabled = on; if (on && !enNote) { bPrender.Enabled = bApagar.Enabled = bRespaldo.Enabled = false; } }

    bool PrenderYEsperar()
    {
        Mundo m = Sel();
        if (m.Combo != null)
        {
            string motd; string r = Ping("127.0.0.1", m.Puerto, out motd);
            if (r != null && !EsEste(m, motd))
            {
                if (!r.StartsWith("0 de") && MessageBox.Show("Esta prendido otro mundo (" + r + "). Apagarlo y prender " + m.Nombre + "?", "Minecraft", MessageBoxButtons.YesNo) != DialogResult.Yes) return false;
                if (!Parar(m.Puerto)) return false;
            }
            Msg("Preparando los mods de " + m.Nombre + "...");
            if (Salida("python", "\"" + REPO + "\\tienda\\armar.py\" --activar " + m.Combo) != 0) { Msg("No se pudo publicar el pack de " + m.Nombre + "."); return false; }
        }
        if (m.Tienda == "8765")
        {
            if (!Escucha("127.0.0.1", 8765))
            {
                ProcessStartInfo t = new ProcessStartInfo("python", "\"" + REPO + "\\tienda\\tienda.py\""); t.WindowStyle = ProcessWindowStyle.Minimized; Process.Start(t);
                Thread.Sleep(3000);
            }
        }
        if (Escucha("127.0.0.1", m.Puerto)) { Msg("El server ya estaba prendido."); return true; }
        Msg("Prendiendo el server de " + m.Nombre + "... (tarda 1 a 3 minutos)");
        ProcessStartInfo si = new ProcessStartInfo(m.Arranque); si.WorkingDirectory = Path.GetDirectoryName(m.Arranque);
        si.WindowStyle = ProcessWindowStyle.Hidden; si.UseShellExecute = true;
        Process.Start(si);
        DateTime hasta = DateTime.Now.AddMinutes(8); int s = 0;
        while (DateTime.Now < hasta)
        {
            if (Escucha("127.0.0.1", m.Puerto)) { Msg("Server prendido (" + s + " s)."); return true; }
            Thread.Sleep(5000); s += 5; Msg("Prendiendo el server... " + s + " s");
        }
        Msg("El server no prendio en 8 minutos. Mira el log en " + m.ServerDir + @"\logs\latest.log");
        return false;
    }

    void Jugar()
    {
        if (cQuien.SelectedItem == null) { Msg("Elegi quien juega (si no hay nadie, agregalo en Prism > Cuentas)."); return; }
        Guardar();
        Mundo m = Sel(); string quien = cQuien.Text;
        if (Process.GetProcessesByName("javaw").Length > 0 &&
            MessageBox.Show("Ya hay un Minecraft abierto en esta maquina. Cerrarlo y abrir el nuevo?", "Minecraft", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
        EnFondo(delegate
        {
            string ip;
            if (enNote) { if (!PrenderYEsperar()) return; ip = "127.0.0.1"; }
            else
            {
                ip = null; string motd = ""; foreach (string i in IPS_NOTE) if (Ping(i, m.Puerto, out motd) != null) { ip = i; break; }
                if (ip != null && !EsEste(m, motd)) { Msg("La notebook tiene prendido otro mundo: alla elegi " + m.Nombre + " y toca JUGAR, y despues aca."); return; }
                if (ip == null) { Msg("El server esta apagado: en la notebook, abri este mismo programa y toca JUGAR (o Prender server). Despues aca de nuevo."); return; }
            }
            foreach (Process p in Process.GetProcessesByName("javaw")) try { p.CloseMainWindow(); p.WaitForExit(10000); if (!p.HasExited) p.Kill(); } catch { }
            foreach (Process p in Process.GetProcessesByName("prismlauncher")) try { p.Kill(); p.WaitForExit(5000); } catch { }
            Thread.Sleep(1000);
            Msg("Abriendo " + m.Nombre + " como " + quien + "... (Prism se pone al dia y entra solo al mundo)");
            Process.Start(Prism(), "--launch \"" + m.Instancia + "\" --server " + ip + ":" + m.Puerto + " --profile \"" + quien + "\"");
        });
    }

    int PidServer(int port)
    {
        string o = Correr("powershell", "-NoProfile -Command \"(Get-NetTCPConnection -LocalPort " + port + " -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1).OwningProcess\"");
        int pid; return int.TryParse(o.Trim(), out pid) ? pid : 0;
    }

    void Apagar()
    {
        Mundo m = Sel();
        if (MessageBox.Show("Apagar el server de " + m.Nombre + "? Guarda el mundo y saca a todos.", "Minecraft", MessageBoxButtons.YesNo) != DialogResult.Yes) return;
        EnFondo(delegate { Parar(m.Puerto); });
    }

    bool Parar(int port)
    {
        int pid = PidServer(port);
        if (pid == 0) { Msg("El server ya estaba apagado."); return true; }
        Msg("Guardando y apagando...");
        Correr("powershell", "-NoProfile -ExecutionPolicy Bypass -File \"" + REPO + "\\herramientas\\escribir-en-consola.ps1\" -Proceso " + pid + " -Texto stop");
        for (int i = 0; i < 60; i++)
        {
            try { Process.GetProcessById(pid); } catch { Msg("Server apagado, mundo guardado."); return true; }
            Thread.Sleep(2000);
        }
        Msg("El server no termino de apagarse en 2 minutos: NO lo cierres a la fuerza (se pierde lo no guardado). Avisale a Claude.");
        return false;
    }

    static int Salida(string exe, string args)
    {
        ProcessStartInfo si = new ProcessStartInfo(exe, args); si.UseShellExecute = false; si.CreateNoWindow = true;
        using (Process p = Process.Start(si)) { p.WaitForExit(); return p.ExitCode; }
    }

    void Respaldar()
    {
        Mundo m = Sel();
        EnFondo(delegate
        {
            if (Escucha("127.0.0.1", m.Puerto)) { Msg("Primero apaga el server (boton Apagar server): un mundo prendido se copia a medias."); return; }
            string nivel = m.Combo == null ? "world" : "mundo-" + m.Combo;
            if (m.Combo == null) try { foreach (string l in File.ReadAllLines(Path.Combine(m.ServerDir, "server.properties"))) if (l.StartsWith("level-name=")) nivel = l.Substring(11); } catch { }
            string origen = Path.Combine(m.ServerDir, nivel);
            string destino = Path.Combine(SERVERS, @"respaldos\" + Path.GetFileName(m.ServerDir) + "-" + nivel + "-" + DateTime.Now.ToString("yyyy-MM-dd-HHmm"));
            Msg("Copiando el mundo a " + destino + " ...");
            Correr("robocopy", "\"" + origen + "\" \"" + destino + "\" /E /R:1 /W:1 /XF session.lock /NFL /NDL /NJH /NJS /NP");
            Msg(Directory.Exists(destino) ? "Respaldo listo: " + destino : "No se pudo copiar el mundo.");
        });
    }

    static string Correr(string exe, string args)
    {
        ProcessStartInfo si = new ProcessStartInfo(exe, args); si.UseShellExecute = false; si.CreateNoWindow = true; si.RedirectStandardOutput = true;
        using (Process p = Process.Start(si)) { string o = p.StandardOutput.ReadToEnd(); p.WaitForExit(); return o; }
    }
    void Abrir(string que) { try { Process.Start(que); } catch (Exception e) { Msg("No se pudo abrir " + que + ": " + e.Message); } }
}
