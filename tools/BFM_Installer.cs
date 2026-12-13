using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.IO.Compression;
using System.Management;
using System.Net;
using System.Reflection;
using System.Threading;
using System.Windows.Forms;

namespace BfmInstaller
{
    internal static class Program
    {
        private const string RawBaseUrl = "https://raw.githubusercontent.com/jbirdlebough1/JVEEPOO/delta/";
        private const string PythonEmbedUrl = "https://www.python.org/ftp/python/3.11.9/python-3.11.9-embed-amd64.zip";
        private const string GetPipUrl = "https://bootstrap.pypa.io/get-pip.py";

        private static readonly string[][] InstallManifest = new[]
        {
            new[] { "BFM_Launcher.exe", "BFM_Launcher.exe", "4000" },
            new[] { "w11_htm_app/bfm.ico", @"w11_htm_app\bfm.ico", "500" },
            new[] { "w11_htm_app/icon-192.png", @"w11_htm_app\icon-192.png", "500" },
            new[] { "w11_htm_app/icon-512.png", @"w11_htm_app\icon-512.png", "500" },
            new[] { "w11_htm_app/index.html", @"w11_htm_app\index.html", "500000" },
            new[] { "w11_htm_app/cell.html", @"w11_htm_app\cell.html", "10000" },
            new[] { "w11_htm_app/mobile_upload.html", @"w11_htm_app\mobile_upload.html", "2000" },
            new[] { "w11_htm_app/server.py", @"w11_htm_app\server.py", "50000" },
            new[] { "w11_htm_app/charlie_core.py", @"w11_htm_app\charlie_core.py", "5000" },
            new[] { "w11_htm_app/jieli_dial_engine.py", @"w11_htm_app\jieli_dial_engine.py", "5000" },
            new[] { "w11_htm_app/fhir_export_engine.py", @"w11_htm_app\fhir_export_engine.py", "1000" },
            new[] { "w11_htm_app/dual_backup_engine.py", @"w11_htm_app\dual_backup_engine.py", "1000" },
            new[] { "w11_htm_app/usb_backup_engine.py", @"w11_htm_app\usb_backup_engine.py", "1000" },
            new[] { "w11_htm_app/BFM-Cell.apk", @"w11_htm_app\BFM-Cell.apk", "20000" },
            new[] { "w11_htm_app/sw.js", @"w11_htm_app\sw.js", "200" },
            new[] { "w11_htm_app/manifest.json", @"w11_htm_app\manifest.json", "100" },
            new[] { "w11_htm_app/veepoo_dials_catalog.json", @"w11_htm_app\veepoo_dials_catalog.json", "10000" }
        };

