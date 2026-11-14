"""Remove models, textures and sounds of the base package that nothing in classic uses (2026-11-14).

    python classic/prune_assets.py [--delete]

Run after classic/prune_content.py (and the deletions in smart/). An asset is used if its name
appears in the remaining content descriptions (smart/), in a used Spine model, in a particle effect, in another package
the classic game loads, in the server configs, or as a string literal in the Java sources. A
texture whose name starts with a Java literal ending in "-" or "_" is kept too (the code builds
names like "icon-tag-" + id). --delete removes the rest (git rm); then scripts/make_data.py.
"""
import glob
import json
import os
import re
import subprocess
import sys
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE = os.path.join(ROOT, "data", "packages", "base")
ANIM = os.path.join(BASE, "contents", "content", "animations")
SOUNDS = os.path.join(BASE, "contents", "content", "sounds")
TEXTURE_FOLDERS = ("GAME", "ICONS", "BADGES", "ANIM_BADGES", "CARDS")   # QUESTS: the game loads that atlas by name
LOADED = ("sounds", "mainmenu", "lobby", "map_factory", "map_forest", "map_hospital", "map_siber",
          "map_bridge", "map_station")   # the other packages classic loads (make_classic_folder.py)
TOKEN = re.compile(r"[A-Za-z0-9_.\-]+")


def tokens(text, out):
    for t in TOKEN.findall(text):
        out.add(t)
        out.add(os.path.splitext(t)[0])


def main():
    used = set()
    prefixes = set()
    for p in glob.glob(os.path.join(BASE, "smart", "**", "*.txt"), recursive=True):
        tokens(open(p, encoding="utf-8", errors="replace").read().replace("/", " ").replace(":", " "), used)
    for p in glob.glob(os.path.join(ROOT, "*", "src", "**", "*.java"), recursive=True):
        for lit in re.findall(r'"([^"\n]{3,})"', open(p, encoding="utf-8", errors="replace").read()):
            tokens(lit.replace("/", " ").replace(":", " "), used)
            if re.fullmatch(r"[A-Za-z0-9_.\-]+[-_]", lit):
                prefixes.add(lit)
    for name in ("server-settings.json", "maps-set-classic.json", "default-profile.json"):
        p = os.path.join(ROOT, "bin", "server", name)
        tokens(open(p, encoding="utf-8", errors="replace").read(), used)
    for name in LOADED:
        pk = os.path.join(ROOT, "bin", "client", "packages", name + ".zip")
        with zipfile.ZipFile(pk) as z:
            for n in z.namelist():
                if n.endswith((".json", ".txt", ".atlas")):
                    tokens(z.read(n).decode("utf-8", "replace").replace("/", " ").replace(":", " "), used)

    # particle effects are all kept; they name their images ("- Image Path -" / file paths)
    for p in glob.glob(os.path.join(BASE, "contents", "content", "particles", "**", "*"), recursive=True):
        if os.path.isfile(p):
            tokens(open(p, encoding="utf-8", errors="replace").read().replace("/", " ").replace(":", " "), used)

    # models: kept if named anywhere; the kept ones name their textures and sounds
    remove = []
    kept_models = []
    for p in sorted(glob.glob(os.path.join(ANIM, "*.json"))):
        name = os.path.splitext(os.path.basename(p))[0]
        if name in used:
            kept_models.append(p)
        else:
            remove.append(p)
    for p in kept_models:
        tokens(open(p, encoding="utf-8", errors="replace").read().replace("/", " "), used)

    def is_used(name):
        return name in used or any(name.startswith(x) for x in prefixes)

    stats = {}
    for folder in TEXTURE_FOLDERS:
        for p in glob.glob(os.path.join(BASE, "textures", folder, "**", "*.png"), recursive=True):
            if not is_used(os.path.splitext(os.path.basename(p))[0]):
                remove.append(p)
                stats[folder] = stats.get(folder, 0) + 1
    for p in glob.glob(os.path.join(SOUNDS, "**", "*.*"), recursive=True):
        if not is_used(os.path.splitext(os.path.basename(p))[0]):
            remove.append(p)
            stats["sounds"] = stats.get("sounds", 0) + 1

    if "--list" in sys.argv:
        print("kept models:", " ".join(os.path.basename(x)[:-5] for x in kept_models))
    print("models: %d kept, %d unused" % (len(kept_models), len(remove) - sum(stats.values())))
    for k, v in sorted(stats.items()):
        print("%s: %d unused" % (k, v))
    if "--delete" in sys.argv and remove:
        rel = [os.path.relpath(p, ROOT) for p in remove]
        for i in range(0, len(rel), 200):
            subprocess.run(["git", "rm", "-q", "--"] + rel[i:i + 200], check=True, cwd=ROOT)
        print("removed", len(remove))


if __name__ == "__main__":
    main()
