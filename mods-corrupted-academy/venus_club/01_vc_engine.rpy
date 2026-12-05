# Moteur complet Venus's Club Happy Hour (clone fidèle intégré à Corrupted Academy)

default venus_club = None

init -1 python:
    import os
    import json
    import random

    VC_MOD_REL = "_mods/venus_club"
    VC_IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp")
    VC_VIDEO_EXTS = (".webm", ".mp4", ".m4v", ".ogv", ".avi", ".mkv", ".mov", ".wmv")

    # Correspondance exacte des actes -> dossiers Girlpacks + Politique requise (None = toujours dispo)
    VC_ACTS = [
        ("Dance/Dance", "Dance", None),
        ("Dance/Closer", "Dance Closer", "Closer dance"),
        ("Dance/Topless", "Topless Dance", "Topless dance"),
        ("Pose/Naked", "Pose Naked", "Pose naked"),
        ("Pose/HandMast", "Hand Masturbation", "Solo fingering"),
        ("Pose/ToyMast", "Toy Masturbation", "Toy masturbation"),
        ("Foreplay/HJ", "Handjob", "Handjob"),
        ("Foreplay/FJ", "Footjob", "Footjob"),
        ("Foreplay/TJ", "Titsjob", "Titsjob"),
        ("Oral/BJ", "Blowjob", "Blowjob"),
        ("Oral/Deepthroat", "Deepthroat", "Deepthroat"),
        ("Oral/Facefuck", "Facefuck", "Facefuck"),
        ("Sex/FacingVaginal", "Facing Vaginal", "Facing vaginal"),
        ("Sex/BackVaginal", "Back Vaginal", "Back vaginal"),
        ("Sex/Anal", "Anal Sex", "Anal"),
        ("Group/3Some", "Threesome", "Threesome"),
        ("Group/4Some", "Foursome", "Foursome"),
    ]

    VC_FINISHERS = [
        ("Inside/Creampie", "Inside", "Inside finish"),
        ("Body/Body", "Body", "Body cumshot"),
        ("Facial/Face", "Facial", "Facial"),
        ("Facial/Swallow", "Swallow", "Swallow"),
        ("Body/Tits", "Tits", "Tits cumshot"),
        ("Inside/AnalCreampie", "Anal", "Anal creampie"),
        ("Group/3Some", "Group", "Group finish"),
    ]

    VC_CLIENT_TYPES = [
        ("WORKING_CLASS", "Ouvrier", 0.9),
        ("AVERAGE", "Moyen", 1.1),
        ("UPPER_MIDDLE_CLASS", "Aisé", 1.4),
        ("UPPER_CLASS", "Riche", 1.8),
        ("RICH", "VIP Millionnaire", 2.4),
    ]

    VC_CLIENT_GROUPS = [
        ("CIVILIAN", "Client"),
        ("CRIMINAL", "Mafia"),
        ("POLITICIAN", "Politicien"),
        ("INVESTOR", "Investisseur"),
    ]

    VC_BACKOFFICE_JOBS = [
        ("ADVERTISING", "Publicité", "Attire plus de clients et augmente la qualité des clients."),
        ("TRAINING", "Formation", "Améliore les compétences de la fille assignée chaque jour."),
        ("MORALE", "Moral & Repos", "Accélère la récupération d'énergie de toutes les filles."),
        ("SECRETARY", "Secrétariat", "Génère des Points d'Assistante chaque jour."),
        ("ACCOUNTING", "Comptabilité", "Augmente les revenus nets des cabines (+15%)."),
        ("HOSTESS", "Hôtesse d'accueil", "Augmente le bonheur initial des clients (+12)."),
    ]

    def vc_mod_abs_dir():
        return os.path.join(config.gamedir, VC_MOD_REL)

    def vc_to_rel_path(abs_path):
        gamedir_norm = os.path.normpath(config.gamedir)
        abs_norm = os.path.normpath(abs_path)
        if abs_norm.startswith(gamedir_norm):
            return os.path.relpath(abs_norm, gamedir_norm).replace("\\", "/")
        return abs_norm.replace("\\", "/")

    def vc_image_exists(p):
        if not p or not isinstance(p, str):
            return False
        return renpy.loadable(p) or os.path.isfile(os.path.join(config.gamedir, p))

    def vc_ui(asset_name, fallback=""):
        rel = f"{VC_MOD_REL}/ui_assets/{asset_name}.png"
        if vc_image_exists(rel):
            return rel
        if fallback and vc_image_exists(fallback):
            return fallback
        return ""

    def vc_safe_txt(s):
        return str(s or "").replace("[", "[[")

    class VCGirl(object):
        def __init__(self, gid, name, source="girlpack", data=None, rel_dir="", portrait="", images=None, videos=None, bio=""):
            self.id = gid
            self.name = name
            self.source = source
            self.data = data or {}
            self.rel_dir = rel_dir
            self.portrait = portrait
            self.images = images or []
            self.videos = videos or []
            self.videos_by_cat = {}
            self.bio = bio

            self.recruited = bool(self.data.get("firstgirl", False))
            self.backoffice_job = "NONE"
            self.energy = 100
            self.max_energy = 100
            self.costume_name = ""
            self.costume_level = 0

            self.dancing = int(self.data.get("dancing", 15) or 15)
            self.posing = int(self.data.get("posing", 15) or 15)
            self.foreplay = int(self.data.get("foreplay", 10) or 10)
            self.oral = int(self.data.get("oral", 10) or 10)
            self.sex = int(self.data.get("sex", 10) or 10)
            self.group = int(self.data.get("group", 5) or 5)
            self.popularity = int(self.data.get("popularity", 15) or 15)
            self.openness = int(self.data.get("openness", 20) or 20)

        def avg_skill(self):
            return int((self.dancing + self.posing + self.foreplay + self.oral + self.sex) / 5)

        def skill_for_act(self, act_key):
            if act_key.startswith("Dance"):
                return self.dancing
            if act_key.startswith("Pose"):
                return self.posing
            if act_key.startswith("Foreplay"):
                return self.foreplay
            if act_key.startswith("Oral"):
                return self.oral
            if act_key.startswith("Sex"):
                return self.sex
            if act_key.startswith("Group"):
                return self.group
            return self.avg_skill()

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
            by_cat = {}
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
                            rel_v = vc_to_rel_path(os.path.join(root, fn))
                            vids.append(rel_v)
                            norm_r = root.replace("\\", "/")
                            marker = "/Performances/Work/"
                            if marker in norm_r:
                                cat = norm_r.split(marker, 1)[1].strip("/")
                                by_cat.setdefault(cat, []).append(rel_v)
                            else:
                                by_cat.setdefault("Other", []).append(rel_v)
            self.images = imgs
            self.videos = vids
            self.videos_by_cat = by_cat
            if not self.portrait and imgs:
                for p in imgs:
                    if os.path.basename(p).lower().startswith("portrait."):
                        self.portrait = p
                        break
                if not self.portrait:
                    self.portrait = imgs[0]

        def pick_video_for(self, cat_key):
            if not hasattr(self, "videos_by_cat") or not self.videos_by_cat:
                return self.videos[0] if self.videos else ""
            pool = self.videos_by_cat.get(cat_key)
            if pool:
                return random.choice(pool)
            # Fallback sur la même famille (ex: Dance/*, Oral/*, Sex/*)
            fam = cat_key.split("/")[0]
            for k, lst in self.videos_by_cat.items():
                if k.startswith(fam) and lst:
                    return random.choice(lst)
            return self.videos[0] if self.videos else ""

    class VCClient(object):
        def __init__(self, cid, rep=15, inf=5, hostess_bonus=0):
            self.id = cid
            idx = 0
            roll = random.random() + min(0.5, rep / 120.0)
            if roll > 1.25:
                idx = 4
            elif roll > 0.95:
                idx = 3
            elif roll > 0.68:
                idx = 2
            elif roll > 0.40:
                idx = 1
            self.client_type, self.type_label, self.multiplier = VC_CLIENT_TYPES[idx]

            g_roll = random.random()
            if inf >= 15 and g_roll < 0.25:
                self.client_group, self.group_label = VC_CLIENT_GROUPS[1]
            elif rep >= 30 and g_roll < 0.40:
                self.client_group, self.group_label = VC_CLIENT_GROUPS[2]
            else:
                self.client_group, self.group_label = VC_CLIENT_GROUPS[0]

            self.favorite_act = random.choice([a[0] for a in VC_ACTS[:12]])
            self.favorite_finisher = random.choice([f[0] for f in VC_FINISHERS[:6]])
            self.happiness = min(100, 50 + hostess_bonus)
            self.wait_timer = 35.0
            self.name = f"Client #{cid} ({self.type_label})"

    class VCBooth(object):
        def __init__(self, number):
            self.number = number
            self.girl_id = None
            self.client = None
            self.act_index = 0
            self.current_act = VC_ACTS[0][0]
            self.current_video = ""
            self.duration = 20.0
            self.time_left = 0.0
            self.finished = False
            self.help_asked = None  # None | "drink" | "cigarette" | "pill" | "condom"
            self.help_timer = 0.0
            self.earned = 0
            self.extended = False

        def is_empty(self):
            return self.girl_id is None and self.client is None

        def is_ready_for_client(self):
            return self.girl_id is not None and self.client is None

        def is_running(self):
            return self.girl_id is not None and self.client is not None and not self.finished

        def clear_client(self):
            self.client = None
            self.time_left = 0.0
            self.finished = False
            self.help_asked = None
            self.help_timer = 0.0
            self.earned = 0
            self.extended = False

        def clear_all(self):
            self.girl_id = None
            self.clear_client()

    class VCNightShift(object):
        def __init__(self, state):
            self.active = True
            self.paused = False
            self.speed = 1
            self.time_left = 120.0
            self.spawn_timer = 1.5
            self.next_client_id = 1
            self.waiting_clients = []
            self.booths = [VCBooth(i + 1) for i in range(state.max_booths())]
            self.selected_girl_id = None
            self.selected_client_id = None
            self.zoomed_booth_num = None
            self.show_recap = False

            self.total_earned = 0
            self.clients_served = 0
            self.rep_earned = 0
            self.inf_earned = 0
            self.con_earned = 0
            self.ap_earned = 0
            self.events_log = ["La soirée vient d'ouvrir ! Place une fille et un client dans une cabine."]

            # Spawn 2 clients dès l'ouverture
            self._spawn_client(state)
            self._spawn_client(state)

        def _spawn_client(self, state):
            if len(self.waiting_clients) >= 6:
                return
            hostess_on = any(g.backoffice_job == "HOSTESS" for g in state.girls.values() if g.recruited)
            c = VCClient(self.next_client_id, state.reputation, state.influence, 12 if hostess_on else 0)
            self.next_client_id += 1
            self.waiting_clients.append(c)

        def log_event(self, txt):
            self.events_log.insert(0, txt)
            if len(self.events_log) > 14:
                self.events_log = self.events_log[:14]

        def girl_in_any_booth(self, gid):
            for b in self.booths:
                if b.girl_id == gid:
                    return b.number
            return 0

        def assign_girl_to_booth(self, state, gid, booth_num):
            g = state.girls.get(gid)
            if not g or not g.recruited:
                return "Fille indisponible."
            if g.energy < 10:
                return f"{g.name} est épuisée (<10% énergie)."
            old = self.girl_in_any_booth(gid)
            if old:
                return f"{g.name} est déjà en Cabine {old}."
            b = self.booths[booth_num - 1]
            if b.girl_id is not None:
                return f"La Cabine {booth_num} a déjà une fille."
            b.girl_id = gid
            b.current_act = VC_ACTS[0][0]
            b.act_index = 0
            b.current_video = g.pick_video_for(b.current_act)
            self.selected_girl_id = None
            return f"{g.name} installée en Cabine {booth_num}."

        def assign_client_to_booth(self, state, cid, booth_num):
            b = self.booths[booth_num - 1]
            if not b.girl_id:
                return f"Placez d'abord une fille en Cabine {booth_num}."
            if b.client is not None:
                return f"La Cabine {booth_num} a déjà un client."
            cl = None
            for c in self.waiting_clients:
                if c.id == cid:
                    cl = c
                    break
            if not cl:
                return "Client introuvable."
            self.waiting_clients.remove(cl)
            b.client = cl
            b.duration = max(12.0, 22.0 - state.improvement_level("Security") * 1.5)
            b.time_left = b.duration
            b.finished = False
            b.earned = 0
            b.help_asked = None
            g = state.girls.get(b.girl_id)
            if g:
                b.current_video = g.pick_video_for(b.current_act)
            self.selected_client_id = None
            self.log_event(f"{cl.name} entre en Cabine {booth_num} avec {g.name if g else ''}.")
            return f"{cl.name} en Cabine {booth_num}."

        def cycle_booth_act(self, state, booth_num, delta):
            b = self.booths[booth_num - 1]
            g = state.girls.get(b.girl_id) if b.girl_id else None
            if not g:
                return "Aucune fille dans cette cabine."
            allowed = []
            for idx, (akey, alabel, req_pol) in enumerate(VC_ACTS):
                if req_pol is None or state.has_policy(req_pol):
                    allowed.append((idx, akey, alabel))
            if not allowed:
                return "Aucun acte débloqué."
            cur_pos = 0
            for i, item in enumerate(allowed):
                if item[1] == b.current_act:
                    cur_pos = i
                    break
            nxt = allowed[(cur_pos + delta) % len(allowed)]
            b.act_index, b.current_act = nxt[0], nxt[1]
            b.current_video = g.pick_video_for(b.current_act)
            if b.client and b.current_act == b.client.favorite_act:
                b.client.happiness = min(100, b.client.happiness + 8)
            return f"Cabine {booth_num} : {nxt[2]}"

        def serve_help(self, state, booth_num, help_type):
            b = self.booths[booth_num - 1]
            if not b.client or not b.help_asked:
                return "Aucune demande en cours."
            if b.help_asked == help_type:
                b.client.happiness = min(100, b.client.happiness + 18)
                b.earned += 35
                b.help_asked = None
                b.help_timer = 0.0
                self.log_event(f"Cabine {booth_num} : {help_type} servi ! (+$35 & bonheur)")
                return f"{help_type} servi avec succès !"
            else:
                b.client.happiness = max(0, b.client.happiness - 10)
                return f"Mauvais objet (le client demandait : {b.help_asked})."

        def apply_finisher(self, state, booth_num, fin_key):
            b = self.booths[booth_num - 1]
            if not b.client or not b.finished:
                return "Pas prêt pour le finisher."
            g = state.girls.get(b.girl_id)
            bonus = 80
            if fin_key == b.client.favorite_finisher:
                b.client.happiness = min(100, b.client.happiness + 20)
                bonus = int(160 * b.client.multiplier)
                self.log_event(f"Cabine {booth_num} : Finisher favori ({fin_key}) ! Bonus +${bonus}")
            else:
                bonus = int(90 * b.client.multiplier)
                self.log_event(f"Cabine {booth_num} : Finisher {fin_key} (+${bonus})")

            total_session = b.earned + bonus
            if any(x.backoffice_job == "ACCOUNTING" for x in state.girls.values() if x.recruited):
                total_session = int(total_session * 1.15)
            self.total_earned += total_session
            self.clients_served += 1

            if b.client.happiness >= 65:
                self.rep_earned += 2
                if b.client.client_group == "CRIMINAL":
                    self.con_earned += 2
                elif b.client.client_group == "POLITICIAN":
                    self.inf_earned += 2
                else:
                    self.inf_earned += 1
            self.ap_earned += 4

            if g:
                g.popularity = min(100, g.popularity + 1)
                g.openness = min(100, g.openness + 1)
                if b.current_act.startswith("Dance"):
                    g.dancing = min(100, g.dancing + 1)
                elif b.current_act.startswith("Pose"):
                    g.posing = min(100, g.posing + 1)
                elif b.current_act.startswith("Foreplay"):
                    g.foreplay = min(100, g.foreplay + 1)
                elif b.current_act.startswith("Oral"):
                    g.oral = min(100, g.oral + 1)
                elif b.current_act.startswith("Sex"):
                    g.sex = min(100, g.sex + 1)

            b.clear_client()
            if g and g.energy < 10:
                b.girl_id = None
                self.log_event(f"{g.name} quitte la cabine (épuisée).")
            if self.zoomed_booth_num == booth_num:
                self.zoomed_booth_num = None
            return f"Session terminée : +${total_session} !"

        def extend_booth(self, booth_num):
            b = self.booths[booth_num - 1]
            if not b.client or not b.finished:
                return "Impossible de prolonger."
            b.finished = False
            b.extended = True
            b.time_left = 12.0
            b.earned += 50
            self.log_event(f"Cabine {booth_num} : session prolongée (+12s).")
            return "Session prolongée !"

        def tick(self, state, dt=0.5):
            if not self.active or self.paused or self.show_recap:
                return
            step = dt * self.speed
            if self.time_left > 0:
                self.time_left = max(0.0, self.time_left - step)

            # Arrivée des clients
            if self.time_left > 5.0:
                self.spawn_timer -= step
                if self.spawn_timer <= 0:
                    self._spawn_client(state)
                    base_interval = max(3.5, 9.0 - state.improvement_level("Security") * 0.9 - state.improvement_level("Advertisements") * 0.8)
                    self.spawn_timer = base_interval

            # Patience des clients en attente
            for c in list(self.waiting_clients):
                c.wait_timer -= step
                if c.wait_timer <= 0:
                    self.waiting_clients.remove(c)
                    self.log_event(f"{c.name} est parti (trop d'attente).")

            # Progression des cabines
            any_running = False
            for b in self.booths:
                if b.client and not b.finished:
                    any_running = True
                    g = state.girls.get(b.girl_id)
                    b.time_left = max(0.0, b.time_left - step)
                    # Gains continus
                    skill = g.skill_for_act(b.current_act) if g else 15
                    tick_gain = max(2, int((5 + skill * 0.25) * b.client.multiplier * step))
                    b.earned += tick_gain
                    if g:
                        g.energy = max(0, g.energy - 0.55 * step)

                    # Demande d'aide aléatoire
                    if not b.help_asked and b.time_left > 5.0 and random.random() < (0.04 * step):
                        b.help_asked = random.choice(["drink", "cigarette", "pill", "condom"])
                        b.help_timer = 10.0
                        # Service automatique par les services criminels
                        auto_map = {
                            "drink": "We bring gifts (drinks)",
                            "cigarette": "We bring gifts (cigarettes)",
                            "pill": "We bring gifts (drugs)",
                        }
                        svc_name = auto_map.get(b.help_asked)
                        if svc_name and state.crime_services.get(svc_name):
                            b.client.happiness = min(100, b.client.happiness + 12)
                            b.earned += 25
                            b.help_asked = None
                            b.help_timer = 0.0
                    elif b.help_asked:
                        b.help_timer -= step
                        if b.help_timer <= 0:
                            b.client.happiness = max(0, b.client.happiness - 12)
                            b.help_asked = None

                    if b.time_left <= 0:
                        b.finished = True
                        b.help_asked = None
                        self.log_event(f"Cabine {b.number} prête pour le Finisher !")
                elif b.client and b.finished:
                    any_running = True

            if self.time_left <= 0 and not any_running:
                self.finish_night(state)

        def finish_night(self, state):
            if self.show_recap:
                return
            self.show_recap = True
            self.paused = True
            self.zoomed_booth_num = None

    class VenusClubState(object):
        def __init__(self):
            self.club_owned = True
            self.club_name = "Venus's Club"
            self.club_level = 1
            self.crowns = 1
            self.reputation = 20
            self.influence = 8
            self.connections = 8
            self.assistant_points = 60
            self.assistant_openness = 25

            self.total_shifts = 0
            self.total_revenue = 0
            self.last_shift_report = "Aucune soirée terminée pour le moment."

            self.improvements = {}
            self.policies = set()
            self.crime_services = {}
            self.unlocked_costumes = {}
            self.assistant_items = {}
            self.assistant_costume = "Sexy casual clothes"
            self.assistant_costume_level = 1

            self.girls = {}
            self.selected_girl_id = None
            self.night_shift = None
            self.scan_girlpacks()

        def improvement_level(self, name):
            return int(self.improvements.get(name, 0))

        def has_policy(self, name):
            return name in self.policies

        def max_booths(self):
            return min(5, 1 + self.improvement_level("New booths"))

        def broker_unlocked(self):
            return self.improvement_level("Broker") >= 1 or self.influence >= 10

        def scan_girlpacks(self):
            gp_root = os.path.join(vc_mod_abs_dir(), "girlpacks")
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
                        self.girls[gid] = VCGirl(
                            gid, f"{ag.first_name} (Académie)", source="academy",
                            data={"moneyCost": 450, "reputationCost": 5, "dancing": 20, "posing": 20, "openness": 25},
                            portrait=portrait,
                            bio="Élève de Corrupted Academy pouvant travailler en cabine au Venus's Club."
                        )

            rec = [g for g in self.girls.values() if g.recruited]
            if not rec and self.girls:
                first = next(iter(self.girls.values()))
                first.recruited = True

            if not self.selected_girl_id or self.selected_girl_id not in self.girls:
                rec = [g for g in self.girls.values() if g.recruited]
                self.selected_girl_id = rec[0].id if rec else (next(iter(self.girls.keys())) if self.girls else None)

        def recruited_girls(self):
            return [g for g in self.girls.values() if g.recruited]

        def available_girls(self):
            return [g for g in self.girls.values() if not g.recruited]

        def recruit_girl(self, gid):
            g = self.girls.get(gid)
            if not g or g.recruited:
                return False, "Fille introuvable ou déjà recrutée."
            mc, rc, ic, cc = g.money_cost(), g.rep_cost(), g.inf_cost(), g.con_cost()
            if player.cash < mc:
                return False, f"${mc} requis."
            if self.reputation < rc:
                return False, f"Réputation {rc} requise."
            if self.influence < ic:
                return False, f"Influence {ic} requise."
            if self.connections < cc:
                return False, f"Connexions {cc} requises."
            if mc > 0:
                player.modify_cash(-mc)
            g.recruited = True
            self.selected_girl_id = g.id
            return True, f"{g.name} a été recrutée !"

        def can_buy_improvement(self, imp):
            name = imp["name"]
            lvl = self.improvement_level(name)
            max_lvl = int(imp.get("maxLevel", 1))
            if lvl >= max_lvl:
                return False, "Niveau max"
            pm = (imp.get("priceMoney") or [0])[min(lvl, len(imp.get("priceMoney") or [1]) - 1)]
            pi = (imp.get("priceInfluence") or [0])[min(lvl, len(imp.get("priceInfluence") or [1]) - 1)]
            pc = (imp.get("priceConnection") or [0])[min(lvl, len(imp.get("priceConnection") or [1]) - 1)]
            if player.cash < pm:
                return False, f"${pm} requis"
            if self.influence < pi:
                return False, f"Inf. {pi} requise"
            if self.connections < pc:
                return False, f"Con. {pc} requises"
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
            return True, f"{name} passé au niveau {lvl + 1} !"

        def can_buy_policy(self, pol):
            name = pol["name"]
            if self.has_policy(name):
                return False, "Active"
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
                return False, f"Rép. {pr} requise"
            if self.influence < pi:
                return False, f"Inf. {pi} requise"
            if self.connections < pc:
                return False, f"Con. {pc} requises"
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
                    return False, f"Inf./Con. {req_inf} requises."
                self.crime_services[name] = True
                return True, f"{name} activé (${svc.get('pricePerDayMoney', 0)}/jour)."
            self.crime_services[name] = False
            return True, f"{name} désactivé."

        def buy_assistant_item(self, item):
            name = item["name"]
            lvl = int(self.assistant_items.get(name, 0))
            max_lvl = int(item.get("maxLevel", 1))
            if lvl >= max_lvl:
                return False, "Niveau max atteint."
            costs = item.get("priceAssistantPoints") or [50]
            cost = int(costs[min(lvl, len(costs) - 1)])
            if self.assistant_points < cost:
                return False, f"{cost} pts assistante requis."
            self.assistant_points -= cost
            self.assistant_items[name] = lvl + 1
            return True, f"Nicole : {name} (niv. {lvl + 1}) débloqué !"

        def start_night_shift(self):
            if not any(g.energy >= 10 for g in self.recruited_girls()):
                return False, "Aucune fille avec assez d'énergie (>= 10%)."
            self.night_shift = VCNightShift(self)
            return True, "Soirée lancée !"

        def commit_night_recap(self):
            ns = self.night_shift
            if not ns:
                return
            if ns.total_earned > 0:
                player.modify_cash(ns.total_earned)
            self.reputation += ns.rep_earned
            self.influence += ns.inf_earned
            self.connections += ns.con_earned
            self.assistant_points += ns.ap_earned
            self.total_shifts += 1
            self.total_revenue += ns.total_earned
            self.crowns = 1 + (self.reputation // 40)
            self.club_level = 1 + sum(self.improvements.values()) // 3 + len(self.policies) // 4
            self.last_shift_report = (
                f"Dernière soirée : +${ns.total_earned} ({ns.clients_served} clients) | "
                f"+{ns.rep_earned} Rép, +{ns.inf_earned} Inf, +{ns.con_earned} Con, +{ns.ap_earned} Pts Nicole"
            )
            self.night_shift = None
            time_manager.skip_time(hours=3)

        def daily_update(self):
            morale_on = any(g.backoffice_job == "MORALE" for g in self.girls.values() if g.recruited)
            regen = 85 if morale_on else 60
            for g in self.girls.values():
                if not g.recruited:
                    continue
                g.energy = min(g.max_energy, g.energy + regen)
                if g.backoffice_job == "TRAINING":
                    g.dancing = min(100, g.dancing + 3)
                    g.posing = min(100, g.posing + 3)
                    g.foreplay = min(100, g.foreplay + 2)
                elif g.backoffice_job == "SECRETARY":
                    self.assistant_points += 15
                elif g.backoffice_job == "ADVERTISING":
                    self.reputation += 2

            daily_cost = sum(int(s.get("pricePerDayMoney", 0) or 0) for s in VC_CRIME_SERVICES if self.crime_services.get(s["name"]))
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
        vc_ensure_state().daily_update()

    def vc_is_club_hours():
        return time_manager.hour >= 7 or time_manager.hour < 3

    def vc_set_msg(res):
        ok, msg = res
        renpy.store.vc_msg = msg
        renpy.notify(msg)

    # Actions Hub Club
    def vc_act_open_night():
        st = vc_ensure_state()
        ok, msg = st.start_night_shift()
        renpy.store.vc_msg = msg
        if ok:
            renpy.store.vc_mode = "night"
        else:
            renpy.notify(msg)

    def vc_act_rescan():
        vc_ensure_state().scan_girlpacks()
        vc_set_msg((True, "Girlpacks & élèves synchronisés."))

    def vc_act_recruit(gid):
        vc_set_msg(vc_ensure_state().recruit_girl(gid))

    def vc_act_buy_imp(name):
        st = vc_ensure_state()
        for it in VC_IMPROVEMENTS:
            if it["name"] == name:
                vc_set_msg(st.buy_improvement(it))
                return

    def vc_act_buy_pol(name):
        st = vc_ensure_state()
        for pl in VC_POLICIES:
            if pl["name"] == name:
                vc_set_msg(st.buy_policy(pl))
                return

    def vc_act_toggle_svc(name):
        st = vc_ensure_state()
        for sv in VC_CRIME_SERVICES:
            if sv["name"] == name:
                vc_set_msg(st.toggle_crime_service(sv))
                return

    def vc_act_buy_assistant(name):
        st = vc_ensure_state()
        for ai in VC_ASSISTANT_ITEMS:
            if ai["name"] == name:
                vc_set_msg(st.buy_assistant_item(ai))
                return

    def vc_act_set_bo_job(gid, job_id):
        st = vc_ensure_state()
        g = st.girls.get(gid)
        if g:
            g.backoffice_job = job_id
            vc_set_msg((True, f"{g.name} : Back Office -> {job_id}"))

    # Actions Soirée en temps réel (Night Shift / Cabines)
    def vc_night_tick():
        st = vc_ensure_state()
        if st.night_shift:
            st.night_shift.tick(st, 0.5)

    def vc_night_toggle_pause():
        ns = vc_ensure_state().night_shift
        if ns:
            ns.paused = not ns.paused

    def vc_night_toggle_speed():
        ns = vc_ensure_state().night_shift
        if ns:
            ns.speed = 2 if ns.speed == 1 else 1

    def vc_night_select_girl(gid):
        ns = vc_ensure_state().night_shift
        if ns:
            ns.selected_girl_id = None if ns.selected_girl_id == gid else gid

    def vc_night_select_client(cid):
        ns = vc_ensure_state().night_shift
        if ns:
            ns.selected_client_id = None if ns.selected_client_id == cid else cid

    def vc_night_click_booth(booth_num):
        st = vc_ensure_state()
        ns = st.night_shift
        if not ns:
            return
        if ns.selected_girl_id:
            vc_set_msg((True, ns.assign_girl_to_booth(st, ns.selected_girl_id, booth_num)))
        elif ns.selected_client_id:
            vc_set_msg((True, ns.assign_client_to_booth(st, ns.selected_client_id, booth_num)))

    def vc_night_cycle_act(booth_num, delta):
        st = vc_ensure_state()
        if st.night_shift:
            vc_set_msg((True, st.night_shift.cycle_booth_act(st, booth_num, delta)))

    def vc_night_help(booth_num, help_type):
        st = vc_ensure_state()
        if st.night_shift:
            vc_set_msg((True, st.night_shift.serve_help(st, booth_num, help_type)))

    def vc_night_finisher(booth_num, fin_key):
        st = vc_ensure_state()
        if st.night_shift:
            vc_set_msg((True, st.night_shift.apply_finisher(st, booth_num, fin_key)))

    def vc_night_extend(booth_num):
        st = vc_ensure_state()
        if st.night_shift:
            vc_set_msg((True, st.night_shift.extend_booth(booth_num)))

    def vc_night_free_girl(booth_num):
        st = vc_ensure_state()
        ns = st.night_shift
        if ns:
            b = ns.booths[booth_num - 1]
            if not b.client:
                b.girl_id = None

    def vc_night_zoom(booth_num):
        ns = vc_ensure_state().night_shift
        if ns:
            ns.zoomed_booth_num = booth_num

    def vc_night_finish_now():
        st = vc_ensure_state()
        if st.night_shift:
            st.night_shift.finish_night(st)

    def vc_night_close_recap():
        st = vc_ensure_state()
        st.commit_night_recap()
        renpy.store.vc_mode = "hub"
        renpy.store.vc_tab = "club"
