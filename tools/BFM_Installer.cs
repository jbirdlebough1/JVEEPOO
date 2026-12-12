using System;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Net;
using System.Reflection;
using System.Threading;
using System.Windows.Forms;

namespace BfmInstaller
{
    internal static class Program
    {
        private const string RawBaseUrl = "https://raw.githubusercontent.com/jbirdlebough1/JVEEPOO/charlie/";

        private static readonly string[][] InstallManifest = new[]
        {
            new[] { "BFM_Launcher.exe", "BFM_Launcher.exe", "4000" },
            new[] { "w11_htm_app/bfm.ico", @"w11_htm_app\bfm.ico", "500" },
            new[] { "w11_htm_app/index.html", @"w11_htm_app\index.html", "500000" },
            new[] { "w11_htm_app/server.py", @"w11_htm_app\server.py", "50000" },
            new[] { "w11_htm_app/charlie_core.py", @"w11_htm_app\charlie_core.py", "5000" },
            new[] { "w11_htm_app/jieli_dial_engine.py", @"w11_htm_app\jieli_dial_engine.py", "5000" },
            new[] { "w11_htm_app/cell.html", @"w11_htm_app\cell.html", "10000" },
            new[] { "w11_htm_app/BFM-Cell.apk", @"w11_htm_app\BFM-Cell.apk", "20000" },
            new[] { "w11_htm_app/sw.js", @"w11_htm_app\sw.js", "200" },
            new[] { "w11_htm_app/manifest.json", @"w11_htm_app\manifest.json", "100" },
            new[] { "w11_htm_app/fhir_export_engine.py", @"w11_htm_app\fhir_export_engine.py", "1000" },
            new[] { "w11_htm_app/dual_backup_engine.py", @"w11_htm_app\dual_backup_engine.py", "1000" },
            new[] { "w11_htm_app/usb_backup_engine.py", @"w11_htm_app\usb_backup_engine.py", "1000" }
        };

        private static string GetArgValue(string[] args, string prefix)
        {
            foreach (string a in args)
            {
                if (a.StartsWith(prefix, StringComparison.OrdinalIgnoreCase))
                {
                    return a.Substring(prefix.Length).Trim().Trim('"');
                }
            }
            return null;
        }

        private static bool HasFlag(string[] args, string flag)
        {
            foreach (string a in args)
            {
                if (string.Equals(a.Trim(), flag, StringComparison.OrdinalIgnoreCase))
                {
                    return true;
                }
            }
            return false;
        }

        private static void CreateShortcut(
            string shortcutPath,
            string targetPath,
            string arguments,
            string workingDir,
            string iconLocation,
            string description,
            int windowStyle)
        {
            string dir = Path.GetDirectoryName(shortcutPath);
            if (!string.IsNullOrEmpty(dir) && !Directory.Exists(dir))
            {
                Directory.CreateDirectory(dir);
            }

            Type shellType = Type.GetTypeFromProgID("WScript.Shell");
            if (shellType == null)
            {
                throw new InvalidOperationException("WScript.Shell COM object unavailable on this system.");
            }

            object shell = Activator.CreateInstance(shellType);
            try
            {
                object shortcut = shellType.InvokeMember(
                    "CreateShortcut",
                    BindingFlags.InvokeMethod,
                    null,
                    shell,
                    new object[] { shortcutPath }
                );
                Type scType = shortcut.GetType();
                scType.InvokeMember("TargetPath", BindingFlags.SetProperty, null, shortcut, new object[] { targetPath });
                if (!string.IsNullOrEmpty(arguments))
                {
                    scType.InvokeMember("Arguments", BindingFlags.SetProperty, null, shortcut, new object[] { arguments });
                }
                scType.InvokeMember("WorkingDirectory", BindingFlags.SetProperty, null, shortcut, new object[] { workingDir });
                scType.InvokeMember("IconLocation", BindingFlags.SetProperty, null, shortcut, new object[] { iconLocation });
                scType.InvokeMember("Description", BindingFlags.SetProperty, null, shortcut, new object[] { description });
                scType.InvokeMember("WindowStyle", BindingFlags.SetProperty, null, shortcut, new object[] { windowStyle });
                scType.InvokeMember("Save", BindingFlags.InvokeMethod, null, shortcut, null);
            }
            finally
            {
                if (System.Runtime.InteropServices.Marshal.IsComObject(shell))
                {
                    System.Runtime.InteropServices.Marshal.ReleaseComObject(shell);
                }
            }
        }

        private static void LogFault(string scope, Exception ex)
        {
            try
            {
                string logPath = Path.Combine(Path.GetTempPath(), "bfm_charlie_installer_fault.log");
                File.AppendAllText(logPath, string.Format("[{0:yyyy-MM-dd HH:mm:ss}] [MIL-SPEC HANDLED FAULT] {1}: {2}{3}",
                    DateTime.Now, scope, ex, Environment.NewLine));
            }
            catch (Exception logEx)
            {
                Trace.WriteLine("[MIL-SPEC HANDLED FAULT] LogFault: " + logEx.Message);
            }
        }

