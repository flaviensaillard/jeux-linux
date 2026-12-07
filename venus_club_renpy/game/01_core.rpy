default game_day = 1
default phase_idx = 0
default money = 3500
default academy_funds = 2500
default academy_prestige = 30
default club_rep = 25
default influence = 20
default connections = 15
default pta_suspicion = 15

default nicole_ap = 35
default nicole_affection = 40
default nicole_openness = 35
default nicole_unlocks = {}

default club_investments = 0
default total_clients_served = 0
default total_exams_done = 0
default lounge_lessons_today = 0

default active_girl_id = "coco_lovelock"
default active_location_id = "club"
default current_screen_name = "club_hub_screen"
default academy_tab = "students"
default club_tab = "overview"
default classroom_page = 0
default policy_filter_cat = "all"
default teaching_style = "suggestive"
default selected_exam_subject = "literature"
default pta_candidate_rule_id = ""
default active_video_path = ""
default club_video_pick_id = ""
default club_video_page = 0

default last_event_msg = "Bienvenue au Venus's Club. Gérez le personnel, les cabines et le Lounge."
default last_ai_reply = ""

default girls_db = {}
default girls_order = []
default conflicts_list = []
default lawsuits_list = []
default booth_clients = {}
default pending_finisher_booth = -1

default unlocked_policies = ["dance"]
default club_improvements = {
    "new_booths": 0, "bar": 0, "condom_dispenser": 0, "pharmacy": 0,
    "security": 0, "advertisements": 0, "lounge": 0, "dressing_room": 0,
    "maid": 0, "wardrobe": 0, "secretary": 0, "personal_study": 0,
    "personal_coach": 0, "waitresses_costumes": 0, "level_up": 0, "broker": 0
}
default active_crime_services = []
default owned_costumes = {}
default owned_personal_date_imps = []
default active_academy_rules = []
default active_academy_upgrades = []
default active_sponsors = []
default claimed_missions = []
default unlocked_achievements = []

default ext_club_packs = []
default ext_academy_mods = []
default custom_portrait_map = {}

