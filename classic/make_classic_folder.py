"""Assemble the BRAIN / OUT classic game folder (GGY, 2026-11-14).

    python classic/make_classic_folder.py [OUT] --jre PATH

OUT defaults to ../BrainOut-classic-game (not ../BrainOut-classic: on Windows that is this
repository folder, names are case-insensitive). Takes the built jars and packages from bin/ (run
scripts/make_data.py client|server and classic/classic_package.py first), the launchers and
README from classic/, and a ready Java runtime folder (--jre, e.g. the jre/ of a BrainOut release).
Only what the classic set needs goes in: the two maps (hospital, mall) and the packages they load.
Re-running replaces the game files and keeps settings.json, logs and profiles.
"""
import argparse
import os
import shutil

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
HERE = os.path.dirname(os.path.abspath(__file__))

PACKAGES = ["base", "sounds", "mainmenu", "lobby",
            "map_factory", "map_forest", "map_hospital", "map_siber", "map_bridge", "map_station"]
MAPS = ["hospital", "mall"]
SERVER_FILES = ["server-settings.json", "maps-set-classic.json", "default-profile.json",
                "greetings-default.xml"]
TOP = ["host.bat", "connect.bat", "README.txt"]


def copy(src, dst):
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?", default=os.path.join(ROOT, "..", "BrainOut-classic-game"))
    ap.add_argument("--jre", required=True)
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    if os.path.normcase(out) == os.path.normcase(ROOT) or os.path.exists(os.path.join(out, ".git")):
        raise SystemExit("refusing to write into a repository folder: " + out)

    for side in ("client", "server"):
        b = os.path.join(ROOT, "bin", side)
        jar = "brainout-desktop.jar" if side == "client" else "brainout-server.jar"
        copy(os.path.join(b, jar), os.path.join(out, side, jar))
        pk = os.path.join(out, side, "packages")
        if os.path.isdir(pk):
            shutil.rmtree(pk)
        for p in PACKAGES:
            if side == "server" and not os.path.exists(os.path.join(b, "packages", p + ".zip")):
                continue          # the server has no menu packages
            copy(os.path.join(b, "packages", p + ".zip"), os.path.join(pk, p + ".zip"))
    copy(os.path.join(ROOT, "bin", "client", "version.txt"), os.path.join(out, "client", "version.txt"))

    srv = os.path.join(ROOT, "bin", "server")
    for f in SERVER_FILES:
        copy(os.path.join(srv, f), os.path.join(out, "server", f))
    for m in MAPS:
        copy(os.path.join(srv, "maps", m + ".map"), os.path.join(out, "server", "maps", m + ".map"))

    for f in TOP:
        copy(os.path.join(HERE, f), os.path.join(out, f))
    copy(os.path.join(ROOT, "LICENSE"), os.path.join(out, "LICENSE.txt"))

    jre = os.path.join(out, "jre")
    if not os.path.isdir(jre):
        shutil.copytree(a.jre, jre)
    print("ok:", out)


if __name__ == "__main__":
    main()
