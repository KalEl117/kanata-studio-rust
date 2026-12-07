import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tarfile
import shutil
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("release_installer", Path(__file__).resolve().parents[1] / "install.py")
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)


class InstallerTests(unittest.TestCase):
    def fake_download(self, directory, corrupt=False, traversal=False, link=False, architecture="x86_64", minimum="2.36"):
        names = [f"kanata-studio-{kind}-0.2.0-linux-{architecture}.tar.gz" for kind in ("rust", "plugin")]
        for name in names:
            app = "studio-rust" in name
            root = f"kanata-studio-rust-0.2.0-linux-{architecture}" if app else "zoltan.kanata-studio"
            path = directory / name
            with tarfile.open(path, "w:gz") as archive:
                files = {root + "/install.py": "# test fixture\n"}
                if app:
                    files[root + "/manifest.json"] = json.dumps({"architecture": architecture, "minimumGlibc": minimum})
                if link:
                    entry = tarfile.TarInfo(root + "/escape")
                    entry.type = tarfile.SYMTYPE
                    entry.linkname = "../../escaped"
                    archive.addfile(entry)
                if traversal:
                    files["../escaped"] = "must not escape"
                for filename, text in files.items():
                    data = text.encode()
                    entry = tarfile.TarInfo(filename)
                    entry.size = len(data)
                    archive.addfile(entry, io.BytesIO(data))
            digest = "0" * 64 if corrupt and not app else hashlib.sha256(path.read_bytes()).hexdigest()
            Path(str(path) + ".sha256").write_text(f"{digest}  {name}\n")

    def download(self, directory, **options):
        self.fake_download(directory, **options)
        metadata = {"tag_name": "v0.2.0", "assets": [{"name": p.name, "browser_download_url": "https://github.com/fixture/" + p.name} for p in directory.iterdir()]}
        with patch.object(installer, "release_metadata", return_value=metadata), patch.object(installer, "download_asset"), patch.object(installer.platform, "machine", return_value=options.get("architecture", "x86_64")), patch.object(installer.platform, "libc_ver", return_value=("glibc", "2.36")):
            return installer.download(directory, True)

    def test_both_archives_verified_and_extracted(self):
        with tempfile.TemporaryDirectory() as folder:
            app, plugin = self.download(Path(folder))
            self.assertTrue((app / "install.py").is_file())
            self.assertTrue((plugin / "install.py").is_file())

    def test_corrupt_plugin_prevents_even_app_extraction(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(RuntimeError, "Prüfsumme stimmt nicht"):
                self.download(Path(folder), corrupt=True)
            self.assertFalse((Path(folder) / "kanata-studio-rust-0.2.0-linux-x86_64").exists())

    def test_archive_cannot_escape_download_directory(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(RuntimeError, "Unsicherer Archiveintrag"):
                self.download(Path(folder), traversal=True)

    def test_archive_cannot_create_links(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(RuntimeError, "Unsicherer Archiveintrag"):
                self.download(Path(folder), link=True)

    def test_glibc_requirement_comes_from_manifest(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(RuntimeError, "glibc 2.44"):
                self.download(Path(folder), minimum="2.44")

    def test_aarch64_asset_selection(self):
        with tempfile.TemporaryDirectory() as folder:
            app, _ = self.download(Path(folder), architecture="aarch64")
            self.assertTrue(app.name.endswith("aarch64"))

    def test_missing_architecture_fails_before_download(self):
        with tempfile.TemporaryDirectory() as folder:
            with patch.object(installer, "release_metadata", return_value={"tag_name": "v0.2.0", "assets": []}), patch.object(installer, "download_asset") as fetch:
                with self.assertRaisesRegex(RuntimeError, "App-Paket"):
                    installer.download(Path(folder), False)
                fetch.assert_not_called()

    def test_foreign_download_url_is_rejected(self):
        with patch.object(installer, "open_url") as fetch:
            with self.assertRaisesRegex(RuntimeError, "Download-Adresse"):
                installer.download_asset("https://example.com/payload", Path("unused"))
            fetch.assert_not_called()

    def test_preflight_needs_no_gh_and_accepts_older_glibc(self):
        with patch.object(installer.platform, "system", return_value="Linux"), patch.object(installer.platform, "machine", return_value="x86_64"), patch.object(installer.platform, "libc_ver", return_value=("glibc", "2.35")), patch.object(installer.os, "geteuid", return_value=1000), patch.object(installer.shutil, "which", return_value=None):
            installer.preflight()

    def main_calls(self, arguments):
        with patch.object(sys, "argv", ["install.py"] + arguments), patch.object(installer, "preflight"), patch.object(installer.shutil, "which", return_value="/fake/tool"), patch.object(installer, "download", return_value=(Path("/fixture/app"), None if "--app-only" in arguments else Path("/fixture/plugin"))), patch.object(installer, "wait_for_plugin"), patch.object(installer, "run") as run:
            installer.main()
            return [call.args[0] for call in run.call_args_list]

    def test_default_installs_both_and_restarts_shell(self):
        self.assertEqual(self.main_calls([]), [
            ["omarchy", "plugin", "validate", "/fixture/plugin"],
            [sys.executable, "/fixture/app/install.py"],
            [sys.executable, "/fixture/plugin/install.py"],
            ["omarchy-shell", "shell", "rescanPlugins"],
            ["omarchy", "plugin", "enable", "zoltan.kanata-studio", "--section", "right"],
            ["omarchy", "restart", "shell"],
        ])

    def test_check_only_does_not_install_or_restart(self):
        self.assertEqual(self.main_calls(["--check-only"]), [["omarchy", "plugin", "validate", "/fixture/plugin"]])

    def test_app_only_and_deferred_restart(self):
        self.assertEqual(self.main_calls(["--app-only"]), [[sys.executable, "/fixture/app/install.py"]])
        self.assertNotIn(["omarchy", "restart", "shell"], self.main_calls(["--no-restart"]))

    def test_custom_prefix_reaches_bundle_installer(self):
        self.assertEqual(self.main_calls(["--app-only", "--prefix", "/tmp/custom prefix"]), [[sys.executable, "/fixture/app/install.py", "--prefix", "/tmp/custom prefix"]])

    def test_other_distros_install_without_omarchy(self):
        with patch.object(sys, "argv", ["install.py"]), patch.object(installer, "preflight"), patch.object(installer.shutil, "which", return_value=None), patch.object(installer, "download", return_value=(Path("/fixture/app"), None)) as download, patch.object(installer, "run") as run:
            installer.main()
            self.assertFalse(download.call_args.args[1])
            run.assert_called_once_with([sys.executable, "/fixture/app/install.py"])

    def test_setup_requires_terminal_before_downloading(self):
        with patch.object(sys, "argv", ["install.py", "--setup-kanata"]), \
             patch.object(installer, "preflight"), \
             patch.object(installer.shutil, "which", return_value="/fake/tool"), \
             patch.object(sys.stdin, "isatty", return_value=False), \
             patch.object(installer, "download") as download:
            with self.assertRaises(SystemExit):
                installer.main()
            download.assert_not_called()

    def test_setup_check_only_never_changes_system_or_opens_app(self):
        with patch.object(installer, "setup_kanata") as setup, \
             patch.object(installer.subprocess, "Popen") as launch:
            self.main_calls(["--check-only", "--setup-kanata"])
            setup.assert_not_called()
            launch.assert_not_called()

    def test_missing_omarchy_shell_fails_before_download(self):
        with patch.object(sys, "argv", ["install.py"]), \
             patch.object(installer, "preflight"), \
             patch.object(installer.shutil, "which", side_effect=lambda name: "/fake/omarchy" if name == "omarchy" else None), \
             patch.object(installer, "download") as download:
            with self.assertRaises(SystemExit):
                installer.main()
            download.assert_not_called()

    def test_setup_ready_machine_does_not_install_packages_or_run_sudo(self):
        with patch.object(installer, "kanata_binary", return_value="/usr/bin/kanata"), \
             patch.object(installer, "setup_status", return_value={"ready": True, "relogin": False, "commands": []}), \
             patch.object(installer, "run") as run, \
             patch.object(installer.subprocess, "run") as process:
            self.assertFalse(installer.setup_kanata(Path("/fixture/helper")))
            run.assert_not_called()
            process.assert_not_called()

    def test_failed_kanata_install_does_not_change_permissions(self):
        with patch.object(installer, "kanata_binary", return_value=None), \
             patch.object(installer, "run"), patch.object(installer, "setup_status") as status:
            with self.assertRaisesRegex(RuntimeError, "nicht ausführbar"):
                installer.setup_kanata(Path("/fixture/helper"))
            status.assert_not_called()

    def test_installer_refuses_root(self):
        with patch.object(installer.os, "geteuid", return_value=0):
            with self.assertRaisesRegex(SystemExit, "ohne sudo"):
                installer.preflight()

    def test_fresh_omarchy_install_with_real_bundle_installers(self):
        """Drive both installers with a clean HOME and fake system commands; no host writes."""
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            home = folder / "home"
            home.mkdir()
            bindir = folder / "bin"
            bindir.mkdir()
            app = folder / "app"
            (app / "bin").mkdir(parents=True)
            plugin = folder / "plugin"
            plugin.mkdir()
            shutil.copy2(root / "tools/install.py", app / "install.py")
            shutil.copy2(root / "tools/install-plugin.py", plugin / "install.py")
            (app / "manifest.json").write_text(json.dumps({"architecture": installer.platform.machine(), "minimumGlibc": "2.0"}))
            (app / "launch.sh").write_text("#!/bin/sh\nexit 0\n")
            (plugin / "manifest.json").write_text(json.dumps({"id": "zoltan.kanata-studio"}))
            script = '''#!{python}
import json, os, pathlib, sys
root = pathlib.Path(os.environ["FIXTURE_ROOT"])
name = pathlib.Path(sys.argv[0]).name
args = sys.argv[1:]
with (root / "calls").open("a") as log:
    log.write(json.dumps([name] + args) + "\\n")
if name == "omarchy" and args[:3] == ["pkg", "aur", "add"]:
    binary = root / "bin/kanata"
    binary.write_text("#!/bin/sh\\nexit 0\\n")
    binary.chmod(0o755)
elif name == "omarchy" and args[:2] == ["plugin", "enable"]:
    assert (root / "rescanned").exists(), "must rescan before enabling a new plugin"
    assert (root / "home/.config/omarchy/plugins/zoltan.kanata-studio/manifest.json").exists()
elif name == "omarchy" and args[:2] == ["plugin", "list"]:
    # First query races with discovery; a later query must see the plugin.
    seen = (root / "queried").exists()
    (root / "queried").touch()
    print(json.dumps([{{"id": "zoltan.kanata-studio"}}] if seen else []))
elif name == "omarchy-shell":
    (root / "rescanned").touch()
elif name == "sudo":
    (root / "permissions").touch()
elif name == "kanata-studio-helper":
    assert json.load(sys.stdin)["op"] == "kanataSetup"
    configured = (root / "permissions").exists()
    print(json.dumps({{"ok": True, "ready": False, "relogin": True,
                      "commands": [] if configured else ["sudo true"]}}))
'''.format(python=sys.executable)
            for path in [bindir / "omarchy", bindir / "omarchy-shell", bindir / "sudo", app / "bin/kanata-studio-helper"]:
                path.write_text(script)
                path.chmod(0o755)
            # Existing user configuration must survive, even on the first Studio install.
            config = home / ".config/kanata/kanata.kbd"
            config.parent.mkdir(parents=True)
            config.write_text(";; personal keymap\n")
            environment = {"HOME": str(home), "PATH": str(bindir) + ":/usr/bin:/bin",
                           "XDG_CONFIG_HOME": str(home / ".config"),
                           "XDG_STATE_HOME": str(home / ".local/state"), "FIXTURE_ROOT": str(folder)}
            with patch.dict(os.environ, environment), \
                 patch.object(installer.os, "geteuid", return_value=1000), \
                 patch.object(sys, "argv", ["install.py", "--setup-kanata", "--no-launch"]), \
                 patch.object(sys.stdin, "isatty", return_value=True), \
                 patch.object(installer, "download", return_value=(app, plugin)), \
                 patch.object(installer.subprocess, "Popen", wraps=installer.subprocess.Popen) as process:
                installer.main()
                # Every spawned process was waited on; the app was not launched.
                self.assertTrue(all(call.kwargs.get("start_new_session") is not True for call in process.call_args_list))
            calls = [json.loads(line) for line in (folder / "calls").read_text().splitlines()]
            self.assertIn(["omarchy", "pkg", "aur", "add", "kanata-bin"], calls)
            self.assertIn(["sudo", "true"], calls)
            self.assertIn(["omarchy", "restart", "shell"], calls)
            self.assertEqual(calls.count(["omarchy", "plugin", "list", "--json"]), 2)
            self.assertTrue((home / ".local/bin/kanata-studio-rust").is_symlink())
            self.assertTrue((home / ".local/share/applications/kanata-studio-rust.desktop").is_file())
            self.assertEqual(config.read_text(), ";; personal keymap\n")
            self.assertFalse((home / ".config/systemd/user/kanata.service").exists())



bundle_spec = importlib.util.spec_from_file_location("bundle_installer", Path(__file__).resolve().parents[1] / "tools/install.py")
bundle_installer = importlib.util.module_from_spec(bundle_spec)
bundle_spec.loader.exec_module(bundle_installer)


class BundleInstallerTests(unittest.TestCase):
    def bundle(self, root, files):
        root.mkdir(parents=True)
        (root / "manifest.json").write_text(json.dumps({"architecture": bundle_installer.platform.machine(), "minimumGlibc": "2.0"}))
        (root / "launch.sh").write_text("#!/bin/sh\n")
        for name, text in files.items():
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            (root / name).write_text(text)
        return root

    def test_reinstall_replaces_files_from_another_build(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            old = self.bundle(folder / "old", {"plugins/platforms/libqwayland.so": "Qt 6.12", "lib/libQt6Core.so.6": "old"})
            new = self.bundle(folder / "new", {"lib/libQt6Core.so.6": "new"})
            with patch.dict(bundle_installer.os.environ, {"XDG_STATE_HOME": str(folder / "state")}), \
                 patch.object(bundle_installer.shutil, "which", return_value=None), patch("builtins.print"):
                bundle_installer.install(old, folder / "prefix")
                bundle_installer.install(new, folder / "prefix")
            installed = folder / "prefix/share/kanata-studio-rust"
            self.assertFalse((installed / "plugins/platforms/libqwayland.so").exists())
            self.assertEqual((installed / "lib/libQt6Core.so.6").read_text(), "new")
            self.assertEqual(sorted(p.name for p in installed.parent.iterdir()), ["applications", "kanata-studio-rust"])
            self.assertEqual((folder / "prefix/bin/kanata-studio-rust").resolve(), (installed / "launch.sh").resolve())


if __name__ == "__main__":
    unittest.main()
