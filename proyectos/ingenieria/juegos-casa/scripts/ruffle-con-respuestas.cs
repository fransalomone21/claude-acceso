// Abre un juego de Flash en Ruffle dándole, desde el disco, lo que el juego le pide a servidores que ya no existen.
//
// Uso: ruffle-con-respuestas.exe <carpeta de respuestas> <dirección original del juego> <ruffle.exe> <juego.swf> [opciones de Ruffle...]
//
// Es lo mismo que hace Flashpoint: el juego y las respuestas van sin modificar, en <carpeta>\<servidor>\<ruta>.
// Escucha sólo en 127.0.0.1, en un puerto libre al azar, mientras Ruffle está abierto. Lo que no está en la carpeta
// contesta 404 y nunca sale a internet. Con RCR_LOG=<archivo> anota cada pedido (para probarlo).
// Se compila con scripts/instalar-fireboy4.ps1 (no necesita nada instalado: usa el .NET de Windows).
using System;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Threading;

static class Programa
{
    static string raiz, log;
    static readonly object candado = new object();

    static void Anotar(string s)
    {
        if (string.IsNullOrEmpty(log)) return;
        lock (candado) File.AppendAllText(log, s + "\r\n");
    }

    static void Atender(TcpClient c)
    {
        try
        {
            using (c)
            using (var s = c.GetStream())
            {
                c.ReceiveTimeout = 5000;
                var cab = new StringBuilder();
                int b;
                while (cab.Length < 65536 && (b = s.ReadByte()) >= 0)
                {
                    cab.Append((char)b);
                    if (b == '\n' && cab.ToString().EndsWith("\r\n\r\n")) break;
                }
                var partes = cab.ToString().Split('\n')[0].Trim().Split(' ');
                byte[] cuerpo = null;
                Uri u;
                if (partes.Length >= 2 && partes[0] == "GET" && Uri.TryCreate(partes[1], UriKind.Absolute, out u))
                {
                    var rel = u.Host + Uri.UnescapeDataString(u.AbsolutePath).Replace('/', '\\');
                    var f = Path.GetFullPath(Path.Combine(raiz, rel));
                    if (f.StartsWith(raiz + "\\", StringComparison.OrdinalIgnoreCase) && File.Exists(f)) cuerpo = File.ReadAllBytes(f);
                }
                Anotar((cuerpo != null ? "200 " : "404 ") + (partes.Length > 1 ? partes[0] + " " + partes[1] : "?"));
                var r = Encoding.ASCII.GetBytes((cuerpo != null ? "HTTP/1.1 200 OK" : "HTTP/1.1 404 Not Found") +
                    "\r\nContent-Type: application/octet-stream\r\nContent-Length: " + (cuerpo == null ? 0 : cuerpo.Length) +
                    "\r\nConnection: close\r\n\r\n");
                s.Write(r, 0, r.Length);
                if (cuerpo != null) s.Write(cuerpo, 0, cuerpo.Length);
            }
        }
        catch (Exception e) { Anotar("ERROR " + e.Message); }
    }

    static int Main(string[] a)
    {
        if (a.Length < 4) return 2;
        raiz = Path.GetFullPath(a[0]).TrimEnd('\\');
        log = Environment.GetEnvironmentVariable("RCR_LOG");
        if (!Directory.Exists(raiz)) return 3;
        var t = new TcpListener(IPAddress.Loopback, 0);
        t.Start();
        new Thread(() => { while (true) { var c = t.AcceptTcpClient(); ThreadPool.QueueUserWorkItem(_ => Atender(c)); } }) { IsBackground = true }.Start();
        var extra = "";
        for (int i = 4; i < a.Length; i++) extra += " \"" + a[i] + "\"";
        var p = Process.Start(new ProcessStartInfo(a[2],
            "--proxy http://127.0.0.1:" + ((IPEndPoint)t.LocalEndpoint).Port + " --spoof-url \"" + a[1] + "\"" + extra + " \"" + a[3] + "\"")
            { UseShellExecute = false, WorkingDirectory = Path.GetDirectoryName(Path.GetFullPath(a[3])) });
        p.WaitForExit();
        return p.ExitCode;
    }
}
