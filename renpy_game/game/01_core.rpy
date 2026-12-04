default game_day = 1
default phase_idx = 0
default money = 3500
default academy_prestige = 30
default club_rep = 25
default pta_suspicion = 15
default connections = 15
default nicole_ap = 25
default nicole_affection = 40
default nicole_openness = 35
default club_investments = 0
default total_clients_served = 0
default total_exams_done = 0

default active_girl_id = "elsa_jean"
default active_location_id = "academy"
default current_screen_name = "city_map_screen"
default academy_tab = "students"
default club_tab = "overview"
default classroom_page = 0
default policy_filter_cat = "all"
default teaching_style = "suggestive"

default last_event_msg = "Bienvenue ! Gérez Corrupted Academy le jour et Venus's Club la nuit."
default last_ai_reply = ""
default ai_input_text = ""

default girls_db = {}
default girls_order = []
default conflicts_list = []
default lawsuits_list = []
default booth_clients = {}
default pending_finisher_booth = -1

default unlocked_policies = ["dance"]
default club_improvements = {
    "new_booths": 0, "bar": 0, "security": 0, "advertisements": 0,
    "lounge": 0, "dressing_room": 0, "maid": 0, "secretary": 0, "broker": 0
}
default active_crime_services = []
default owned_costumes = []
default active_academy_rules = []
default active_academy_upgrades = []
default owned_personal_upgrades = []
default active_sponsors = []
default claimed_missions = []
default active_video_path = ""

default ext_club_packs = []
default ext_academy_mods = []
default custom_portrait_map = {}