        private static readonly string[] RemoteDialsFallback = new[]
        {
            "dials_library/manifest.json",
            "dials_library/custom_designs/BFM1_BFM1_Clinical_Digital__HH_MM_SS_bgp_w001.png",
            "dials_library/custom_designs/BFM2_BFM2_Unified_Chronometer__Dark_bgp_w001.png",
            "dials_library/custom_designs/BFM3_BFM3_Unified_Chronometer__Inverted_bgp_w001.png",
            "dials_library/jl_converted/BFM1_BFM1_Clinical_Digital__HH_MM_SS_bgp_w001.rgb565",
            "dials_library/jl_converted/BFM2_BFM2_Unified_Chronometer__Dark_bgp_w001.rgb565",
            "dials_library/jl_converted/BFM3_BFM3_Unified_Chronometer__Inverted_bgp_w001.rgb565",
            "dials_library/thumbnails/BFM1_BFM1_Clinical_Digital__HH_MM_SS_bgp_w000.png",
            "dials_library/thumbnails/BFM2_BFM2_Unified_Chronometer__Dark_bgp_w000.png",
            "dials_library/thumbnails/BFM3_BFM3_Unified_Chronometer__Inverted_bgp_w000.png",
            "dials_library/cloud_shape50/shape50_catalog.json"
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
                scType.InvokeMember("Arguments", BindingFlags.SetProperty, null, shortcut, new object[] { arguments ?? string.Empty });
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

        private static bool RunCapturedProcess(string exePath, string arguments, string workDir, int timeoutMs, out string stdout, out string stderr, out int exitCode)
        {
            stdout = string.Empty;
            stderr = string.Empty;
            exitCode = -1;
            try
            {
                var psi = new ProcessStartInfo
                {
                    FileName = exePath,
                    Arguments = arguments,
                    WorkingDirectory = workDir,
                    UseShellExecute = false,
                    RedirectStandardOutput = true,
                    RedirectStandardError = true,
                    CreateNoWindow = true
                };
                using (var proc = Process.Start(psi))
                {
                    stdout = proc.StandardOutput.ReadToEnd();
                    stderr = proc.StandardError.ReadToEnd();
                    if (!proc.WaitForExit(timeoutMs))
                    {
                        try { proc.Kill(); } catch (Exception killEx) { LogFault("KillTimedOutProc", killEx); }
                        return false;
                    }
                    exitCode = proc.ExitCode;
                    return exitCode == 0;
                }
            }
            catch (Exception ex)
            {
                LogFault("RunCapturedProcess_" + Path.GetFileName(exePath), ex);
                stderr = ex.Message;
                return false;
            }
        }

        private static void StopExistingInstalledServer(string installDir, Action<string> logLine)
        {
            string localApp = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
            string[] targetScripts =
            {
                Path.GetFullPath(Path.Combine(installDir, @"w11_htm_app\server.py")),
                Path.GetFullPath(Path.Combine(localApp, @"BFM_Charlie\w11_htm_app\server.py")),
                Path.GetFullPath(Path.Combine(localApp, @"BFM\w11_htm_app\server.py"))
            };
            try
            {
                string query = "SELECT ProcessId, CommandLine FROM Win32_Process WHERE Name = 'python.exe' OR Name = 'pythonw.exe'";
                using (var searcher = new ManagementObjectSearcher(query))
                {
                    foreach (ManagementObject mo in searcher.Get())
                    {
                        string cmd = Convert.ToString(mo["CommandLine"]) ?? string.Empty;
                        bool matchesInstalled = false;
                        foreach (string ts in targetScripts)
                        {
                            if (cmd.IndexOf(ts, StringComparison.OrdinalIgnoreCase) >= 0)
                            {
                                matchesInstalled = true;
                                break;
                            }
                        }
                        if (matchesInstalled)
                        {
                            int pid = Convert.ToInt32(mo["ProcessId"]);
                            try
                            {
                                using (var proc = Process.GetProcessById(pid))
                                {
                                    proc.Kill();
                                    proc.WaitForExit(2500);
                                    logLine("[OK] Stopped prior installed server.py (PID " + pid + ") before upgrade.");
                                }
                            }
                            catch (Exception killEx)
                            {
                                LogFault("StopExistingInstalledServer_PID_" + pid, killEx);
                            }
                        }
                    }
                }
            }
            catch (Exception ex)
            {
                LogFault("StopExistingInstalledServer", ex);
            }
        }

        private static void BackupExistingDatabaseIfPresent(string installDir, string sourceDir, Action<string> logLine)
        {
            string w11Dir = Path.Combine(installDir, "w11_htm_app");
            string dbPath = Path.Combine(w11Dir, "telemetry.db");
            try
            {
                long existingLen = File.Exists(dbPath) ? new FileInfo(dbPath).Length : 0L;
                if (existingLen > 0)
                {
                    string backupDir = Path.Combine(w11Dir, "backups");
                    if (!Directory.Exists(backupDir)) Directory.CreateDirectory(backupDir);
                    string stamp = DateTime.Now.ToString("yyyyMMdd_HHmmss");
                    string backupPath = Path.Combine(backupDir, "telemetry_pre_upgrade_" + stamp + ".db");
                    File.Copy(dbPath, backupPath, true);
                    logLine(string.Format("[OK] Preserved historical SQLite3 database backup -> {0} ({1:N0} bytes)", Path.GetFileName(backupPath), existingLen));
                }

                const long FiveMb = 5L * 1024L * 1024L;
                const long TenMb = 10L * 1024L * 1024L;
                string localApp = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
                string[] candidateDbs =
                {
                    string.IsNullOrEmpty(sourceDir) ? string.Empty : Path.Combine(sourceDir, @"w11_htm_app\telemetry.db"),
                    Path.Combine(localApp, @"BFM_Charlie\w11_htm_app\telemetry.db"),
                    Path.Combine(localApp, @"BFM\w11_htm_app\telemetry.db"),
                    @"D:\JVEEPOO\Delta\w11_htm_app\telemetry.db",
                    @"D:\veepoo\Charlie\w11_htm_app\telemetry.db",
                    @"D:\veepoo\w11_htm_app\telemetry.db"
                };

                string bestDb = null;
                long bestLen = 0L;
                foreach (string cand in candidateDbs)
                {
                    if (string.IsNullOrEmpty(cand) || !File.Exists(cand)) continue;
                    if (string.Equals(Path.GetFullPath(cand), Path.GetFullPath(dbPath), StringComparison.OrdinalIgnoreCase)) continue;
                    long len = new FileInfo(cand).Length;
                    if (len > bestLen)
                    {
                        bestLen = len;
                        bestDb = cand;
                    }
                }

                bool shouldMigrate = !string.IsNullOrEmpty(bestDb) && (existingLen == 0 || (existingLen < FiveMb && bestLen >= TenMb));
                if (shouldMigrate)
                {
                    if (!Directory.Exists(w11Dir)) Directory.CreateDirectory(w11Dir);
                    File.Copy(bestDb, dbPath, true);
                    logLine(string.Format("[OK] Migrated populated SQLite3 database from {0} ({1:N0} bytes)", bestDb, bestLen));
                }
            }
            catch (Exception ex)
            {
                LogFault("BackupExistingDatabaseIfPresent", ex);
                logLine("[!] Pre-upgrade backup warning (non-fatal): " + ex.Message);
            }
        }

        private static void CopyDirectoryFiltered(string srcDir, string dstDir, HashSet<string> skipDirs)
        {
            if (!Directory.Exists(dstDir)) Directory.CreateDirectory(dstDir);
            foreach (string file in Directory.GetFiles(srcDir))
            {
                string name = Path.GetFileName(file);
                string dstFile = Path.Combine(dstDir, name);
                if (!string.Equals(Path.GetFullPath(file), Path.GetFullPath(dstFile), StringComparison.OrdinalIgnoreCase))
                {
                    File.Copy(file, dstFile, true);
                }
            }
            foreach (string sub in Directory.GetDirectories(srcDir))
            {
                string dirName = Path.GetFileName(sub);
                if (skipDirs != null && skipDirs.Contains(dirName.ToLowerInvariant()))
                {
                    continue;
                }
                CopyDirectoryFiltered(sub, Path.Combine(dstDir, dirName), skipDirs);
            }
        }

        private static bool VerifyPythonRuntime(string pythonExe, out string versionOut)
        {
            versionOut = string.Empty;
            if (!File.Exists(pythonExe)) return false;
            string stdout, stderr;
            int code;
            bool ok = RunCapturedProcess(
                pythonExe,
                "-c \"import sqlite3, bleak, qrcode; print('RUNTIME_OK|' + sqlite3.sqlite_version)\"",
                Path.GetDirectoryName(pythonExe),
                15000,
                out stdout,
                out stderr,
                out code
            );
            versionOut = (stdout ?? string.Empty).Trim();
            return ok && versionOut.StartsWith("RUNTIME_OK|");
        }

        private static bool EnsureIndependentPythonRuntime(
            string installDir,
            string sourceDir,
            bool forceWebPython,
            Action<int, string> reportProgress,
            Action<string> logLine)
        {
            string pyDir = Path.Combine(installDir, @"tools\python");
            string targetPy = Path.Combine(pyDir, "python.exe");
            string verOut;

            if (!forceWebPython && VerifyPythonRuntime(targetPy, out verOut))
            {
                logLine("[OK] Existing independent Python + SQLite3 runtime verified (" + verOut + ")");
                return true;
            }

            if (!Directory.Exists(pyDir)) Directory.CreateDirectory(pyDir);

            // Tier 1: Bundled runtime archive beside installer
            if (!forceWebPython)
            {
                string bundledZip = Path.Combine(sourceDir, "bfm_python_runtime.zip");
                if (File.Exists(bundledZip))
                {
                    try
                    {
                        reportProgress(12, "Extracting bundled Python + SQLite3 runtime...");
                        if (Directory.Exists(pyDir)) Directory.Delete(pyDir, true);
                        Directory.CreateDirectory(pyDir);
                        ZipFile.ExtractToDirectory(bundledZip, pyDir);
                        if (VerifyPythonRuntime(targetPy, out verOut))
                        {
                            logLine("[OK] Extracted independent Python + SQLite3 runtime (" + verOut + ")");
                            return true;
                        }
                    }
                    catch (Exception ex)
                    {
                        LogFault("Tier1RuntimeZip", ex);
                        logLine("[!] Bundled runtime zip extraction failed: " + ex.Message);
                    }
                }

                // Tier 2: Sibling portable Python directory (local kit / dev workspace)
                string[] siblingPyDirs =
                {
                    Path.Combine(sourceDir, @"tools\python"),
                    @"D:\veepoo\tools\python"
                };
                var skip = new HashSet<string> { "__pycache__" };
                foreach (string candDir in siblingPyDirs)
                {
                    string candExe = Path.Combine(candDir, "python.exe");
                    if (File.Exists(candExe) && !string.Equals(Path.GetFullPath(candDir), Path.GetFullPath(pyDir), StringComparison.OrdinalIgnoreCase))
                    {
                        try
                        {
                            reportProgress(15, "Copying portable Python + SQLite3 runtime to install folder...");
                            CopyDirectoryFiltered(candDir, pyDir, skip);
                            if (VerifyPythonRuntime(targetPy, out verOut))
                            {
                                logLine("[OK] Provisioned independent Python + SQLite3 runtime (" + verOut + ")");
                                return true;
                            }
                        }
                        catch (Exception ex)
                        {
                            LogFault("Tier2CopyRuntime", ex);
                            logLine("[!] Local runtime copy fallback failed: " + ex.Message);
                        }
                    }
                }
            }

            // Tier 3: Clean Windows 11 Web Bootstrap (official Python 3.11 embeddable + SQLite3 + pip + bleak + qrcode)
            string tempZip = Path.Combine(Path.GetTempPath(), "bfm_python_3119_embed_" + Guid.NewGuid().ToString("N").Substring(0, 8) + ".zip");
            string tempGetPip = Path.Combine(Path.GetTempPath(), "bfm_get_pip_" + Guid.NewGuid().ToString("N").Substring(0, 8) + ".py");
            try
            {
                reportProgress(15, "Downloading independent Python 3.11 + SQLite3 runtime...");
                if (Directory.Exists(pyDir)) Directory.Delete(pyDir, true);
                Directory.CreateDirectory(pyDir);

                using (var wc = new WebClient())
                {
                    wc.Headers.Add("User-Agent", "BFM-Charlie-Installer/1.0");
                    wc.DownloadFile(PythonEmbedUrl, tempZip);
                }
                ZipFile.ExtractToDirectory(tempZip, pyDir);

                // Enable site-packages in python311._pth
                string pthFile = Path.Combine(pyDir, "python311._pth");
                if (File.Exists(pthFile))
                {
                    string pthText = File.ReadAllText(pthFile);
                    pthText = pthText.Replace("#import site", "import site");
                    if (!pthText.Contains("import site"))
                    {
                        pthText = pthText.TrimEnd() + Environment.NewLine + "import site" + Environment.NewLine;
                    }
                    File.WriteAllText(pthFile, pthText);
                }

                reportProgress(25, "Installing pip, bleak, and qrcode into local runtime...");
                using (var wc = new WebClient())
                {
                    wc.Headers.Add("User-Agent", "BFM-Charlie-Installer/1.0");
                    wc.DownloadFile(GetPipUrl, tempGetPip);
                }

                string stdout, stderr;
                int code;
                if (!RunCapturedProcess(targetPy, "\"" + tempGetPip + "\" --no-warn-script-location", pyDir, 120000, out stdout, out stderr, out code))
                {
                    logLine("[ERROR] get-pip failed (exit=" + code + "): " + stderr);
                    return false;
                }
                if (!RunCapturedProcess(targetPy, "-m pip install --no-warn-script-location bleak qrcode", pyDir, 180000, out stdout, out stderr, out code))
                {
                    logLine("[ERROR] pip install bleak qrcode failed (exit=" + code + "): " + stderr);
                    return false;
                }

                if (VerifyPythonRuntime(targetPy, out verOut))
                {
                    logLine("[OK] Bootstrapped clean-W11 Python + SQLite3 + bleak + qrcode (" + verOut + ")");
                    return true;
                }
                logLine("[ERROR] Runtime verification failed after web bootstrap: " + verOut);
                return false;
            }
            catch (Exception ex)
            {
                LogFault("Tier3WebBootstrap", ex);
                logLine("[ERROR] Clean-W11 Python web bootstrap failed: " + ex.Message);
                return false;
            }
            finally
            {
                try { if (File.Exists(tempZip)) File.Delete(tempZip); } catch (Exception ex) { LogFault("DelTempZip", ex); }
                try { if (File.Exists(tempGetPip)) File.Delete(tempGetPip); } catch (Exception ex) { LogFault("DelTempGetPip", ex); }
            }
        }

        private static bool InstallAsset(string remoteRel, string localPath, int minBytes, string sourceDir, Action<string> logLine)
        {
            string targetDir = Path.GetDirectoryName(localPath);
            if (!string.IsNullOrEmpty(targetDir) && !Directory.Exists(targetDir))
            {
                Directory.CreateDirectory(targetDir);
            }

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
                        logLine(string.Format("[OK] Installed {0} ({1:N0} bytes)", remoteRel, lfi.Length));
                        return true;
                    }
                }
                catch (Exception copyEx)
                {
                    LogFault("LocalCopy_" + remoteRel, copyEx);
                    logLine("[!] Local copy failed for " + remoteRel + ": " + copyEx.Message);
                }
            }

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

