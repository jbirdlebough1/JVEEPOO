using System;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Net.Sockets;
using System.Threading;

namespace BfmLauncher
{
    internal static class Program
    {
        private const int ServerPort = 8999;
        private const string LocalServerUrl = "http://127.0.0.1:8999/";

        private static string GetBaseDir()
        {
            return AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\', '/');
        }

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

        private static bool IsServerListening(string host, int port, int timeoutMs)
        {
            try
            {
                using (var client = new TcpClient())
                {
                    var result = client.BeginConnect(host, port, null, null);
                    bool connected = result.AsyncWaitHandle.WaitOne(TimeSpan.FromMilliseconds(timeoutMs));
                    if (!connected) return false;
                    client.EndConnect(result);
                    return true;
                }
            }
            catch (Exception ex)
            {
                LogFault("IsServerListening", ex);
                return false;
            }
        }

        private static string FindPythonExecutable(string baseDir)
        {
            string[] explicitCandidates =
            {
                Path.Combine(baseDir, @"tools\python\python.exe"),
                @"D:\veepoo\tools\python\python.exe",
                @"C:\Program Files\CLE\python_runtime\python.exe"
            };
            foreach (string c in explicitCandidates)
            {
                if (File.Exists(c)) return c;
            }

            string[] names = { "python.exe", "py.exe" };
            string pathEnv = Environment.GetEnvironmentVariable("PATH") ?? string.Empty;
            foreach (string dir in pathEnv.Split(new[] { ';' }, StringSplitOptions.RemoveEmptyEntries))
            {
                string cleanDir = dir.Trim();
                if (string.IsNullOrEmpty(cleanDir)) continue;
                foreach (string name in names)
                {
                    try
                    {
                        string cand = Path.Combine(cleanDir, name);
                        if (File.Exists(cand)) return cand;
                    }
                    catch (Exception ex)
                    {
                        LogFault("FindPythonExecutable", ex);
                    }
                }
            }
            return null;
        }

        private static bool IsServerHttpReady(int timeoutMs)
        {
            try
            {
                var req = (HttpWebRequest)WebRequest.Create("http://127.0.0.1:" + ServerPort + "/api/meals/popular");
                req.Method = "GET";
                req.Timeout = timeoutMs;
                req.ReadWriteTimeout = timeoutMs;
                using (var resp = (HttpWebResponse)req.GetResponse())
                {
                    return ((int)resp.StatusCode) == 200;
                }
            }
            catch (Exception ex)
            {
                LogFault("IsServerHttpReady", ex);
                return false;
            }
        }

        private static bool EnsureServerRunning(string baseDir)
        {
            if (IsServerListening("127.0.0.1", ServerPort, 150) && IsServerHttpReady(1000))
            {
                return true;
            }

            string serverScript = Path.Combine(baseDir, @"w11_htm_app\server.py");
            string workingRoot = baseDir;
            if (!File.Exists(serverScript))
            {
                string localApp = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
                string[] installedRoots =
                {
                    Path.Combine(localApp, "BFM_Delta"),
                    Path.Combine(localApp, "BFM_Charlie")
                };
                bool foundAlt = false;
                foreach (string installedRoot in installedRoots)
                {
                    string altScript = Path.Combine(installedRoot, @"w11_htm_app\server.py");
                    if (File.Exists(altScript))
                    {
                        serverScript = altScript;
                        workingRoot = installedRoot;
                        foundAlt = true;
                        break;
                    }
                }
                if (!foundAlt)
                {
                    return false;
                }
            }

            string pythonExe = FindPythonExecutable(workingRoot);
            if (string.IsNullOrEmpty(pythonExe))
            {
                LogFault("EnsureServerRunning", new FileNotFoundException("Python 3 executable not found for Charlie server.py."));
                return false;
            }

            try
            {
                if (!IsServerListening("127.0.0.1", ServerPort, 150))
                {
                    var psi = new ProcessStartInfo
                    {
                        FileName = pythonExe,
                        Arguments = "-u \"" + serverScript + "\"",
                        WorkingDirectory = Path.GetDirectoryName(serverScript) ?? workingRoot,
                        UseShellExecute = false,
                        CreateNoWindow = true,
                        WindowStyle = ProcessWindowStyle.Hidden
                    };
                    psi.EnvironmentVariables["BFM_PORT"] = ServerPort.ToString();
                    Process.Start(psi);
                }
                for (int i = 0; i < 80; i++)
                {
                    if (IsServerListening("127.0.0.1", ServerPort, 150) && IsServerHttpReady(1000))
                    {
                        return true;
                    }
                    Thread.Sleep(150);
                }
                return IsServerListening("127.0.0.1", ServerPort, 200) && IsServerHttpReady(1500);
            }
            catch (Exception ex)
            {
                LogFault("EnsureServerRunning", ex);
                return false;
            }
        }

        private static string ResolveLaunchUrl(string baseDir)
        {
            return LocalServerUrl;
        }

        private static string FindBrowserExecutable()
        {
            string pf = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles);
            string pfx86 = Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86);
            string localApp = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);

            string[] candidates =
            {
                Path.Combine(pf, @"Google\Chrome\Application\chrome.exe"),
                Path.Combine(pfx86, @"Google\Chrome\Application\chrome.exe"),
                Path.Combine(localApp, @"Google\Chrome\Application\chrome.exe"),
                Path.Combine(pfx86, @"Microsoft\Edge\Application\msedge.exe"),
                Path.Combine(pf, @"Microsoft\Edge\Application\msedge.exe"),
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

        private static void LaunchBrowserConsole(string baseDir, string targetUrl)
        {
            try
            {
                string browserExe = FindBrowserExecutable();
                if (!string.IsNullOrEmpty(browserExe))
                {
                    var psi = new ProcessStartInfo
                    {
                        FileName = browserExe,
                        Arguments = "\"" + targetUrl + "\"",
                        WorkingDirectory = baseDir,
                        UseShellExecute = false
                    };
                    Process.Start(psi);
                    return;
                }

                var fallbackPsi = new ProcessStartInfo
                {
                    FileName = targetUrl,
                    WorkingDirectory = baseDir,
                    UseShellExecute = true
                };
                Process.Start(fallbackPsi);
            }
            catch (Exception ex)
            {
                LogFault("LaunchBrowserConsole", ex);
            }
        }

        private static void LogFault(string scope, Exception ex)
        {
            try
            {
                string faultLog = Path.Combine(Path.GetTempPath(), "bfm_delta_launcher_fault.log");
                string line = string.Format("[{0:yyyy-MM-dd HH:mm:ss}] [MIL-SPEC HANDLED FAULT] {1}: {2}{3}",
                    DateTime.Now, scope, ex, Environment.NewLine);
                File.AppendAllText(faultLog, line);
            }
            catch (Exception logEx)
            {
                Trace.WriteLine("[MIL-SPEC HANDLED FAULT] LogFault failed: " + logEx.Message);
            }
        }

        [STAThread]
        private static int Main(string[] args)
        {
            try
            {
                string baseDir = GetBaseDir();
                bool startupOnly = HasFlag(args, "--startup") || HasFlag(args, "--daemon-only");
                bool ok = EnsureServerRunning(baseDir);
                if (startupOnly)
                {
                    return ok ? 0 : 1;
                }
                string launchUrl = ResolveLaunchUrl(baseDir);
                LaunchBrowserConsole(baseDir, launchUrl);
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
