import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
LIB_FILES = [
    "aarch64-unix/lsteamclient.so",
    "aarch64-windows/lsteamclient.dll",
    "aarch64-windows/steam.exe",
    "i386-windows/lsteamclient.dll",
    "i386-windows/steam.exe",
]
ALIASES = {
    "aarch64-windows/steamclient64.dll": "lsteamclient.dll",
    "i386-windows/steamclient.dll": "lsteamclient.dll",
    "aarch64-unix/steamclient.so": "lsteamclient.so",
    "aarch64-unix/steamclient64.so": "lsteamclient.so",
}
LEGACY = ["steamclient.dll", "steamclient64.dll", "GameOverlayRenderer64.dll", "Steam.dll", "SteamService.exe"]
STUB = """#!/bin/sh
printf '%s|%s|%s|%s\\n' "$(basename "$0")" "$*" "${WINEDLLPATH-}" "${WINEDLLOVERRIDES-}" >>"$CALLS"
"""
REALIGN = """import os, sys
with open(os.environ["CALLS"], "a") as f:
    f.write("realign|%s\\n" % " ".join(sys.argv[1:]))
with open(sys.argv[2], "w") as f:
    f.write("aligned")
sys.exit(1 if os.environ.get("REALIGN_FAIL") else 0)
"""


def write(path, content=""):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(content)


class WineEcTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = self.tmp.name
        self.tool = os.path.join(t, "tool")
        os.makedirs(self.tool)
        shutil.copy(os.path.join(HERE, "wine-ec"), self.tool)
        shutil.copy(os.path.join(HERE, "steam.reg"), self.tool)
        write(os.path.join(self.tool, "realign.py"), REALIGN)
        self.bin = os.path.join(t, "bin")
        for name in ("wine", "bwrap"):
            write(os.path.join(self.bin, name), STUB)
            os.chmod(os.path.join(self.bin, name), 0o755)
        self.home = os.path.join(t, "home")
        self.steam = os.path.join(self.home, ".local/share/Steam")
        self.cache = os.path.join(self.home, ".cache/steam-box64")
        self.lib = os.path.join(self.cache, "wine-ec")
        self.sc = os.path.join(self.home, ".steam/sdkarm64/steamclient.so")
        self.sc16 = os.path.join(self.cache, "steamclient-16k.so")
        self.compat = os.path.join(t, "compat")
        self.pfx = os.path.join(self.compat, "pfx")
        self.calls = os.path.join(t, "calls")
        self.env = {
            "PATH": self.bin + ":/usr/bin:/bin",
            "HOME": self.home,
            "STEAM_COMPAT_DATA_PATH": self.compat,
            "CALLS": self.calls,
        }

    def tearDown(self):
        self.tmp.cleanup()

    def add_proton(self, name):
        root = os.path.join(self.steam, "steamapps/common", name)
        for f in LIB_FILES:
            write(os.path.join(root, "files/lib/wine", f))
        return root

    def add_steamworks(self):
        self.proton = self.add_proton("Proton 10.0 ARM64")
        self.add_proton("Proton 9.0 ARM64")
        self.add_proton("Proton 11.0")
        write(self.sc, "4k")
        for f in LEGACY:
            write(os.path.join(self.steam, "legacycompat", f), f)

    def run_tool(self, *args, **env):
        result = subprocess.run(
            [os.path.join(self.tool, "wine-ec"), *args],
            env={**self.env, **env},
            capture_output=True,
            text=True,
        )
        calls = pathlib.Path(self.calls).read_text().splitlines() if os.path.exists(self.calls) else []
        return result.returncode, calls

    def test_non_run_verbs_exit_zero(self):
        for verb in ("getcompatpath", "getnativepath", "insert", ""):
            code, calls = self.run_tool(verb, "game.exe")
            self.assertEqual(code, 0, verb)
            self.assertEqual(calls, [], verb)
        self.assertFalse(os.path.exists(self.pfx))

    def test_without_proton_runs_plain_wine(self):
        write(self.sc, "4k")
        for verb in ("run", "waitforexitandrun"):
            pathlib.Path(self.calls).unlink(missing_ok=True)
            code, calls = self.run_tool(verb, "game.exe", "-x")
            self.assertEqual(code, 0)
            self.assertEqual(calls, ["wine|game.exe -x||"])
        self.assertTrue(os.path.isdir(self.pfx))
        self.assertFalse(os.path.exists(self.lib))

    def test_without_steamclient_runs_plain_wine(self):
        self.add_proton("Proton 10.0 ARM64")
        code, calls = self.run_tool("run", "game.exe")
        self.assertEqual(calls, ["wine|game.exe||"])
        self.assertFalse(os.path.exists(self.lib))

    def test_symlinks_target_newest_arm64_proton(self):
        self.add_steamworks()
        stale = os.path.join(self.lib, LIB_FILES[0])
        os.makedirs(os.path.dirname(stale))
        os.symlink(os.path.join(self.steam, "steamapps/common/Proton 9.0 ARM64/files/lib/wine", LIB_FILES[0]), stale)
        self.run_tool("run", "game.exe")
        for f in LIB_FILES:
            link = os.path.join(self.lib, f)
            self.assertEqual(os.readlink(link), os.path.join(self.proton, "files/lib/wine", f))
            self.assertTrue(os.path.isfile(link))
        for f, target in ALIASES.items():
            link = os.path.join(self.lib, f)
            self.assertEqual(os.readlink(link), target)
            self.assertTrue(os.path.isfile(link))

    def test_steam_compat_client_install_path_overrides_default(self):
        self.add_steamworks()
        moved = os.path.join(self.tmp.name, "steamroot")
        shutil.move(self.steam, moved)
        self.run_tool("run", "game.exe", STEAM_COMPAT_CLIENT_INSTALL_PATH=moved)
        link = os.path.join(self.lib, LIB_FILES[0])
        self.assertEqual(os.readlink(link), os.path.join(moved, "steamapps/common/Proton 10.0 ARM64/files/lib/wine", LIB_FILES[0]))

    def test_legacycompat_copied_into_prefix(self):
        self.add_steamworks()
        s = os.path.join(self.pfx, "drive_c/Program Files (x86)/Steam")
        write(os.path.join(s, "Steam.dll"), "newer")
        future = os.path.getmtime(os.path.join(self.steam, "legacycompat/Steam.dll")) + 100
        os.utime(os.path.join(s, "Steam.dll"), (future, future))
        self.run_tool("run", "game.exe")
        for f in LEGACY[:3]:
            self.assertEqual(pathlib.Path(os.path.join(s, f)).read_text(), f)
        self.assertEqual(pathlib.Path(os.path.join(s, "Steam.dll")).read_text(), "newer")
        self.assertEqual(pathlib.Path(os.path.join(s, "steam.exe")).read_text(), "SteamService.exe")

    def test_registry_imported_once(self):
        self.add_steamworks()
        _, calls = self.run_tool("run", "game.exe")
        reg = "wine|regedit /S %s|%s|steam.exe,steamclient,steamclient64=b" % (os.path.join(self.tool, "steam.reg"), self.lib)
        self.assertIn(reg, calls)
        os.remove(self.calls)
        write(os.path.join(self.pfx, "user.reg"), '"SteamClientDll64"="x"\n')
        _, calls = self.run_tool("run", "game.exe")
        self.assertFalse(any("regedit" in c for c in calls))

    def test_dll_overrides_keep_existing(self):
        self.add_steamworks()
        write(os.path.join(self.pfx, "user.reg"), "SteamClientDll64")
        _, calls = self.run_tool("run", "game.exe", WINEDLLOVERRIDES="d3d11=n")
        self.assertEqual(calls[-1].split("|")[3], "steam.exe,steamclient,steamclient64=b;d3d11=n")

    def test_realign_success_runs_under_bwrap(self):
        self.add_steamworks()
        write(os.path.join(self.pfx, "user.reg"), "SteamClientDll64")
        code, calls = self.run_tool("run", "game.exe", "-x")
        self.assertEqual(code, 0)
        self.assertEqual(calls[0], "realign|%s %s.new" % (self.sc, self.sc16))
        self.assertEqual(pathlib.Path(self.sc16).read_text(), "aligned")
        self.assertFalse(os.path.exists(self.sc16 + ".new"))
        self.assertEqual(
            calls[1],
            "bwrap|--dev-bind / / --ro-bind %s %s wine steam.exe game.exe -x|%s|steam.exe,steamclient,steamclient64=b"
            % (self.sc16, self.sc, self.lib),
        )
        self.assertEqual(len(calls), 2)

    def test_cached_sc16_reused_when_newer(self):
        self.add_steamworks()
        write(os.path.join(self.pfx, "user.reg"), "SteamClientDll64")
        write(self.sc16, "cached")
        future = os.path.getmtime(self.sc) + 100
        os.utime(self.sc16, (future, future))
        _, calls = self.run_tool("run", "game.exe")
        self.assertFalse(any(c.startswith("realign") for c in calls))
        self.assertTrue(calls[-1].startswith("bwrap|"))
        self.assertEqual(pathlib.Path(self.sc16).read_text(), "cached")

    def test_failed_realign_removes_sc16_and_runs_plain_wine(self):
        self.add_steamworks()
        write(os.path.join(self.pfx, "user.reg"), "SteamClientDll64")
        write(self.sc16, "stale")
        past = os.path.getmtime(self.sc) - 100
        os.utime(self.sc16, (past, past))
        code, calls = self.run_tool("run", "game.exe", REALIGN_FAIL="1")
        self.assertEqual(code, 0)
        self.assertFalse(os.path.exists(self.sc16))
        self.assertEqual(calls[0], "realign|%s %s.new" % (self.sc, self.sc16))
        self.assertEqual(calls[1], "wine|game.exe|%s|steam.exe,steamclient,steamclient64=b" % self.lib)
        self.assertEqual(len(calls), 2)


if __name__ == "__main__":
    unittest.main()