        private static void InstallDialsLibrary(string installDir, string sourceDir, Action<string> logLine)
        {
            string localDials = Path.Combine(sourceDir, "dials_library");
            string dstDials = Path.Combine(installDir, "dials_library");
            if (Directory.Exists(localDials))
            {
                try
                {
                    CopyDirectoryFiltered(localDials, dstDials, new HashSet<string> { "__pycache__" });
                    logLine("[OK] Installed local dials_library collection.");
                    return;
                }
                catch (Exception ex)
                {
                    LogFault("InstallLocalDialsLibrary", ex);
                }
            }

            int dlCount = 0;
            foreach (string rel in RemoteDialsFallback)
            {
                string dst = Path.Combine(installDir, rel.Replace('/', Path.DirectorySeparatorChar));
                if (InstallAsset(rel, dst, 50, sourceDir, _ => { }))
                {
                    dlCount++;
                }
            }
            logLine("[OK] Installed " + dlCount + " dials_library collection assets.");
        }

        private static bool InitializeAndVerifySqlite3(string installDir, Action<string> logLine)
        {
            string pythonExe = Path.Combine(installDir, @"tools\python\python.exe");
            if (!File.Exists(pythonExe))
            {
                logLine("[ERROR] Independent Python runtime missing at " + pythonExe);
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
                "print('SQLITE_OK|' + chk + '|tables=' + str(len(tbls)));",
                "sys.exit(0 if chk == 'ok' and 'vital_records' in tbls and 'registered_cells' in tbls else 2)"
            });

