# Moteur du mod Venus's Club intégré à Corrupted Academy

default venus_club = None

init -1 python:
    import os
    import json
    import random

    VC_MOD_REL = "_mods/venus_club"
    VC_IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp")
    VC_VIDEO_EXTS = (".webm", ".mp4", ".m4v", ".ogv", ".avi", ".mkv")

    def vc_mod_abs_dir():
        return os.path.join(config.gamedir, VC_MOD_REL)

    def vc_to_rel_path(abs_path):
        gamedir_norm = os.path.normpath(config.gamedir)
        abs_norm = os.path.normpath(abs_path)
        if abs_norm.startswith(gamedir_norm):
            rel = os.path.relpath(abs_norm, gamedir_norm)
            return rel.replace("\\", "/")
        return abs_norm.replace("\\", "/")

    class VCGirl(object):
        def __init__(self, gid, name, source="girlpack", data=None, rel_dir="", portrait="", images=None, videos=None, bio=""):
            self.id = gid
            self.name = name
            self.source = source  # "girlpack" | "academy"
            self.data = data or {}
            self.rel_dir = rel_dir
            self.portrait = portrait
            self.images = images or []
            self.videos = videos or []
            self.bio = bio

            self.recruited = bool(self.data.get("firstgirl", False))
            self.role = "Stage" if self.recruited else "Rest"  # Stage, Booths, Bar, Advertiser, Rest
            self.energy = 100
            self.max_energy = 100
            self.costume_name = ""
            self.costume_level = 0

            self.dancing = int(self.data.get("dancing", 10) or 10)
            self.posing = int(self.data.get("posing", 10) or 10)
            self.foreplay = int(self.data.get("foreplay", 5) or 5)
            self.oral = int(self.data.get("oral", 5) or 5)
            self.sex = int(self.data.get("sex", 5) or 5)
            self.group = int(self.data.get("group", 0) or 0)
            self.popularity = int(self.data.get("popularity", 10) or 10)
            self.openness = int(self.data.get("openness", 15) or 15)

        def avg_skill(self):
            return int((self.dancing + self.posing + self.foreplay + self.oral + self.sex) / 5)

        def money_cost(self):
            return int(self.data.get("moneyCost", 300) or 0)

        def rep_cost(self):
            return int(self.data.get("reputationCost", 0) or 0)

        def inf_cost(self):
            return int(self.data.get("influenceCost", 0) or 0)

        def con_cost(self):
            return int(self.data.get("connectionCost", 0) or 0)

        def refresh_media(self):
            if self.source != "girlpack" or not self.rel_dir:
                return
            abs_dir = os.path.join(config.gamedir, self.rel_dir)
            if not os.path.isdir(abs_dir):
                return
            imgs, vids = [], []
            img_root = os.path.join(abs_dir, "images")
            vid_root = os.path.join(abs_dir, "videos")
            if os.path.isdir(img_root):
                for root, _, files in os.walk(img_root):
                    for fn in sorted(files):
                        if fn.lower().endswith(VC_IMAGE_EXTS):
                            imgs.append(vc_to_rel_path(os.path.join(root, fn)))
            if os.path.isdir(vid_root):
                for root, _, files in os.walk(vid_root):
                    for fn in sorted(files):
                        if fn.lower().endswith(VC_VIDEO_EXTS):
                            vids.append(vc_to_rel_path(os.path.join(root, fn)))
            self.images = imgs
            self.videos = vids
            if not self.portrait and imgs:
                for p in imgs:
                    if os.path.basename(p).lower().startswith("portrait."):
                        self.portrait = p
                        break
                if not self.portrait:
                    self.portrait = imgs[0]

    class VenusClubState(object):
        def __init__(self):
            self.club_owned = True
            self.club_name = "Venus's Club"
            self.club_level = 1
            self.reputation = 15
            self.influence = 5
            self.connections = 5
            self.assistant_points = 50
            self.assistant_openness = 20

            self.total_shifts = 0
            self.total_revenue = 0
            self.shifts_today = 0
            self.last_shift_report = "Le Club est prêt pour sa première soirée."

            self.improvements = {}  # name -> level (int)
            self.policies = set()   # active policy names
            self.crime_services = {}  # name -> bool (active)
            self.unlocked_costumes = {}  # name -> max bought level (1..3)
            self.assistant_items = {}  # name -> level
            self.assistant_costume = "Sexy casual clothes"
            self.assistant_costume_level = 1

            self.girls = {}  # gid -> VCGirl
            self.selected_girl_id = None
            self.scan_girlpacks()

        def improvement_level(self, name):
            return int(self.improvements.get(name, 0))

        def has_policy(self, name):
            return name in self.policies

        def max_booths(self):
            return 1 + self.improvement_level("New booths")

        def max_staff(self):
            return 3 + self.improvement_level("New booths") + self.improvement_level("Security")

        def broker_unlocked(self):
            return self.improvement_level("Broker") >= 1 or self.influence >= 10

        def scan_girlpacks(self):
            gp_root = os.path.join(vc_mod_abs_dir(), "girlpacks")
            found = 0
            if os.path.isdir(gp_root):
                for entry in sorted(os.listdir(gp_root)):
                    full = os.path.join(gp_root, entry)
                    if not os.path.isdir(full):
                        continue
                    desc_path = os.path.join(full, "JSON_data", "Description.json")
                    data = {}
                    if os.path.isfile(desc_path):
                        try:
                            with open(desc_path, "r", encoding="utf-8", errors="replace") as fp:
                                data = json.load(fp)
                        except Exception:
                            data = {}
                    name = data.get("name") or entry
                    gid = "gp_" + entry.lower().replace(" ", "_")
                    bio = ""
                    bio_path = os.path.join(full, "texts", "Bio.txt")
                    if os.path.isfile(bio_path):
                        try:
                            with open(bio_path, "r", encoding="utf-8", errors="replace") as fp:
                                bio = fp.read().strip()
                        except Exception:
                            bio = ""
                    rel_dir = vc_to_rel_path(full)
                    if gid in self.girls:
                        self.girls[gid].data = data or self.girls[gid].data
                        self.girls[gid].rel_dir = rel_dir
                        if bio:
                            self.girls[gid].bio = bio
                        self.girls[gid].refresh_media()
                    else:
                        g = VCGirl(gid, name, source="girlpack", data=data, rel_dir=rel_dir, bio=bio)
                        g.refresh_media()
                        self.girls[gid] = g
                    found += 1

            # Synchronisation avec les élèves recrutables de Corrupted Academy
            if hasattr(renpy.store, "academy") and renpy.store.academy:
                for ag in getattr(renpy.store.academy, "girls", []):
                    gid = "ca_" + str(getattr(ag, "id", ag.first_name)).lower()
                    if gid not in self.girls:
                        portrait = ""
                        try:
                            portrait = ag.get_portrait() if hasattr(ag, "get_portrait") else ""
                        except Exception:
                            portrait = ""
                        if not isinstance(portrait, str):
                            portrait = ""
                        g = VCGirl(
                            gid,
                            f"{ag.first_name} (Académie)",
                            source="academy",
                            data={"moneyCost": 450, "reputationCost": 5, "dancing": 18, "posing": 18, "openness": 25},
                            portrait=portrait,
                            bio="Élève de Corrupted Academy pouvant travailler le soir au Venus's Club."
                        )
                        self.girls[gid] = g
                    else:
                        try:
                            p = ag.get_portrait() if hasattr(ag, "get_portrait") else ""
                            if isinstance(p, str) and p:
                                self.girls[gid].portrait = p
                        except Exception:
                            pass

            # Assure au moins 1 fille recrutée au démarrage si firstgirl absent
            recruited = [g for g in self.girls.values() if g.recruited]
            if not recruited and self.girls:
                first = next(iter(self.girls.values()))
                first.recruited = True
                first.role = "Stage"

            if not self.selected_girl_id or self.selected_girl_id not in self.girls:
                rec = [g for g in self.girls.values() if g.recruited]
                self.selected_girl_id = rec[0].id if rec else (next(iter(self.girls.keys())) if self.girls else None)

            return found

        def recruited_girls(self):
            return [g for g in self.girls.values() if g.recruited]

        def available_girls(self):
            return [g for g in self.girls.values() if not g.recruited]

        def recruit_girl(self, gid):
            g = self.girls.get(gid)
            if not g or g.recruited:
                return False, "Fille introuvable ou déjà recrutée."
            mc = g.money_cost()
            rc = g.rep_cost()
            ic = g.inf_cost()
            cc = g.con_cost()
            if player.cash < mc:
                return False, f"Fonds insuffisants (${mc} requis)."
            if self.reputation < rc:
                return False, f"Réputation insuffisante ({rc} requise)."
            if self.influence < ic:
                return False, f"Influence insuffisante ({ic} requise)."
            if self.connections < cc:
                return False, f"Connexions insuffisantes ({cc} requises)."
            if mc > 0:
                player.modify_cash(-mc)
            g.recruited = True
            g.role = "Stage"
            self.selected_girl_id = g.id
            return True, f"{g.name} a rejoint l'équipe du Venus's Club !"

        def can_buy_improvement(self, imp):
            name = imp["name"]
            lvl = self.improvement_level(name)
            max_lvl = int(imp.get("maxLevel", 1))
            if lvl >= max_lvl:
                return False, "Niveau maximum atteint"
            pm = (imp.get("priceMoney") or [0])[min(lvl, len(imp.get("priceMoney") or [1]) - 1)]
            pi = (imp.get("priceInfluence") or [0])[min(lvl, len(imp.get("priceInfluence") or [1]) - 1)]
            pc = (imp.get("priceConnection") or [0])[min(lvl, len(imp.get("priceConnection") or [1]) - 1)]
            if player.cash < pm:
                return False, f"${pm} requis"
            if self.influence < pi:
                return False, f"Influence {pi} requise"
            if self.connections < pc:
                return False, f"Connexions {pc} requises"
            return True, f"${pm}" + (f" | Inf {pi}" if pi else "") + (f" | Con {pc}" if pc else "")

        def buy_improvement(self, imp):
            ok, msg = self.can_buy_improvement(imp)
            if not ok:
                return False, msg
            name = imp["name"]
            lvl = self.improvement_level(name)
            pm = (imp.get("priceMoney") or [0])[min(lvl, len(imp.get("priceMoney") or [1]) - 1)]
            if pm > 0:
                player.modify_cash(-pm)
            self.improvements[name] = lvl + 1
            self.reputation += 3
            self.club_level = 1 + sum(self.improvements.values()) // 3 + len(self.policies) // 4
            return True, f"{name} amélioré au niveau {lvl + 1} !"

        def can_buy_policy(self, pol):
            name = pol["name"]
            if self.has_policy(name):
                return False, "Déjà active"
            for pred in pol.get("predecessorsName") or []:
                if not self.has_policy(pred):
                    return False, f"Requiert : {pred}"
            pm = int(pol.get("priceMoney", 0) or 0)
            pr = int(pol.get("priceReputation", 0) or 0)
            pi = int(pol.get("priceInfluence", 0) or 0)
            pc = int(pol.get("priceConnection", 0) or 0)
            if player.cash < pm:
                return False, f"${pm} requis"
            if self.reputation < pr:
                return False, f"Réputation {pr} requise"
            if self.influence < pi:
                return False, f"Influence {pi} requise"
            if self.connections < pc:
                return False, f"Connexions {pc} requises"
            return True, f"${pm}" + (f" | Rép {pr}" if pr else "") + (f" | Inf {pi}" if pi else "")

        def buy_policy(self, pol):
            ok, msg = self.can_buy_policy(pol)
            if not ok:
                return False, msg
            pm = int(pol.get("priceMoney", 0) or 0)
            if pm > 0:
                player.modify_cash(-pm)
            self.policies.add(pol["name"])
            self.reputation += 2
            self.club_level = 1 + sum(self.improvements.values()) // 3 + len(self.policies) // 4
            return True, f"Politique '{pol['name']}' adoptée !"

        def toggle_crime_service(self, svc):
            name = svc["name"]
            cur = bool(self.crime_services.get(name, False))
            if not cur:
                req_inf = int(svc.get("priceToAccess", 0) or 0)
                if self.influence < req_inf and self.connections < req_inf:
                    return False, f"Influence ou Connexions {req_inf} requises pour activer ce service."
                self.crime_services[name] = True
                return True, f"Service '{name}' activé (${svc.get('pricePerDayMoney', 0)}/jour)."
            else:
                self.crime_services[name] = False
                return True, f"Service '{name}' désactivé."

        def buy_assistant_item(self, item):
            name = item["name"]
            lvl = int(self.assistant_items.get(name, 0))
            max_lvl = int(item.get("maxLevel", 1))
            if lvl >= max_lvl:
                return False, "Niveau maximum atteint."
            costs = item.get("priceAssistantPoints") or [50]
            cost = int(costs[min(lvl, len(costs) - 1)])
            if self.assistant_points < cost:
                return False, f"{cost} points d'assistante requis."
            self.assistant_points -= cost
            self.assistant_items[name] = lvl + 1
            self.assistant_openness = min(100, self.assistant_openness + 5)
            return True, f"Nicole : {name} (niv. {lvl + 1}) débloqué !"

        def train_girl(self, gid, stat_name):
            g = self.girls.get(gid)
            if not g or not g.recruited:
                return False, "Fille non recrutée."
            if g.energy < 20:
                return False, f"{g.name} est trop fatiguée (énergie < 20)."
            cost = 100
            if player.cash < cost:
                return False, f"${cost} requis pour l'entraînement."
            player.modify_cash(-cost)
            g.energy -= 20
            cur = getattr(g, stat_name, 10)
            setattr(g, stat_name, min(100, cur + 6))
            g.openness = min(100, g.openness + 3)
            time_manager.skip_time(minutes=30)
            return True, f"{g.name} a progressé en {stat_name} (+6) !"

        def run_shift(self):
            active = [g for g in self.recruited_girls() if g.role != "Rest" and g.energy >= 20]
            if not active:
                return False, "Aucune fille disponible avec assez d'énergie (>= 20) et un poste assigné."

            # Facteurs de soirée basés sur l'évolution réelle du Club
            booths = self.max_booths()
            sec_lvl = self.improvement_level("Security")
            ad_lvl = self.improvement_level("Advertisements")
            pharm_lvl = self.improvement_level("Pharmacy")
            pol_count = len(self.policies)

            is_evening = (time_manager.hour >= 17 or time_manager.hour < 3)
            time_mult = 1.35 if is_evening else 1.0

            base_clients = 8 + self.reputation // 4 + ad_lvl * 5 + booths * 3
            if self.crime_services.get("Influencers"):
                base_clients += 6
            if self.crime_services.get("Patronage"):
                base_clients += 5

            gross = 0
            rep_gain = 1 + ad_lvl
            inf_gain = 1 if self.broker_unlocked() else 0
            con_gain = 1 if len(self.policies) >= 3 else 0
            ap_gain = 8 + len(self.assistant_items) * 2

            details = []
            for g in active:
                skill_score = g.avg_skill()
                role_bonus = 1.25 if g.role == "Booths" else (1.15 if g.role == "Stage" else 1.0)
                pol_mult = 1.0 + min(1.5, pol_count * 0.08)
                pharm_mult = 1.0 + pharm_lvl * 0.07
                sec_mult = 1.0 + sec_lvl * 0.08
                coach_mult = 1.20 if self.crime_services.get("Coach") else 1.0

                earned = int((70 + skill_score * 3.5 + g.popularity * 2.0) * role_bonus * pol_mult * pharm_mult * sec_mult * coach_mult * time_mult)
                gross += earned

                g.energy = max(0, g.energy - 35)
                g.popularity = min(100, g.popularity + 2)
                g.openness = min(100, g.openness + 2)
                if g.role == "Stage":
                    g.dancing = min(100, g.dancing + 2)
                elif g.role == "Booths":
                    g.foreplay = min(100, g.foreplay + 2)
                    g.sex = min(100, g.sex + 1)
                details.append(f"• {g.name} ({g.role}) : +${earned}")

            gross += booths * 45
            player.modify_cash(gross)
            self.reputation += rep_gain
            self.influence += inf_gain
            self.connections += con_gain
            self.assistant_points += ap_gain
            self.total_shifts += 1
            self.total_revenue += gross
            self.shifts_today += 1
            self.club_level = 1 + sum(self.improvements.values()) // 3 + len(self.policies) // 4

            time_manager.skip_time(hours=3)

            period_lbl = "Soirée (bonus x1.35)" if is_evening else "Session en journée"
            self.last_shift_report = (
                f"{period_lbl} — {base_clients} clients accueillis ({booths} cabines)\n"
                + "\n".join(details)
                + f"\nTotal versé : +${gross} | +{rep_gain} Rép | +{ap_gain} Pts Assistante"
            )
            return True, self.last_shift_report

        def daily_update(self):
            self.shifts_today = 0
            for g in self.girls.values():
                g.energy = min(g.max_energy, g.energy + 60)
            # Coût journalier des services criminels actifs
            daily_cost = 0
            for svc in VC_CRIME_SERVICES:
                if self.crime_services.get(svc["name"]):
                    daily_cost += int(svc.get("pricePerDayMoney", 0) or 0)
            if daily_cost > 0 and hasattr(renpy.store, "player") and renpy.store.player:
                if renpy.store.player.cash >= daily_cost:
                    renpy.store.player.modify_cash(-daily_cost, show_notification=False)

    def vc_ensure_state():
        if getattr(renpy.store, "venus_club", None) is None:
            renpy.store.venus_club = VenusClubState()
        else:
            renpy.store.venus_club.scan_girlpacks()
        return renpy.store.venus_club

    def vc_daily_hook():
        st = vc_ensure_state()
        st.daily_update()

    def vc_is_club_hours():
        # Ouvert de 07:00 à 03:00 (presque continu, avec bonus le soir)
        return time_manager.hour >= 7 or time_manager.hour < 3

    def vc_image_exists(p):
        if not p or not isinstance(p, str):
            return False
        return renpy.loadable(p) or os.path.isfile(os.path.join(config.gamedir, p))

    def vc_safe_txt(s):
        return str(s or "").replace("[", "[[")

    def vc_set_msg(res):
        ok, msg = res
        renpy.store.vc_msg = msg
        renpy.notify(msg)

    def vc_action_run_shift():
        vc_set_msg(vc_ensure_state().run_shift())

    def vc_action_rescan():
        vc_ensure_state().scan_girlpacks()
        msg = "Girlpacks et élèves synchronisés !"
        renpy.store.vc_msg = msg
        renpy.notify(msg)

    def vc_action_recruit(gid):
        vc_set_msg(vc_ensure_state().recruit_girl(gid))

    def vc_action_train(gid, stat_name):
        vc_set_msg(vc_ensure_state().train_girl(gid, stat_name))

    def vc_action_buy_imp(imp_name):
        st = vc_ensure_state()
        for imp in VC_IMPROVEMENTS:
            if imp["name"] == imp_name:
                vc_set_msg(st.buy_improvement(imp))
                return

    def vc_action_buy_pol(pol_name):
        st = vc_ensure_state()
        for pol in VC_POLICIES:
            if pol["name"] == pol_name:
                vc_set_msg(st.buy_policy(pol))
                return

    def vc_action_toggle_svc(svc_name):
        st = vc_ensure_state()
        for svc in VC_CRIME_SERVICES:
            if svc["name"] == svc_name:
                vc_set_msg(st.toggle_crime_service(svc))
                return

    def vc_action_buy_assistant(item_name):
        st = vc_ensure_state()
        for item in VC_ASSISTANT_ITEMS:
            if item["name"] == item_name:
                vc_set_msg(st.buy_assistant_item(item))
                return
