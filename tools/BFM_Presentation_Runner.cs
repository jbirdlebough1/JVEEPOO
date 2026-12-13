using System;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Reflection;

namespace BfmPresentationRunner
{
    internal static class Program
    {
        private const string BuildStamp = "delta.00.01.0008";
        private const string ResourceName = "BFM_Delta_Presentation.zip";

        private static bool HasFlag(string[] args, string flag)
        {
            if (args == null) return false;
            foreach (string a in args)
            {
                if (string.Equals((a ?? string.Empty).Trim(), flag, StringComparison.OrdinalIgnoreCase))
                {
                    return true;
                }
            }
            return false;
        }

        private static void LogFault(string scope, Exception ex)
        {
            try
            {
                string logPath = Path.Combine(Path.GetTempPath(), "bfm_delta_presentation_fault.log");
                string line = string.Format("[{0:yyyy-MM-dd HH:mm:ss}] [MIL-SPEC HANDLED FAULT] {1}: {2}{3}",
                    DateTime.Now, scope, ex, Environment.NewLine);
                File.AppendAllText(logPath, line);
            }
            catch (Exception logEx)
            {
                Trace.WriteLine("[MIL-SPEC HANDLED FAULT] LogFault failed: " + logEx.Message);
            }
        }

        private static void ExtractEmbeddedPresentation(string cacheDir)
        {
            Directory.CreateDirectory(cacheDir);
            string fullBase = Path.GetFullPath(cacheDir);
            if (!fullBase.EndsWith(Path.DirectorySeparatorChar.ToString()))
            {
                fullBase += Path.DirectorySeparatorChar;
            }

            Assembly asm = Assembly.GetExecutingAssembly();
            using (Stream resStream = asm.GetManifestResourceStream(ResourceName))
            {
                if (resStream == null)
                {
                    throw new FileNotFoundException("Embedded presentation archive missing: " + ResourceName);
                }

                using (var archive = new ZipArchive(resStream, ZipArchiveMode.Read))
                {
                    foreach (ZipArchiveEntry entry in archive.Entries)
                    {
                        string rel = (entry.FullName ?? string.Empty).Replace('/', Path.DirectorySeparatorChar);
                        if (string.IsNullOrEmpty(rel)) continue;

                        string destPath = Path.GetFullPath(Path.Combine(cacheDir, rel));
                        if (!destPath.StartsWith(fullBase, StringComparison.OrdinalIgnoreCase))
                        {
                            throw new InvalidOperationException("Blocked unsafe archive entry path: " + entry.FullName);
                        }

                        if (string.IsNullOrEmpty(entry.Name))
                        {
                            Directory.CreateDirectory(destPath);
                            continue;
                        }

                        string parent = Path.GetDirectoryName(destPath);
                        if (!string.IsNullOrEmpty(parent))
                        {
                            Directory.CreateDirectory(parent);
                        }
                        entry.ExtractToFile(destPath, true);
                    }
                }
            }
        }

        private static string FindBrowserExecutable()
        {
            string pf = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles);
            string pfx86 = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86);
            string localApp = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);

            string[] candidates =
            {
                Path.Combine(pf, @"Microsoft\Edge\Application\msedge.exe"),
                Path.Combine(pfx86, @"Microsoft\Edge\Application\msedge.exe"),
                Path.Combine(pf, @"Google\Chrome\Application\chrome.exe"),
                Path.Combine(pfx86, @"Google\Chrome\Application\chrome.exe"),
                Path.Combine(localApp, @"Google\Chrome\Application\chrome.exe"),
                Path.Combine(localApp, @"Microsoft\Edge\Application\msedge.exe")
            };

            foreach (string path in candidates)
            {
                if (!string.IsNullOrEmpty(path) && File.Exists(path))
                {
                    return path;
                }
            }
            return null;
        }

        private static void LaunchBrowser(string previewHtmlPath)
        {
            string targetUri = new Uri(Path.GetFullPath(previewHtmlPath)).AbsoluteUri;
            string browserExe = FindBrowserExecutable();
            if (!string.IsNullOrEmpty(browserExe))
            {
                try
                {
                    var psi = new ProcessStartInfo
                    {
                        FileName = browserExe,
                        Arguments = "--autoplay-policy=no-user-gesture-required \"" + targetUri + "\"",
                        WorkingDirectory = Path.GetDirectoryName(previewHtmlPath) ?? Environment.CurrentDirectory,
                        UseShellExecute = false
                    };
                    Process.Start(psi);
                    return;
                }
                catch (Exception ex)
                {
                    LogFault("LaunchBrowser_Direct", ex);
                }
            }

            try
            {
                Process.Start(new ProcessStartInfo(targetUri) { UseShellExecute = true });
            }
            catch (Exception ex)
            {
                LogFault("LaunchBrowser_ShellFallback", ex);
                throw;
            }
        }

        [STAThread]
        private static int Main(string[] args)
        {
            try
            {
                string localApp = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
                string cacheDir = Path.Combine(localApp, "BFM_Delta_Presentation", BuildStamp);
                string markerPath = Path.Combine(cacheDir, ".extracted_ok");
                string previewPath = Path.Combine(cacheDir, @"BFM_Delta_Presentation\preview.html");

                if (!File.Exists(markerPath) || !File.Exists(previewPath))
                {
                    ExtractEmbeddedPresentation(cacheDir);
                    File.WriteAllText(markerPath, BuildStamp);
                }

                if (HasFlag(args, "--extract-only"))
                {
                    return File.Exists(previewPath) ? 0 : 1;
                }

                LaunchBrowser(previewPath);
                return 0;
            }
            catch (Exception ex)
            {
                LogFault("Main", ex);
                return 1;
            }
        }
    }
}