            string stdout, stderr;
            int code;
            if (RunCapturedProcess(pythonExe, "-c \"" + pyScript.Replace("\"", "\\\"") + "\"", w11Dir, 20000, out stdout, out stderr, out code)
                && stdout.Contains("SQLITE_OK|ok|"))
            {
                logLine("[OK] SQLite3 telemetry.db initialized & verified (" + stdout.Trim() + ")");
                return true;
            }
            logLine("[ERROR] SQLite3 verification failed (exit=" + code + "): " + stderr + " " + stdout);
            return false;
        }

        private static bool IsBfmShortcutName(string name)
        {
            if (string.IsNullOrEmpty(name)) return false;
            return name.StartsWith("BFM", StringComparison.OrdinalIgnoreCase)
                || name.StartsWith("Biometric Function Monitor", StringComparison.OrdinalIgnoreCase);
        }

        private static void CleanBfmItemsInFolder(string folderPath, Action<string> logLine)
        {
            if (string.IsNullOrEmpty(folderPath) || !Directory.Exists(folderPath)) return;
            try
            {
                foreach (string file in Directory.GetFiles(folderPath))
                {
                    string name = Path.GetFileName(file);
                    string ext = Path.GetExtension(file);
                    if (IsBfmShortcutName(name) &&
                        (string.Equals(ext, ".lnk", StringComparison.OrdinalIgnoreCase) ||
                         string.Equals(ext, ".url", StringComparison.OrdinalIgnoreCase)))
                    {
                        try
                        {
                            File.Delete(file);
                            logLine("[CLEAN] Removed shortcut: " + file);
                        }
                        catch (Exception ex)
                        {
                            LogFault("CleanBfmFile_" + name, ex);
                        }
                    }
                }
                foreach (string dir in Directory.GetDirectories(folderPath))
                {
                    string dirName = Path.GetFileName(dir);
                    if (IsBfmShortcutName(dirName))
                    {
                        try
                        {
                            Directory.Delete(dir, true);
                            logLine("[CLEAN] Removed Start Menu folder: " + dir);
                        }
                        catch (Exception ex)
                        {
                            LogFault("CleanBfmDir_" + dirName, ex);
                        }
                    }
                }
            }
            catch (Exception ex)
            {
                LogFault("CleanBfmItemsInFolder_" + folderPath, ex);
            }
        }

        private static void CleanAllLegacyBfmShortcuts(string desktopDir, string startDir, string startupDir, Action<string> logLine)
        {
            CleanBfmItemsInFolder(startDir, logLine);
            CleanBfmItemsInFolder(desktopDir, logLine);
            try
            {
                CleanBfmItemsInFolder(Environment.GetFolderPath(Environment.SpecialFolder.CommonPrograms), logLine);
                CleanBfmItemsInFolder(Environment.GetFolderPath(Environment.SpecialFolder.CommonDesktopDirectory), logLine);
            }
            catch (Exception ex)
            {
                LogFault("CleanAllLegacyBfmShortcuts_Common", ex);
            }

            if (!string.IsNullOrEmpty(startupDir) && Directory.Exists(startupDir))
            {
                string[] startupBfmLinks = { "BFM_Charlie_Server.lnk", "BFM_Delta_Server.lnk", "BFM_Server.lnk" };
                foreach (string lnkName in startupBfmLinks)
                {
                    string p = Path.Combine(startupDir, lnkName);
                    if (File.Exists(p))
                    {
                        try
                        {
                            File.Delete(p);
                            logLine("[CLEAN] Removed old Startup entry: " + p);
                        }
                        catch (Exception ex)
                        {
                            LogFault("CleanStartup_" + lnkName, ex);
                        }
                    }
                }
            }
        }

        private static void EnsureFirewallRuleBestEffort(string installDir, Action<string> logLine)
        {
            string pythonExe = Path.Combine(installDir, @"tools\python\python.exe");
            string ruleName = "BFM Delta Server (TCP 8999)";
            string stdout, stderr;
            int code;
            if (RunCapturedProcess("netsh", "advfirewall firewall show rule name=\"" + ruleName + "\"", installDir, 5000, out stdout, out stderr, out code))
            {
                logLine("[OK] Windows Firewall rule already present for TCP 8999.");
                return;
            }
            if (RunCapturedProcess(
                "netsh",
                "advfirewall firewall add rule name=\"" + ruleName + "\" dir=in action=allow program=\"" + pythonExe + "\" protocol=TCP localport=8999 profile=private",
                installDir,
                5000,
                out stdout,
                out stderr,
                out code))
            {
                logLine("[OK] Added Windows Firewall rule for TCP 8999 (Private LAN).");
            }
            else
            {
                logLine("[INFO] Firewall rule deferred to Windows prompt on first run (non-admin).");
            }
        }

        private static bool RunInstall(
            string installDir,
            string desktopDir,
            string startDir,
            string startupDir,
            string sourceDir,
            bool noLaunch,
            bool forceWebPython,
            Action<int, string> reportProgress,
            Action<string> logLine)
        {
            ServicePointManager.SecurityProtocol = (SecurityProtocolType)3072 | SecurityProtocolType.Tls;

            if (!Directory.Exists(installDir))
            {
                Directory.CreateDirectory(installDir);
            }

            reportProgress(5, "Checking running server and backing up historical database...");
            StopExistingInstalledServer(installDir, logLine);
            BackupExistingDatabaseIfPresent(installDir, sourceDir, logLine);

            reportProgress(12, "Provisioning independent Python 3.11 + SQLite3 runtime...");
            if (!EnsureIndependentPythonRuntime(installDir, sourceDir, forceWebPython, reportProgress, logLine))
            {
                reportProgress(100, "Independent Python/SQLite3 runtime setup failed");
                return false;
            }

            int total = InstallManifest.Length;
            for (int i = 0; i < total; i++)
            {
                string remoteRel = InstallManifest[i][0];
                string relDest = InstallManifest[i][1];
                int minBytes = int.Parse(InstallManifest[i][2]);
                string destPath = Path.Combine(installDir, relDest);
                reportProgress(35 + (int)((i * 40.0) / total), "Installing " + remoteRel + "...");

                if (!InstallAsset(remoteRel, destPath, minBytes, sourceDir, logLine))
                {
                    reportProgress(100, "Failed to install " + remoteRel);
                    return false;
                }
            }

            reportProgress(78, "Installing Watchface Dials Library...");
            InstallDialsLibrary(installDir, sourceDir, logLine);

            reportProgress(84, "Initializing and verifying SQLite3 telemetry.db...");
            if (!InitializeAndVerifySqlite3(installDir, logLine))
            {
                reportProgress(100, "SQLite3 initialization failed");
                return false;
            }

            EnsureFirewallRuleBestEffort(installDir, logLine);

            reportProgress(92, "Cleaning legacy shortcuts and creating Delta Desktop, Start Menu, and Startup entries...");
            CleanAllLegacyBfmShortcuts(desktopDir, startDir, startupDir, logLine);

            string launcherExe = Path.Combine(installDir, "BFM_Launcher.exe");
            string iconPath = Path.Combine(installDir, @"w11_htm_app\bfm.ico") + ",0";

            string desktopLink = Path.Combine(desktopDir, "BFM Biometric Function Monitor (Delta).lnk");
            CreateShortcut(desktopLink, launcherExe, "", installDir, iconPath, "Launch BFM Biometric Function Monitor (Delta — http://127.0.0.1:8999/)", 1);
            logLine("[OK] Desktop shortcut: " + desktopLink);

            string startLink = Path.Combine(startDir, "BFM Biometric Function Monitor (Delta).lnk");
            CreateShortcut(startLink, launcherExe, "", installDir, iconPath, "Launch BFM Biometric Function Monitor (Delta — http://127.0.0.1:8999/)", 1);
            logLine("[OK] Start Menu shortcut (single Delta icon): " + startLink);

            string w11StartupLink = Path.Combine(startupDir, "BFM_Delta_Server.lnk");
            CreateShortcut(w11StartupLink, launcherExe, "--startup", installDir, iconPath, "BFM Delta Auto-Sync & SQLite3 Boot Daemon", 7);
            logLine("[OK] Windows 11 Startup shortcut: " + w11StartupLink);

            reportProgress(100, "BFM Delta Installation Complete — Opening http://127.0.0.1:8999/!");
            logLine("[COMPLETE] Standalone install complete in " + installDir + " (Single Delta icon + W11 Startup + SQLite3 verified).");

            if (!noLaunch && File.Exists(launcherExe))
            {
                Process.Start(new ProcessStartInfo
                {
                    FileName = launcherExe,
                    Arguments = "",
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
            string installDir = GetArgValue(args, "/installdir=") ?? Path.Combine(localApp, "BFM_Delta");
            string desktopDir = GetArgValue(args, "/desktopdir=") ?? Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
            string startDir = GetArgValue(args, "/startdir=") ?? Environment.GetFolderPath(Environment.SpecialFolder.Programs);
            string startupDir = GetArgValue(args, "/startupdir=") ?? Environment.GetFolderPath(Environment.SpecialFolder.Startup);
            bool noLaunch = HasFlag(args, "/nolaunch");
            bool silent = HasFlag(args, "/silent");
            bool forceWebPython = HasFlag(args, "/force-web-python");
            string sourceDir = AppDomain.CurrentDomain.BaseDirectory.TrimEnd('\\', '/');

            if (silent)
            {
                try
                {
                    bool ok = RunInstall(
                        installDir, desktopDir, startDir, startupDir, sourceDir, noLaunch, forceWebPython,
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
                Text = "BFM Biometric Function Monitor (Delta) — Standalone Setup",
                Width = 650,
                Height = 430,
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
                Text = "Installing Standalone BFM Delta (Python + SQLite3 + W11 Startup)...",
                Font = new Font("Segoe UI", 11.2f, FontStyle.Bold),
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
                Width = 590
            };

            var bar = new ProgressBar
            {
                Minimum = 0,
                Maximum = 100,
                Value = 5,
                Location = new Point(22, 74),
                Width = 590,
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
                Width = 590,
                Height = 220
            };

            var btnClose = new Button
            {
                Text = "Installing...",
                Enabled = false,
                Location = new Point(492, 344),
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
                            forceWebPython,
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
                                lblHeader.Text = "BFM Delta Installed & Launched!";
                                lblHeader.ForeColor = Color.FromArgb(21, 128, 61);
                            }
                            else
                            {
                                lblHeader.Text = "BFM Delta Installation Failed";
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