        private static string FindPythonExecutable(string installDir, string sourceDir)
        {
            string[] candidates =
            {
                Path.Combine(installDir, @"tools\python\python.exe"),
                Path.Combine(sourceDir, @"tools\python\python.exe"),
                @"D:\veepoo\tools\python\python.exe",
                @"C:\Program Files\CLE\python_runtime\python.exe"
            };
            foreach (string cand in candidates)
            {
                if (File.Exists(cand)) return cand;
            }

            string pathEnv = Environment.GetEnvironmentVariable("PATH") ?? string.Empty;
            foreach (string dir in pathEnv.Split(new[] { ';' }, StringSplitOptions.RemoveEmptyEntries))
            {
                string cleanDir = dir.Trim();
                if (string.IsNullOrEmpty(cleanDir)) continue;
                try
                {
                    string cand = Path.Combine(cleanDir, "python.exe");
                    if (File.Exists(cand)) return cand;
                }
                catch (Exception ex)
                {
                    LogFault("FindPythonExecutable", ex);
                }
            }
            return null;
        }

        private static bool InitializeAndVerifySqlite3(string installDir, string sourceDir, Action<string> logLine)
        {
            string pythonExe = FindPythonExecutable(installDir, sourceDir);
            if (string.IsNullOrEmpty(pythonExe))
            {
                logLine("[ERROR] Python 3 runtime not found — cannot initialize SQLite3 telemetry.db.");
                return false;
            }

            string w11Dir = Path.Combine(installDir, "w11_htm_app");
            string dbPath = Path.Combine(w11Dir, "telemetry.db");
            string pyScript = string.Join(" ", new[]
            {
                "import sys, sqlite3;",
                "sys.path.insert(0, r'" + w11Dir.Replace("'", "\\'") + "');",
                "import server;",
                "server.init_database(r'" + dbPath.Replace("'", "\\'") + "');",
                "c = sqlite3.connect(r'" + dbPath.Replace("'", "\\'") + "');",
                "chk = c.execute('PRAGMA integrity_check').fetchone()[0];",
                "tbls = [r[0] for r in c.execute(\"SELECT name FROM sqlite_master WHERE type='table'\").fetchall()];",
                "c.close();",
                "print('SQLITE_OK|' + chk + '|' + str(len(tbls)));",
                "sys.exit(0 if chk == 'ok' and 'vital_records' in tbls and 'registered_cells' in tbls else 2)"
            });

            try
            {
                var psi = new ProcessStartInfo
                {
                    FileName = pythonExe,
                    Arguments = "-c \"" + pyScript.Replace("\"", "\\\"") + "\"",
                    WorkingDirectory = w11Dir,
                    UseShellExecute = false,
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    CreateNoWindow = true
                };
                using (var proc = Process.Start(psi))
                {
                    string stdout = proc.StandardOutput.ReadToEnd();
                    string stderr = proc.StandardError.ReadToEnd();
                    proc.WaitForExit(15000);
                    if (proc.ExitCode == 0 && stdout.Contains("SQLITE_OK|ok|"))
                    {
                        logLine("[OK] SQLite3 telemetry.db initialized & verified (" + stdout.Trim() + ")");
                        return true;
                    }
                    logLine("[ERROR] SQLite3 verification failed (exit=" + proc.ExitCode + "): " + stderr + " " + stdout);
                    return false;
                }
            }
            catch (Exception ex)
            {
                LogFault("InitializeAndVerifySqlite3", ex);
                logLine("[ERROR] SQLite3 init exception: " + ex.Message);
                return false;
            }
        }

