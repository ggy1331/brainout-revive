"""BRAIN / OUT classic: cut the original base.zip down to the classic set (GGY, 2026-11-14).

Note: after deleting files from data/packages/base run make_data from a clean data/tmp/<client|server>/base
(make_data copies the package there without removing stale files and repacks a texture atlas only
when a picture is newer than it, so deleted models and textures would stay in the package).

Run after scripts/make_data.py client|server, for the client and the server package:
    python classic/classic_package.py bin/client/packages/base.zip
    python classic/classic_package.py bin/server/packages/base.zip
(the untouched package is kept next to it as base.zip.orig; re-running starts from it).

Classic set: AKMS, Makarov, M4A1, MP5, AK-74, SVD, TOZ-34, knife; HE grenade; perks vest and
helmet; player skins green and blue. Everything in it is owned by everyone from the start
(no unlock, no price), weapons have no skins and no upgrades. Every other shop item is disabled
(enabled = false: not in the menus, not given to bots).
"""
import json
import os
import shutil
import sys
import zipfile
import zlib

KEEP = {
    # weapons
    "sl-pri-akm", "sl-pri-ak74", "sl-pri-m4a1", "sl-pri-mp5", "sl-pri-svd", "sl-pri-toz34",
    "sl-sec-makarov", "sl-ml-knife",
    # gadget
    "sl-grn-he",
    # perks (and "no perk")
    "sl-pl-heavy", "sl-pl-helmet", "sl-pl-default",
    # player skins
    "sl-skin-green", "sl-skin-blue",
}
MARKER = "classic.txt"   # inside a processed package
# "nothing in this slot" items stay as they are
NONE_ITEMS = ("-none",)

SLOT_ITEM = "content.shop."   # every shop item class lives here (InstrumentSlotItem, PlayerSlotItem ...)
NOT_SLOT_ITEMS = {"content.shop.Shop"}


def is_slot_item(v):
    cls = v.get("class", "") if isinstance(v, dict) else ""
    return cls.startswith(SLOT_ITEM) and cls not in NOT_SLOT_ITEMS and "slot" in v


def cut(content):
    lock = content["unlock-tree"]["items"]
    shop = content["shop"]["items"]
    kept, hidden = [], 0
    for cid, v in content.items():
        if not is_slot_item(v):
            continue
        if cid in KEEP:
            v["access"] = "byDefault"
            lock.pop(cid, None)
            shop.pop(cid, None)
            inst = v.get("instrument")
            if isinstance(inst, dict):
                skins = inst.get("skins")
                if isinstance(skins, list) and skins:
                    inst.pop("skins")
                    inst["skin"] = skins[0]          # the default skin only
                inst.pop("upgrades", None)           # no attachments / upgrade chains
            kept.append(cid)
        elif not cid.endswith(NONE_ITEMS):
            v["enabled"] = False
            hidden += 1
    return kept, hidden


def main(path):
    original = path + ".orig"
    # a package without the marker is a fresh make_data build: it becomes the new original
    with zipfile.ZipFile(path) as z:
        processed = MARKER in z.namelist()
    if not processed or not os.path.exists(original):
        if processed:
            raise SystemExit(path + " is already processed and there is no .orig: run make_data again")
        shutil.copyfile(path, original)
    tmp = path + ".tmp"
    with zipfile.ZipFile(original) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        hashes = json.loads(src.read("__H")) if "__H" in src.namelist() else None
        for info in src.infolist():
            if info.filename == "__H":
                continue
            data = src.read(info.filename)
            if info.filename == "content.json":
                doc = json.loads(data)
                kept, hidden = cut(doc["content"])
                data = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
                if hashes is not None:
                    hashes["content.json"] = zlib.crc32(data)   # the package's file checksums
            dst.writestr(info, data)
        if hashes is not None:
            dst.writestr("__H", json.dumps(hashes, separators=(",", ":")))
        dst.writestr(MARKER, "processed by classic/classic_package.py\n")
    os.replace(tmp, path)
    missing = KEEP - set(kept)
    print("%s: kept %d, hidden %d%s" % (path, len(kept), hidden,
                                         ", MISSING " + ", ".join(sorted(missing)) if missing else ""))


if __name__ == "__main__":
    for p in sys.argv[1:]:
        main(p)
