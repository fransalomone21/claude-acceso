"""La ventana nueva en Lanzador.cs: cinco pestanas, un solo selector de mundo, la mitad de Jugar con los colores del mundo."""
import re, sys
F = sys.argv[1]
t = open(F, encoding="utf-8-sig", newline="").read()
nl = "\r\n" if "\r\n" in t else "\n"
t = t.replace("\r\n", "\n")


def c(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:110])
    t = t.replace(a, b)


def bloque(desde, hasta, nuevo):   # desde (incluido) hasta (sin incluir)
    global t
    assert t.count(desde) == 1, (t.count(desde), desde)
    i = t.index(desde); j = t.index(hasta, i + 1)
    t = t[:i] + nuevo + t[j:]


bloque("//   Tres pestanas:", "//   Puede haber dos Casas", """//   Cinco pestanas: Jugar, Mundo, Mods, Estilo y Maquinas (docs/28). Arriba, para todas, el mundo y quien juega. Las paginas son de
//   la Casa y van adentro de esta ventana (WebView2, L1-60); la mitad izquierda de Jugar la dibuja este programa y anda aunque no
//   haya pagina: el server (prender y apagar sin abrir el juego: L1-53, L1-54), la memoria del juego y JUGAR.
//   Lo de esta maquina (opciones, shader, texturas, skins, fotos) lo lee y lo escribe este programa, que la pagina llama por
//   mensajes (DeAjustes). Los textos de los globitos y los colores de cada mundo van adentro: web/opciones.json y web/caras.js.
""")
bloque("    ComboBox cMundo = new ComboBox(), cQuien", "    System.Windows.Forms.Timer reloj", """    ComboBox cMundo = new ComboBox(), cQuien = new ComboBox();
    Label lNombre = new Label(), lEstado = new Label(), lMsg = new Label(), lRam = new Label(), lAlDia = new Label();
    Panel pCab = new Panel(), pJugar = new Panel(), riel = new Panel(), barra = new Panel();
    Button bJugar = new Button(), bServer = new Button();
    Button[] bRam = { new Button(), new Button(), new Button() };
    static readonly string[] RAM = { "liviano", "normal", "fondo" }, RAM_T = { "Liviano", "Normal", "A fondo" };
    static readonly string[] PESTANAS = { "jugar", "Jugar", "mundo", "Mundo", "mods", "Mods", "estilo", "Estilo", "maquinas", "Máquinas" };
    readonly List<Button> tabs = new List<Button>();
    PaginaMods pMods;
    string vista = "jugar", ram = "normal", donde = "auto", quienVe = "";
    volatile bool avisar = true, llenando; bool sinPagina, duenio;
    const int ALTO_CAB = 58, ANCHO_JUGAR = 372;
""")
c("    volatile bool ocupado;\n    int altoBase;\n", "    volatile bool ocupado;\n")

bloque('        Text = "Minecraft Casa";\n', "    // ================= arranque: la Casa, la version del programa, los mundos\n", '''        Text = "Minecraft Casa";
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

    static string Adentro(string recurso) { byte[] b = Recurso(recurso); return b == null ? "" : Encoding.UTF8.GetString(b).TrimStart('\\uFEFF'); }

    string CaraDe(Dictionary<string, object> m)   // la misma regla que caraDe() de web/caras.js
    {
        if (caras == null)
        {
            caras = new Dictionary<string, Color[]>();
            foreach (System.Text.RegularExpressions.Match x in System.Text.RegularExpressions.Regex.Matches(Adentro("caras.js"), @"(\\w+): \\{ t: '[^']+', mundo: '(#\\w{6})', mundo2: '(#\\w{6})' \\}"))
                caras[x.Groups[1].Value] = new Color[] { ColorTranslator.FromHtml(x.Groups[2].Value), ColorTranslator.FromHtml(x.Groups[3].Value) };
        }
        string i = S(m, "icono"), n = (S(m, "id") + " " + S(m, "nombre")).ToLowerInvariant();
        return i != null && caras.ContainsKey(i) ? i : n.Contains("conejit") ? "conejitos" : n.Contains("apretundo") ? "gatito" : n.Contains("vegeta") ? "vegeta" : "granja";
    }

    void Pintar()
    {
        Color[] par; if (Sel() != null && (CaraDe(Sel()) ?? "") != "" && caras.TryGetValue(CaraDe(Sel()), out par)) { mundo1 = par[0]; mundo2 = par[1]; }
        BackColor = Fondo; pCab.BackColor = Hueco; pJugar.BackColor = CPanel; riel.BackColor = Hueco; barra.BackColor = mundo1;
        foreach (ComboBox k in new ComboBox[] { cMundo, cQuien }) { k.BackColor = CPanel; k.ForeColor = Claro; k.Invalidate(); }
        lEstado.ForeColor = lAlDia.ForeColor = Suave; lMsg.ForeColor = Claro; lNombre.ForeColor = Claro;
        Marcar();
    }

    void Plano(Button b)
    {
        b.FlatStyle = FlatStyle.Flat; b.FlatAppearance.BorderSize = 0; b.ForeColor = Claro; b.Cursor = Cursors.Hand; b.Font = new Font("Segoe UI Semibold", 15f, GraphicsUnit.Pixel);
        b.Paint += delegate (object s, PaintEventArgs e) { if (b.Focused && teclado) using (Pen p = new Pen(Oro, 3)) e.Graphics.DrawRectangle(p, 2, 2, b.Width - 5, b.Height - 5); };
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

''')