init python:
    import json, os, random, re

    def _repo_asset_dir():
        return os.path.join(config.gamedir, "images")

    def _slugify(name):
        s = re.sub(r'[^a-z0-9]+', '_', (name or "").lower()).strip('_')
        return s or "girl"

    def _link_ext_images(gid, img_dir, preview_path=None):
        p_map = {}
        if preview_path and os.path.isfile(preview_path):
            p_map["default"] = preview_path
        if not img_dir or not os.path.isdir(img_dir):
            return p_map
        files = sorted([
            os.path.join(img_dir, f) for f in os.listdir(img_dir)
            if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
        ])
        if files and "default" not in p_map:
            p_map["default"] = files[0]
        for f in files:
            low = os.path.basename(f).lower()
            if "nude" in low or "naked" in low:
                p_map["naked"] = f
            elif "lingerie" in low or "topless" in low or "bikini" in low:
                p_map["lingerie"] = f
            elif "portrait" in low or "clothed" in low or "uniform" in low:
                p_map["clothed"] = f
        if files:
            p_map.setdefault("clothed", files[0])
            p_map.setdefault("lingerie", files[min(1, len(files)-1)])
            p_map.setdefault("naked", files[-1])
        return p_map

    def _scan_club_girlpacks(db, order):
        found = []
        roots = [
            os.path.normpath(os.path.join(config.basedir, "girlpacks_club")),
            os.path.expanduser("~/Games/Club-liberté/Girlpacks"),
            os.path.expanduser("~/Téléchargements/Club-liberté/Girlpacks"),
        ]
        for root in roots:
            if not os.path.isdir(root):
                continue
            for entry in sorted(os.listdir(root)):
                pdir = os.path.join(root, entry)
                if not os.path.isdir(pdir):
                    continue
                desc_file = os.path.join(pdir, "JSON_data", "Description.json")
                if not os.path.isfile(desc_file):
                    continue
                try:
                    with open(desc_file, "r", encoding="utf-8", errors="ignore") as f:
                        meta = json.load(f)
                except Exception:
                    meta = {}
                name = meta.get("Name") or meta.get("name") or entry
                gid = _slugify(name)
                img_dir = os.path.join(pdir, "images")
                prev = os.path.join(pdir, "Preview.jpg")
                pmap = _link_ext_images(gid, img_dir, prev)
                if pmap:
                    custom_portrait_map[gid] = pmap
                vid_dir = os.path.join(pdir, "videos")
                vcount = len([v for v in os.listdir(vid_dir) if v.lower().endswith((".webm", ".mp4"))]) if os.path.isdir(vid_dir) else 0
                found.append({"name": name, "id": gid, "source": root, "videos": vcount})
                if gid not in db:
                    db[gid] = {
                        "id": gid, "name": name, "age": int(meta.get("Age", 21)),
                        "stage": "club", "role": "club", "location": "bar",
                        "affection": 30, "corruption": 45, "obedience": 40, "naturism": 45,
                        "grades": 65, "fame": 25, "openness": 40, "energy": 100, "stamina": 100,
                        "examsCompleted": 0, "backOfficeRole": "none", "costume": "",
                        "contraception": False, "pregnantDays": 0, "postPartumDays": 0,
                        "lactating": False, "sti": "healthy", "onLeaveDays": 0, "birthsCount": 0,
                        "traits": meta.get("Traits", []) if isinstance(meta.get("Traits"), list) else ["GirlPack"],
                        "bio": meta.get("Description", "GirlPack Venus's Club."),
                        "portraits": {}, "ext_video_dir": vid_dir if os.path.isdir(vid_dir) else "",
                    }
                    order.append(gid)
                elif os.path.isdir(vid_dir):
                    db[gid]["ext_video_dir"] = vid_dir
        return found

    def _scan_academy_mods(db, order):
        found = []
        roots = [
            os.path.normpath(os.path.join(config.basedir, "mods_academy")),
            os.path.expanduser("~/Games/CorruptedSchool/downloaded_mods"),
            os.path.expanduser("~/Téléchargements/CorruptedSchool/downloaded_mods"),
        ]
        for root in roots:
            if not os.path.isdir(root):
                continue
            for dirpath, _dn, filenames in os.walk(root):
                if "manifest.json" not in filenames:
                    continue
                mpath = os.path.join(dirpath, "manifest.json")
                try:
                    with open(mpath, "r", encoding="utf-8", errors="ignore") as f:
                        meta = json.load(f)
                except Exception:
                    meta = {}
                name = meta.get("name") or meta.get("girl_name") or os.path.basename(dirpath)
                gid = _slugify(meta.get("id") or name)
                pmap = _link_ext_images(gid, os.path.join(dirpath, "images"), None)
                if not pmap:
                    pmap = _link_ext_images(gid, dirpath, None)
                if pmap:
                    custom_portrait_map[gid] = pmap
                found.append({"name": name, "id": gid, "source": dirpath})
                if gid not in db:
                    db[gid] = {
                        "id": gid, "name": name, "age": 19,
                        "stage": "academy", "role": "student", "location": "academy",
                        "affection": 20, "corruption": 15, "obedience": 25, "naturism": 15,
                        "grades": 55, "fame": 10, "openness": 20, "energy": 100, "stamina": 100,
                        "examsCompleted": 0, "backOfficeRole": "none", "costume": "",
                        "contraception": False, "pregnantDays": 0, "postPartumDays": 0,
                        "lactating": False, "sti": "healthy", "onLeaveDays": 0, "birthsCount": 0,
                        "traits": ["Mod Académie"], "bio": meta.get("description", "Mod externe Corrupted Academy."),
                        "portraits": {}, "ext_video_dir": os.path.join(dirpath, "videos") if os.path.isdir(os.path.join(dirpath, "videos")) else "",
                    }
                    order.append(gid)
        return found

    def sync_girls_from_disk():
        global girls_db, girls_order, ext_club_packs, ext_academy_mods
        gp_dir = os.path.join(config.basedir, "girlpacks")
        new_db = dict(girls_db) if girls_db else {}
        order = list(girls_order) if girls_order else []

        if os.path.isdir(gp_dir):
            for entry in sorted(os.listdir(gp_dir)):
                fpath = os.path.join(gp_dir, entry, "fiche.json")
                if not os.path.isfile(fpath):
                    continue
                try:
                    with open(fpath, "r", encoding="utf-8") as f:
                        raw = json.load(f)
                    data = raw.get("girl", raw)
                    gid = data.get("id") or entry
                    if gid in new_db:
                        for k in ("name", "age", "bio", "traits"):
                            if k in data:
                                new_db[gid][k] = data[k]
                        continue
                    aca = data.get("academy", {})
                    clb = data.get("club", {})
                    hea = data.get("health", {})
                    prt = data.get("portraits", {})
                    merged = {
                        "id": gid, "name": data.get("name", gid.title()), "age": int(data.get("age", 20)),
                        "stage": data.get("stage", "academy"),
                        "role": data.get("role", "mother" if data.get("stage") == "mother" else "student"),
                        "location": data.get("location", "academy"),
                        "affection": int(aca.get("affection", 25)), "corruption": int(aca.get("corruption", 20)),
                        "obedience": int(aca.get("obedience", 25)), "naturism": int(aca.get("naturism", 20)),
                        "grades": int(aca.get("grades", 60)), "fame": int(aca.get("fame", 15)),
                        "examsCompleted": int(aca.get("examsCompleted", 0)),
                        "openness": int(clb.get("openness", max(10, int(aca.get("corruption", 20))))),
                        "energy": int(clb.get("energy", 100)), "stamina": int(clb.get("stamina", 100)),
                        "backOfficeRole": clb.get("backOfficeRole", "none"), "costume": "",
                        "contraception": bool(hea.get("contraception", False)),
                        "pregnantDays": int(hea.get("pregnantDays", 0)),
                        "postPartumDays": int(hea.get("postPartumDays", 0)),
                        "lactating": bool(hea.get("lactating", False)),
                        "sti": hea.get("sti", "healthy"),
                        "onLeaveDays": int(hea.get("onLeaveDays", 0)),
                        "birthsCount": int(hea.get("birthsCount", 0)),
                        "traits": data.get("traits", []), "bio": data.get("bio", ""),
                        "portraits": {
                            "clothed": prt.get("academyClothed") or prt.get("club") or "",
                            "lingerie": prt.get("academyLingerie") or prt.get("academyClothed") or prt.get("club") or "",
                            "naked": prt.get("academyNaked") or prt.get("academyLingerie") or prt.get("club") or "",
                            "club": prt.get("club") or prt.get("academyClothed") or "",
                        },
                    }
                    new_db[gid] = merged
                    if gid not in order:
                        order.append(gid)
                except Exception:
                    pass

        ext_club_packs = _scan_club_girlpacks(new_db, order)
        ext_academy_mods = _scan_academy_mods(new_db, order)
        girls_db = new_db
        girls_order = order

    def load_girls_from_disk():
        sync_girls_from_disk()

    def get_girl(gid=None):
        if gid is None:
            gid = active_girl_id
        if gid in girls_db:
            return girls_db[gid]
        if girls_order:
            return girls_db[girls_order[0]]
        return None

    def get_girl_portrait(gid, mode="auto"):
        g = get_girl(gid)
        if not g:
            return "academy/girls/elsa_jean/clothed.webp"
        if gid in custom_portrait_map:
            pmap = custom_portrait_map[gid]
            if mode == "naked":
                return pmap.get("naked") or pmap.get("default")
            if mode == "lingerie":
                return pmap.get("lingerie") or pmap.get("default")
            return pmap.get("clothed") or pmap.get("default")
        p = g.get("portraits", {})
        if mode == "auto":
            if g["stage"] == "club":
                rel = p.get("club") or p.get("clothed")
            elif g["naturism"] >= 65:
                rel = p.get("naked") or p.get("lingerie") or p.get("clothed")
            elif g["naturism"] >= 35:
                rel = p.get("lingerie") or p.get("clothed")
            else:
                rel = p.get("clothed") or p.get("club")
        else:
            rel = p.get(mode) or p.get("clothed") or p.get("club")
        if rel:
            rel = rel.lstrip("/")
            if rel.startswith("assets/"):
                rel = rel[7:]
            if os.path.exists(os.path.join(_repo_asset_dir(), rel)):
                return rel
        return "academy/girls/elsa_jean/clothed.webp"

    def stage_label(stage):
        return {
            "academy": "Élève Académie",
            "mother": "Mère / PTA",
            "street": "En ville",
            "club": "Recrue Club",
        }.get(stage, stage)

    def stage_girls(stages):
        return [girls_db[gid] for gid in girls_order if gid in girls_db and girls_db[gid]["stage"] in stages]

    def can_graduate(g):
        return g["stage"] == "academy" and g["grades"] >= 70 and (g["corruption"] >= 40 or g["examsCompleted"] >= 3)

    def graduate_girl(gid):
        global last_event_msg
        g = get_girl(gid)
        if not g:
            return
        g["stage"] = "club"
        g["openness"] = max(g["openness"], int((g["corruption"] + g["naturism"]) / 2))
        g["energy"] = 100
        last_event_msg = "🎓 %s est diplômée et rejoint le Venus's Club (Ouverture %d) !" % (g["name"], g["openness"])

    def recruit_girl(gid, to_stage="academy", cost=0):
        global money, last_event_msg
        g = get_girl(gid)
        if not g:
            return False
        if cost > 0 and money < cost:
            last_event_msg = "Fonds insuffisants (%d$ requis)." % cost
            return False
        money -= cost
        g["stage"] = to_stage
        g["energy"] = 100
        last_event_msg = "✨ %s recrutée (%s) !" % (g["name"], stage_label(to_stage))
        return True

    def policy_unlocked(pol_id):
        return pol_id in unlocked_policies

    def buy_policy(pol_id):
        global money, last_event_msg
        pol = next((p for p in CLUB_POLICIES_LIST if p["id"] == pol_id), None)
        if not pol or pol_id in unlocked_policies:
            return
        if money < pol["cost"]:
            last_event_msg = "Fonds insuffisants (%d$ requis pour %s)." % (pol["cost"], pol["name"])
            return
        money -= pol["cost"]
        unlocked_policies.append(pol_id)
        last_event_msg = "📜 Politique débloquée : %s ! Les clients en cabine peuvent désormais la demander." % pol["name"]

    def buy_club_improvement(imp_id):
        global money, club_rep, connections, last_event_msg
        imp = next((i for i in CLUB_IMPROVEMENTS_LIST if i["id"] == imp_id), None)
        if not imp:
            return
        lvl = club_improvements.get(imp_id, 0)
        if lvl >= imp["max"]:
            return
        cost = imp["prices"][lvl]
        if money < cost:
            last_event_msg = "Fonds insuffisants (%d$ requis)." % cost
            return
        money -= cost
        club_improvements[imp_id] = lvl + 1
        club_rep = min(100, club_rep + 4)
        connections += 3
        sub = imp["subs"][lvl]
        last_event_msg = "🏗 Travaux terminés : %s (niv %d — %s) !" % (imp["name"], lvl + 1, sub)
        if imp_id == "new_booths":
            spawn_booth_clients()

    def buy_crime_service(srv_id):
        global money, last_event_msg
        srv = next((s for s in CRIME_SERVICES_LIST if s["id"] == srv_id), None)
        if not srv or srv_id in active_crime_services:
            return
        if money < srv["cost"]:
            last_event_msg = "Fonds insuffisants (%d$ requis)." % srv["cost"]
            return
        money -= srv["cost"]
        active_crime_services.append(srv_id)
        last_event_msg = "🕶 Service activé : %s (%d$/jour)." % (srv["name"], srv["fee"])

    def buy_costume(cos_id):
        global money, last_event_msg
        cos = next((c for c in CLUB_COSTUMES_LIST if c["id"] == cos_id), None)
        if not cos or cos_id in owned_costumes:
            return
        cost = int(cos["cost"] * (0.8 if "sp_boutique" in active_sponsors else 1.0))
        if money < cost:
            last_event_msg = "Fonds insuffisants (%d$ requis)." % cost
            return
        money -= cost
        owned_costumes.append(cos_id)
        last_event_msg = "👗 Tenue achetée : %s !" % cos["name"]

    def equip_costume(gid, cos_id):
        g = get_girl(gid)
        if g:
            g["costume"] = "" if g.get("costume") == cos_id else cos_id

    def buy_academy_rule(rule_id):
        global money, pta_suspicion, academy_prestige, last_event_msg
        r = next((x for x in ACADEMY_RULES_LIST if x["id"] == rule_id), None)
        if not r or rule_id in active_academy_rules:
            return
        if academy_prestige < r["reqPres"]:
            last_event_msg = "Prestige insuffisant (%d requis)." % r["reqPres"]
            return
        if money < r["cost"]:
            last_event_msg = "Fonds insuffisants (%d$ requis)." % r["cost"]
            return
        money -= r["cost"]
        active_academy_rules.append(rule_id)
        pta_suspicion = min(100, pta_suspicion + r["pta"])
        for g in stage_girls(["academy"]):
            g["corruption"] = min(100, g["corruption"] + r["cor"])
            g["naturism"] = min(100, g["naturism"] + r["nat"])
        last_event_msg = "⚖ Règle votée : %s ! (Suspicion PTA +%d)" % (r["name"], r["pta"])

    def sign_sponsor(sp_id):
        global academy_prestige, last_event_msg
        sp = next((x for x in ACADEMY_SPONSORS_LIST if x["id"] == sp_id), None)
        if not sp or sp_id in active_sponsors:
            return
        if academy_prestige < sp["reqPres"]:
            last_event_msg = "Prestige insuffisant (%d requis)." % sp["reqPres"]
            return
        active_sponsors.append(sp_id)
        last_event_msg = "🤝 Sponsor signé : %s (+%d$/semaine) !" % (sp["name"], sp["pay"])

    def buy_academy_upgrade(uid):
        global money, academy_prestige, pta_suspicion, last_event_msg
        u = next((x for x in ACADEMY_UPGRADES_LIST if x["id"] == uid), None)
        if not u or uid in active_academy_upgrades:
            return
        if money < u["cost"]:
            last_event_msg = "Fonds insuffisants (%d$)." % u["cost"]
            return
        money -= u["cost"]
        active_academy_upgrades.append(uid)
        academy_prestige = min(100, academy_prestige + u["pres"])
        if uid == "acad_gym":
            for g in stage_girls(["academy"]):
                g["naturism"] = min(100, g["naturism"] + 6)
        if uid == "acad_lounge":
            pta_suspicion = max(0, pta_suspicion - 15)
        last_event_msg = "🏫 Bâtiment amélioré : %s (+%d Prestige) !" % (u["name"], u["pres"])

    def buy_personal_upgrade(pid):
        global money, academy_prestige, club_rep, last_event_msg
        p = next((x for x in PERSONAL_UPGRADES_LIST if x["id"] == pid), None)
        if not p or pid in owned_personal_upgrades:
            return
        if money < p["cost"]:
            last_event_msg = "Fonds insuffisants (%d$)." % p["cost"]
            return
        money -= p["cost"]
        owned_personal_upgrades.append(pid)
        if pid == "pers_reputation":
            academy_prestige = min(100, academy_prestige + 10)
            club_rep = min(100, club_rep + 10)
        last_event_msg = "⭐ Compétence acquise : %s !" % p["name"]

    def resolve_conflict(cid, mode="mediate"):
        global money, last_event_msg
        idx = next((i for i, x in enumerate(conflicts_list) if x["id"] == cid), None)
        if idx is None:
            return
        cf = conflicts_list[idx]
        if mode == "gift":
            if money < 150:
                last_event_msg = "150$ requis."
                return
            money -= 150
        for gid in (cf["a"], cf["b"]):
            g = get_girl(gid)
            if g:
                g["affection"] = min(100, g["affection"] + 5)
        conflicts_list.pop(idx)
        last_event_msg = "🕊 Conflit apaisé (%s)." % cf["title"]

    def get_girl_videos(gid):
        g = get_girl(gid)
        if not g:
            return []
        vdir = g.get("ext_video_dir", "")
        if not vdir or not os.path.isdir(vdir):
            return []
        return sorted([
            os.path.join(vdir, f) for f in os.listdir(vdir)
            if f.lower().endswith((".webm", ".mp4", ".mkv"))
        ])

    def buy_ubuy_gift(gid, item_id):
        global money, last_event_msg
        g = get_girl(gid)
        it = next((x for x in UBUY_ITEMS_LIST if x["id"] == item_id), None)
        if not g or not it:
            return
        if money < it["cost"]:
            last_event_msg = "Fonds insuffisants (%d$ requis)." % it["cost"]
            return
        money -= it["cost"]
        g["affection"] = min(100, g["affection"] + it["aff"])
        g["corruption"] = min(100, g["corruption"] + it["cor"])
        g["naturism"] = min(100, g["naturism"] + it["nat"])
        last_event_msg = "🎁 %s offert à %s !" % (it["name"], g["name"])

    def girl_consents_to_act(g, act_id):
        pol = next((p for p in CLUB_POLICIES_LIST if p["id"] == act_id), None)
        if not pol:
            return (True, "")
        eff_open = g["openness"] + (12 if "negotiator" in active_crime_services else 0)
        if eff_open < pol["minOpen"]:
            return (False, "Ouverture %d/%d requise" % (eff_open, pol["minOpen"]))
        return (True, "")

    def available_finishers():
        fins = [p for p in CLUB_POLICIES_LIST if p["cat"] == "finisher" and p["id"] in unlocked_policies]
        if not fins:
            fins = [{"id": "none_finish", "name": "Fin classique (Pourboire standard)", "minOpen": 0}]
        return fins

    def spawn_booth_clients():
        global booth_clients
        total_booths = 2 + club_improvements.get("new_booths", 0)
        act_pols = [p for p in CLUB_POLICIES_LIST if p["cat"] != "finisher" and p["id"] in unlocked_policies]
        if not act_pols:
            act_pols = [CLUB_POLICIES_LIST[0]]
        types = ["VIP", "Mafia", "Touriste", "Habitué", "Inspecteur"]
        helps = [None, None, "drink", "cigarettes", "condoms", "drugs"]
        auto_map = {
            "drink": "auto_drinks" in active_crime_services or club_improvements.get("bar", 0) >= 5,
            "cigarettes": "auto_cigs" in active_crime_services,
            "condoms": "auto_condoms" in active_crime_services,
            "drugs": "auto_drugs" in active_crime_services,
        }
        new_map = {}
        for i in range(1, total_booths + 1):
            if i in booth_clients and booth_clients[i].get("assigned_gid"):
                new_map[i] = booth_clients[i]
                continue
            pol = random.choice(act_pols)
            ctype = random.choice(types)
            pay = int(95 + pol["minOpen"] * 3.5 + (60 if ctype in ("VIP", "Mafia") else 0))
            htype = random.choice(helps)
            new_map[i] = {
                "booth": i, "type": ctype, "act_id": pol["id"], "act": pol["name"],
                "pay": pay, "repGain": 2 + (2 if ctype == "VIP" else 0),
                "helpType": htype, "helpResolved": auto_map.get(htype, False) if htype else True,
                "assigned_gid": None,
            }
        booth_clients = new_map

    def resolve_booth_help(booth_idx):
        global money, last_event_msg
        cl = booth_clients.get(booth_idx)
        if not cl or cl.get("helpResolved"):
            return
        cl["helpResolved"] = True
        cl["pay"] += 45
        last_event_msg = "🍸 Service en Cabine #%d assuré (+45$ de pourboire)." % booth_idx

    def start_booth_service(booth_idx, gid):
        global pending_finisher_booth, last_event_msg
        g = get_girl(gid)
        cl = booth_clients.get(booth_idx)
        if not g or not cl:
            return
        if g["onLeaveDays"] > 0 or g["postPartumDays"] > 0:
            last_event_msg = "%s est en congé / repos." % g["name"]
            return
        if g["energy"] < 20:
            last_event_msg = "%s est trop fatiguée (%d%% énergie)." % (g["name"], g["energy"])
            return
        ok, reason = girl_consents_to_act(g, cl["act_id"])
        if not ok:
            last_event_msg = "❌ %s refuse %s (%s)." % (g["name"], cl["act"], reason)
            return
        cl["assigned_gid"] = gid
        pending_finisher_booth = booth_idx

    def complete_booth_service(booth_idx, finisher_id="none_finish"):
        global money, club_rep, connections, total_clients_served, pending_finisher_booth, last_event_msg
        cl = booth_clients.get(booth_idx)
        if not cl or not cl.get("assigned_gid"):
            return
        g = get_girl(cl["assigned_gid"])
        cos = g.get("costume", "")
        mult = 1.0
        if "accounting" in [girls_db[k]["backOfficeRole"] for k in girls_db]:
            mult += 0.15
        if cl["type"] == "Mafia" and "patronage" in active_crime_services:
            mult += 0.35
        if "coach" in active_crime_services:
            mult += 0.20
        if cos in ("costume_earnings", "costume_all"):
            mult += 0.25
        if cl.get("helpType") == "drink" and cl.get("helpResolved"):
            mult += 0.15 * club_improvements.get("bar", 0)
        if finisher_id != "none_finish":
            mult += 0.30
        pay = int(cl["pay"] * mult)
        e_loss = max(10, int(24 * (1.0 - 0.12 * club_improvements.get("maid", 0)) * (0.75 if cos in ("costume_energy", "costume_all") else 1.0)))
        g["energy"] = max(0, g["energy"] - e_loss)
        op_gain = 4 if cos in ("costume_skill", "costume_all") else 2
        g["openness"] = min(100, g["openness"] + op_gain)
        g["fame"] = min(100, g["fame"] + 2)
        rep_gain = cl["repGain"] + (2 if cos in ("costume_rep", "costume_all") else 0) + int(club_improvements.get("advertisements", 0))
        club_rep = min(100, club_rep + rep_gain)
        connections += 1 + club_improvements.get("secretary", 0)
        money += pay
        total_clients_served += 1

        if finisher_id in ("creampie", "group_finish") and not g["contraception"] and g["pregnantDays"] == 0:
            if random.random() < 0.35:
                g["pregnantDays"] = 1
                last_event_msg = "💵 +%d$ en Cabine #%d ! 🤰 %s vient de tomber enceinte !" % (pay, booth_idx, g["name"])
            else:
                last_event_msg = "💵 %s termine la Cabine #%d (+%d$, %d%% énergie)." % (g["name"], booth_idx, pay, g["energy"])
        else:
            last_event_msg = "💵 %s termine la Cabine #%d (+%d$, %d%% énergie)." % (g["name"], booth_idx, pay, g["energy"])

        if cl["type"] == "Inspecteur" and club_improvements.get("security", 0) == 0 and random.random() < 0.25:
            lawsuits_list.append({"id": "l_%d_%d" % (game_day, booth_idx), "title": "Plainte Inspecteur", "fine": 600, "daysLeft": 3})

        pending_finisher_booth = -1
        del booth_clients[booth_idx]
        spawn_booth_clients()

    def run_health_check(gid):
        global money, last_event_msg
        g = get_girl(gid)
        if not g:
            return
        if money < 80:
            last_event_msg = "Fonds insuffisants (80$)."
            return
        money -= 80
        g["sti"] = "healthy"
        last_event_msg = "🩺 Bilan médical complet pour %s : apte (RAS)." % g["name"]

    def toggle_contraception(gid):
        global money, last_event_msg
        g = get_girl(gid)
        if not g:
            return
        if not g["contraception"]:
            if money < 60:
                last_event_msg = "60$ requis."
                return
            money -= 60
        g["contraception"] = not g["contraception"]
        last_event_msg = "💊 Contraception %s pour %s." % ("activée" if g["contraception"] else "arrêtée", g["name"])

    def resolve_lawsuit(lid, mode="settle"):
        global money, connections, club_rep, last_event_msg
        idx = next((i for i, x in enumerate(lawsuits_list) if x["id"] == lid), None)
        if idx is None:
            return
        law = lawsuits_list[idx]
        if mode == "settle":
            if money < law["fine"]:
                last_event_msg = "Fonds insuffisants (%d$)." % law["fine"]
                return
            money -= law["fine"]
            lawsuits_list.pop(idx)
            last_event_msg = "⚖ Litige réglé à l'amiable (-%d$)." % law["fine"]
        elif mode == "influence":
            if connections < 10:
                last_event_msg = "10 Connexions requises."
                return
            connections -= 10
            lawsuits_list.pop(idx)
            last_event_msg = "🎩 Litige classé sans suite grâce à vos Connexions !"

    def claim_nicole_mission(mid):
        global money, nicole_ap, last_event_msg
        m = next((x for x in NICOLE_MISSIONS_LIST if x["id"] == mid), None)
        if not m or mid in claimed_missions:
            return
        val = {
            "clientsServed": total_clients_served,
            "examsDone": total_exams_done,
            "graduatedCount": len(stage_girls(["club"])),
            "policiesCount": len(unlocked_policies),
        }.get(m["stat"], 0)
        if val < m["target"]:
            last_event_msg = "Objectif non atteint (%d / %d)." % (val, m["target"])
            return
        claimed_missions.append(mid)
        money += m["rewardMoney"]
        nicole_ap += m["rewardAP"]
        last_event_msg = "🏆 Mission validée : +%d$ & +%d PA Nicole !" % (m["rewardMoney"], m["rewardAP"])

    def advance_phase(force_next_day=False):
        global phase_idx, game_day, money, pta_suspicion, academy_prestige, last_event_msg
        if force_next_day:
            phase_idx = 3
        phase_idx += 1
        logs = []
        if phase_idx >= len(PHASES):
            phase_idx = 0
            game_day += 1
            logs.append("☀ Jour %d" % game_day)
            ## Revenus Académie & Sponsors
            if "rule_tuition_1" in active_academy_rules:
                tu = 120 * len(stage_girls(["academy"]))
                money += tu
                if tu:
                    logs.append("Scolarité +%d$" % tu)
            if game_day % 7 == 0 and active_sponsors:
                sp_pay = sum(s["pay"] for s in ACADEMY_SPONSORS_LIST if s["id"] in active_sponsors)
                money += sp_pay
                logs.append("Sponsors +%d$" % sp_pay)
            ## Placements Power Broker
            if club_investments > 0:
                div = int(club_investments * 0.08)
                money += div
                logs.append("Dividendes +%d$" % div)
            ## Back-office & frais Crime Services
            bo_roles = [girls_db[k]["backOfficeRole"] for k in girls_db if girls_db[k]["stage"] == "club"]
            if "bar" in bo_roles:
                money += 250
                logs.append("Bar BO +250$")
            if "advertising" in bo_roles:
                club_rep_add = 3
                logs.append("Promo BO +3 Rep")
            fee_tot = sum(s["fee"] for s in CRIME_SERVICES_LIST if s["id"] in active_crime_services)
            if fee_tot > 0:
                money -= fee_tot
                logs.append("Services Crime -%d$" % fee_tot)
            ## PTA Shield
            if "pta_shield" in active_crime_services and pta_suspicion > 0:
                pta_suspicion = max(0, pta_suspicion - 12)
                logs.append("Couverture PTA -12 suspicion")
            ## Santé & Repos
            lounge_bonus = 10 * club_improvements.get("dressing_room", 0)
            morale_bonus = 12 if "morale" in bo_roles else 0
            for g in girls_db.values():
                g["energy"] = min(100, g["energy"] + 35 + lounge_bonus + morale_bonus)
                if "training" in bo_roles and g["stage"] == "club":
                    g["openness"] = min(100, g["openness"] + 4)
                if g["onLeaveDays"] > 0:
                    g["onLeaveDays"] -= 1
                if g["postPartumDays"] > 0:
                    g["postPartumDays"] -= 1
                if g["pregnantDays"] > 0:
                    g["pregnantDays"] += 1
                    if g["pregnantDays"] > 10:
                        g["pregnantDays"] = 0
                        g["postPartumDays"] = 2
                        g["lactating"] = True
                        g["birthsCount"] += 1
                        logs.append("👶 %s a accouché ! (Lactation activée)" % g["name"])
            for law in lawsuits_list:
                law["daysLeft"] -= 1
            c_girls = stage_girls(["club"])
            if len(c_girls) >= 2 and "morale" not in bo_roles and not conflicts_list and random.random() < 0.20:
                a, b = c_girls[0], c_girls[1]
                conflicts_list.append({"id": "cf_%d" % game_day, "a": a["id"], "b": b["id"], "title": "%s vs %s" % (a["name"], b["name"])})
                logs.append("⚡ Tension en loges : %s vs %s" % (a["name"], b["name"]))
            spawn_booth_clients()
        else:
            logs.append("🕒 %s (Jour %d)" % (PHASES[phase_idx], game_day))
        last_event_msg = " · ".join(logs) if logs else "Phase avancée."
