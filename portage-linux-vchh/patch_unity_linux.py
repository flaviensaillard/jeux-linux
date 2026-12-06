#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Convertit les fichiers Data d'une build Windows Unity 2019.4.38f1 (VCHH v9.5.0.1)
vers StandaloneLinux64 (target_platform = 24), OpenGLCore, mode fenêtré 1280x720,
sans rendu multithreadé, et transfère les shaders OpenGLCore depuis une build Linux
de référence (resources.assets + Resources/unity_builtin_extra).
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


def load_linux_shaders(asset_path: str) -> dict:
    if not asset_path or not os.path.isfile(asset_path):
        return {}
    env_lin = UnityPy.load(asset_path)
    shaders = {}
    for obj in env_lin.objects:
        if obj.type.name == "Shader":
            d = obj.read_typetree()
            name = d.get("m_ParsedForm", {}).get("m_Name") or d.get("m_Name")
            if name:
                shaders[name] = d
    return shaders


def replace_shaders_in_env(env, linux_shaders: dict) -> int:
    replaced = 0
    for obj in env.objects:
        if obj.type.name == "Shader":
            d = obj.read_typetree()
            name = d.get("m_ParsedForm", {}).get("m_Name") or d.get("m_Name")
            if name in linux_shaders:
                src_d = linux_shaders[name]
                # Préserve les champs attendus par le typetree cible 2019.4.38f1
                for k in list(d.keys()):
                    if k in src_d:
                        d[k] = src_d[k]
                obj.save_typetree(d)
                replaced += 1
    return replaced


def patch_data_dir(data_dir: str, linux_ref_data: str = "") -> None:
    linux_res_shaders = {}
    linux_ube_shaders = {}
    if linux_ref_data:
        lin_res = os.path.join(linux_ref_data, "resources.assets")
        lin_ube = os.path.join(linux_ref_data, "Resources", "unity_builtin_extra")
        linux_res_shaders = load_linux_shaders(lin_res)
        linux_ube_shaders = load_linux_shaders(lin_ube)
        all_ref = {**linux_ube_shaders, **linux_res_shaders}
        if all_ref:
            print(
                f"[INFO] Shaders Linux chargés depuis {linux_ref_data} : "
                f"{len(linux_res_shaders)} (resources.assets) + {len(linux_ube_shaders)} (unity_builtin_extra)"
            )
    else:
        all_ref = {}

    files = sorted(f for f in glob.glob(os.path.join(data_dir, "*")) if is_serialized_asset(f))
    ube_path = os.path.join(data_dir, "Resources", "unity_builtin_extra")
    if os.path.isfile(ube_path):
        files.append(ube_path)
    if not files:
        raise SystemExit(f"Aucun fichier Unity sérialisé trouvé dans {data_dir}")

    shaders_replaced_res = 0
    shaders_replaced_ube = 0

    for f in files:
        base = os.path.basename(f)
        if base == "globalgamemanagers.assets":
            backup = f + ".vchh-script-order.bak"
            if not os.path.exists(backup):
                import shutil
                shutil.copy2(f, backup)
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
                    d["fullscreenMode"] = 3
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
                        d["m_ExecutionOrder"] = -1000
                        obj.save_typetree(d)
                    elif d.get("m_ClassName") == "MainMenuNavigation":
                        d["m_ExecutionOrder"] = 0
                        obj.save_typetree(d)

        elif base == "resources.assets" and all_ref:
            shaders_replaced_res = replace_shaders_in_env(env, all_ref)

        elif base == "unity_builtin_extra" and all_ref:
            shaders_replaced_ube = replace_shaders_in_env(env, all_ref)

        data = env.file.save()
        with open(f, "wb") as fp:
            fp.write(data)

    ggm_check = UnityPy.load(os.path.join(data_dir, "globalgamemanagers"))
    assert ggm_check.file.target_platform == LINUX64_PLATFORM, "target_platform non appliqué"
    print(f"[OK] {len(files)} fichiers sérialisés convertis vers StandaloneLinux64 (24).")
    print("[OK] globalgamemanagers configuré en OpenGLCore + fenêtré 1280x720 + MT=False.")
    if shaders_replaced_res or shaders_replaced_ube:
        print(
            f"[OK] Shaders convertis pour Linux OpenGLCore : "
            f"{shaders_replaced_res} dans resources.assets, {shaders_replaced_ube} dans unity_builtin_extra."
        )
    else:
        print("[INFO] Aucun shader Linux transféré (fournissez --linux-ref-data).")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", required=True, help="Dossier *_Data cible à convertir pour Linux")
    ap.add_argument("--linux-ref-data", default="", help="Dossier *_Data d'une build Linux de référence (optionnel)")
    args = ap.parse_args()
    patch_data_dir(args.data_dir, args.linux_ref_data)


if __name__ == "__main__":
    main()