# ---- los textos que se ven, en criollo y con acentos
for a, b in (
    ('Msg(enNote ? "No pude prender la Casa (tienda.py). Mira que este Python instalado."\n                           : "No encuentro ni la notebook ni la PC de casa: una de las dos tiene que estar prendida, y ZeroTier conectado aca. Sigo buscando...");',
     'Msg(enNote ? "No pude arrancar la parte que maneja los mundos. Reiniciá la notebook; si sigue, avisale a una sesión."\n                           : "No encuentro ni la notebook ni la PC de casa: una de las dos tiene que estar prendida, y ZeroTier conectado acá. Sigo buscando…");'),
    ('"No hay servers prendidos."', '""'),
    ('"Servers prendidos: " + string.Join("; ", prendidos.ToArray()) + ". Si no los usas, apagalos."', '"Prendido ahora: " + string.Join("; ", prendidos.ToArray()) + ". Si no lo usan, apagalo."'),
    ('Msg("Prendiendo la Casa...");', 'Msg("Un segundo: estoy arrancando…");'),
    ('"Hay una version nueva del programa: actualizando..."', '"Hay una versión nueva de esta app: la estoy poniendo…"'),
    ('"La version nueva llego rota: sigo con esta."', '"La versión nueva llegó rota: sigo con ésta."'),
    ('"No pude actualizar el programa (" + e.Message + "): sigo con esta version."', '"No pude poner la versión nueva (" + e.Message + "): sigo con ésta."'),
    ('h == null ? "La Casa no contesta." : "Cambiando de Casa..."; lEstado.ForeColor = Color.Firebrick;', 'h == null ? "No contesta ni la notebook ni la PC." : "Cambiando de compu…"; lEstado.ForeColor = Oro;'),
    ('PonerPie("Esta maquina esta al dia", 0); return; }', 'PonerPie("Esta compu está al día.", 0); return; }'),
    ('hechos[id] = sello; PonerPie("Esta maquina esta al dia", 0);', 'hechos[id] = sello; PonerPie("Esta compu está al día.", 0);'),
    ('"La primera vez se baja al tocar JUGAR"', '"La primera vez se baja al tocar JUGAR."'),
    ('"Hay cambios en este mundo: se ponen al cerrar el juego"', '"Hay cambios en este mundo: se ponen al cerrar el juego."'),
    ('"Mirando que cambio..."', '"Mirando qué cambió…"'),
    ('"No pude bajar todo: pruebo de nuevo solo"', '"No pude bajar todo: pruebo de nuevo solo."'),
    ('"No pude mirar los cambios: pruebo de nuevo solo"', '"No pude mirar los cambios: pruebo de nuevo solo."'),
    ('pie("Poniendo al dia esta maquina: "', 'pie("Poniendo al día esta compu: "'),
    ('return "no lo abri: cuando vuelva internet se arregla solo"', 'return "no lo abrí: cuando vuelva internet se arregla solo"'),
    ('"No hay como preguntar"', '"No hay cómo preguntar"'), ('"Si alguien jugo ahi', '"Si alguien jugó ahí') if '"Si alguien jugo ahi' in t else ('Si alguien jugo ahi despues de esa hora y lo abris aca', 'Si alguien jugó ahí después de esa hora y lo abrís acá'),
    ('"Nadie lo abrio: abrirlo en "', '"Nadie lo abrió: abrirlo en "'),
    ('"Se jugo en las dos maquinas mientras no habia internet. Elegi con cual seguir: la otra se guarda, no se borra."', '"Se jugó en las dos compus mientras no había internet. Elegí con cuál seguir: la otra se guarda, no se borra."'),
    ('"Seguir con la de la otra maquina", "Despues"', '"Seguir con la de la otra compu", "Después"'),
    ('" (1 a 3 minutos). El juego no se abre."', '": tarda de 1 a 3 minutos. El juego no se abre."'),
    ('": ya pueden entrar. Queda prendido aunque cierres esto."', '": ya pueden entrar. Queda prendido aunque cierres esto."'),
    ('"Elegi quien juega (si no hay nadie, agregalo en Prism > Cuentas)."', '"Falta tu nombre para jugar: se crea en Máquinas, en «Cuentas»."'),
    ('nombreMal + ". Elegi otra cuenta o cambiala en Prism."', 'nombreMal + ". Elegí otro arriba, o creá uno en Máquinas, en «Cuentas»."'),
    ('"Ya hay un Minecraft abierto en esta maquina. Cerrarlo y abrir el nuevo?"', '"Ya hay un Minecraft abierto en esta compu. ¿Lo cierro y abro éste?"'),
    ('" y poniendo al dia esta maquina..."', '" y poniendo al día esta compu…"'),
    ('"No se pudo poner al dia: "', '"No pude poner al día esta compu: "'),
    ('"Al dia en " + alDia.ToString("0") + " s. Esperando el server (tarda 1 a 3 minutos)..."', '"Esta compu ya está al día. Falta el server: tarda de 1 a 3 minutos…"'),
    ('"... (al dia en " + alDia.ToString("0") + " s)"', '"…"'),
    ('"El juego se cerro con un error: "', '"El juego se cerró con un error: "'), ('"El juego se cerro con un error.\\n\\n"', '"El juego se cerró con un error.\\n\\n"'),
    ('"Creando la instancia de " + S(m, "nombre") + "..."', '"Preparando " + S(m, "nombre") + " en esta compu por primera vez…"'),
    ('"Bajando mods: " + bajados + " de " + bajar.Count + "..."', '"Bajando mods: " + bajados + " de " + bajar.Count + "…"'),
    ('"Apagar el server de " + S(m, "nombre") + "? " + (js.Count > 0 ? "Estan adentro " + string.Join(", ", js.ToArray()) + ": se los saca. " : "No hay nadie adentro. ") + "El mundo se guarda."', '"¿Apagar " + S(m, "nombre") + "? Está adentro " + string.Join(", ", js.ToArray()) + ": se desconecta. El mundo se guarda."'),
    ('"Guardando y apagando...", "Server apagado, mundo guardado."', '"Guardando y apagando…", "Apagado, con el mundo guardado."'),
):
    c(a, b)
