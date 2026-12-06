#!/usr/bin/env python3
"""Fix VCHH v9.5.0.1's Windows-only path split in RegisterGirl.Awake.

The game's missing-girl-file error handler splits FileNotFoundException.FileName
on '\\' and indexes the last two components. On Linux Mono, file names use '/';
when a girl asset is missing the handler itself throws IndexOutOfRangeException,
aborting girl registration and leaving the main menu with a null girlsList.
This narrowly patches the one IL char constant to '/' in Assembly-CSharp.dll.
"""
from pathlib import Path
import os
import shutil
import stat
import sys

# IL: FileNotFoundException.get_FileName(); new char[1] { '\\' };
# String.Split(char[]). This exact sequence is unique in the supported assembly.
PATTERN = bytes.fromhex("6f6902000a178d9000000125161f5c9d6f3701000a")
DELIMITER_OFFSET = 14
LINUX_PATTERN = PATTERN[:DELIMITER_OFFSET] + b"/" + PATTERN[DELIMITER_OFFSET + 1 :]
BACKUP_SUFFIX = ".vchh-path-fix.bak"


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {Path(sys.argv[0]).name} /path/to/Assembly-CSharp.dll", file=sys.stderr)
        return 2

    target = Path(sys.argv[1])
    if not target.is_file():
        print(f"Assembly introuvable : {target}", file=sys.stderr)
        return 2

    data = target.read_bytes()
    old_count = data.count(PATTERN)
    new_count = data.count(LINUX_PATTERN)
    if old_count == 0 and new_count == 1:
        print(f"Chemin Linux déjà corrigé : {target}")
        return 0
    if old_count != 1 or new_count != 0:
        print(
            "Version d'Assembly-CSharp.dll non reconnue; aucune modification effectuée "
            f"(motif Windows={old_count}, motif Linux={new_count}).",
            file=sys.stderr,
        )
        return 1

    backup = target.with_name(target.name + BACKUP_SUFFIX)
    if not backup.exists():
        shutil.copy2(target, backup)

    offset = data.find(PATTERN)
    patched = data[:offset] + LINUX_PATTERN + data[offset + len(PATTERN) :]
    temp = target.with_name(target.name + ".vchh-tmp")
    try:
        temp.write_bytes(patched)
        os.chmod(temp, stat.S_IMODE(target.stat().st_mode))
        os.replace(temp, target)
    finally:
        if temp.exists():
            temp.unlink()
    print(f"Compatibilité des chemins Linux appliquée : {target}")
    print(f"Sauvegarde d'origine : {backup}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
