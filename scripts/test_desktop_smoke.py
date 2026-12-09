#!/usr/bin/env python3
"""Check desktop smoke-test failures without launching Metrolist or a display."""

from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
import zipfile

import desktop_smoke as smoke

ROOT = Path(__file__).resolve().parents[1]
HEADER = "[2026-11-10 12:00:00.000]"


class DesktopSmokeTest(unittest.TestCase):
    def test_parses_applogger_levels_tags_and_multiline_native_errors(self):
        harmless = (
            f"{HEADER} [WARN] [Network] Request failed\n"
            f"{HEADER} [ERRO] [Home] Failed to load recommendations\n"
            f"{HEADER} [INFO] [Main] Crash reporting disabled\n"
        )
        self.assertEqual([], smoke.fatal_records(harmless))
        for record in (
            "[ERRO] [UncaughtException] Uncaught exception type=IllegalStateException\nstack trace",
            "[ERRO] [Main] Fatal startup failure",
            "[ERRO] [Crash] Native startup failed",
            "[ERRO] [Player] Initialization failed\njava.lang.UnsatisfiedLinkError: missing DLL",
            "[ERRO] [Main] java.lang.NoClassDefFoundError: MissingClass",
        ):
            with self.subTest(record=record):
                entry = f"{HEADER} {record}"
                self.assertEqual([entry], smoke.fatal_records(harmless + entry + "\n" + harmless))

    def test_windows_without_a_desktop_session_skips_without_launching(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "out"
            with patch.object(smoke, "screenshot", side_effect=RuntimeError("handle is invalid")), \
                    patch.object(smoke.subprocess, "Popen") as popen, patch("builtins.print") as printed:
                self.assertEqual(0, smoke.smoke(Path(temporary) / "Metrolist.zip", output, "win32"))
            popen.assert_not_called()
            self.assertIn("skipped", (output / "result.txt").read_text())
            self.assertTrue(printed.call_args.args[0].startswith("::warning::"))

    def test_native_service_runner_uses_backend_probe_instead_of_skipping(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(smoke, "desktop_available", return_value=False), patch.object(smoke, "native_backend_smoke", return_value=1) as backend:
            self.assertEqual(1, smoke.smoke(Path("native.zip"), Path(directory), system="win32", native=True))
            backend.assert_called_once()

    @unittest.skipIf(sys.platform == "win32", "The native Linux path lowers RLIMIT_CORE through the Unix resource module")
    def test_native_desktop_run_also_requires_the_backend_probe(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(smoke, "desktop_available", return_value=True), \
                patch.object(smoke, "native_backend_smoke", return_value=1) as backend, \
                patch.object(smoke, "packaged_command", side_effect=RuntimeError("stop after probe")):
            self.assertEqual(1, smoke.smoke(Path("native.AppImage"), Path(directory), system="linux", native=True))
            backend.assert_called_once()
            self.assertIn("Native backend smoke failed", (Path(directory) / "result.txt").read_text())

    def test_windows_uses_the_extracted_zip_launcher(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            package = work / "portable.zip"
            with zipfile.ZipFile(package, "w") as archive:
                archive.writestr("Metrolist.exe", b"launcher")
                archive.writestr("runtime/bin/server/jvm.dll", b"runtime")
            with smoke.packaged_command(package, work, "win32", None) as command:
                self.assertEqual([str(work / "app/Metrolist.exe")], command)
                self.assertEqual(b"launcher", Path(command[0]).read_bytes())
                self.assertTrue((work / "app/runtime/bin/server/jvm.dll").is_file())

    def test_macos_launches_app_and_zip_with_executable_modes(self):
        with tempfile.TemporaryDirectory() as directory:
            work = Path(directory)
            app = work / 'Metrolist.app'
            launcher = app / 'Contents/MacOS/Metrolist'
            launcher.parent.mkdir(parents=True)
            launcher.write_bytes(b'launcher')
            launcher.chmod(0o755)
            with patch.object(smoke.subprocess, 'run') as run:
                with smoke.packaged_command(app, work, 'darwin', None) as command:
                    self.assertEqual(command, [str(launcher)])
                package = work / 'native.zip'
                with zipfile.ZipFile(package, 'w') as archive:
                    archive.write(launcher, 'Metrolist.app/Contents/MacOS/Metrolist')
                with smoke.packaged_command(package, work, 'darwin', None) as command:
                    extracted = work / 'app/Metrolist.app/Contents/MacOS/Metrolist'
                    self.assertEqual(command, [str(extracted)])
                    self.assertEqual(extracted.read_bytes(), b'launcher')
                    self.assertEqual(extracted.stat().st_mode & 0o777, 0o755)
                run.assert_not_called()

    def test_macos_launches_from_final_dmg_and_detaches_on_failure(self):
        for failure in (False, True):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as directory:
                work = Path(directory)
                with patch.object(smoke.subprocess, "run") as run:
                    try:
                        with smoke.packaged_command(work / "final.dmg", work, "darwin", None) as command:
                            self.assertEqual([str(work / "dmg/Metrolist.app/Contents/MacOS/Metrolist")], command)
                            if failure:
                                raise RuntimeError("launch failed")
                    except RuntimeError:
                        self.assertTrue(failure)
                self.assertEqual(["attach", "detach"], [call.args[0][1] for call in run.call_args_list])
                self.assertIn(str(work / "final.dmg"), run.call_args_list[0].args[0])

    def test_screenshots_use_platform_tools_and_propagate_capture_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "desktop.png"
            for system, tool in (("linux", "scrot"), ("win32", "powershell.exe"), ("darwin", "screencapture")):
                with self.subTest(system=system), patch.object(smoke.subprocess, "run") as run:
                    run.side_effect = lambda *args, **kwargs: destination.write_bytes(b"screenshot")
                    smoke.screenshot(destination, system)
                    self.assertEqual(tool, run.call_args.args[0][0])
                    self.assertTrue(run.call_args.kwargs["check"])
                    run.side_effect = subprocess.CalledProcessError(1, tool)
                    with self.assertRaises(subprocess.CalledProcessError):
                        smoke.screenshot(destination, system)
                    destination.write_bytes(b"stale screenshot")
                    run.side_effect = None
                    with self.assertRaisesRegex(RuntimeError, "screenshot is missing or empty"):
                        smoke.screenshot(destination, system)

    def test_windows_requests_window_close_before_waiting(self):
        process = Mock(pid=123, returncode=0)
        process.poll.return_value = 0
        with patch.object(smoke.subprocess, "run") as run:
            smoke.quit_app(process, r"C:\app\Metrolist.exe", "win32")
        script = run.call_args.args[0][-1]
        self.assertIn("CloseMainWindow()", script)
        self.assertIn(r"C:\app\Metrolist.exe", script)
        self.assertNotIn("Stop-Process", script)
        process.wait.assert_called_once_with(timeout=smoke.SHUTDOWN_SECONDS)

    def test_windows_shutdown_timeout_fails_and_kills_the_process_tree(self):
        for trace in (False, True):
            with self.subTest(java_trace=trace):
                process = Mock(pid=123)
                process.poll.return_value = None
                process.wait.side_effect = [subprocess.TimeoutExpired("Metrolist.exe", 2), None]
                with patch.object(smoke.subprocess, "run") as run:
                    with self.assertRaises(subprocess.TimeoutExpired):
                        smoke.quit_app(process, r"C:\app\Metrolist.exe", "win32", java_trace=trace)
                self.assertEqual(["taskkill", "/PID", "123", "/T", "/F"], run.call_args.args[0])
                if trace:
                    self.assertIn("Get-Process -Id 123", run.call_args_list[0].args[0][-1])

    def test_script_changes_trigger_x64_self_check_without_new_runners(self):
        sys.path.insert(0, str(ROOT / ".github/scripts"))
        from ci_paths import classify
        workflow = (ROOT / ".github/workflows/ci.yml").read_text()
        for event in ("push", "pull_request"):
            block = re.search(rf"(?ms)^  {event}:\n(.*?)(?=^  \w|^\w|\Z)", workflow)[1]
            self.assertNotIn("paths:", block)
            for path in ("scripts/desktop_smoke.py", "scripts/test_desktop_smoke.py"):
                self.assertTrue(classify([path])["desktop"], path)
        verify = (ROOT / ".github/workflows/reusable-desktop-verify.yml").read_text()
        step = verify.split("      - name: Check local CI scripts\n")[1].split("      - name:")[0]
        self.assertIn("if: matrix.arch == 'x64'", step)
        self.assertIn("python3 scripts/test_desktop_smoke.py", step)
        for system in ("linux", "windows", "macos"):
            package = (ROOT / f".github/workflows/reusable-desktop-{system}.yml").read_text()
            self.assertIn("timeout-minutes: 3", package)
            self.assertIn("scripts/desktop_smoke.py", package)
            self.assertIn("if: always() && steps.smoke.outcome != 'skipped'", package)


if __name__ == "__main__":
    unittest.main()