t = t.replace('"El server no prendio: "', '"El server no prendió: "').replace('la Casa contesto ', 'contestó ')
# apagar pide confirmacion solo si echa a alguien (docs/28 §1.5)
c('        if (MessageBox.Show("¿Apagar ', '        if (js.Count > 0 && MessageBox.Show("¿Apagar ')

# ---- la lista de mundos
bloque("            string antes = Sel() != null ? S(Sel(), \"id\") : null;\n", "        });\n        if (primero) return;\n", '''            mundos = ms; duenio = EsDuenio(r);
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
''')
c('            if (S(m, "estado") == "vivo" || S(m, "instancia") != null) ms.Add(m);\n        }\n', '            if (S(m, "estado") == "vivo" || S(m, "instancia") != null) ms.Add(m);\n        }\n        Avisar(r, ms, primero);\n')
c('    // ================= al dia sin tocar nada:', '''    bool EsDuenio(Dictionary<string, object> r)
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
        return "?compu=" + Uri.EscapeDataString(Environment.MachineName) + "&quien=" + Uri.EscapeDataString(quienVe) + "&version=" + Version() + "&aldia=" + al + "&avisos=" + ultimoAviso;
    }

    // ================= al dia sin tocar nada:''')
c('        try { r = Json(Get(Url("/api/mundos"), 8000)); }\n        catch\n', '        try { r = Json(Get(Url("/api/mundos") + Latido(), 8000)); }\n        catch\n')
c("(int)(480 * Math.Min(1, cuanto))", "(int)(riel.Width * Math.Min(1, cuanto))")

