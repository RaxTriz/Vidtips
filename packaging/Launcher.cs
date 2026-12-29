using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Windows.Forms;

[assembly: AssemblyTitle("Yerel Video Analizi")]
[assembly: AssemblyProduct("Yerel Video Analizi")]
[assembly: AssemblyDescription("Video karelerini ve transkriptlerini yerelde çıkarır.")]

internal static class Launcher
{
    [STAThread]
    private static int Main()
    {
        var folder = AppDomain.CurrentDomain.BaseDirectory;
        var python = Path.Combine(folder, "python", "pythonw.exe");
        var script = Path.Combine(folder, "app.py");

        if (!File.Exists(python) || !File.Exists(script))
        {
            MessageBox.Show("Programın destek dosyaları eksik. EXE dosyasını uygulama klasörüyle birlikte kullanın.",
                "Yerel Video Analizi", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }

        try
        {
            Process.Start(new ProcessStartInfo
            {
                FileName = python,
                Arguments = "-E -B \"" + script + "\"",
                WorkingDirectory = folder,
                UseShellExecute = false,
                CreateNoWindow = true
            }).Dispose();
            return 0;
        }
        catch (Exception error)
        {
            MessageBox.Show("Program açılamadı. " + error.Message, "Yerel Video Analizi",
                MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }
}