        private static bool InstallAsset(string remoteRel, string localPath, int minBytes, string sourceDir, Action<string> logLine)
        {
            string targetDir = Path.GetDirectoryName(localPath);
            if (!string.IsNullOrEmpty(targetDir) && !Directory.Exists(targetDir))
            {
                Directory.CreateDirectory(targetDir);
            }

            // Local-first copy when installer runs alongside local Charlie workspace/kit
            string localSource = Path.Combine(sourceDir, remoteRel.Replace('/', Path.DirectorySeparatorChar));
            if (File.Exists(localSource))
            {
                try
                {
                    if (!string.Equals(Path.GetFullPath(localSource), Path.GetFullPath(localPath), StringComparison.OrdinalIgnoreCase))
                    {
                        File.Copy(localSource, localPath, true);
                    }
                    var lfi = new FileInfo(localPath);
                    if (lfi.Exists && lfi.Length >= minBytes)
                    {
                        logLine(string.Format("[OK] Installed local {0} ({1:N0} bytes)", remoteRel, lfi.Length));
                        return true;
                    }
                }
                catch (Exception copyEx)
                {
                    LogFault("LocalCopy_" + remoteRel, copyEx);
                    logLine("[!] Local copy failed for " + remoteRel + ": " + copyEx.Message);
                }
            }

            // Remote fallback from Charlie branch
            string tmpPath = localPath + ".tmp";
            string url = RawBaseUrl + remoteRel;
            try
            {
                using (var wc = new WebClient())
                {
                    wc.Headers.Add("User-Agent", "BFM-Charlie-Installer/1.0");
                    wc.DownloadFile(url, tmpPath);
                }
                var fi = new FileInfo(tmpPath);
                if (fi.Exists && fi.Length >= minBytes)
                {
                    if (File.Exists(localPath)) File.Delete(localPath);
                    File.Move(tmpPath, localPath);
                    logLine(string.Format("[OK] Downloaded {0} ({1:N0} bytes)", remoteRel, fi.Length));
                    return true;
                }
                if (File.Exists(tmpPath)) File.Delete(tmpPath);
            }
            catch (Exception ex)
            {
                LogFault("Download_" + remoteRel, ex);
                logLine("[!] Web download failed for " + remoteRel + ": " + ex.Message);
                if (File.Exists(tmpPath))
                {
                    try { File.Delete(tmpPath); } catch (Exception delEx) { LogFault("CleanupTmp", delEx); }
                }
            }

            return false;
        }

        private static bool RunInstall(
            string installDir,
            string desktopDir,
            string startDir,
            string startupDir,
            string sourceDir,
            bool noLaunch,
            Action<int, string> reportProgress,
            Action<string> logLine)
        {
            ServicePointManager.SecurityProtocol = (SecurityProtocolType)3072 | SecurityProtocolType.Tls;

            if (!Directory.Exists(installDir))
            {
                Directory.CreateDirectory(installDir);
            }

            int total = InstallManifest.Length;
            for (int i = 0; i < total; i++)
            {
                string remoteRel = InstallManifest[i][0];
                string relDest = InstallManifest[i][1];
                int minBytes = int.Parse(InstallManifest[i][2]);
                string destPath = Path.Combine(installDir, relDest);
                reportProgress(10 + (int)((i * 55.0) / total), "Installing " + remoteRel + "...");

                if (!InstallAsset(remoteRel, destPath, minBytes, sourceDir, logLine))
                {
                    reportProgress(100, "Failed to install " + remoteRel);
                    return false;
                }
            }

            reportProgress(70, "Initializing and verifying SQLite3 telemetry.db...");
            if (!InitializeAndVerifySqlite3(installDir, sourceDir, logLine))
            {
                reportProgress(100, "SQLite3 initialization failed");
                return false;
            }

            reportProgress(85, "Creating Desktop, Start Menu, and Windows 11 Startup shortcuts...");
            string launcherExe = Path.Combine(installDir, "BFM_Launcher.exe");
            string iconPath = Path.Combine(installDir, @"w11_htm_app\bfm.ico") + ",0";

            string desktopLink = Path.Combine(desktopDir, "BFM Biometric Monitor Charlie.lnk");
            CreateShortcut(desktopLink, launcherExe, "", installDir, iconPath, "Launch BFM Biometric Function Monitor (Charlie)", 1);
            logLine("[OK] Desktop shortcut: " + desktopLink);

            string startAppFolder = Path.Combine(startDir, "BFM Biometric Monitor Charlie");
            string startLink = Path.Combine(startAppFolder, "BFM Biometric Monitor Charlie.lnk");
            CreateShortcut(startLink, launcherExe, "", installDir, iconPath, "Launch BFM Biometric Function Monitor (Charlie)", 1);
            logLine("[OK] Start Menu shortcut: " + startLink);

            string w11StartupLink = Path.Combine(startupDir, "BFM_Charlie_Server.lnk");
            CreateShortcut(w11StartupLink, launcherExe, "--startup", installDir, iconPath, "BFM Charlie Auto-Sync & SQLite3 Boot Daemon", 7);
            logLine("[OK] Windows 11 Startup shortcut: " + w11StartupLink);

            reportProgress(100, "BFM Charlie Installation Complete!");
            logLine("[COMPLETE] Installed cleanly to " + installDir + " with W11 Startup & SQLite3 verified.");

            if (!noLaunch && File.Exists(launcherExe))
            {
                Process.Start(new ProcessStartInfo
                {
                    FileName = launcherExe,
                    Arguments = "--startup",
                    WorkingDirectory = installDir,
                    UseShellExecute = true
                });
            }
            return true;
        }