init python:
    import json, os, random, re

    def weekday_name():
        return WEEKDAYS[(game_day - 1) % 7]

    def is_school_day():
        return ((game_day - 1) % 7) < 5

    def grade_letter(score):
        if score >= 95: return "A+"
        if score >= 85: return "A"
        if score >= 75: return "B"
        if score >= 65: return "C"
        if score >= 50: return "D"
        return "F"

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
        files = []
        for dp, _dn, fns in os.walk(img_dir):
            for f in sorted(fns):
                if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                    files.append(os.path.join(dp, f))
        files.sort()
        if files and "default" not in p_map:
            p_map["default"] = files[0]
        for f in files:
            low = os.path.basename(f).lower()
            if "nude" in low or "naked" in low or "100" in low:
                p_map.setdefault("naked", f)
            elif "lingerie" in low or "topless" in low or "bikini" in low or "50" in low or "75" in low:
                p_map.setdefault("lingerie", f)
            elif "portrait" in low or "clothed" in low or "uniform" in low:
                p_map.setdefault("clothed", f)
        if files:
            p_map.setdefault("clothed", files[0])
            p_map.setdefault("lingerie", files[min(1, len(files)-1)])
            p_map.setdefault("naked", files[-1])
        return p_map

    def _collect_videos(vid_dir):
        vids = []
        if not vid_dir or not os.path.isdir(vid_dir):
            return vids
        for dp, _dn, fns in os.walk(vid_dir):
            for f in sorted(fns):
                if f.lower().endswith((".webm", ".mp4", ".mkv", ".mov", ".avi")):
                    vids.append(os.path.join(dp, f))
        vids.sort()
        return vids

    def _make_girl_defaults(gid, name, age, stage, bio, traits, aca, clb, hea, prt):
        cor = int(aca.get("corruption", 20))
        nat = int(aca.get("naturism", 20))
        opn = int(clb.get("openness", max(10, cor)))
        return {
            "id": gid, "name": name, "age": int(age), "stage": stage,
            "role": "mother" if stage == "mother" else ("club" if stage == "club" else "student"),
            "affection": int(aca.get("affection", 25)), "corruption": cor,
            "obedience": int(aca.get("obedience", 25)), "naturism": nat,
            "fear": int(aca.get("fear", 10)), "intellect": int(aca.get("intellect", 55)),
            "grades": int(aca.get("grades", 60)), "fame": int(aca.get("fame", 15)),
            "examsCompleted": int(aca.get("examsCompleted", 0)),
            "homework": "maths", "punishment": "", "punishDays": 0, "facultyRole": "",
            "openness": opn, "energy": int(clb.get("energy", 100)), "stamina": int(clb.get("stamina", 100)),
            "dancing": int(clb.get("dancing", max(20, opn + 10))),
            "posing": int(clb.get("posing", max(15, nat))),
            "foreplay": int(clb.get("foreplay", cor)),
            "oral": int(clb.get("oral", max(5, cor - 10))),
            "sex": int(clb.get("sex", max(0, cor - 20))),
            "group": int(clb.get("group", max(0, cor - 35))),
            "backOfficeRole": clb.get("backOfficeRole", "none"),
            "schedule": {"morning": "work", "evening": "work", "night": "rest"},
            "costume": "", "wardrobe": [],
            "contraception": bool(hea.get("contraception", False)),
            "pregnantDays": int(hea.get("pregnantDays", 0)),
            "postPartumDays": int(hea.get("postPartumDays", 0)),
            "lactating": bool(hea.get("lactating", False)),
            "sti": hea.get("sti", "healthy"),
            "onLeaveDays": int(hea.get("onLeaveDays", 0)),
            "birthsCount": int(hea.get("birthsCount", 0)),
            "traits": traits, "bio": bio, "portraits": prt, "ext_video_dir": "",
        }

    def _scan_club_girlpacks(db, order):
        found = []
        roots = [
            os.path.normpath(os.path.join(config.basedir, "girlpacks_club")),
            os.path.expanduser("~/Games/Club-liberté/Girlpacks"),
            os.path.expanduser("~/Téléchargements/Club-liberté/Girlpacks"),
            os.path.expanduser("~/Games/VenusClub-Linux/Girlpacks"),
            os.path.expanduser("~/Téléchargements/VenusClub-Linux/Girlpacks"),
            os.path.expanduser("~/Downloads/VenusClub-Linux/Girlpacks"),
            "/home/anonym/Téléchargements/VenusClub-Linux/Girlpacks",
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
                pmap = _link_ext_images(gid, os.path.join(pdir, "images"), os.path.join(pdir, "Preview.jpg"))
                if pmap:
                    custom_portrait_map[gid] = pmap
                vid_dir = os.path.join(pdir, "videos")
                vcount = len(_collect_videos(vid_dir))
                found.append({"name": name, "id": gid, "source": root, "videos": vcount})
                if gid not in db:
                    db[gid] = _make_girl_defaults(
                        gid, name, int(meta.get("Age", 21)), "club",
                        meta.get("Description", "GirlPack Venus's Club."),
                        meta.get("Traits", []) if isinstance(meta.get("Traits"), list) else ["GirlPack"],
                        {"corruption": 45, "naturism": 45}, {"openness": 45}, {}, {}
                    )
                    order.append(gid)
                if os.path.isdir(vid_dir):
                    db[gid]["ext_video_dir"] = vid_dir
        return found

    def _scan_academy_mods(db, order):
        found = []
        roots = [
            os.path.normpath(os.path.join(config.basedir, "mods_academy")),
            os.path.expanduser("~/Games/CorruptedSchool/downloaded_mods"),
            os.path.expanduser("~/Games/CorruptedSchool/game/_mods"),
            os.path.expanduser("~/Games/CorruptedSchool/game/ca_mods"),
            os.path.expanduser("~/Téléchargements/CorruptedSchool/downloaded_mods"),
            os.path.expanduser("~/Téléchargements/CorruptedSchool/game/_mods"),
            os.path.expanduser("~/Téléchargements/CorruptedSchool/game/ca_mods"),
        ]
        seen = set()
        for root in roots:
            if not os.path.isdir(root):
                continue
            for dirpath, _dn, filenames in os.walk(root):
                if "manifest.json" not in filenames:
                    continue
                if dirpath in seen:
                    continue
                seen.add(dirpath)
                mpath = os.path.join(dirpath, "manifest.json")
                try:
                    with open(mpath, "r", encoding="utf-8", errors="ignore") as f:
                        meta = json.load(f)
                except Exception:
                    meta = {}
                name = meta.get("name") or meta.get("girl_name") or os.path.basename(dirpath)
                gid = _slugify(meta.get("id") or name)
                pmap = _link_ext_images(gid, os.path.join(dirpath, "images"), None) or _link_ext_images(gid, dirpath, None)
                if pmap:
                    custom_portrait_map[gid] = pmap
                found.append({"name": name, "id": gid, "source": dirpath})
                if gid not in db:
                    db[gid] = _make_girl_defaults(
                        gid, name, 19, "academy",
                        meta.get("description", "Mod externe Corrupted Academy."),
                        ["Mod Académie"], {}, {}, {}, {}
                    )
                    order.append(gid)
                vdir = os.path.join(dirpath, "videos")
                if os.path.isdir(vdir):
                    db[gid]["ext_video_dir"] = vdir
        return found

    def _find_profile_video_dir(data):
        rel = data.get("videoFolderClub") or data.get("videoDir") or ""
        if not rel:
            return ""
        roots = [
            os.path.expanduser("~/Téléchargements/VenusClub-Linux"),
            os.path.expanduser("~/Downloads/VenusClub-Linux"),
            os.path.expanduser("~/Games/VenusClub-Linux"),
            "/home/anonym/Téléchargements/VenusClub-Linux",
        ]
        for root in roots:
            candidate = os.path.normpath(os.path.join(root, rel))
            if os.path.isdir(candidate):
                return candidate
        return ""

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
                    physical = data.get("physical", {}) if isinstance(data.get("physical", {}), dict) else {}
                    club_data = data.get("club", {}) if isinstance(data.get("club", {}), dict) else {}
                    health_data = data.get("health", {}) if isinstance(data.get("health", {}), dict) else {}
                    name = data.get("name") or data.get("fullName") or " ".join(
                        x for x in (data.get("firstName", ""), data.get("lastName", "")) if x
                    ) or gid.replace("_", " ").title()
                    age = data.get("age", physical.get("age", 20))
                    traits = data.get("traits", physical.get("traits", []))
                    prt = data.get("portraits", {}) if isinstance(data.get("portraits", {}), dict) else {}
                    portrait_club = prt.get("club") or prt.get("portrait") or prt.get("clothed") or ""
                    portraits = {
                        "clothed": prt.get("clothed") or prt.get("portrait") or portrait_club,
                        "lingerie": prt.get("lingerie") or prt.get("underwear") or prt.get("bikini") or portrait_club,
                        "naked": prt.get("naked") or prt.get("bare") or prt.get("topless") or portrait_club,
                        "club": portrait_club,
                    }
                    if gid in new_db:
                        girl = new_db[gid]
                        girl["name"] = name
                        girl["age"] = int(age)
                        girl["bio"] = data.get("bio", girl.get("bio", ""))
                        girl["traits"] = traits if isinstance(traits, list) else []
                        girl["portraits"].update({k: v for k, v in portraits.items() if v})
                    else:
                        girl = _make_girl_defaults(
                            gid, name, age, data.get("stage", "street"), data.get("bio", ""),
                            traits if isinstance(traits, list) else [], data.get("academy", {}),
                            club_data, health_data, portraits
                        )
                        new_db[gid] = girl
                    # The source installation stores some values under physical/health subobjects.
                    girl["age"] = int(age)
                    if isinstance(traits, list):
                        girl["traits"] = traits
                    girl["contraception"] = bool(health_data.get("contraception", False))
                    if isinstance(health_data.get("contraception"), str):
                        girl["contraception"] = health_data.get("contraception", "none").lower() not in ("", "none", "false", "no")
                    if health_data.get("isPregnant"):
                        girl["pregnantDays"] = max(1, int(health_data.get("pregnancyDay", 1)))
                    girl["lactating"] = bool(health_data.get("isLactating", girl.get("lactating", False)))
                    direct_video_dir = _find_profile_video_dir(data)
                    if direct_video_dir:
                        girl["ext_video_dir"] = direct_video_dir
                    if gid not in order:
                        order.append(gid)
                except Exception:
                    pass

        ext_club_packs = _scan_club_girlpacks(new_db, order)
        # Standalone Venus's Club deliberately does not load Academy mods.
        ext_academy_mods = []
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
            return "club/girls/piper_perri/portrait.webp"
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
        return "club/girls/piper_perri/portrait.webp"

    def stage_label(stage):
        return {
            "academy": "Élève Académie",
            "mother": "Mère / PTA",
            "street": "En ville",
            "club": "Recrue Club",
        }.get(stage, stage)

    def stage_girls(stages):
        return [
            girls_db[gid] for gid in girls_order
            if gid in girls_db
            and girls_db[gid]["stage"] in stages
            and int(girls_db[gid].get("age", 0)) >= 18
        ]

    def unlock_achievement(aid):
        if aid not in unlocked_achievements:
            unlocked_achievements.append(aid)

    def can_graduate(g):
        return g["stage"] == "academy" and g["grades"] >= 70 and (g["corruption"] >= 40 or g["examsCompleted"] >= 3)

    def graduate_girl(gid):
        global last_event_msg
        g = get_girl(gid)
        if not g:
            return
        g["stage"] = "club"
        g["openness"] = max(g["openness"], int((g["corruption"] + g["naturism"]) / 2))
        g["dancing"] = max(g["dancing"], 30)
        g["posing"] = max(g["posing"], g["naturism"])
        g["foreplay"] = max(g["foreplay"], g["corruption"])
        g["energy"] = 100
        unlock_achievement("ach_first_grad")
        last_event_msg = "%s est diplômée ! Elle rejoint le Venus's Club et peut aussi servir au Personnel (Faculty) !" % g["name"]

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
        last_event_msg = "%s recrutée (%s) !" % (g["name"], stage_label(to_stage))
        return True

    def pta_vote_tally(rule_id):
        global academy_funds, pta_suspicion, last_event_msg
        r = next((x for x in ACADEMY_RULES_LIST if x["id"] == rule_id), None)
        if not r or rule_id in active_academy_rules:
            return (False, 0, 0, [])
        if academy_prestige < r["reqPres"]:
            last_event_msg = "Prestige insuffisant (%d requis)." % r["reqPres"]
            return (False, 0, 0, [])
        if academy_funds < r["cost"]:
            last_event_msg = "Fonds École insuffisants (%d$ requis)." % r["cost"]
            return (False, 0, 0, [])
        moms = stage_girls(["mother"])
        yes_v, no_v, details = 0, 0, []
        for m in moms:
            forced = any(d["punishment"] == "force_pta_vote" and d["punishDays"] > 0 for d in stage_girls(["academy"]))
            score = max(m["affection"], m["corruption"]) + (20 if pta_suspicion < 25 else 0)
            ok = forced or (score >= r["diff"] + int(pta_suspicion * 0.25))
            if ok:
                yes_v += 1
            else:
                no_v += 1
            details.append("%s: %s" % (m["name"], "OUI" if ok else "NON"))
        passed = yes_v >= no_v
        if passed:
            academy_funds -= r["cost"]
            active_academy_rules.append(rule_id)
            pta_suspicion = min(100, pta_suspicion + int(r["diff"] * 0.4))
            for g in stage_girls(["academy"]):
                g["corruption"] = min(100, g["corruption"] + r["cor"])
                g["naturism"] = min(100, g["naturism"] + r["nat"])
            unlock_achievement("ach_pta_win")
            last_event_msg = "OK · Règle adoptée par le PTA (%d Pour / %d Contre) : %s !" % (yes_v, no_v, r["name"])
        else:
            pta_suspicion = min(100, pta_suspicion + 6)
            last_event_msg = "Refus · Règle rejetée par le PTA (%d Pour / %d Contre). Séduisez les mères ou baissez la suspicion !" % (yes_v, no_v)
        return (passed, yes_v, no_v, details)

    def buy_academy_upgrade(uid):
        global academy_funds, academy_prestige, pta_suspicion, last_event_msg
        u = next((x for x in ACADEMY_UPGRADES_LIST if x["id"] == uid), None)
        if not u or uid in active_academy_upgrades:
            return
        if academy_funds < u["cost"]:
            last_event_msg = "Fonds École insuffisants (%d$)." % u["cost"]
            return
        academy_funds -= u["cost"]
        active_academy_upgrades.append(uid)
        academy_prestige = min(100, academy_prestige + u["pres"])
        if uid == "campus_park":
            pta_suspicion = max(0, pta_suspicion - 12)
        last_event_msg = "Salle/Travaux terminés : %s (+%d Prestige) !" % (u["name"], u["pres"])

    def assign_faculty_role(gid, role_name):
        global last_event_msg
        g = get_girl(gid)
        if g:
            g["facultyRole"] = "" if g.get("facultyRole") == role_name else role_name
            last_event_msg = "👩‍%s assignée au poste Académie : %s." % (g["name"], g["facultyRole"] or "Aucun")

    def sign_sponsor(sp_id):
        global last_event_msg
        sp = next((x for x in ACADEMY_SPONSORS_LIST if x["id"] == sp_id), None)
        if not sp or sp_id in active_sponsors:
            return
        if academy_prestige < sp["reqPres"]:
            last_event_msg = "Prestige insuffisant (%d requis)." % sp["reqPres"]
            return
        active_sponsors.append(sp_id)
        last_event_msg = "Sponsor signé : %s (+%d$/semaine en Caisse École) !" % (sp["name"], sp["pay"])

    def transfer_funds(direction, amt=500):
        global money, academy_funds, last_event_msg
        if direction == "to_player":
            if academy_funds < amt:
                last_event_msg = "Fonds École insuffisants."
                return
            academy_funds -= amt
            money += amt
            last_event_msg = "Salaire/Prélèvement : +%d$ vers compte personnel." % amt
        else:
            if money < amt:
                last_event_msg = "Fonds personnels insuffisants."
                return
            money -= amt
            academy_funds += amt
            last_event_msg = "Injection de fonds : +%d$ dans la Caisse École." % amt

    def buy_ubuy_gift(gid, item_id):
        global money, last_event_msg
        g = get_girl(gid)
        it = next((x for x in UBUY_ITEMS_LIST if x["id"] == item_id), None)
        if not g or not it:
            return
        if money < it["cost"]:
            last_event_msg = "Fonds personnels insuffisants (%d$)." % it["cost"]
            return
        money -= it["cost"]
        g["affection"] = min(100, g["affection"] + it["aff"])
        g["corruption"] = min(100, g["corruption"] + it["cor"])
        g["naturism"] = min(100, g["naturism"] + it["nat"])
        g["fear"] = max(0, g["fear"] + it["fear"])
        if item_id not in g["wardrobe"]:
            g["wardrobe"].append(item_id)
        last_event_msg = "%s offert à %s !" % (it["name"], g["name"])

    def apply_punishment(gid, pid):
        global last_event_msg
        g = get_girl(gid)
        p = next((x for x in PUNISHMENTS_LIST if x["id"] == pid), None)
        if not g or not p:
            return
        g["punishment"] = pid
        g["punishDays"] = 3
        g["obedience"] = min(100, g["obedience"] + 8)
        g["fear"] = min(100, g["fear"] + 6)
        last_event_msg = "Punition appliquée à %s : %s (3 jours)." % (g["name"], p["name"])

    def buy_policy(pol_id):
        global money, last_event_msg
        pol = next((p for p in CLUB_POLICIES_LIST if p["id"] == pol_id), None)
        if not pol or pol_id in unlocked_policies:
            return
        if money < pol["cost"]:
            last_event_msg = "Fonds insuffisants (%d$ requis)." % pol["cost"]
            return
        money -= pol["cost"]
        unlocked_policies.append(pol_id)
        last_event_msg = "Politique débloquée : %s !" % pol["name"]

    def buy_club_improvement(imp_id):
        global money, club_rep, influence, connections, last_event_msg
        imp = next((i for i in CLUB_IMPROVEMENTS_LIST if i["id"] == imp_id), None)
        if not imp:
            return
        lvl = club_improvements.get(imp_id, 0)
        if lvl >= imp["max"]:
            return
        cost = imp["prices"][lvl]
        if money < cost:
            last_event_msg = "Fonds insuffisants (%d$)." % cost
            return
        money -= cost
        club_improvements[imp_id] = lvl + 1
        club_rep = min(100, club_rep + 4)
        influence += 3
        connections += 3
        last_event_msg = "Travaux Club : %s -> %s !" % (imp["name"], imp["subs"][lvl])
        if imp_id == "new_booths":
            spawn_booth_clients()

    def buy_crime_service(srv_id):
        global money, last_event_msg
        srv = next((s for s in CRIME_SERVICES_LIST if s["id"] == srv_id), None)
        if not srv or srv_id in active_crime_services:
            return
        if money < srv["cost"]:
            last_event_msg = "Fonds insuffisants (%d$)." % srv["cost"]
            return
        money -= srv["cost"]
        active_crime_services.append(srv_id)
        last_event_msg = "Service activé : %s (%d$/jour)." % (srv["name"], srv["fee"])

    def buy_costume_tier(cos_id):
        global money, last_event_msg
        if club_improvements.get("wardrobe", 0) == 0:
            last_event_msg = "Construisez d'abord « Garde-Robe du Club » dans Travaux (600$) !"
            return
        cos = next((c for c in CLUB_COSTUMES_LIST if c["id"] == cos_id), None)
        if not cos:
            return
        cur = owned_costumes.get(cos_id, 0)
        max_allowed = min(3, club_improvements.get("wardrobe", 1))
        if cur >= max_allowed:
            last_event_msg = "Améliorez la Garde-Robe du Club pour débloquer le palier suivant !"
            return
        cost = int(cos["costs"][cur] * (0.8 if "sp_boutique" in active_sponsors else 1.0))
        if money < cost:
            last_event_msg = "Fonds insuffisants (%d$)." % cost
            return
        money -= cost
        owned_costumes[cos_id] = cur + 1
        last_event_msg = "Tenue débloquée : %s (%s) !" % (cos["name"], cos["subs"][cur])

    def equip_costume(gid, cos_id):
        g = get_girl(gid)
        if g and owned_costumes.get(cos_id, 0) > 0:
            g["costume"] = "" if g.get("costume") == cos_id else cos_id

    def train_club_girl_lounge(gid, skill_key):
        global lounge_lessons_today, last_event_msg
        max_l = club_improvements.get("lounge", 0) + club_improvements.get("personal_study", 0)
        if max_l == 0:
            last_event_msg = "Construisez d'abord « Salon Privé (Lounge) » dans Travaux !"
            return
        if lounge_lessons_today >= max_l:
            last_event_msg = "Limite de leçons atteinte aujourd'hui (%d/%d). Agrandissez le Salon !" % (lounge_lessons_today, max_l)
            return
        g = get_girl(gid)
        if not g:
            return
        g[skill_key] = min(100, g[skill_key] + 10)
        g["openness"] = min(100, g["openness"] + 6)
        lounge_lessons_today += 1
        last_event_msg = "Leçon Salon (%d/%d) : %s +10 %s & +6 Ouverture !" % (lounge_lessons_today, max_l, g["name"], skill_key)

    def girl_consents_to_act(g, act_id):
        pol = next((p for p in CLUB_POLICIES_LIST if p["id"] == act_id), None)
        if not pol:
            return (True, "")
        bonus = 15 if "negotiator" in active_crime_services else 0
        eff_open = g["openness"] + bonus
        sk = pol.get("skill", "dancing")
        eff_skill = g.get(sk, 0) + bonus
        if eff_open < pol["minOpen"]:
            return (False, "Ouverture %d/%d" % (eff_open, pol["minOpen"]))
        if eff_skill < int(pol["minOpen"] * 0.7):
            return (False, "Compétence %s %d/%d" % (sk, eff_skill, int(pol["minOpen"] * 0.7)))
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
        if "patronage" in active_crime_services:
            types += ["Mafia", "Mafia"]
        if "influencers" in active_crime_services:
            types += ["VIP", "VIP"]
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
            pay = int(100 + pol["minOpen"] * 3.8 + (70 if ctype in ("VIP", "Mafia") else 0))
            htype = random.choice(helps)
            new_map[i] = {
                "booth": i, "type": ctype, "act_id": pol["id"], "act": pol["name"], "skill": pol.get("skill", "dancing"),
                "pay": pay, "happiness": 70, "repGain": 2 + (2 if ctype == "VIP" else 0),
                "helpType": htype, "helpResolved": auto_map.get(htype, False) if htype else True,
                "assigned_gid": None,
            }
        booth_clients = new_map

    def resolve_booth_help(booth_idx):
        global last_event_msg
        cl = booth_clients.get(booth_idx)
        if not cl or cl.get("helpResolved"):
            return
        ht = cl.get("helpType")
        if ht == "drink" and club_improvements.get("bar", 0) == 0:
            last_event_msg = "Construisez le Bar ou activez Livraison Boissons !"
            return
        if ht == "condoms" and club_improvements.get("condom_dispenser", 0) == 0:
            last_event_msg = "Construisez le Distributeur Préservatifs ou Livraison Préservatifs !"
            return
        if ht == "drugs" and club_improvements.get("pharmacy", 0) == 0:
            last_event_msg = "Construisez la Pharmacie ou Livraison Stimulants !"
            return
        cl["helpResolved"] = True
        cl["happiness"] = min(100, cl["happiness"] + 20)
        cl["pay"] += 55
        last_event_msg = "Service en Cabine #%d assuré (+20 Bonheur client, +55$) !" % booth_idx

    def start_booth_service(booth_idx, gid):
        global pending_finisher_booth, last_event_msg
        g = get_girl(gid)
        cl = booth_clients.get(booth_idx)
        if not g or not cl:
            return
        if g["onLeaveDays"] > 0 or g["postPartumDays"] > 0:
            last_event_msg = "%s est en congé / repos." % g["name"]
            return
        if g["energy"] < 18:
            last_event_msg = "%s est trop fatiguée (%d%% énergie)." % (g["name"], g["energy"])
            return
        ok, reason = girl_consents_to_act(g, cl["act_id"])
        if not ok:
            last_event_msg = "Refus · %s refuse %s (%s)." % (g["name"], cl["act"], reason)
            return
        if cl.get("skill") == "group":
            club_others = [x for x in stage_girls(["club"]) if x["id"] != g["id"]]
            if not club_others:
                last_event_msg = "Refus · Un acte de Groupe requiert au moins 2 recrues disponibles au Club !"
                return
        cl["assigned_gid"] = gid
        pending_finisher_booth = booth_idx

    def complete_booth_service(booth_idx, finisher_id="none_finish"):
        global money, club_rep, influence, connections, total_clients_served, pending_finisher_booth, last_event_msg
        cl = booth_clients.get(booth_idx)
        if not cl or not cl.get("assigned_gid"):
            return
        g = get_girl(cl["assigned_gid"])
        cos = g.get("costume", "")
        cos_lvl = owned_costumes.get(cos, 0) if cos else 0
        bo_roles = [girls_db[k]["backOfficeRole"] for k in girls_db if girls_db[k]["stage"] == "club"]

        mult = 1.0 + 0.15 * club_improvements.get("level_up", 0)
        if "accounting" in bo_roles:
            mult += 0.15
        if cl["type"] == "Mafia" and "patronage" in active_crime_services:
            mult += 0.35
        if "coach" in active_crime_services:
            mult += 0.25
        if cos in ("costume_earnings", "costume_all"):
            mult += 0.12 * max(1, cos_lvl)
        if cos in ("costume_long",):
            mult += 0.25
        if cl.get("helpResolved") and cl.get("helpType"):
            mult += 0.12 * max(1, club_improvements.get("bar", 1)) * (1.5 if cos == "costume_helps" else 1.0)
        if finisher_id != "none_finish":
            mult += 0.30

        pay = int(cl["pay"] * mult)
        e_red = 0.10 * club_improvements.get("maid", 0) + (0.20 if "masseur" in active_crime_services else 0.0) + (0.15 * cos_lvl if cos in ("costume_energy", "costume_all") else 0.0)
        e_loss = max(8, int(24 * max(0.35, 1.0 - e_red)))
        g["energy"] = max(0, g["energy"] - e_loss)

        sk = cl.get("skill", "dancing")
        sk_gain = 6 if cos in ("costume_skill", "costume_all") else 3
        g[sk] = min(100, g[sk] + sk_gain)
        g["openness"] = min(100, g["openness"] + 3)
        g["fame"] = min(100, g["fame"] + 2)

        rep_add = cl["repGain"] + club_improvements.get("advertisements", 0) + (2 if cos in ("costume_rep", "costume_all") else 0)
        club_rep = min(100, club_rep + rep_add)
        influence += 2 + club_improvements.get("waitresses_costumes", 0)
        connections += 1 + club_improvements.get("secretary", 0)
        money += pay
        total_clients_served += 1
        if total_clients_served >= 10:
            unlock_achievement("ach_booths_10")

        if finisher_id in ("creampie", "group_finish") and not g["contraception"] and g["pregnantDays"] == 0:
            if random.random() < 0.35:
                g["pregnantDays"] = 1
                last_event_msg = "+%d$ en Cabine #%d ! %s vient de tomber enceinte !" % (pay, booth_idx, g["name"])
            else:
                last_event_msg = "%s termine la Cabine #%d (+%d$, %s +%d)." % (g["name"], booth_idx, pay, sk, sk_gain)
        else:
            last_event_msg = "%s termine la Cabine #%d (+%d$, %s +%d)." % (g["name"], booth_idx, pay, sk, sk_gain)

        sec_ok = club_improvements.get("security", 0) > 0 or ("security" in bo_roles)
        if cl["type"] == "Inspecteur" and not sec_ok and random.random() < 0.25:
            lawsuits_list.append({"id": "l_%d_%d" % (game_day, booth_idx), "title": "Plainte Inspecteur", "fine": 600, "daysLeft": 3})

        pending_finisher_booth = -1
        del booth_clients[booth_idx]
        spawn_booth_clients()

    def buy_nicole_unlock(uid):
        global nicole_ap, nicole_openness, nicole_affection, last_event_msg
        it = next((x for x in NICOLE_UNLOCKS_LIST if x["id"] == uid), None)
        if not it:
            return
        cur = nicole_unlocks.get(uid, 0)
        if cur >= it["max"]:
            return
        cost = it["costs"][cur]
        if nicole_ap < cost:
            last_event_msg = "PA Nicole insuffisants (%d PA requis)." % cost
            return
        nicole_ap -= cost
        nicole_unlocks[uid] = cur + 1
        nicole_openness = min(100, nicole_openness + 5)
        nicole_affection = min(100, nicole_affection + 3)
        last_event_msg = "Débloqué pour Nicole : %s (niv %d/%d) !" % (it["name"], cur + 1, it["max"])

    def buy_personal_date_imp(pid):
        global money, last_event_msg
        if club_improvements.get("personal_coach", 0) == 0:
            last_event_msg = "Construisez d'abord « Coach Personnel (Dates) » dans Travaux !"
            return
        p = next((x for x in PERSONAL_DATE_IMPS if x["id"] == pid), None)
        if not p or pid in owned_personal_date_imps:
            return
        if money < p["cost"]:
            last_event_msg = "Fonds insuffisants (%d$)." % p["cost"]
            return
        money -= p["cost"]
        owned_personal_date_imps.append(pid)
        last_event_msg = "Bonus Date acquis : %s !" % p["name"]

    def power_broker_action(mode):
        global club_rep, connections, influence, money, club_investments, last_event_msg
        if club_improvements.get("broker", 0) == 0:
            last_event_msg = "Débloquez « Réseau Power Broker » dans Travaux (1500$) !"
            return
        if mode == "rep_to_con":
            if club_rep < 10:
                last_event_msg = "10 Réputation requise."
                return
            club_rep -= 10
            connections += 12
            last_event_msg = "Power Broker : 10 Réputation -> +12 Connexions !"
        elif mode == "inf_to_cash":
            if influence < 10:
                last_event_msg = "10 Influence requise."
                return
            influence -= 10
            money += 450
            last_event_msg = "Power Broker : 10 Influence -> +450$ !"
        elif mode == "invest_1000":
            if money < 1000:
                last_event_msg = "1000$ requis."
                return
            money -= 1000
            club_investments += 1000
            unlock_achievement("ach_broker")
            last_event_msg = "+1000$ investis au Power Broker (+8%%/jour)."
        elif mode == "withdraw_1000":
            take = min(1000, club_investments)
            club_investments -= take
            money += take
            last_event_msg = "%d$ retirés des placements." % take

    def run_health_check(gid):
        global money, last_event_msg
        g = get_girl(gid)
        if not g:
            return
        cost = 0 if "clinic_renovation" in active_academy_upgrades else 80
        if money < cost:
            last_event_msg = "Fonds insuffisants (80$)."
            return
        money -= cost
        g["sti"] = "healthy"
        last_event_msg = "Bilan médical pour %s : apte (RAS)." % g["name"]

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
        last_event_msg = "Contraception %s pour %s." % ("activée" if g["contraception"] else "arrêtée", g["name"])

    def resolve_lawsuit(lid, mode="settle"):
        global money, connections, last_event_msg
        idx = next((i for i, x in enumerate(lawsuits_list) if x["id"] == lid), None)
        if idx is None:
            return
        law = lawsuits_list[idx]
        if mode == "settle":
            if money < law["fine"]:
                last_event_msg = "Fonds insuffisants."
                return
            money -= law["fine"]
            lawsuits_list.pop(idx)
            last_event_msg = "Litige réglé (-%d$)." % law["fine"]
        elif mode == "influence":
            if connections < 10:
                last_event_msg = "10 Connexions requises."
                return
            connections -= 10
            lawsuits_list.pop(idx)
            last_event_msg = "Litige classé sans suite via Power Broker !"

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
        last_event_msg = "Conflit apaisé (%s)." % cf["title"]

    def get_girl_videos(gid):
        g = get_girl(gid)
        if not g:
            return []
        cache = renpy.store.__dict__.setdefault("_club_video_cache", {})
        vdir = g.get("ext_video_dir", "")
        try:
            stamp = os.path.getmtime(vdir) if vdir and os.path.isdir(vdir) else None
        except OSError:
            stamp = None
        cached = cache.get(gid)
        if cached and cached[0] == (vdir, stamp):
            return cached[1]
        vids = _collect_videos(vdir)
        cache[gid] = ((vdir, stamp), vids)
        return vids

    def refresh_club_video_cache():
        renpy.store.__dict__.pop("_club_video_cache", None)

    def claim_nicole_mission(mid):
        global money, nicole_ap, last_event_msg
        m = next((x for x in NICOLE_MISSIONS_LIST if x["id"] == mid), None)
        if not m or mid in claimed_missions:
            return
        val = {
            "clientsServed": total_clients_served,
            "examsDone": total_exams_done,
            "graduatedCount": len(stage_girls(["club"])),
            "clubGirls": len(stage_girls(["club"])),
            "clubImprovements": sum(club_improvements.values()),
            "policiesCount": len(unlocked_policies),
        }.get(m["stat"], 0)
        if val < m["target"]:
            last_event_msg = "Objectif non atteint (%d / %d)." % (val, m["target"])
            return
        claimed_missions.append(mid)
        money += m["rewardMoney"]
        nicole_ap += m["rewardAP"]
        last_event_msg = "Mission validée : +%d$ & +%d PA Nicole !" % (m["rewardMoney"], m["rewardAP"])

    def advance_phase(force_next_day=False):
        global phase_idx, game_day, money, academy_funds, academy_prestige, pta_suspicion, club_rep, influence, lounge_lessons_today, last_event_msg
        if force_next_day:
            phase_idx = len(PHASES) - 1
        phase_idx += 1
        logs = []
        if phase_idx >= len(PHASES):
            phase_idx = 0
            game_day += 1
            lounge_lessons_today = 0
            logs.append("%s (Jour %d)" % (weekday_name(), game_day))

            ## Scolarité & Devoirs en semaine
            if is_school_day():
                tu_per = 100 * ("rule_tuition_1" in active_academy_rules) + 160 * ("rule_tuition_2" in active_academy_rules)
                if tu_per:
                    tu = tu_per * len(stage_girls(["academy"]))
                    academy_funds += tu
                    logs.append("Scolarité +%d$ (École)" % tu)
                for st in stage_girls(["academy"]):
                    hw = st.get("homework", "maths")
                    if hw == "maths":
                        st["grades"] = min(100, st["grades"] + 2)
                        st["intellect"] = min(100, st["intellect"] + 2)
                    elif hw == "social_studies":
                        st["corruption"] = min(100, st["corruption"] + 2)
                        st["naturism"] = min(100, st["naturism"] + 2)
                    elif hw == "photography":
                        st["naturism"] = min(100, st["naturism"] + 3)
                        st["fame"] = min(100, st["fame"] + 2)
                    elif hw == "slut_studies":
                        st["corruption"] = min(100, st["corruption"] + 4)
                        st["openness"] = min(100, st["openness"] + 3)
                    if st.get("punishment") == "forced_uniform" and st["punishDays"] > 0:
                        st["naturism"] = min(100, st["naturism"] + 6)
                    if st["punishDays"] > 0:
                        st["punishDays"] -= 1

            ## Personnel Académie (Faculty)
            if any(g.get("facultyRole") == "Secrétaire" for g in girls_db.values()):
                academy_prestige = min(100, academy_prestige + 2)
                logs.append("Secrétaire +2 Prestige")

            ## Sponsors hebdo
            if game_day % 7 == 0 and active_sponsors:
                sp_pay = sum(s["pay"] for s in ACADEMY_SPONSORS_LIST if s["id"] in active_sponsors)
                academy_funds += sp_pay
                logs.append("Sponsors +%d$ (École)" % sp_pay)

            ## Placements Power Broker
            if club_investments > 0:
                div = int(club_investments * 0.08)
                money += div
                logs.append("Dividendes +%d$" % div)

            ## Back-office & Crime Services
            bo_roles = [girls_db[k]["backOfficeRole"] for k in girls_db if girls_db[k]["stage"] == "club"]
            if "bar" in bo_roles:
                money += 280
                logs.append("Bar BO +280$")
            if "advertising" in bo_roles:
                club_rep = min(100, club_rep + 3)
                influence += 3
                logs.append("Promo BO +3 Rép/Inf")
            fee_tot = sum(s["fee"] for s in CRIME_SERVICES_LIST if s["id"] in active_crime_services)
            if fee_tot > 0:
                money -= fee_tot
                logs.append("Crime -%d$" % fee_tot)
            if "pta_shield" in active_crime_services and pta_suspicion > 0:
                pta_suspicion = max(0, pta_suspicion - 12)
                logs.append("Couverture PTA -12")

            ## Santé, Repos, Grossesse & Conflits
            lounge_bonus = 8 * club_improvements.get("dressing_room", 0)
            morale_bonus = 12 if "morale" in bo_roles else 0
            for g in girls_db.values():
                g["energy"] = min(100, g["energy"] + 35 + lounge_bonus + morale_bonus)
                if "training" in bo_roles and g["stage"] == "club":
                    g["openness"] = min(100, g["openness"] + 4)
                    g["dancing"] = min(100, g["dancing"] + 3)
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
                        logs.append("%s a accouché ! (Lactation)" % g["name"])
            for law in lawsuits_list:
                law["daysLeft"] -= 1
            c_girls = stage_girls(["club"])
            if len(c_girls) >= 2 and "morale" not in bo_roles and not conflicts_list and random.random() < 0.20:
                a, b = c_girls[0], c_girls[1]
                conflicts_list.append({"id": "cf_%d" % game_day, "a": a["id"], "b": b["id"], "title": "%s vs %s" % (a["name"], b["name"])})
                logs.append("Conflit en loges : %s vs %s" % (a["name"], b["name"]))
            spawn_booth_clients()
        else:
            logs.append("%s — %s (Jour %d)" % (weekday_name(), PHASES[phase_idx], game_day))
        last_event_msg = " · ".join(logs) if logs else "Phase avancée."