# ---- donde corre, y las pestanas
bloque("    void Donde(string elegida)\n", "    // La tienda avisa: 'jugar:<mundo>'", '''    string DondeElegido() { return donde; }   // auto, note o pc: se elige en Maquinas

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
            pMods.Mensaje = DeLaTienda; Controls.Add(pMods); Acomodar();
        }
        pMods.Ir(Url("/" + cual + ".html") + "?mundo=" + Uri.EscapeDataString(mundo ?? elegido) + "&quien=" + Uri.EscapeDataString(quienVe), Fondo);
    }
    void Acomodar() { int x = vista == "jugar" ? ANCHO_JUGAR : 0; if (pMods != null) pMods.SetBounds(x, ALTO_CAB, ClientSize.Width - x, ClientSize.Height - ALTO_CAB); }

''')
c("    public async void Ir(string url)\n", "    public async void Ir(string url, Color fondo)\n")
c("                web = w;\n            }\n", "                web = w;\n            }\n            web.DefaultBackgroundColor = fondo;   // sin el fogonazo blanco entre pagina y pagina\n")
bloque("        if (!m.StartsWith(\"jugar:\")) return;\n", "    // ================= Ajustes: lo de esta maquina", '''        if (m == "mundos:") { ThreadPool.QueueUserWorkItem(delegate { Cargar(false); UI(Pintar); }); return; }   // cambio el nombre o la cara
        if (m.StartsWith("ir:")) { string[] p = m.Split(':'); BeginInvoke((MethodInvoker)delegate { ThreadPool.QueueUserWorkItem(delegate { Cargar(false); UI(delegate { if (p[2] != "" && p[2] != elegido) { vista = p[1]; int i = mundos.FindIndex(delegate (Dictionary<string, object> x) { return S(x, "id") == p[2]; }); if (i >= 0) { cMundo.SelectedIndex = i; return; } } Ver(p[1], null); }); }); }); return; }
        if (m.StartsWith("jugar:")) { string id = m.Substring(6); ThreadPool.QueueUserWorkItem(delegate { Cargar(false); UI(delegate { Elegir(id); }); }); }
    }

''')
bloque("        { \"lang\", ", "    void DeAjustes(string json)\n", '''        { "lang", "^[a-z]{2,3}_[a-z]{2,4}$" }, { "renderDistance", "^([2-9]|[12][0-9]|3[0-2])$" }, { "maxFps", "^[1-9][0-9]{1,2}$" }, { "enableVsync", SINO }, { "graphicsMode", "^[0-2]$" },
        { "renderClouds", "^\\"(true|false|fast)\\"$" }, { "particles", "^[0-2]$" }, { "fov", "^-?" + CERO_UNO.Substring(1) }, { "guiScale", "^[0-6]$" }, { "gamma", CERO_UNO }, { "fullscreen", SINO },
        { "entityShadows", SINO }, { "biomeBlendRadius", "^[0-7]$" }, { "entityDistanceScaling", "^[0-5][.][0-9]{1,3}$" }, { "bobView", SINO }, { "showSubtitles", SINO }, { "mouseSensitivity", CERO_UNO },
        { "autoJump", SINO }, { "toggleCrouch", SINO }, { "toggleSprint", SINO }, { "soundCategory_master", CERO_UNO }, { "soundCategory_music", CERO_UNO }, { "soundCategory_hostile", CERO_UNO },
        { "soundCategory_neutral", CERO_UNO }, { "soundCategory_ambient", CERO_UNO }, { "soundCategory_weather", CERO_UNO } };
    const string SINO = "^(true|false)$", CERO_UNO = "^(0([.][0-9]+)?|1([.]0+)?)$";

''')
bloque("        r[\"n\"] = p[\"n\"]; r[\"ok\"] = true;\n        try\n", "    void Atender(string mc", '''        r["n"] = p["n"]; r["ok"] = true;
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

''')
c('        if (!File.Exists(Path.Combine(mc, "options.txt"))) throw new Exception("Este mundo todavia no se abrio en esta maquina: toca JUGAR una vez y volve.");\n        if (que == "leer") LeerJuego(mc, r);\n',
  '''        if (que == "fotos") { r["nuevas"] = FotosNuevas(mc, DateTime.MinValue).Count; return; }
        if (que == "sumar-fotos") { r["motivo"] = SumarFotos(mc, S(p, "mundo"), FotosNuevas(mc, DateTime.MinValue)); return; }
        if (que == "sumar-estilo") { r["motivo"] = SumarEstilo(S(p, "mundo"), S(p, "tipo")); return; }
        if (que == "avisos") { avisar = B(p, "si"); Guardar(); r["motivo"] = avisar ? "Te aviso cuando entre alguien." : "No te aviso más."; return; }
        if (que == "donde") { donde = S(p, "en") ?? "auto"; Guardar(); r["motivo"] = "Guardado."; return; }
        if (que == "cuentas") { Abrir(Prism()); r["motivo"] = "Abrí Prism: arriba a la derecha, en Cuentas, se agrega tu nombre sin conexión. Después volvé a abrir esta app."; return; }
        if (que == "carpeta") { if (!Directory.Exists(mc)) throw new Exception("Este mundo todavía no se abrió en esta compu."); Abrir(mc); r["motivo"] = "La abrí."; return; }
        if (!File.Exists(Path.Combine(mc, "options.txt"))) throw new Exception("Este mundo todavía no se abrió en esta compu: tocá JUGAR una vez y volvé.");
        if (que == "leer") { LeerJuego(mc, r); r["placa"] = Placa(); }
''')
c('r["motivo"] = "guardado.";', 'r["motivo"] = "Guardado.";')
c('throw new Exception("el juego esta abierto: cerralo y toca Guardar de nuevo.");', 'throw new Exception("El juego está abierto: cerralo y tocá Guardar de nuevo.");')
c("    string SumarSkin(string mc)\n    {\n", '''    // La placa de video que mas puede de las que hay: una notebook tiene dos
    static string Placa()
    {
        string mejor = null; int puntos = -1;
        try
        {
            using (Microsoft.Win32.RegistryKey k = Microsoft.Win32.Registry.LocalMachine.OpenSubKey(@"SYSTEM\\CurrentControlSet\\Control\\Class\\{4d36e968-e325-11ce-bfc1-08002be10318}"))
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
            File.AppendAllText(Path.Combine(mc, "casa-fotos.txt"), Path.GetFileName(f) + "\\r\\n"); n++;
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
        { foreach (string f in fs) File.AppendAllText(Path.Combine(mc, "casa-fotos.txt"), Path.GetFileName(f) + "\\r\\n"); return; }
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
''')
c('"Elegi la imagen de la skin"', '"Elegí la imagen de la skin"'); c('"No sume nada."', '"No sumé nada."')
c('            Thread vigia = new Thread(delegate ()\n', '            string nombreMundo = S(m, "nombre");\n            Thread fotos = new Thread(delegate () { try { OfrecerFotos(id, mc, nombreMundo); } catch (Exception e) { Registro("fotos: " + e.Message); } }); fotos.IsBackground = true; fotos.Start();\n            Thread vigia = new Thread(delegate ()\n')
c("    static bool Escucha(string ip, int port)\n", '''    static string PostArchivo(string url, string f, out int code)
    {
        HttpWebRequest q = (HttpWebRequest)WebRequest.Create(url); q.Method = "POST"; q.Timeout = q.ReadWriteTimeout = 300000; q.Proxy = null; q.ContentType = "application/octet-stream";
        using (FileStream a = File.OpenRead(f)) { q.ContentLength = a.Length; using (Stream s = q.GetRequestStream()) a.CopyTo(s); }
        HttpWebResponse r; try { r = (HttpWebResponse)q.GetResponse(); } catch (WebException e) { r = e.Response as HttpWebResponse; if (r == null) throw; }
        using (r) using (StreamReader sr = new StreamReader(r.GetResponseStream(), Encoding.UTF8)) { code = (int)r.StatusCode; return sr.ReadToEnd(); }
    }

    static bool Escucha(string ip, int port)
''')

