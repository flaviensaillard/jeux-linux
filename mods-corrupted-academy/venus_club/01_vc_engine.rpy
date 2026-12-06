# Moteur complet Venus's Club Happy Hour (clone fidèle intégré à Corrupted Academy)

default venus_club = None

init -1 python:
    import os
    import json
    import random

    VC_MOD_REL = "_mods/venus_club"
    VC_IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp")
    VC_VIDEO_EXTS = (".webm", ".mp4", ".m4v", ".ogv", ".avi", ".mkv", ".mov", ".wmv")
    VC_AUDIO_EXTS = (".ogg", ".mp3", ".wav", ".opus")

    # Correspondance exacte des actes -> dossiers Girlpacks + Politique requise + Openness min
    VC_ACTS = [
        ("Dance/Dance", "Dance", None, 0),
        ("Dance/Closer", "Dance Closer", "Dance closer", 5),
        ("Dance/Topless", "Topless Dance", "Dance topless", 11),
        ("Pose/Naked", "Pose Naked", "Pose naked", 16),
        ("Pose/HandMast", "Hand Masturbation", "Solo fingering", 22),
        ("Pose/ToyMast", "Toy Masturbation", "Toys masturbation", 27),
        ("Foreplay/HJ", "Handjob", "Handjob", 33),
        ("Foreplay/FJ", "Footjob", "Footjob", 38),
        ("Foreplay/TJ", "Titsjob", "Titsjob", 44),
        ("Oral/BJ", "Blowjob", "Blowjob", 49),
        ("Oral/Deepthroat", "Deepthroat", "Deepthroat", 55),
        ("Oral/Facefuck", "Facefuck", "Facefuck", 60),
        ("Sex/FacingVaginal", "Facing Vaginal", "Facing vaginal", 66),
        ("Sex/BackVaginal", "Back Vaginal", "Back vaginal", 72),
        ("Sex/Anal", "Anal Sex", "Anal", 77),
        ("Group/3Some", "Threesome", "Threesome", 83),
        ("Group/4Some", "Foursome", "Foursome", 88),
    ]

    VC_FINISHERS = [
        ("Inside/Creampie", "Inside", "Creampie"),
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
        ("CRIMINAL", "Mafia Gespote"),
        ("POLITICIAN", "Politicien"),
        ("INVESTOR", "Investisseur"),
    ]

    VC_BACKOFFICE_JOBS = [
        ("ADVERTISING", "Advertiser (Publicité)", "Attire plus de clients et augmente leur richesse."),
        ("TRAINING", "Trainer (Formation)", "Améliore les compétences de l'équipe chaque jour."),
        ("MORALE", "Backstage Leader (Moral)", "Accélère la récupération d'énergie de toutes les filles."),
        ("SECRETARY", "Secretary (Secrétariat)", "Génère Influence, Connexions et Pts Nicole chaque jour."),
        ("ACCOUNTING", "Accounting (Comptabilité)", "Augmente les revenus nets des cabines (+15%)."),
        ("HOSTESS", "Hostess (Accueil)", "Augmente le bonheur initial des clients (+14)."),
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

    def vc_ensure_movie_channel(ch):
        if not renpy.audio.music.channel_defined(ch):
            renpy.audio.music.register_channel(
                ch, renpy.config.movie_mixer, loop=True, stop_on_mute=False, movie=True, force=True
            )

    def vc_stop_all_booth_movies():
        for i in range(1, 6):
            ch = f"vc_booth_{i}"
            if renpy.audio.music.channel_defined(ch):
                renpy.audio.music.stop(channel=ch, fadeout=0)
        if renpy.audio.music.channel_defined("vc_gallery"):
            renpy.audio.music.stop(channel="vc_gallery", fadeout=0)

    def vc_get_gallery_movie(vid_path):
        if not vid_path or not vc_image_exists(vid_path):
            return None
        cached_p = getattr(renpy.store, "_vc_gal_movie_path", None)
        cached_m = getattr(renpy.store, "_vc_gal_movie_obj", None)
        if cached_p != vid_path or cached_m is None:
            vc_ensure_movie_channel("vc_gallery")
            cached_m = Movie(play=vid_path, channel="vc_gallery", size=(640, 360), loop=True)
            renpy.store._vc_gal_movie_path = vid_path
            renpy.store._vc_gal_movie_obj = cached_m
        return cached_m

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
            self.lessons_today = 0
            self.broker_days_left = 0
            self.broker_id = None
            self.crown_jewel = False
            # Health, fertility and family-management state (saved with the girl).
            self.sti_infections = []
            self.sti_tested = False
            self.fertility_enabled = False
            self.pregnancy_days = 0
            self.pregnancy_theme_opt_in = False
            self.lactation_theme_opt_in = False
            self.postpartum_theme_opt_in = False
            self.lactation_days = 0
            self.postpartum_days = 0
            self.maternity_leave = False
            self.last_baby_care_day = -1
            self.health_theme_day = -1
            self.prenatal_visits = 0

            t_idx = abs(hash(gid)) % len(VC_GIRL_TRAITS)
            self.trait_name, self.trait_desc, self.trait_job = VC_GIRL_TRAITS[t_idx]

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

        def can_perform_act(self, act_key, state):
            for k, _, req_pol, min_open in VC_ACTS:
                if k == act_key:
                    if req_pol and not state.has_policy(req_pol):
                        return False, f"Politique '{req_pol}' requise"
                    eff_open = self.openness
                    if self.trait_name == "Exhibitionist" and (act_key.startswith("Dance") or act_key.startswith("Pose")):
                        return True, "OK"
                    if eff_open < min_open:
                        return False, f"Openness {min_open} requise (actuel: {int(eff_open)})"
                    return True, "OK"
            return True, "OK"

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
            fam = cat_key.split("/")[0]
            for k, lst in self.videos_by_cat.items():
                if k.startswith(fam) and lst:
                    return random.choice(lst)
            return self.videos[0] if self.videos else ""

    class VCClient(object):
        def __init__(self, cid, rep=15, inf=5, hostess_bonus=0, patronage=False):
            self.id = cid
            idx = 0
            roll = random.random() + min(0.6, rep / 110.0)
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
            mafia_prob = 0.42 if patronage else (0.25 if inf >= 10 else 0.08)
            if g_roll < mafia_prob:
                self.client_group, self.group_label = VC_CLIENT_GROUPS[1]
            elif rep >= 30 and g_roll < mafia_prob + 0.20:
                self.client_group, self.group_label = VC_CLIENT_GROUPS[2]
            elif rep >= 45 and g_roll < mafia_prob + 0.30:
                self.client_group, self.group_label = VC_CLIENT_GROUPS[3]
            else:
                self.client_group, self.group_label = VC_CLIENT_GROUPS[0]

            self.favorite_act = random.choice([a[0] for a in VC_ACTS[:12]])
            self.favorite_finisher = random.choice([f[0] for f in VC_FINISHERS[:6]])
            self.happiness = min(100, 50 + hostess_bonus)
            self.wait_timer = 38.0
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
            self.finishing_key = None
            self.finishing_timer = 0.0
            self.help_asked = None
            self.help_timer = 0.0
            self.earned = 0
            self.extended = False
            self._cached_video_path = None
            self._movie_obj = None

        def get_movie_widget(self):
            if not self.current_video or not vc_image_exists(self.current_video):
                return None
            if getattr(self, "_cached_video_path", None) != self.current_video or getattr(self, "_movie_obj", None) is None:
                ch = f"vc_booth_{self.number}"
                vc_ensure_movie_channel(ch)
                self._cached_video_path = self.current_video
                self._movie_obj = Movie(play=self.current_video, channel=ch, size=(640, 360), loop=True)
            return self._movie_obj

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
            self.finishing_key = None
            self.finishing_timer = 0.0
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
            self.time_left = 120.0 + state.improvement_level("New booths") * 30.0
            self.spawn_timer = 1.5
            self.next_client_id = 1
            self.waiting_clients = []
            self.booths = [VCBooth(i + 1) for i in range(state.max_booths())]
            self.selected_girl_id = None
            self.selected_client_id = None
            self.zoomed_booth_num = None
            self.show_recap = False
            self.theme_night = bool(state.theme_night_active)

            self.total_earned = 0
            self.clients_served = 0
            self.rep_earned = 0
            self.inf_earned = 0
            self.con_earned = 0
            self.ap_earned = 0
            self.events_log = ["La soirée est ouverte ! Installez vos filles et vos clients en cabine."]

            self._spawn_client(state)
            self._spawn_client(state)

        def _spawn_client(self, state):
            if len(self.waiting_clients) >= 6:
                return
            hostess_on = any(g.backoffice_job == "HOSTESS" for g in state.girls.values() if g.recruited)
            patronage = bool(state.crime_services.get("Patronage"))
            c = VCClient(self.next_client_id, state.reputation, state.influence, 14 if hostess_on else 0, patronage=patronage)
            self.next_client_id += 1
            self.waiting_clients.append(c)

        def log_event(self, txt):
            self.events_log.insert(0, txt)
            if len(self.events_log) > 16:
                self.events_log = self.events_log[:16]

        def girl_in_any_booth(self, gid):
            for b in self.booths:
                if b.girl_id == gid:
                    return b.number
            return 0

        def auto_fill_booths(self, state):
            placed = 0
            for b in self.booths:
                if b.is_empty():
                    for g in state.recruited_girls():
                        if g.energy >= 10 and g.broker_days_left == 0 and g.pregnancy_days <= 0 and g.postpartum_days <= 0 and self.girl_in_any_booth(g.id) == 0:
                            self.assign_girl_to_booth(state, g.id, b.number)
                            placed += 1
                            break
                if b.is_ready_for_client() and self.waiting_clients:
                    self.assign_client_to_booth(state, self.waiting_clients[0].id, b.number)
            return f"{placed} fille(s) placée(s) et clients assignés !"

        def assign_girl_to_booth(self, state, gid, booth_num):
            g = state.girls.get(gid)
            if not g or not g.recruited:
                return "Fille indisponible."
            if g.broker_days_left > 0:
                return f"{g.name} travaille pour un Broker ({g.broker_days_left}j restants)."
            if g.energy < 10:
                return f"{g.name} est épuisée (<10% énergie)."
            if g.pregnancy_days > 0 or g.postpartum_days > 0:
                return f"{g.name} est en congé maternité et ne travaille pas actuellement."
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
            b.finishing_key = None
            b.finishing_timer = 0.0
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
            for idx, (akey, alabel, req_pol, min_open) in enumerate(VC_ACTS):
                ok_act, _ = g.can_perform_act(akey, state)
                if ok_act:
                    allowed.append((idx, akey, alabel))
            if not allowed:
                return "Aucun autre acte débloqué (Politique ou Openness insuffisante)."
            cur_pos = 0
            for i, item in enumerate(allowed):
                if item[1] == b.current_act:
                    cur_pos = i
                    break
            nxt = allowed[(cur_pos + delta) % len(allowed)]
            b.act_index, b.current_act = nxt[0], nxt[1]
            b.current_video = g.pick_video_for(b.current_act)
            if b.client and b.current_act == b.client.favorite_act:
                b.client.happiness = min(100, b.client.happiness + 10)
            return f"Cabine {booth_num} : {nxt[2]}"

        def serve_help(self, state, booth_num, help_type):
            b = self.booths[booth_num - 1]
            if not b.client or not b.help_asked:
                return "Aucune demande en cours."
            if b.help_asked == help_type:
                boost = 18 + (8 if b.girl_id and state.girls[b.girl_id].costume_name == "Helps increase" else 0)
                b.client.happiness = min(100, b.client.happiness + boost)
                b.earned += 35
                b.help_asked = None
                b.help_timer = 0.0
                self.log_event(f"Cabine {booth_num} : {help_type} servi ! (+$35 & bonheur)")
                return f"{help_type} servi avec succès !"
            b.client.happiness = max(0, b.client.happiness - 10)
            return f"Mauvais objet (le client demandait : {b.help_asked})."

        def start_finisher(self, state, booth_num, fin_key):
            b = self.booths[booth_num - 1]
            if not b.client or not b.finished:
                return "Pas prêt pour le finisher."
            g = state.girls.get(b.girl_id)
            b.finishing_key = fin_key
            b.finishing_timer = 4.0
            if g:
                fin_vid = g.pick_video_for(f"Finish/{fin_key}")
                if fin_vid:
                    b.current_video = fin_vid
            self.log_event(f"Cabine {booth_num} : Finisher {fin_key} en cours !")
            return f"Finisher {fin_key} lancé !"

        def complete_finisher(self, state, booth_num):
            b = self.booths[booth_num - 1]
            if not b.client or not b.finishing_key:
                return ""
            fin_key = b.finishing_key
            g = state.girls.get(b.girl_id)
            if fin_key == b.client.favorite_finisher:
                b.client.happiness = min(100, b.client.happiness + 20)
                bonus = int(165 * b.client.multiplier)
                self.log_event(f"Cabine {booth_num} : Finisher favori ({fin_key}) ! +${bonus}")
            else:
                bonus = int(95 * b.client.multiplier)
                self.log_event(f"Cabine {booth_num} : Finisher {fin_key} (+${bonus})")

            total_session = b.earned + bonus
            if g and g.trait_name == "High Roller Specialist" and b.client.multiplier >= 1.8:
                total_session = int(total_session * 1.25)
            if state.crime_services.get("Coach"):
                total_session = int(total_session * 1.15)
            if any(x.backoffice_job == "ACCOUNTING" for x in state.girls.values() if x.recruited):
                total_session = int(total_session * 1.15)

            self.total_earned += total_session
            self.clients_served += 1

            if b.client.happiness >= 65:
                self.rep_earned += 2
                if b.client.client_group == "CRIMINAL":
                    self.con_earned += 2
                    self.inf_earned += 1
                elif b.client.client_group == "POLITICIAN":
                    self.inf_earned += 2
                else:
                    self.inf_earned += 1
            if g and g.trait_name == "Gespote Connected":
                self.inf_earned += 2
            self.ap_earned += 5

            if g:
                self.resolve_health_exposure(g, b.current_act, fin_key)
                g.popularity = min(100, g.popularity + (2 if g.trait_name == "Social Butterfly" else 1))
                g.openness = min(100, g.openness + 1)
                gain = 2 if (g.trait_name == "Scholar" or g.costume_name == "Skill gain increase") else 1
                if b.current_act.startswith("Dance"):
                    g.dancing = min(100, g.dancing + gain)
                elif b.current_act.startswith("Pose"):
                    g.posing = min(100, g.posing + gain)
                elif b.current_act.startswith("Foreplay"):
                    g.foreplay = min(100, g.foreplay + gain)
                elif b.current_act.startswith("Oral"):
                    g.oral = min(100, g.oral + gain)
                elif b.current_act.startswith("Sex"):
                    g.sex = min(100, g.sex + gain)

            b.clear_client()
            if g:
                if g.pregnancy_days > 0 or g.postpartum_days > 0:
                    b.girl_id = None
                    self.log_event(f"{g.name} quitte la cabine pour son congé maternité.")
                else:
                    b.current_act = VC_ACTS[0][0]
                    b.current_video = g.pick_video_for(b.current_act)
                    if g.energy < 10:
                        b.girl_id = None
                        self.log_event(f"{g.name} quitte la cabine (épuisée).")
            if self.zoomed_booth_num == booth_num:
                self.zoomed_booth_num = None
            return f"Session terminée : +${total_session} !"

        def extend_booth(self, booth_num):
            b = self.booths[booth_num - 1]
            if not b.client or not b.finished or b.finishing_key:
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

            if self.time_left > 5.0:
                self.spawn_timer -= step
                if self.spawn_timer <= 0:
                    self._spawn_client(state)
                    base_interval = max(3.5, 9.0 - state.improvement_level("Security") * 0.9 - state.improvement_level("Advertisements") * 0.8)
                    self.spawn_timer = base_interval

            for c in list(self.waiting_clients):
                c.wait_timer -= step
                if c.wait_timer <= 0:
                    self.waiting_clients.remove(c)
                    self.log_event(f"{c.name} est parti (trop d'attente).")

            any_running = False
            for b in self.booths:
                if b.client and b.finishing_key:
                    any_running = True
                    b.finishing_timer -= step
                    if b.finishing_timer <= 0:
                        self.complete_finisher(state, b.number)
                elif b.client and not b.finished:
                    any_running = True
                    g = state.girls.get(b.girl_id)
                    b.time_left = max(0.0, b.time_left - step)
                    skill = g.skill_for_act(b.current_act) if g else 15
                    costume_mult = 1.2 if (g and g.costume_name in ("Earnings increase", "All increase")) else 1.0
                    tick_gain = max(2, int((5 + skill * 0.25) * b.client.multiplier * costume_mult * step))
                    b.earned += tick_gain
                    if g:
                        e_mult = 0.7 if (g.trait_name == "Energy Drinker" or state.crime_services.get("Masseur")) else 1.0
                        g.energy = max(0, g.energy - 0.50 * step * e_mult)
                        if self.zoomed_booth_num == b.number and g.trait_name == "Tease" and random.random() < 0.08:
                            g.popularity = min(100, g.popularity + 1)
                    if self.theme_night:
                        b.client.happiness = min(100, b.client.happiness + 0.6 * step)

                    if not b.help_asked and b.time_left > 5.0 and random.random() < (0.04 * step):
                        b.help_asked = random.choice(["drink", "cigarette", "pill", "condom"])
                        b.help_timer = 10.0
                        auto_map = {
                            "drink": "We bring gifts (drinks)",
                            "cigarette": "We bring gifts (cigarettes)",
                            "pill": "We bring gifts (drugs)",
                            "condom": "We bring gifts (condoms)",
                        }
                        svc_name = auto_map.get(b.help_asked)
                        if svc_name and state.crime_services.get(svc_name):
                            b.client.happiness = min(100, b.client.happiness + 14)
                            b.earned += 30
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
            self.policies = set(["Dance"])
            self.crime_services = {}
            self.unlocked_costumes = {}
            self.assistant_items = {}
            self.assistant_costume = "Starting outfit"
            self.assistant_costume_level = 1

            self.completed_missions = set()
            self.active_investors = set()
            self.story_flags = set()
            self.nicole_dates_count = 0
            self.nicole_portrait_idx = 2
            self.theme_night_active = False
            self.muted = False
            self.clinic_level = 0
            self.contraception_active = False
            self.nursery_level = 0
            self.babies = []
            self.next_baby_id = 1
            self.health_log = []

            self.girls = {}
            self.selected_girl_id = None
            self.night_shift = None
            self.scan_girlpacks()

        def improvement_level(self, name):
            return int(self.improvements.get(name, 0))

        def has_policy(self, name):
            return name in self.policies

        def max_booths(self):
            return min(5, 2 + self.improvement_level("New booths"))

        def broker_unlocked(self):
            return self.improvement_level("Broker") >= 1 or "gespote_met" in self.story_flags or self.influence >= 10

        def nicole_portrait(self):
            idx = max(2, min(35, int(getattr(self, "nicole_portrait_idx", 2))))
            p = vc_ui(f"Nicole-portrait_small_{idx:02d}")
            return p or vc_ui("Nicole-portrait_small_02")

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

        def give_lesson(self, gid):
            g = self.girls.get(gid)
            if not g or not g.recruited:
                return False, "Fille introuvable."
            max_l = 1 + self.improvement_level("Lounge")
            if g.lessons_today >= max_l:
                return False, f"Max {max_l} leçon(s)/jour (améliorez le Lounge)."
            cost = 100 if g.trait_name == "Scholar" else 150
            if player.cash < cost:
                return False, f"${cost} requis pour la leçon."
            player.modify_cash(-cost)
            g.lessons_today += 1
            g.openness = min(100, g.openness + 7)
            g.dancing = min(100, g.dancing + 3)
            g.posing = min(100, g.posing + 3)
            g.foreplay = min(100, g.foreplay + 2)
            g.oral = min(100, g.oral + 2)
            g.sex = min(100, g.sex + 2)
            return True, f"Leçon terminée pour {g.name} : +7 Openness et +2/+3 compétences !"

        def use_negotiator(self, gid):
            g = self.girls.get(gid)
            if not g or not g.recruited:
                return False, "Fille introuvable."
            if self.influence < 5:
                return False, "5 Influence requise pour envoyer le Négociateur."
            self.influence -= 5
            g.openness = min(100, g.openness + 15)
            return True, f"Le Négociateur a convaincu {g.name} (+15 Openness) !"

        def equip_costume(self, gid, cname):
            g = self.girls.get(gid)
            if not g:
                return False, "Fille introuvable."
            if cname not in self.unlocked_costumes:
                for c in VC_COSTUMES:
                    if c["name"] == cname:
                        cost = int(c["pricesMoney"][0])
                        if player.cash < cost:
                            return False, f"${cost} requis pour débloquer {cname}."
                        player.modify_cash(-cost)
                        self.unlocked_costumes[cname] = 1
                        break
            g.costume_name = cname
            g.costume_level = self.unlocked_costumes.get(cname, 1)
            return True, f"{g.name} porte maintenant : {cname} !"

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
                if pred and not self.has_policy(pred):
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

        def send_to_broker(self, gid, broker_id):
            g = self.girls.get(gid)
            if not g or not g.recruited:
                return False, "Fille introuvable."
            if g.broker_days_left > 0:
                return False, f"{g.name} est déjà en mission Broker."
            br = None
            for b in VC_BROKERS:
                if b["id"] == broker_id:
                    br = b
                    break
            if not br:
                return False, "Broker introuvable."
            if self.reputation < br["rep_cost"]:
                return False, f"Réputation {br['rep_cost']} requise."
            self.reputation -= br["rep_cost"]
            g.broker_id = broker_id
            g.broker_days_left = br["days"]
            return True, f"{g.name} envoyée au Broker '{br['title']}' pour {br['days']} jours !"

        def check_investor(self, inv):
            rt, rv = inv["req_type"], inv["req_val"]
            if rt == "girls":
                return len(self.recruited_girls()) >= rv
            if rt == "rep":
                return self.reputation >= rv
            if rt == "inf":
                return self.influence >= rv
            if rt == "cash":
                return player.cash >= rv
            return False

        def activate_investor(self, inv_id):
            if inv_id in self.active_investors:
                return True, "Investisseur déjà actif."
            for inv in VC_INVESTORS:
                if inv["id"] == inv_id:
                    if not self.check_investor(inv):
                        return False, f"Condition non remplie : {inv['req_label']}"
                    self.active_investors.add(inv_id)
                    return True, f"{inv['name']} investit désormais dans votre club !"
            return False, "Investisseur introuvable."

        def check_mission_ready(self, mid):
            if mid == "m1_staff":
                return len(self.recruited_girls()) >= 3
            if mid == "m2_equip":
                return sum(self.improvements.values()) >= 2
            if mid == "m3_openness":
                return any(g.openness >= 25 for g in self.recruited_girls())
            if mid == "m4_gespote":
                return "gespote_met" in self.story_flags
            if mid == "m5_nicole_late":
                return self.total_shifts >= 1
            return False

        def claim_mission(self, mid):
            if mid in self.completed_missions:
                return False, "Mission déjà validée."
            if not self.check_mission_ready(mid):
                return False, "Objectif non encore atteint."
            self.completed_missions.add(mid)
            if mid == "m1_staff":
                player.modify_cash(500)
                self.assistant_points += 25
                return True, "Mission 1 validée ! +$500 trouvés dans le bureau & +25 Pts Nicole !"
            if mid == "m2_equip":
                self.reputation += 10
                self.assistant_points += 30
                return True, "Mission 2 validée ! +10 Réputation & +30 Pts Nicole !"
            if mid == "m3_openness":
                self.assistant_points += 40
                self.nicole_portrait_idx = 12
                return True, "Mission 3 validée ! Nicole retire sa veste & +40 Pts Nicole !"
            if mid == "m4_gespote":
                self.influence += 10
                self.story_flags.add("gespote_met")
                return True, "Mission 4 validée ! +10 Influence & Crime Office débloqué !"
            if mid == "m5_nicole_late":
                self.assistant_points += 50
                self.story_flags.add("nicole_dates_unlocked")
                return True, "Mission 5 validée ! Dates avec Nicole débloquées & +50 Pts !"
            return True, "Mission validée !"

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
            self.assistant_openness = min(100, self.assistant_openness + 5)
            self.nicole_portrait_idx = min(35, self.nicole_portrait_idx + 2)
            return True, f"Nicole : {name} (niv. {lvl + 1}) débloqué !"

        def exchange_cash_for_ap(self):
            if player.cash < 100:
                return False, "$100 requis pour échanger contre 20 Pts Nicole."
            player.modify_cash(-100)
            self.assistant_points += 20
            return True, "+20 Pts Nicole échangés contre $100 !"

        def start_night_shift(self):
            if not any(g.energy >= 10 and g.broker_days_left == 0 and g.pregnancy_days <= 0 and g.postpartum_days <= 0 for g in self.recruited_girls()):
                return False, "Aucune fille disponible (>= 10% énergie et pas en mission Broker)."
            self.night_shift = VCNightShift(self)
            return True, "Soirée lancée !"

        def commit_night_recap(self):
            ns = self.night_shift
            if not ns:
                return
            vc_stop_all_booth_movies()
            if ns.total_earned > 0:
                player.modify_cash(ns.total_earned)
            self.reputation += ns.rep_earned
            self.influence += ns.inf_earned
            self.connections += ns.con_earned
            self.assistant_points += ns.ap_earned
            self.total_shifts += 1
            self.total_revenue += ns.total_earned
            self.theme_night_active = False
            self.crowns = min(5, 1 + (self.reputation // 35))
            self.club_level = 1 + sum(self.improvements.values()) // 3 + len(self.policies) // 4
            self.last_shift_report = (
                f"Dernière soirée : +${ns.total_earned} ({ns.clients_served} clients) | "
                f"+{ns.rep_earned} Rép, +{ns.inf_earned} Inf, +{ns.con_earned} Con, +{ns.ap_earned} Pts Nicole"
            )
            self.night_shift = None
            time_manager.skip_time(hours=3)

        def resolve_health_exposure(self, g, act_key, fin_key):
            """Resolve fictional health risks after an adult club session."""
            sexual = act_key.startswith(("Sex/", "Group/"))
            vaginal = act_key.startswith("Sex/") and act_key != "Sex/Anal"
            protected = self.clinic_level > 0 and self.contraception_active
            if sexual and random.random() < (0.004 if protected else 0.025):
                infection = random.choice(["Chlamydia", "Gonorrhée", "Syphilis"])
                if infection not in g.sti_infections:
                    g.sti_infections.append(infection)
                    g.sti_tested = False
                    self.health_log.insert(0, f"{g.name} : dépistage recommandé après une exposition potentielle.")
                    self.health_log = self.health_log[:8]
            if (vaginal and fin_key == "Inside/Creampie" and g.fertility_enabled
                    and g.pregnancy_days <= 0 and g.postpartum_days <= 0):
                chance = 0.008 if protected else 0.12
                if random.random() < chance:
                    g.pregnancy_days = 1
                    g.maternity_leave = True
                    self.health_log.insert(0, f"{g.name} : grossesse confirmée. Congé maternité commencé.")
                    self.health_log = self.health_log[:8]

        def clinic_action(self, action, gid=None):
            g = self.girls.get(gid) if gid else None
            if action == "clinic":
                if self.clinic_level:
                    return False, "La clinique du club est déjà ouverte."
                if player.cash < 1500:
                    return False, "$1 500 requis pour ouvrir la clinique."
                player.modify_cash(-1500)
                self.clinic_level = 1
                return True, "Clinique ouverte : dépistage et soins disponibles."
            if action == "contraception":
                if not self.clinic_level:
                    return False, "Ouvrez d'abord la clinique."
                self.contraception_active = not self.contraception_active
                return True, "Prévention " + ("activée." if self.contraception_active else "désactivée.")
            if action == "nursery":
                if self.nursery_level:
                    return False, "La crèche est déjà ouverte."
                if player.cash < 2500:
                    return False, "$2 500 requis pour aménager la crèche."
                player.modify_cash(-2500)
                self.nursery_level = 1
                return True, "Crèche ouverte : soins quotidiens et garde disponibles."
            if not self.clinic_level:
                return False, "Ouvrez d'abord la clinique."
            if not g or not g.recruited:
                return False, "Sélectionnez une fille recrutée."
            if action == "prenatal":
                if g.pregnancy_days <= 0:
                    return False, "Aucune grossesse en cours."
                if player.cash < 200:
                    return False, "$200 requis pour le suivi prénatal."
                player.modify_cash(-200)
                g.prenatal_visits = int(getattr(g, "prenatal_visits", 0)) + 1
                return True, f"Suivi prénatal de {g.name} enregistré."
            if action == "test":
                if player.cash < 100:
                    return False, "$100 requis pour un dépistage."
                player.modify_cash(-100)
                g.sti_tested = True
                result = ", ".join(g.sti_infections) if g.sti_infections else "aucune infection détectée"
                return True, f"Dépistage de {g.name} : {result}."
            if action == "treat":
                if not g.sti_tested:
                    return False, "Effectuez d'abord un dépistage."
                if not g.sti_infections:
                    return False, "Aucun traitement nécessaire."
                cost = 350 * len(g.sti_infections)
                if player.cash < cost:
                    return False, f"${cost} requis pour le traitement complet."
                player.modify_cash(-cost)
                g.sti_infections = []
                return True, f"Traitement terminé pour {g.name}."
            return False, "Action médicale inconnue."

        def toggle_health_preference(self, gid, preference):
            g = self.girls.get(gid)
            if not g or not g.recruited:
                return False, "Fille introuvable."
            field_map = {
                "fertility": "fertility_enabled",
                "pregnancy_theme": "pregnancy_theme_opt_in",
                "lactation_theme": "lactation_theme_opt_in",
                "postpartum_theme": "postpartum_theme_opt_in",
            }
            field = field_map.get(preference)
            if not field:
                return False, "Préférence inconnue."
            setattr(g, field, not bool(getattr(g, field, False)))
            return True, f"Préférence mise à jour pour {g.name}."

        def run_health_theme(self, gid, theme):
            g = self.girls.get(gid)
            if not g or not g.recruited:
                return False, "Fille introuvable."
            prefs = {
                "pregnancy": ("pregnancy_theme_opt_in", g.pregnancy_days > 0),
                "lactation": ("lactation_theme_opt_in", g.lactation_days > 0),
                "postpartum": ("postpartum_theme_opt_in", g.postpartum_days > 0),
            }
            item = prefs.get(theme)
            if not item or not item[0] or not getattr(g, item[0], False) or not item[1]:
                return False, "Ce thème n'est pas disponible ou n'a pas été accepté par la fille."
            if g.health_theme_day == getattr(time_manager, "day", 0):
                return False, "Une seule campagne santé/thème par fille et par jour."
            if player.cash < 150:
                return False, "$150 requis pour la campagne promotionnelle."
            player.modify_cash(-150)
            g.health_theme_day = getattr(time_manager, "day", 0)
            self.reputation += 3
            self.assistant_points += 4
            self.health_log.insert(0, f"Campagne {theme} réalisée avec l'accord de {g.name}.")
            self.health_log = self.health_log[:8]
            return True, f"Campagne consentie réalisée : +3 Réputation, +4 Pts Nicole."

        def care_for_baby(self, baby_id):
            baby = next((b for b in self.babies if b.get("id") == baby_id), None)
            if not baby:
                return False, "Bébé introuvable."
            if baby.get("last_care_day") == getattr(time_manager, "day", 0):
                return False, "Les soins du jour ont déjà été donnés."
            cost = 50 if self.nursery_level else 100
            if player.cash < cost:
                return False, f"${cost} requis pour les soins du bébé."
            player.modify_cash(-cost)
            baby["health"] = min(100, int(baby.get("health", 70)) + 25)
            baby["last_care_day"] = getattr(time_manager, "day", 0)
            return True, "Soins du bébé effectués."

        def daily_update(self):
            morale_on = any(g.backoffice_job == "MORALE" for g in self.girls.values() if g.recruited)
            regen = 85 if morale_on else 60
            for g in self.girls.values():
                if not g.recruited:
                    continue
                g.lessons_today = 0
                g.energy = min(g.max_energy, g.energy + regen)
                if g.backoffice_job == "TRAINING":
                    g.dancing = min(100, g.dancing + 3)
                    g.posing = min(100, g.posing + 3)
                    g.foreplay = min(100, g.foreplay + 2)
                elif g.backoffice_job == "SECRETARY":
                    self.assistant_points += 15
                    self.influence += 1
                    self.connections += 1
                elif g.backoffice_job == "ADVERTISING":
                    self.reputation += 2

                # Résolution missions Brokers
                if g.broker_days_left > 0:
                    g.broker_days_left -= 1
                    if g.broker_days_left == 0:
                        bid = g.broker_id
                        g.broker_id = None
                        for br in VC_BROKERS:
                            if br["id"] == bid:
                                if "reward_cash" in br and hasattr(renpy.store, "player"):
                                    player.modify_cash(br["reward_cash"], show_notification=False)
                                self.influence += br.get("reward_inf", 0)
                                self.connections += br.get("reward_con", 0)
                                if "reward_skill" in br:
                                    sk = br["reward_skill"]
                                    g.dancing = min(100, g.dancing + sk)
                                    g.posing = min(100, g.posing + sk)
                                    g.foreplay = min(100, g.foreplay + sk)
                                    g.oral = min(100, g.oral + sk)
                                    g.sex = min(100, g.sex + sk)
                                    g.openness = min(100, g.openness + br.get("reward_openness", 0))
                                if bid == "blackmail":
                                    av = self.available_girls()
                                    if av:
                                        av[0].recruited = True

                # Grossesse (7 jours simulés), récupération post-partum et allaitement optionnel.
                if g.pregnancy_days > 0:
                    g.pregnancy_days += 1
                    if g.pregnancy_days >= 7:
                        g.pregnancy_days = 0
                        g.postpartum_days = 3
                        g.lactation_days = 7
                        g.maternity_leave = True
                        baby = {"id": self.next_baby_id, "name": f"Bébé de {g.name}", "mother_id": g.id,
                                "health": 80, "days_old": 0, "last_care_day": -1}
                        self.next_baby_id += 1
                        self.babies.append(baby)
                        self.health_log.insert(0, f"Naissance : {baby['name']} rejoint la crèche.")
                        self.health_log = self.health_log[:8]
                elif g.postpartum_days > 0:
                    g.postpartum_days -= 1
                    if g.postpartum_days <= 0:
                        g.postpartum_days = 0
                        g.maternity_leave = False
                if g.lactation_days > 0:
                    g.lactation_days -= 1

            for baby in self.babies:
                baby["days_old"] = int(baby.get("days_old", 0)) + 1
                if self.nursery_level:
                    baby["health"] = min(100, int(baby.get("health", 80)) + 3)
                elif baby.get("last_care_day") != getattr(time_manager, "day", 0):
                    baby["health"] = max(10, int(baby.get("health", 80)) - 5)

            # Revenus passifs Investisseurs
            if hasattr(renpy.store, "player") and renpy.store.player:
                for inv in VC_INVESTORS:
                    if inv["id"] in self.active_investors:
                        renpy.store.player.modify_cash(inv["daily_cash"], show_notification=False)
                        if inv["id"] == "inv3":
                            self.connections += 3

            daily_cost = sum(int(s.get("pricePerDayMoney", 0) or 0) for s in VC_CRIME_SERVICES if self.crime_services.get(s["name"]))
            if daily_cost > 0 and hasattr(renpy.store, "player") and renpy.store.player:
                if renpy.store.player.cash >= daily_cost:
                    renpy.store.player.modify_cash(-daily_cost, show_notification=False)

    def vc_ensure_state():
        if getattr(renpy.store, "venus_club", None) is None:
            renpy.store.venus_club = VenusClubState()
        st = renpy.store.venus_club
        for name, value in (("clinic_level", 0), ("contraception_active", False), ("nursery_level", 0),
                            ("babies", []), ("next_baby_id", 1), ("health_log", [])):
            if not hasattr(st, name):
                setattr(st, name, value)
        for g in getattr(st, "girls", {}).values():
            for name, value in (("sti_infections", []), ("sti_tested", False), ("fertility_enabled", False),
                                ("pregnancy_days", 0), ("pregnancy_theme_opt_in", False),
                                ("lactation_theme_opt_in", False), ("postpartum_theme_opt_in", False),
                                ("lactation_days", 0), ("postpartum_days", 0), ("maternity_leave", False),
                                ("last_baby_care_day", -1), ("health_theme_day", -1), ("prenatal_visits", 0)):
                if not hasattr(g, name):
                    setattr(g, name, value)
        return st

    def vc_after_load_hook():
        vc_ensure_state().scan_girlpacks()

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

    def vc_act_lesson(gid):
        vc_set_msg(vc_ensure_state().give_lesson(gid))

    def vc_act_negotiator(gid):
        vc_set_msg(vc_ensure_state().use_negotiator(gid))

    def vc_act_equip_costume(gid, cname):
        vc_set_msg(vc_ensure_state().equip_costume(gid, cname))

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

    def vc_act_send_broker(gid, bid):
        vc_set_msg(vc_ensure_state().send_to_broker(gid, bid))

    def vc_act_activate_investor(inv_id):
        vc_set_msg(vc_ensure_state().activate_investor(inv_id))

    def vc_act_claim_mission(mid):
        vc_set_msg(vc_ensure_state().claim_mission(mid))

    def vc_act_buy_assistant(name):
        st = vc_ensure_state()
        for ai in VC_ASSISTANT_ITEMS:
            if ai["name"] == name:
                vc_set_msg(st.buy_assistant_item(ai))
                return

    def vc_act_exchange_ap():
        vc_set_msg(vc_ensure_state().exchange_cash_for_ap())

    def vc_act_set_bo_job(gid, job_id):
        st = vc_ensure_state()
        g = st.girls.get(gid)
        if g:
            g.backoffice_job = job_id
            vc_set_msg((True, f"{g.name} : Back Office -> {job_id}"))

    def vc_act_toggle_theme():
        st = vc_ensure_state()
        st.theme_night_active = not st.theme_night_active
        vc_set_msg((True, "Theme Night (Spring Break!) activée pour la prochaine soirée !" if st.theme_night_active else "Theme Night désactivée."))

    def vc_act_toggle_mute():
        st = vc_ensure_state()
        st.muted = not st.muted

    def vc_act_close_club():
        vc_stop_all_booth_movies()

    # Actions Soirée en temps réel (Night Shift / Cabines)
    def vc_night_tick():
        st = vc_ensure_state()
        if st.night_shift:
            st.night_shift.tick(st, 0.5)

    def vc_night_auto_fill():
        st = vc_ensure_state()
        if st.night_shift:
            vc_set_msg((True, st.night_shift.auto_fill_booths(st)))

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
            vc_set_msg((True, st.night_shift.start_finisher(st, booth_num, fin_key)))

    def vc_night_finish_collect_now(booth_num):
        st = vc_ensure_state()
        if st.night_shift:
            vc_set_msg((True, st.night_shift.complete_finisher(st, booth_num)))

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
