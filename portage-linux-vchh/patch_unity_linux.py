#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Convertit les fichiers Data d'une build Windows Unity 2019.4.38f1 (VCHH v9.5.0.1)
vers StandaloneLinux64 (target_platform = 24), OpenGLCore, mode fenêtré 1280x720,
et transfère les shaders Linux depuis une build Linux de référence si fournie.
"""
import argparse
import glob
import os
import UnityPy

LINUX64_PLATFORM = 24
OPENGL_CORE_API = 17


def is_serialized_asset(path: str) -> bool:
    if not os.path.isfile(path):
        return False
    base = os.path.basename(path)
    if base.endswith((".resS", ".resource", ".info", ".config", ".bak", ".txt", ".json")):
        return False
    return (
        base in ("globalgamemanagers", "globalgamemanagers.assets", "resources.assets")
        or base.startswith("level")
        or (base.startswith("sharedassets") and base.endswith(".assets"))
    )


def load_linux_shaders(linux_res_path: str) -> dict:
    if not linux_res_path or not os.path.isfile(linux_res_path):
        return {}
    env_lin = UnityPy.load(linux_res_path)
    shaders = {}
    for obj in env_lin.objects:
        if obj.type.name == "Shader":
            d = obj.read_typetree()
            name = d.get("m_ParsedForm", {}).get("m_Name") or d.get("m_Name")
            if name:
                shaders[name] = d
    return shaders


def patch_data_dir(data_dir: str, linux_ref_data: str = "") -> None:
    linux_shaders = {}
    if linux_ref_data:
        lin_res = os.path.join(linux_ref_data, "resources.assets")
        linux_shaders = load_linux_shaders(lin_res)
        if linux_shaders:
            print(f"[INFO] {len(linux_shaders)} shaders Linux chargés depuis {lin_res}")
        else:
            print(f"[WARN] Aucun shader Linux trouvé dans {lin_res}")

    files = sorted(f for f in glob.glob(os.path.join(data_dir, "*")) if is_serialized_asset(f))
    ube_path = os.path.join(data_dir, "Resources", "unity_builtin_extra")
    if os.path.isfile(ube_path):
        files.append(ube_path)
    if not files:
        raise SystemExit(f"Aucun fichier Unity sérialisé trouvé dans {data_dir}")

    shaders_replaced = 0
    for f in files:
        base = os.path.basename(f)
        env = UnityPy.load(f)
        env.file._m_target_platform = LINUX64_PLATFORM

        if base == "globalgamemanagers":
            for obj in env.objects:
                if obj.type.name == "BuildSettings":
                    d = obj.read_typetree()
                    d["m_GraphicsAPIs"] = [OPENGL_CORE_API]
                    obj.save_typetree(d)
                elif obj.type.name == "PlayerSettings":
                    d = obj.read_typetree()
                    d["fullscreenMode"] = 3  # Windowed (évite crash RandR NVIDIA)
                    d["defaultIsNativeResolution"] = 0
                    d["defaultScreenWidth"] = 1280
                    d["defaultScreenHeight"] = 720
                    d["resizableWindow"] = 1
                    d["m_MTRendering"] = False
                    obj.save_typetree(d)

        elif base == "globalgamemanagers.assets":
            for obj in env.objects:
                if obj.type.name == "MonoScript":
                    d = obj.read_typetree()
                    if d.get("m_ClassName") == "RegisterGirl":
                        d["m_ExecutionOrder"] = -100
                        obj.save_typetree(d)

        elif base == "resources.assets" and linux_shaders:
            for obj in env.objects:
                if obj.type.name == "Shader":
                    d = obj.read_typetree()
                    name = d.get("m_ParsedForm", {}).get("m_Name") or d.get("m_Name")
                    if name in linux_shaders:
                        obj.save_typetree(linux_shaders[name])
                        shaders_replaced += 1

        data = env.file.save()
        with open(f, "wb") as fp:
            fp.write(data)

    # Vérification rapide post-écriture
    ggm_check = UnityPy.load(os.path.join(data_dir, "globalgamemanagers"))
    assert ggm_check.file.target_platform == LINUX64_PLATFORM, "target_platform non appliqué"
    print(f"[OK] {len(files)} fichiers sérialisés convertis vers StandaloneLinux64 (24).")
    print("[OK] globalgamemanagers configuré en OpenGLCore + mode fenêtré 1280x720.")
    if shaders_replaced:
        print(f"[OK] {shaders_replaced} shaders TextMeshPro convertis pour Linux OpenGLCore.")
    else:
        print("[INFO] Shaders TextMeshPro conservés (fournissez --linux-ref-data si le texte apparaît rose).")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True, help="Dossier *_Data cible à convertir pour Linux")
    ap.add_argument("--linux-ref-data", default="", help="Dossier *_Data d'une build Linux de référence (optionnel)")
    args = ap.parse_args()
    patch_data_dir(args.data_dir, args.linux_ref_data)


if __name__ == "__main__":
    main()
