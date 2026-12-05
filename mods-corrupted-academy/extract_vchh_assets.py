#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extrait rapidement (< 5s) les textures UI, fonds, icônes, cabines, clients,
cadeaux et portraits Nicole depuis Venus's Club Happy Hour vers ui_assets/.
"""
import argparse
import os
import re
import UnityPy

ASSET_FILES = (
    "resources.assets",
    "sharedassets0.assets",
    "sharedassets2.assets",
    "sharedassets3.assets",
    "sharedassets8.assets",
    "sharedassets23.assets",
    "sharedassets34.assets",
)

KEYWORDS = (
    "main_club", "main_booth", "booth", "client", "waiting", "crown",
    "drink", "cigarette", "pill", "condom", "gifts",
    "venuss_club", "main_booths", "gespote", "arrow", "muted", "unmuted",
    "sound", "mute", "mafia", "police", "investor", "powerbroker", "invest_",
    "office", "crime_office", "messy-office", "nicole-portrait_small",
    "finish_", "triple_finish", "double_finish", "foreplay_", "oral_",
    "sex_", "dance_", "pose_", "basic_dance", "modular_booths",
    "stripicon", "coach", "workout", "camgirl", "tennis_date", "sexy_01",
    "help_01", "pillows_01", "checkmark", "uisprite", "knob",
)


def safe_name(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_.-]+", "_", name.strip())


def should_extract(name: str, w: int, h: int) -> bool:
    if w < 24 or h < 24:
        return False
    nl = name.lower()
    if any(k in nl for k in KEYWORDS):
        return True
    return False


def extract_assets(unity_data_dir: str, out_dir: str) -> int:
    os.makedirs(out_dir, exist_ok=True)
    seen = {}

    for fn in ASSET_FILES:
        asset_path = os.path.join(unity_data_dir, fn)
        if not os.path.isfile(asset_path):
            continue
        try:
            env = UnityPy.load(asset_path)
        except Exception:
            continue
        for obj in env.objects:
            if obj.type.name != "Texture2D":
                continue
            try:
                d = obj.read()
                raw_name = d.m_Name or ""
                if not raw_name or not should_extract(raw_name, d.m_Width, d.m_Height):
                    continue
                sname = safe_name(raw_name)
                area = int(d.m_Width) * int(d.m_Height)
                if area <= seen.get(sname, -1):
                    continue
                out_file = os.path.join(out_dir, sname + ".png")
                if os.path.isfile(out_file):
                    seen[sname] = area
                    continue
                img = d.image
                if img is None:
                    continue
                img.save(out_file, "PNG", compress_level=1)
                seen[sname] = area
            except Exception:
                continue
    print(f"[OK] {len(seen)} textures UI extraites dans {out_dir}")
    return len(seen)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--unity-data", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    extract_assets(args.unity_data, args.out)


if __name__ == "__main__":
    main()
