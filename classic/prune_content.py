"""Find content of the base package that nothing in classic uses (GGY, 2026-11-14).

    python classic/prune_content.py [--delete]

Builds a reference graph over the built package (bin/client/packages/base.zip, content.json):
an entry is used if it is reachable from the roots by any string value equal to another id.
Roots: every shop item / slot / shop / lock tree / team / layout / level / music / parallax entry,
everything under smart/Actives, Blocks, Effects, Animations (placed on maps), and every id that
appears as a string literal in the Java sources (the code asks for content by name).
Prints the unused entries with their source files; --delete removes source files all of whose
entries are unused (git rm). Run scripts/make_data.py client afterwards.
"""
import glob
import json
import os
import re
import subprocess
import sys
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SMART = os.path.join(ROOT, "data", "packages", "base", "smart")
MAP_FOLDERS = ("Actives", "Blocks", "Effects", "Animations")
ROOT_CLASSES = ("content.shop.", "content.SpectatorTeam", "content.ContentLockTree", "content.Team", "content.Levels",
                "content.Layout", "content.Music", "content.parallax.", "content.Parallax")


def strings(v, out):
    if isinstance(v, str):
        out.add(v)
        for part in re.split(r"[,\s]+", v):
            if part:
                out.add(part)
    elif isinstance(v, dict):
        for k, x in v.items():
            out.add(k)
            strings(x, out)
    elif isinstance(v, list):
        for x in v:
            strings(x, out)


def source_files():
    """content id -> source files (smart/**/*.txt, one file may hold several ids)"""
    where = {}
    for p in glob.glob(os.path.join(SMART, "**", "*.txt"), recursive=True):
        text = open(p, encoding="utf-8", errors="replace").read()
        for cid in re.findall(r"^id = (\S+)\s*$", text, re.M):
            where.setdefault(cid, set()).add(p)
    return where


def java_literals():
    lits = set()
    for p in glob.glob(os.path.join(ROOT, "*", "src", "**", "*.java"), recursive=True):
        lits.update(re.findall(r'"([A-Za-z0-9_.\-]+)"', open(p, encoding="utf-8", errors="replace").read()))
    return lits


def config_strings():
    """strings in the server configs and in the other packages the classic game loads"""
    out = set()
    for p in glob.glob(os.path.join(ROOT, "bin", "server", "*.json")):
        out.update(re.findall(r"[A-Za-z0-9_.\-]+", open(p, encoding="utf-8", errors="replace").read()))
    for pk in ("mainmenu", "lobby", "sounds"):
        p = os.path.join(ROOT, "bin", "client", "packages", pk + ".zip")
        if os.path.exists(p):
            with zipfile.ZipFile(p) as z:
                if "content.json" in z.namelist():
                    strings(json.loads(z.read("content.json")), out)
    return out


def main():
    z = zipfile.ZipFile(os.path.join(ROOT, "bin", "client", "packages", "base.zip"))
    content = json.loads(z.read("content.json"))["content"]
    where = source_files()
    lits = java_literals() | config_strings()

    roots = set()
    for cid, v in content.items():
        cls = v.get("class", "") if isinstance(v, dict) else ""
        if cls.startswith(ROOT_CLASSES) or cid in lits or cid.startswith("team-"):
            roots.add(cid)
        for p in where.get(cid, ()):
            rel = os.path.relpath(p, SMART).split(os.sep)[0]
            if rel in MAP_FOLDERS:
                roots.add(cid)

    used, todo = set(), list(roots)
    while todo:
        cid = todo.pop()
        if cid in used or cid not in content:
            continue
        used.add(cid)
        refs = set()
        strings(content[cid], refs)
        todo.extend(r for r in refs if r in content and r not in used)

    unused = sorted(set(content) - used)
    files = {}
    for cid in unused:
        for p in where.get(cid, ()):
            files.setdefault(p, []).append(cid)
    removable = [p for p, ids in files.items()
                 if all(c not in used for c in re.findall(r"^id = (\S+)\s*$",
                        open(p, encoding="utf-8", errors="replace").read(), re.M))]
    for cid in unused:
        print("unused", cid, "|", ", ".join(os.path.relpath(p, SMART) for p in where.get(cid, ())) or "-")
    print("%d of %d entries unused, %d source files removable" % (len(unused), len(content), len(removable)))
    if "--delete" in sys.argv and removable:
        subprocess.run(["git", "rm", "-q", "--"] + removable, check=True, cwd=ROOT)
        print("removed", len(removable))


if __name__ == "__main__":
    main()
