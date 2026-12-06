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

try:
    import dnfile
except ImportError:
    print("dnfile manquant; installe-le avec: python -m pip install dnfile", file=sys.stderr)
    raise SystemExit(2)

# IL: FileNotFoundException.get_FileName(); new char[1] { '\\' };
# String.Split(char[]). Metadata tokens vary across game builds, so match the
# IL opcodes and verify the referenced MemberRef names/types in the PE metadata.
SIGNATURE_LENGTH = 21
DELIMITER_OFFSET = 14
BACKSLASH = ord("\\")
SLASH = ord("/")
BACKUP_SUFFIX = ".vchh-path-fix.bak"


def memberref_is(pe, token: int, name: str, namespace: str, type_name: str) -> bool:
    if token >> 24 != 0x0A:
        return False
    rid = token & 0x00FFFFFF
    rows = pe.net.mdtables.MemberRef.rows
    if rid == 0 or rid > len(rows):
        return False
    member = rows[rid - 1]
    parent = member.Class.row
    return (
        str(member.Name) == name
        and str(getattr(parent, "TypeNamespace", "")) == namespace
        and str(getattr(parent, "TypeName", "")) == type_name
    )


def matching_offsets(data: bytes, delimiter: int, pe) -> list[int]:
    """Find RegisterGirl's path-split IL sequence, independent of token numbers."""
    matches = []
    for offset in range(len(data) - SIGNATURE_LENGTH + 1):
        if (
            data[offset] == 0x6F
            and data[offset + 5] == 0x17
            and data[offset + 6] == 0x8D
            and data[offset + 11] == 0x25
            and data[offset + 12] == 0x16
            and data[offset + 13] == 0x1F
            and data[offset + 14] == delimiter
            and data[offset + 15] == 0x9D
            and data[offset + 16] == 0x6F
            and memberref_is(pe, int.from_bytes(data[offset + 1 : offset + 5], "little"),
                             "get_FileName", "System.IO", "FileNotFoundException")
            and memberref_is(pe, int.from_bytes(data[offset + 17 : offset + 21], "little"),
                             "Split", "System", "String")
        ):
            matches.append(offset)
    return matches


def main() -> int:
    if len(sys.argv) != 2:
        print(f"Usage: {Path(sys.argv[0]).name} /path/to/Assembly-CSharp.dll", file=sys.stderr)
        return 2

    target = Path(sys.argv[1])
    if not target.is_file():
        print(f"Assembly introuvable : {target}", file=sys.stderr)
        return 2

    data = target.read_bytes()
    try:
        pe = dnfile.dnPE(str(target))
    except Exception as exc:
        print(f"Assembly .NET illisible : {exc}", file=sys.stderr)
        return 1
    windows_offsets = matching_offsets(data, BACKSLASH, pe)
    linux_offsets = matching_offsets(data, SLASH, pe)
    if not windows_offsets and len(linux_offsets) == 1:
        print(f"Chemin Linux déjà corrigé : {target}")
        return 0
    if len(windows_offsets) != 1 or linux_offsets:
        print(
            "Version d'Assembly-CSharp.dll non reconnue; aucune modification effectuée "
            f"(signature Windows={len(windows_offsets)}, signature Linux={len(linux_offsets)}).",
            file=sys.stderr,
        )
        return 1

    backup = target.with_name(target.name + BACKUP_SUFFIX)
    if not backup.exists():
        shutil.copy2(target, backup)

    offset = windows_offsets[0] + DELIMITER_OFFSET
    patched = data[:offset] + bytes([SLASH]) + data[offset + 1 :]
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
