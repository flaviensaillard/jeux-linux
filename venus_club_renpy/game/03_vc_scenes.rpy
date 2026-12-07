init python:
    import urllib.request

    def show_bg(path):
        renpy.scene()
        renpy.show("bg_dyn", what=Image(path), at_list=[Transform(xysize=(1920, 1080), fit="cover")])

    def show_girl(gid, mode="auto"):
        path = get_girl_portrait(gid, mode)
        renpy.show("girl_dyn", what=Image(path), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])

    def query_local_ollama(g, user_msg):
        prompt = (
            "Tu incarnes %s, une adulte de %d ans dans un jeu de rôle francophone. "
            "Traits : %s. Affection : %d, ouverture : %d. Réponds en deux phrases naturelles."
        ) % (g["name"], g["age"], ", ".join(g["traits"]), g["affection"], g["openness"])
        payload = json.dumps({
            "model": "huihui_ai/dolphin3-abliterated:8b",
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": user_msg},
            ],
            "stream": False,
        }).encode("utf-8")
        try:
            req = urllib.request.Request(
                "http://127.0.0.1:11434/api/chat", data=payload,
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=8) as response:
                answer = json.loads(response.read().decode("utf-8"))
                text = answer.get("message", {}).get("content", "").strip()
                if text:
                    return text
        except Exception:
            pass
        return "%s vous écoute et répond avec un sourire : « %s »" % (g["name"], g.get("bio", "Ravie de discuter avec vous."))

label start:
    $ load_girls_from_disk()

    # Les fiches héritées peuvent provenir de l'édition Academy x Club.
    # Dans cette édition autonome, toutes les adultes non recrutées démarrent en ville.
    $ club_manager = girls_db.get("nicole_aniston")
    if club_manager and int(club_manager.get("age", 0)) < 18:
        $ club_manager = None
    if not club_manager:
        $ club_manager = _make_girl_defaults(
            "nicole_aniston", "Nicole Aniston", 32, "manager",
            "Co-gérante du Venus's Club.", ["Co-gérante", "Experte"], {},
            {"openness": nicole_openness, "dancing": 60}, {},
            {"club": "club/girls/nicole_aniston/portrait.webp"}
        )
        $ girls_db["nicole_aniston"] = club_manager
        $ girls_order.append("nicole_aniston")
    $ club_manager["stage"] = "manager"
    $ club_manager["age"] = max(18, int(club_manager.get("age", 32)))
    $ club_manager["portraits"]["club"] = club_manager.get("portraits", {}).get("club") or "club/girls/nicole_aniston/portrait.webp"

    python:
        for _gid, _girl in girls_db.items():
            if _girl.get("stage") in ("academy", "mother"):
                _girl["stage"] = "street"
            if int(_girl.get("age", 0)) < 18:
                _girl["stage"] = "ineligible"
        if "coco_lovelock" in girls_db and girls_db["coco_lovelock"].get("stage") == "club":
            active_girl_id = "coco_lovelock"
        elif stage_girls(["club"]):
            active_girl_id = stage_girls(["club"])[0]["id"]
        spawn_booth_clients()

    $ current_screen_name = "club_hub_screen"
    jump vc_hub_loop

label vc_hub_loop:
    $ _result = renpy.call_screen(current_screen_name)
    if _result == "run_nicole_date":
        jump vc_nicole_date
    elif _result == "run_chat":
        jump vc_chat_scene
    elif _result == "play_video":
        jump vc_play_video
    jump vc_hub_loop

label vc_play_video:
    if active_video_path and os.path.isfile(active_video_path):
        python:
            try:
                renpy.movie_cutscene(active_video_path)
                last_event_msg = "Lecture vidéo terminée."
            except Exception as exc:
                last_event_msg = "Ren'Py n'a pas pu lire ce fichier : %s" % os.path.basename(active_video_path)
                renpy.log("Échec de lecture vidéo %r : %s" % (active_video_path, exc))
    else:
        $ last_event_msg = "Le fichier vidéo sélectionné est introuvable."
    jump vc_hub_loop

label vc_nicole_date:
    $ show_bg("club/bg/main_club.webp")
    $ show_girl("nicole_aniston", "club")
    $ d_score = 0
    $ d_patience = 3 + (2 if "p_shades" in owned_personal_date_imps else 0)
    $ d_turn = 1
    $ d_bonus = 5 if "p_eye" in owned_personal_date_imps else 0

label vc_date_loop:
    if d_turn > 3 or d_patience <= 0:
        jump vc_date_end
    menu:
        "Rendez-vous [nicole_date_type] avec Nicole — Tour [d_turn]/3 | Score : [d_score]/60 | Patience : [d_patience]"
        "Regard complice & compliment sincère (+20 pts)":
            $ d_score += 20 + d_bonus
            "Nicole sourit chaleureusement à votre attention."
        "La taquiner gentiment (+28 pts, -1 Patience)":
            $ d_score += 28 + d_bonus
            $ d_patience -= (0 if "p_focus" in owned_personal_date_imps else 1)
            "Nicole rougit légèrement mais apprécie l'audace."
        "Offrir un rafraîchissement (+15 pts, +1 Patience)":
            $ d_score += 15 + d_bonus
            $ d_patience += 1
            "Nicole se détend et profite du moment."
    $ d_turn += 1
    jump vc_date_loop

label vc_date_end:
    $ ap_gain = int((10 + int(d_score / 6)) * (1.5 if "p_listen" in owned_personal_date_imps else 1.0))
    $ nicole_ap += ap_gain
    $ nicole_affection = min(100, nicole_affection + 8)
    $ nicole_openness = min(100, nicole_openness + (10 if d_score >= 55 else 4))
    if d_score >= 55:
        $ unlock_achievement("ach_nicole_date")
    $ last_event_msg = "Rendez-vous terminé (score %d) : +%d PA, affection %d, ouverture %d." % (d_score, ap_gain, nicole_affection, nicole_openness)
    $ current_screen_name = "club_nicole_screen"
    jump vc_hub_loop

label vc_chat_scene:
    $ g = get_girl(active_girl_id)
    if not g or int(g.get("age", 0)) < 18:
        $ current_screen_name = "club_hub_screen"
        jump vc_hub_loop
    $ show_bg("club/bg/main_club.webp")
    $ show_girl(g["id"], "auto")
    $ user_msg = renpy.input("Parler à %s :" % g["name"], default="Comment se passe ta soirée ?", length=180)
    if user_msg:
        $ last_ai_reply = query_local_ollama(g, user_msg)
        $ g["affection"] = min(100, g["affection"] + 3)
        "[g['name']] : « [last_ai_reply] »"
    $ current_screen_name = "club_hub_screen"
    jump vc_hub_loop
