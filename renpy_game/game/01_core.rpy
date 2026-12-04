init -1 python:
    import json
    import os
    import random
    import re
    import urllib.request

    PHASES = ["Matin", "Après-midi", "Soir", "Nuit"]

    CITY_LOCS = [
        {"id": "beach", "name": "Plage Dorée", "bg": "academy/bg/beach.webp", "px": 240, "py": 250, "color": "#f59e0b", "desc": "Profils à l'aise en maillot (Naturisme élevé)."},
        {"id": "pier", "name": "La Jetée", "bg": "academy/bg/pier.webp", "px": 190, "py": 490, "color": "#06b6d4", "desc": "Étudiantes et voyageuses au bord de l'eau."},
        {"id": "park", "name": "Parc Central", "bg": "academy/bg/park.webp", "px": 500, "py": 740, "color": "#10b981", "desc": "Promenade idéale pour recruter de futures élèves."},
        {"id": "mall", "name": "Centre Commercial", "bg": "academy/bg/mall.webp", "px": 840, "py": 380, "color": "#d946ef", "desc": "Boutiques, café et rencontres faciles."},
        {"id": "bar", "name": "Le Velvet Bar", "bg": "academy/bg/bar.webp", "px": 1030, "py": 580, "color": "#9333ea", "desc": "Ambiance nocturne : forte Ouverture pour le Club."},
        {"id": "shoot_studio", "name": "Studio Photo", "bg": "academy/bg/shoot_studio.webp", "px": 1300, "py": 150, "color": "#ec4899", "desc": "Séances photo pour monter Notoriété & Pose."},
        {"id": "academy", "name": "Corrupted Academy", "bg": "academy/bg/school_outside.webp", "px": 1610, "py": 520, "color": "#0ea5e9", "desc": "Bureau du Directeur, Examens et Diplômes."},
    ]

    CLUB_POLICIES_LIST = [
        {"id": "lapdance", "name": "Lapdance VIP", "cost": 350, "desc": "Autorise la danse privée (+25% gains)."},
        {"id": "topless", "name": "Service Topless", "cost": 600, "desc": "Augmente l'ouverture max et les pourboires."},
        {"id": "oral_service", "name": "Service Oral", "cost": 1200, "desc": "Débloque l'acte Oral en cabine."},
        {"id": "full_service", "name": "Service Complet", "cost": 2200, "desc": "Débloque l'acte Sex en cabine."},
        {"id": "double_shift", "name": "Soirées Spéciales VIP", "cost": 1800, "desc": "+40% clients VIP & Mafia."},
        {"id": "cream_finisher", "name": "Finitions Premium", "cost": 1500, "desc": "Gros bonus sur le choix du finisher."},
    ]

    def _repo_root():
        # Supporte le zip autonome (renpy_game/girlpacks) ET le repo Git (../girlpacks)
        local_gp = os.path.join(config.basedir, "girlpacks")
        if os.path.isdir(local_gp):
            return config.basedir
        return os.path.abspath(os.path.join(config.basedir, ".."))

    def _normalize_asset_path(p):
        if not p:
            return ""
        # Convertit "/assets/academy/..." -> "academy/..."
        p = str(p).strip()
        if p.startswith("/assets/"):
            return p[len("/assets/"):]
        if p.startswith("assets/"):
            return p[len("assets/"):]
        return p

    def load_initial_girls():
        girls = []
        gp_dir = os.path.join(_repo_root(), "girlpacks")
        if os.path.isdir(gp_dir):
            for folder in sorted(os.listdir(gp_dir)):
                fjson = os.path.join(gp_dir, folder, "fiche.json")
                if not os.path.isfile(fjson):
                    continue
                try:
                    with open(fjson, "r", encoding="utf-8") as fh:
                        raw = json.load(fh)
                    data = raw.get("girl") or raw
                    portraits = {}
                    for k, v in (data.get("portraits") or {}).items():
                        portraits[k] = _normalize_asset_path(v)
                    acad = data.get("academy") or {}
                    club = data.get("club") or {}
                    phys = data.get("physical") or {}
                    mem = data.get("memory") or {}
                    girls.append({
                        "id": data.get("id", folder),
                        "firstName": data.get("firstName", folder.split("_")[0].title()),
                        "fullName": data.get("fullName", folder.replace("_", " ").title()),
                        "stage": data.get("stage", "academy"),
                        "age": phys.get("age", 20),
                        "height": phys.get("height", 168),
                        "origin": data.get("origin", "unified"),
                        "personality": data.get("bio") or mem.get("personalityPrompt") or "Ambitieuse et curieuse",
                        "portraits": portraits,
                        # Stats Académie
                        "grades": int(acad.get("grades", 60)),
                        "corruption": int(acad.get("corruption", 15)),
                        "affection": int(acad.get("affection", 25)),
                        "obedience": int(acad.get("obedience", 20)),
                        "fear": int(acad.get("fear", 5)),
                        "naturism": int(acad.get("naturism", 10)),
                        "examsTaken": int(acad.get("examsCompleted", acad.get("examsTaken", 0))),
                        "graduated": bool(acad.get("graduatedDay")),
                        # Stats Club
                        "openness": int(club.get("openness", 20)),
                        "energy": int(club.get("energy", 100)),
                        "stamina": int(club.get("stamina", 75)),
                        "specialty": club.get("specialty", "foreplay"),
                        "alumniDiscount": bool(data.get("alumniDiscountApplied", False)),
                        # Santé & Grossesse
                        "contraception": "none",  # none, pill, condom
                        "pregnant": False,
                        "pregnancyDay": 0,
                        "lactating": False,
                        "sti": False,
                        "onLeaveDays": 0,
                        "births": 0,
                        # Mémoire IA
                        "chatHistory": [],
                        "lifeEvents": [],
                        "promises": [],
                    })
                except Exception:
                    pass

        if not any(x["id"] == "nicole_aniston" for x in girls):
            girls.append({
                "id": "nicole_aniston",
                "firstName": "Nicole",
                "fullName": "Nicole Aniston",
                "stage": "club",
                "age": 26,
                "height": 168,
                "origin": "club",
                "personality": "Assistante de direction du Venus's Club : organisée, complice et redoutable en affaires.",
                "portraits": {
                    "portrait": "club/girls/nicole_aniston/portrait.webp",
                    "portrait25": "club/girls/nicole_aniston/portrait25.webp",
                    "portrait75": "club/girls/nicole_aniston/portrait75.webp",
                    "portrait100": "club/girls/nicole_aniston/portrait100.webp",
                },
                "grades": 95, "corruption": 70, "affection": 65, "obedience": 55, "fear": 0, "naturism": 60,
                "examsTaken": 5, "graduated": True,
                "openness": 75, "energy": 100, "stamina": 95, "specialty": "vip", "alumniDiscount": False,
                "contraception": "pill", "pregnant": False, "pregnancyDay": 0, "lactating": False, "sti": False, "onLeaveDays": 0, "births": 0,
                "chatHistory": [], "lifeEvents": [], "promises": [],
            })

        if not girls:
            girls.append({
                "id": "elsa_jean",
                "firstName": "Elsa",
                "fullName": "Elsa Jean",
                "stage": "academy",
                "age": 20,
                "height": 160,
                "origin": "both",
                "personality": "Douce et curieuse",
                "portraits": {"clothed": "academy/girls/elsa_jean/clothed.webp"},
                "grades": 72, "corruption": 25, "affection": 35, "obedience": 30, "fear": 5, "naturism": 20,
                "examsTaken": 0, "graduated": False,
                "openness": 35, "energy": 100, "stamina": 85, "specialty": "oral", "alumniDiscount": False,
                "contraception": "none", "pregnant": False, "pregnancyDay": 0, "lactating": False, "sti": False, "onLeaveDays": 0, "births": 0,
                "chatHistory": [], "lifeEvents": [], "promises": [],
            })
        return girls

    def get_girl_portrait(g, mode="auto"):
        p = g.get("portraits") or {}
        if mode == "club" or (mode == "auto" and g.get("stage") == "club"):
            op = g.get("openness", 0)
            tiers = []
            if op >= 85:
                tiers.append("portrait100")
            if op >= 65:
                tiers.append("portrait75")
            if op >= 40:
                tiers.append("portrait50")
            if op >= 20:
                tiers.append("portrait25")
            tiers.extend(["portrait", "clothed", "bikini", "underwear"])
            for k in tiers:
                if p.get(k) and renpy.loadable(p[k]):
                    return p[k]
        cor = g.get("corruption", 0)
        nat = g.get("naturism", 0)
        lvl = max(cor, nat)
        acad_tiers = []
        if lvl >= 80:
            acad_tiers.append("bare")
        if lvl >= 60:
            acad_tiers.append("topless")
        if lvl >= 40:
            acad_tiers.append("underwear")
        if lvl >= 20:
            acad_tiers.append("bikini")
        acad_tiers.extend(["clothed", "portrait", "bikini", "underwear", "topless", "bare"])
        for k in acad_tiers:
            if p.get(k) and renpy.loadable(p[k]):
                return p[k]
        return "club/ui/client_01.webp"

    def get_girl_portrait_stage(g, stage_key):
        p = g.get("portraits") or {}
        if p.get(stage_key) and renpy.loadable(p[stage_key]):
            return p[stage_key]
        return get_girl_portrait(g)

    def _slugify(name):
        s = re.sub(r"[^a-z0-9]+", "_", str(name).lower()).strip("_")
        return s or "girl_pack"

    def _link_ext_images(sub_name, src_dir):
        if not os.path.isdir(src_dir):
            return None
        ext_root = os.path.join(config.gamedir, "images", "_ext")
        try:
            os.makedirs(ext_root, exist_ok=True)
            link_path = os.path.join(ext_root, sub_name)
            if os.path.islink(link_path) or os.path.exists(link_path):
                try:
                    os.unlink(link_path)
                except Exception:
                    pass
            if not os.path.exists(link_path):
                os.symlink(src_dir, link_path)
            return "_ext/" + sub_name
        except Exception:
            return None

    def _scan_club_girlpacks():
        found = []
        home = os.path.expanduser("~")
        roots = [
            os.path.join(config.basedir, "girlpacks_club"),
            os.path.join(config.basedir, "Girlpacks"),
            os.path.join(_repo_root(), "girlpacks_club"),
            os.path.join(home, "Games", "Club-liberte", "Girlpacks"),
            os.path.join(home, "Games", "Club-liberté", "Girlpacks"),
            "/mnt/data/home-anonym/Téléchargements/Club-liberte/Girlpacks",
            "/mnt/data/home-anonym/Téléchargements/Club-liberté/Girlpacks",
        ]
        seen_dirs = set()
        img_exts = (".webp", ".png", ".jpg", ".jpeg")
        for r in roots:
            if not os.path.isdir(r):
                continue
            for folder in sorted(os.listdir(r)):
                pdir = os.path.join(r, folder)
                if not os.path.isdir(pdir) or pdir in seen_dirs:
                    continue
                seen_dirs.add(pdir)
                desc = {}
                jdir = os.path.join(pdir, "JSON_data")
                if os.path.isdir(jdir):
                    for fn in sorted(os.listdir(jdir)):
                        if fn.lower().endswith(".json"):
                            try:
                                with open(os.path.join(jdir, fn), "r", encoding="utf-8", errors="ignore") as jf:
                                    desc = json.load(jf)
                                break
                            except Exception:
                                pass
                name = desc.get("name") or folder
                gid = _slugify(name)
                rel_prefix = _link_ext_images("club_" + gid, pdir)
                portraits = {}
                if rel_prefix:
                    idir = os.path.join(pdir, "images")
                    if os.path.isdir(idir):
                        for fn in os.listdir(idir):
                            fl = fn.lower()
                            if not fl.endswith(img_exts):
                                continue
                            stem = os.path.splitext(fl)[0]
                            if stem in ("portrait", "portrait25", "portrait50", "portrait75", "portrait100"):
                                portraits[stem] = rel_prefix + "/images/" + fn
                    if "portrait" not in portraits:
                        for root_w, _ds, fs in os.walk(pdir):
                            for fn in sorted(fs):
                                if fn.lower().endswith(img_exts) and "thumb" not in fn.lower():
                                    rel = os.path.relpath(os.path.join(root_w, fn), pdir).replace("\\", "/")
                                    portraits["portrait"] = rel_prefix + "/" + rel
                                    break
                            if "portrait" in portraits:
                                break
                found.append({
                    "id": gid,
                    "firstName": name.split(" ")[0],
                    "fullName": name,
                    "stage": "club_pool",
                    "age": int(desc.get("age", 21) or 21),
                    "height": int(desc.get("height", 166) or 166),
                    "origin": "club_pack",
                    "personality": "Recrue GirlPack Venus's Club (%s)" % folder,
                    "portraits": portraits,
                    "grades": 65, "corruption": 35, "affection": 30, "obedience": 30, "fear": 0, "naturism": 35,
                    "examsTaken": 0, "graduated": False,
                    "openness": int(desc.get("openness", 25) or 25),
                    "energy": 100, "stamina": 85, "specialty": "foreplay", "alumniDiscount": False,
                    "contraception": "none", "pregnant": False, "pregnancyDay": 0, "lactating": False, "sti": False, "onLeaveDays": 0, "births": 0,
                    "chatHistory": [], "lifeEvents": ["GirlPack Club importé (%s)" % folder], "promises": [],
                    "_ext_video_dir": os.path.join(pdir, "videos"),
                })
        return found

    def _scan_academy_mods():
        found = []
        home = os.path.expanduser("~")
        roots = [
            os.path.join(config.basedir, "mods_academy"),
            os.path.join(config.basedir, "downloaded_mods"),
            os.path.join(_repo_root(), "mods_academy"),
            os.path.join(home, "Games", "CorruptedSchool", "downloaded_mods"),
            os.path.join(home, "Games", "CorruptedSchool", "game", "mods"),
            os.path.join(home, "Games", "CorruptedSchool", "game", "girls"),
            os.path.join(home, "Games", "CorruptedSchool", "game", "mothers"),
        ]
        seen_manifests = set()
        img_exts = (".webp", ".png", ".jpg", ".jpeg")
        for r in roots:
            if not os.path.isdir(r):
                continue
            for root_w, _ds, files in os.walk(r):
                if "manifest.json" not in files:
                    continue
                mpath = os.path.join(root_w, "manifest.json")
                if mpath in seen_manifests:
                    continue
                seen_manifests.add(mpath)
                try:
                    with open(mpath, "r", encoding="utf-8", errors="ignore") as mf:
                        m = json.load(mf)
                except Exception:
                    m = {}
                mod_type = str(m.get("type", "")).lower()
                if mod_type and mod_type not in ("girl", "student", "mother", "character", ""):
                    continue
                raw_name = m.get("character_name") or m.get("name") or os.path.basename(root_w)
                gid = _slugify(m.get("character_id") or m.get("id") or raw_name)
                rel_prefix = _link_ext_images("acad_" + gid, root_w)
                portraits = {}
                if rel_prefix:
                    for rw2, _ds2, fs2 in os.walk(root_w):
                        for fn in sorted(fs2):
                            fl = fn.lower()
                            if not fl.endswith(img_exts):
                                continue
                            rel = os.path.relpath(os.path.join(rw2, fn), root_w).replace("\\", "/")
                            for key in ("clothed", "bikini", "underwear", "topless", "bare", "portrait"):
                                if key in fl and key not in portraits:
                                    portraits[key] = rel_prefix + "/" + rel
                            if "clothed" not in portraits and "icon" not in fl:
                                portraits.setdefault("fallback", rel_prefix + "/" + rel)
                    if "clothed" not in portraits and "fallback" in portraits:
                        portraits["clothed"] = portraits["fallback"]
                if not portraits:
                    continue
                stage = "mother" if ("mother" in mod_type or "mothers" in root_w.lower()) else "academy"
                found.append({
                    "id": gid,
                    "firstName": str(raw_name).split(" ")[0],
                    "fullName": str(raw_name),
                    "stage": stage,
                    "age": int(m.get("age", 20) or 20),
                    "height": int(m.get("height", 167) or 167),
                    "origin": "academy_mod",
                    "personality": m.get("description") or "Personnage importé depuis Corrupted-Mods Academy",
                    "portraits": portraits,
                    "grades": 60, "corruption": 20, "affection": 25, "obedience": 20, "fear": 5, "naturism": 15,
                    "examsTaken": 0, "graduated": False,
                    "openness": 20, "energy": 100, "stamina": 80, "specialty": "foreplay", "alumniDiscount": False,
                    "contraception": "none", "pregnant": False, "pregnancyDay": 0, "lactating": False, "sti": False, "onLeaveDays": 0, "births": 0,
                    "chatHistory": [], "lifeEvents": ["Mod Corrupted Academy chargé"], "promises": [],
                    "_ext_video_dir": root_w,
                })
        return found

    def sync_girls_from_disk():
        fresh = load_initial_girls()
        ext_club = _scan_club_girlpacks()
        ext_acad = _scan_academy_mods()
        all_sources = fresh + ext_acad + ext_club

        existing_map = {g["id"]: g for g in (store.girls or [])}
        merged = list(store.girls or [])
        added = 0
        for src in all_sources:
            gid = src["id"]
            if gid in existing_map:
                cur = existing_map[gid]
                if src.get("portraits"):
                    cur_p = cur.get("portraits") or {}
                    for pk, pv in src["portraits"].items():
                        if pv:
                            cur_p[pk] = pv
                    cur["portraits"] = cur_p
                if src.get("_ext_video_dir"):
                    cur["_ext_video_dir"] = src["_ext_video_dir"]
            else:
                merged.append(src)
                existing_map[gid] = src
                added += 1
        store.girls = merged
        store.pack_scan_summary = {
            "base": len(fresh),
            "club_packs": len(ext_club),
            "academy_mods": len(ext_acad),
            "added": added,
        }
        return store.pack_scan_summary

    def find_local_videos(g, direction="academy"):
        vids = []
        root = _repo_root()
        exts = (".webm", ".mp4", ".mkv", ".ogv")
        search_dirs = [
            os.path.join(root, "girlpacks", g["id"], "videos", direction),
            os.path.join(root, "girlpacks", g["id"], "videos"),
        ]
        if g.get("_ext_video_dir"):
            search_dirs.append(g["_ext_video_dir"])
        # Dossiers Linux Mint classiques s'ils existent
        home = os.path.expanduser("~")
        for base in [
            os.path.join(home, "Games", "CorruptedSchool", "game", "videos"),
            os.path.join(home, "Games", "Club-liberte", "Girlpacks"),
            os.path.join(home, "Games", "Club-liberté", "Girlpacks"),
            "/mnt/data/home-anonym/Téléchargements/CorruptedSchool/game/videos",
            "/mnt/data/home-anonym/Téléchargements/Club-liberte/Girlpacks",
            "/mnt/data/home-anonym/Téléchargements/Club-liberté/Girlpacks",
            os.path.join(home, "Téléchargements", "CorruptedSchool", "game", "videos"),
            os.path.join(home, "Téléchargements", "Club-liberté", "Girlpacks"),
        ]:
            if os.path.isdir(base):
                search_dirs.append(os.path.join(base, g["id"]))
                search_dirs.append(os.path.join(base, g["fullName"]))
        seen = set()
        for d in search_dirs:
            if not os.path.isdir(d):
                continue
            for r, _dirs, files in os.walk(d):
                for f in sorted(files):
                    if f.lower().endswith(exts):
                        full = os.path.join(r, f)
                        if full not in seen:
                            seen.add(full)
                            vids.append(full)
        return vids

    def is_eligible_graduation(g):
        return g["stage"] == "academy" and g["grades"] >= 55 and g["corruption"] >= 35 and g["examsTaken"] >= 2

    def graduate_girl_to(g, target_stage="alumni"):
        g["graduated"] = True
        g["alumniDiscount"] = True
        g["stage"] = target_stage
        # Pont de stats Académie -> Club
        g["openness"] = max(g["openness"], min(95, int(g["corruption"] * 0.85 + g["naturism"] * 0.25)))
        g["stamina"] = max(g["stamina"], min(100, 60 + g["examsTaken"] * 6))
        g["lifeEvents"].append("Diplômée de Corrupted Academy (Jour %d)" % store.day)
        store.prestige += 8
        store.reputation += 4

    def compute_club_recruit_cost(g):
        base = 650 + g["openness"] * 6
        if g.get("alumniDiscount"):
            discount = 0.75 if g["grades"] >= 80 else 0.50
            return max(0, int(base * (1.0 - discount)))
        return base

    def generate_street_girl(loc):
        firsts = ["Léa", "Camille", "Jade", "Chloé", "Inès", "Mila", "Zoé", "Nina", "Eva", "Clara"]
        lasts = ["Morel", "Laurent", "Mercier", "Blanc", "Garnier", "Roux", "Faure", "Dupuis"]
        fn = random.choice(firsts)
        ln = random.choice(lasts)
        sample_ids = ["alexa_flexy", "alice_green", "dakota_tyler", "gina_valentina", "kira_noir", "elsa_jean"]
        sid = random.choice(sample_ids)
        return {
            "id": "street_%s_%d" % (fn.lower(), random.randint(100, 999)),
            "firstName": fn,
            "fullName": "%s %s" % (fn, ln),
            "stage": "street",
            "age": random.randint(19, 24),
            "height": random.randint(160, 176),
            "origin": "street",
            "personality": "Rencontrée près de %s" % loc["name"],
            "portraits": {
                "clothed": "academy/girls/%s/clothed.webp" % sid,
                "bikini": "academy/girls/%s/bikini.webp" % sid,
                "underwear": "academy/girls/%s/underwear.webp" % sid,
                "topless": "academy/girls/%s/topless.webp" % sid,
                "bare": "academy/girls/%s/bare.webp" % sid,
            },
            "grades": random.randint(45, 70),
            "corruption": 30 if loc["id"] == "bar" else random.randint(10, 25),
            "affection": 25,
            "obedience": 20,
            "fear": 0,
            "naturism": 35 if loc["id"] == "beach" else random.randint(10, 25),
            "examsTaken": 0, "graduated": False,
            "openness": 45 if loc["id"] == "bar" else 25,
            "energy": 100, "stamina": 80, "specialty": "foreplay", "alumniDiscount": False,
            "contraception": "none", "pregnant": False, "pregnancyDay": 0, "lactating": False, "sti": False, "onLeaveDays": 0, "births": 0,
            "chatHistory": [], "lifeEvents": ["Rencontrée à %s (Jour %d)" % (loc["name"], store.day)], "promises": [],
        }

    def spawn_booth_clients(count):
        names = ["Marc V.", "Lucas D.", "Don Vittorio", "Inspecteur Moreau", "Julien R.", "Alexandre K."]
        acts = [("foreplay", "Préliminaires", 160), ("oral", "Service Oral", 240), ("sex", "Service Complet", 360)]
        finishers = ["Classique", "Gorge profonde", "Visage", "Intérieur"]
        res = []
        for i in range(1, count + 1):
            roll = random.random()
            ctype = "MAFIA" if roll < 0.16 else ("POLICE" if roll < 0.28 else ("VIP" if roll < 0.55 else "STANDARD"))
            act_id, act_lbl, pay = random.choice(acts)
            if ctype == "VIP":
                pay = int(pay * 1.5)
            elif ctype == "MAFIA":
                pay = int(pay * 1.8)
            res.append({
                "booth": i,
                "clientName": random.choice(names),
                "clientType": ctype,
                "actId": act_id,
                "actLabel": act_lbl,
                "payout": pay,
                "finisher": random.choice(finishers),
                "girlId": None,
                "status": "waiting",  # waiting, active, done
                "drinkServed": False,
            })
        return res

    def resolve_booth(b):
        if not b.get("girlId"):
            return
        g = next((x for x in store.girls if x["id"] == b["girlId"]), None)
        if not g:
            return
        bonus = 1.25 if b["drinkServed"] else 1.0
        if g["pregnant"] or g["lactating"]:
            bonus += 0.35
        earned = int(b["payout"] * bonus)
        store.money += earned
        store.reputation += 2
        g["energy"] = max(5, g["energy"] - 18)
        g["openness"] = min(100, g["openness"] + 3)

        # Risque grossesse & MST selon contraception
        if b["actId"] == "sex" and not g["pregnant"]:
            preg_chance = 0.20 if g["contraception"] == "none" else (0.04 if g["contraception"] == "condom" else 0.01)
            if random.random() < preg_chance:
                g["pregnant"] = True
                g["pregnancyDay"] = 1
                g["lifeEvents"].append("Début de grossesse (Jour %d)" % store.day)
                renpy.notify("%s attend un heureux événement !" % g["fullName"])
        if g["contraception"] != "condom" and random.random() < 0.06:
            g["sti"] = True
            renpy.notify("Alerte Infirmerie : %s a besoin d'un dépistage." % g["fullName"])

        b["status"] = "done"
        renpy.notify("+%d$ en Cabine #%d (%s)" % (earned, b["booth"], g["fullName"]))

    def advance_phase_step():
        store.phase_idx += 1
        if store.phase_idx >= len(PHASES):
            store.phase_idx = 0
            store.day += 1
            # Progression journalière : repos, grossesses, congés, litiges
            for g in store.girls:
                g["energy"] = min(100, g["energy"] + 40)
                if g["onLeaveDays"] > 0:
                    g["onLeaveDays"] -= 1
                if g["pregnant"]:
                    g["pregnancyDay"] += 1
                    if g["pregnancyDay"] >= 10:
                        g["pregnant"] = False
                        g["pregnancyDay"] = 0
                        g["lactating"] = True
                        g["onLeaveDays"] = 2
                        g["births"] += 1
                        store.pending_birth_girl_id = g["id"]
            # Rafraîchir les cabines pour la nouvelle journée
            store.booths = spawn_booth_clients(store.booth_count)
            # Revenu passif sponsors
            store.money += 180 + store.prestige * 3
            renpy.notify("Nouveau jour : Jour %d !" % store.day)
        else:
            renpy.notify("Phase : %s (Jour %d)" % (PHASES[store.phase_idx], store.day))

    def detect_ollama_model():
        try:
            req = urllib.request.Request("http://127.0.0.1:11434/api/tags", method="GET")
            with urllib.request.urlopen(req, timeout=1.5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                models = [m.get("name") for m in data.get("models", []) if m.get("name")]
                if models:
                    for pref in ["qwen3.5-abliterated", "dolphin3", "qwen3.5", "qwen3"]:
                        for m in models:
                            if pref in m.lower():
                                return m
                    return models[0]
        except Exception:
            pass
        return None

    def ask_ollama_girl(g, user_msg):
        model = store.ollama_model or detect_ollama_model()
        if not model:
            # Fallback intelligent hors-ligne
            g["affection"] = min(100, g["affection"] + 3)
            return "%s te sourit doucement : « %s... J'aime quand tu viens me parler directement ici. » (Mode hors-ligne — lance Ollama pour les réponses IA complètes)" % (g["firstName"], user_msg[:45])
        store.ollama_model = model
        sys_prompt = (
            "Tu es %s (%d ans) dans un jeu Visual Novel (Corrupted Academy & Venus's Club). "
            "Personnalité: %s. Affection:%d%%, Obéissance:%d%%, Ouverture:%d%%. "
            "Réponds à la 1re personne en français naturel, immersif et expressif (2 à 4 phrases max)."
        ) % (g["fullName"], g["age"], g["personality"], g["affection"], g["obedience"], g["openness"])

        msgs = [{"role": "system", "content": sys_prompt}]
        for h in g["chatHistory"][-6:]:
            msgs.append(h)
        msgs.append({"role": "user", "content": user_msg})

        payload = {
            "model": model,
            "messages": msgs,
            "stream": False,
            "keep_alive": "15m",
            "options": {"num_ctx": 2048, "num_predict": 180, "temperature": 0.8},
        }
        if "qwen3" in model.lower():
            payload["think"] = False

        try:
            req = urllib.request.Request(
                "http://127.0.0.1:11434/api/chat",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
                reply = (raw.get("message") or {}).get("content", "").strip()
                reply = re.sub(r"<think>[\s\S]*?</think>", "", reply, flags=re.IGNORECASE).strip()
                if not reply:
                    reply = "Elle hoche la tête avec un petit sourire complice."
                g["chatHistory"].append({"role": "user", "content": user_msg})
                g["chatHistory"].append({"role": "assistant", "content": reply})
                g["affection"] = min(100, g["affection"] + 4)
                return reply
        except Exception as e:
            return "%s te regarde attentivement. (Erreur Ollama : %s)" % (g["firstName"], str(e)[:60])

default day = 1
default phase_idx = 0
default money = 3500
default prestige = 25
default reputation = 25
default assistant_points = 12
default booth_count = 3
default legal_risk = 10
default girls = load_initial_girls()
default unlocked_policies = ["lapdance"]
default booths = spawn_booth_clients(3)
default conflicts = [{"id": "c1", "g1": "elsa_jean", "g2": "piper_perri", "reason": "Rivalité en loge VIP", "severity": 45}]
default lawsuits = []
default selected_girl_id = "elsa_jean"
default current_loc_id = "academy"
default hovered_tip = "Clique sur un lieu pour explorer, recruter ou passer au Venus's Club."
default ollama_model = None
default pending_birth_girl_id = None
default babies_in_club = 0
default babies_in_academy = 0
default babies_adopted = 0
default current_screen_name = "city_map_screen"
default class_page = 0
default pack_scan_summary = {"base": 0, "club_packs": 0, "academy_mods": 0, "added": 0}

label after_load:
    $ sync_girls_from_disk()
    return
