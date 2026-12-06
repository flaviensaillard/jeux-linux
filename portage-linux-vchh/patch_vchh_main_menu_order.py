#!/usr/bin/env python3
"""Ensure girl registration runs before the main menu reads GameMasterGlobalData.girlsList."""
from pathlib import Path
import os
import shutil
import stat
import sys

try:
    import UnityPy
except ImportError:
    print("UnityPy manquant; installe-le dans un environnement Python isolé puis relance.", file=sys.stderr)
    raise SystemExit(2)

BACKUP_SUFFIX = ".vchh-script-order.bak"
ORDERS = {"RegisterGirl": -1000, "MainMenuNavigation": 0}


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {Path(sys.argv[0]).name} /path/to/globalgamemanagers.assets", file=sys.stderr)
        return 2
    target = Path(sys.argv[1])
    if not target.is_file():
        print(f"Asset Unity introuvable : {target}", file=sys.stderr)
        return 2

    env = UnityPy.load(str(target))
    found = set()
    changes = 0
    for obj in env.objects:
        if obj.type.name != "MonoScript":
            continue
        data = obj.read_typetree()
        class_name = data.get("m_ClassName")
        if class_name not in ORDERS:
            continue
        found.add(class_name)
        wanted = ORDERS[class_name]
        if int(data.get("m_ExecutionOrder", 0)) != wanted:
            data["m_ExecutionOrder"] = wanted
            obj.save_typetree(data)
            changes += 1

    if found != set(ORDERS):
        missing = sorted(set(ORDERS) - found)
        print("MonoScript(s) requis introuvable(s) : " + ", ".join(missing), file=sys.stderr)
        return 1
    if changes == 0:
        print(f"Ordre d'initialisation déjà correct : {target}")
        return 0

    backup = target.with_name(target.name + BACKUP_SUFFIX)
    if not backup.exists():
        shutil.copy2(target, backup)
    temp = target.with_name(target.name + ".vchh-tmp")
    try:
        temp.write_bytes(env.file.save())
        os.chmod(temp, stat.S_IMODE(target.stat().st_mode))
        os.replace(temp, target)
    finally:
        if temp.exists():
            temp.unlink()
    print(f"Ordre corrigé : RegisterGirl (-1000) avant MainMenuNavigation (0) dans {target}")
    print(f"Sauvegarde d'origine : {backup}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