# ---- lo que se muestra en la mitad de Jugar
bloque("    void Mostrar()\n", "    // ================= memoria en tres opciones", '''    void Mostrar()
    {
        Dictionary<string, object> m = Sel();
        if (m == null) return;
        lNombre.Text = S(m, "nombre");
        bool prendido = B(m, "prendido"); List<string> js = Jugadores(m);
        Dictionary<string, object> tg = m.ContainsKey("testigo") ? m["testigo"] as Dictionary<string, object> : null;
        string queCasa = casas.Count > 1 && tg != null ? S(m, "en") : null;
        // Drive (docs/25 §5): la Casa dice si la maquina que tiene el mundo ya se puede apagar
        Dictionary<string, object> nube = m.ContainsKey("nube") ? m["nube"] as Dictionary<string, object> : null, k = tg != null ? CasaDe(S(tg, "casa")) : null;
        lEstado.Text = prendido ? "Prendido" + (queCasa != null ? " en " + NombreCasa(queCasa) : "") + (js.Count > 0 ? ".\\nAdentro: " + string.Join(", ", js.ToArray()) + "." : ".\\nNo hay nadie adentro.")
            : "Apagado." + (nube != null ? "\\n" + S(nube, "texto") : casas.Count > 1 && k != null ? "\\nEl mundo está en " + S(k, "nombre") + (B(k, "contesta") ? "." : ", que está apagada.") : "\\nJUGAR lo prende solo.");
        string fase = prendido ? null : S(nube, "fase");
        lEstado.ForeColor = prendido ? Color.FromArgb(0xa9, 0xec, 0x9f) : fase == "subiendo" || fase == "pendiente" || fase == "partido" ? Oro : Suave;
        bServer.Text = prendido ? "Apagar server" : "Prender server"; bServer.BackColor = prendido ? Color.FromArgb(0xa8, 0x3c, 0x38) : CBoton;
        Globo(bServer, prendido ? "apagar" : "prender");
        int[] gb = TresGb(m);
        for (int i = 0; i < 3; i++) { bool si = RAM[i] == ram; bRam[i].Text = RAM_T[i] + "\\n" + gb[i] + " GB"; bRam[i].BackColor = si ? mundo1 : Hueco; bRam[i].ForeColor = si ? Tinta : Suave; }
    }

''')
bloque("    void Opciones(string elegida)\n", "    static List<string> Jugadores(", '''    int RamElegida() { return Sel() == null ? 8 : GbDe(Sel(), ram); }

''')
# lo de Avanzado: cada cosa a su pestana (docs/28 §2). Pasar el mundo y preparar la PC quedan en Maquinas
bloque("    void Pasar()\n", "    // La lista de Multijugador:", "")
bloque("    // ================= Avanzado\n", "    void Apagar()\n", "")
bloque("    void Botones(bool on)\n", "    void UI(MethodInvoker f)", '''    void Botones(bool on)
    {
        foreach (Control k in new Control[] { bJugar, bServer, bRam[0], bRam[1], bRam[2], cMundo, cQuien }) k.Enabled = on;
        bJugar.BackColor = on ? Verde : Mezcla(Verde, .4, 0x211e2a);
        if (on) Mostrar();
    }
''')
bloque("    void Rotulo(Control p", "    void BorrarViejos()\n", "")
bloque("    // El alto de cada texto sigue al texto", "    static int IndiceDe(", "")
c('string[] r = { "", "", "normal", "auto" };   // mundo, quien, memoria, donde corre\n        try { string[] l = File.ReadAllLines(ajustes); for (int i = 0; i < l.Length && i < 4; i++)',
  'string[] r = { "", "", "normal", "auto", "si" };   // mundo, quien, memoria, donde corre, avisar cuando entran\n        try { string[] l = File.ReadAllLines(ajustes); for (int i = 0; i < l.Length && i < 5; i++)')
bloque("    void Guardar() { Dictionary", "    void Registro(string t)", '''    void Guardar() { if (mundos.Count > 0) try { File.WriteAllLines(ajustes, new string[] { elegido, quienVe, ram, donde, avisar ? "si" : "no" }); } catch { } }
''')
bloque("    // Si WebView2 no anda en esta maquina:", "    void Abrir(string que)", "")
t = t.replace('!enMods', 'vista == "jugar"')
open(F, "w", encoding="utf-8-sig", newline="").write(t.replace("\n", nl))
print('ventana puesta')