        [STAThread]
        private static int Main(string[] args)
        {
            string localApp = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            string installDir = GetArgValue(args, "/installdir=") ?? Path.Combine(localApp, "BFM_Charlie");
            string desktopDir = GetArgValue(args, "/desktopdir=") ?? Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
            string startDir = GetArgValue(args, "/startdir=") ?? Environment.GetFolderPath(Environment.SpecialFolder.Programs);
            string startupDir = GetArgValue(args, "/startupdir=") ?? Environment.GetFolderPath(Environment.SpecialFolder.Startup);
            bool noLaunch = HasFlag(args, "/nolaunch");
            bool silent = HasFlag(args, "/silent");
            string sourceDir = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\', '/');

            if (silent)
            {
                try
                {
                    bool ok = RunInstall(
                        installDir, desktopDir, startDir, startupDir, sourceDir, noLaunch,
                        (pct, msg) => { },
                        line => { }
                    );
                    return ok ? 0 : 1;
                }
                catch (Exception ex)
                {
                    LogFault("SilentMain", ex);
                    return 1;
                }
            }

            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);

            var form = new Form
            {
                Text = "BFM Biometric Function Monitor Charlie — Setup & Installer",
                Width = 640,
                Height = 420,
                StartPosition = FormStartPosition.CenterScreen,
                FormBorderStyle = FormBorderStyle.FixedDialog,
                MaximizeBox = false,
                BackColor = Color.White
            };

            try
            {
                form.Icon = Icon.ExtractAssociatedIcon(Assembly.GetExecutingAssembly().Location);
            }
            catch (Exception icoEx)
            {
                LogFault("FormIcon", icoEx);
            }

            var lblHeader = new Label
            {
                Text = "Installing BFM Charlie (Server + SQLite3 + W11 Startup)...",
                Font = new Font("Segoe UI", 11.5f, FontStyle.Bold),
                ForeColor = Color.FromArgb(2, 132, 199),
                Location = new Point(20, 16),
                AutoSize = true
            };

            var lblStatus = new Label
            {
                Text = "Target folder: " + installDir,
                Font = new Font("Segoe UI", 9.5f),
                ForeColor = Color.FromArgb(51, 65, 85),
                Location = new Point(22, 46),
                Width = 580
            };

            var bar = new ProgressBar
            {
                Minimum = 0,
                Maximum = 100,
                Value = 5,
                Location = new Point(22, 74),
                Width = 580,
                Height = 22
            };

            var txtLog = new TextBox
            {
                Multiline = true,
                ReadOnly = true,
                ScrollBars = ScrollBars.Vertical,
                Font = new Font("Consolas", 9f),
                BackColor = Color.FromArgb(248, 250, 252),
                Location = new Point(22, 110),
                Width = 580,
                Height = 210
            };

            var btnClose = new Button
            {
                Text = "Installing...",
                Enabled = false,
                Location = new Point(482, 334),
                Width = 120,
                Height = 32
            };
            btnClose.Click += (s, e) => form.Close();

            form.Controls.AddRange(new Control[] { lblHeader, lblStatus, bar, txtLog, btnClose });

            bool installSuccess = false;
            form.Shown += (s, e) =>
            {
                var worker = new Thread(() =>
                {
                    try
                    {
                        installSuccess = RunInstall(
                            installDir,
                            desktopDir,
                            startDir,
                            startupDir,
                            sourceDir,
                            noLaunch,
                            (pct, msg) =>
                            {
                                form.BeginInvoke((Action)(() =>
                                {
                                    bar.Value = Math.Max(0, Math.Min(100, pct));
                                    lblStatus.Text = msg;
                                }));
                            },
                            line =>
                            {
                                form.BeginInvoke((Action)(() =>
                                {
                                    txtLog.AppendText(line + Environment.NewLine);
                                }));
                            }
                        );
                    }
                    catch (Exception ex)
                    {
                        LogFault("WorkerThread", ex);
                        form.BeginInvoke((Action)(() =>
                        {
                            txtLog.AppendText("[ERROR] " + ex.Message + Environment.NewLine);
                        }));
                    }
                    finally
                    {
                        form.BeginInvoke((Action)(() =>
                        {
                            btnClose.Enabled = true;
                            btnClose.Text = installSuccess ? "Done" : "Close";
                            if (installSuccess)
                            {
                                lblHeader.Text = "BFM Charlie Installed & W11 Startup Ready!";
                                lblHeader.ForeColor = Color.FromArgb(21, 128, 61);
                            }
                            else
                            {
                                lblHeader.Text = "BFM Charlie Installation Failed";
                                lblHeader.ForeColor = Color.FromArgb(185, 28, 28);
                            }
                        }));
                    }
                });
                worker.IsBackground = true;
                worker.SetApartmentState(ApartmentState.STA);
                worker.Start();
            };

            Application.Run(form);
            return installSuccess ? 0 : 1;
        }
    }
}
