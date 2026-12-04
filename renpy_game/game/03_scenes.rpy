init python:
    import urllib.request

    def query_local_ollama(g, user_msg):
        sys_prompt = (
            "Tu es %s (%s, %d ans) dans un jeu de roleplay adulte francophone. "
            "Traits: %s. Affection:%d, Corruption:%d, Naturisme:%d, Ouverture:%d. "
            "Reponds en 2 phrases naturelles et immersives en francais."
        ) % (g["name"], stage_label(g["stage"]), g["age"], ", ".join(g["traits"]), g["affection"], g["corruption"], g["naturism"], g["openness"])
        payload = json.dumps({
            "model": "huihui_ai/dolphin3-abliterated:8b",
            "messages": [
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": user_msg},
            ],
            "stream": False,
        }).encode("utf-8")
        try:
            req = urllib.request.Request("http://127.0.0.1:11434/api/chat", data=payload, headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                txt = data.get("message", {}).get("content", "").strip()
                if txt:
                    return txt
        except Exception:
            pass
        return "%s sourit en vous écoutant : « %s » (Affection %d · Ouverture %d)" % (g["name"], g["bio"], g["affection"], g["openness"])

label start:
    $ load_girls_from_disk()
    $ spawn_booth_clients()
    jump hub_loop

label hub_loop:
    $ _res = renpy.call_screen(current_screen_name)
    if _res == "explore_loc":
        jump vn_explore_location
    elif _res == "run_exam":
        jump vn_exam_scene
    elif _res == "run_group_lesson":
        jump vn_group_lesson
    elif _res == "run_pta":
        jump vn_pta_meeting
    elif _res == "run_nicole_date":
        jump vn_nicole_date
    elif _res == "run_chat":
        jump vn_chat_scene
    elif _res == "play_video":
        jump vn_play_video
    jump hub_loop

label vn_play_video:
    if active_video_path and os.path.isfile(active_video_path):
        $ renpy.movie_cutscene(active_video_path)
    jump hub_loop

label vn_explore_location:
    $ loc = next((x for x in CITY_LOCS if x["id"] == active_location_id), CITY_LOCS[0])
    $ renpy.scene()
    $ renpy.show(loc["bg"], at_list=[Transform(fit="cover")])

    if active_location_id == "home":
        "Vous êtes dans votre chambre. Vous pouvez dormir pour passer directement au lendemain (Matin), encaisser vos dividendes, et reposer l'équipe."
        menu:
            "🛏 Dormir jusqu'au lendemain matin":
                $ advance_phase(True)
                "[last_event_msg]"
            "🗺 Retourner sur la Carte":
                pass
        $ current_screen_name = "city_map_screen"
        jump hub_loop

    if active_location_id == "academy":
        $ current_screen_name = "academy_office_screen"
        jump hub_loop

    if active_location_id == "shoot_studio":
        $ shoot_cands = stage_girls(["academy", "club", "mother"])
        if shoot_cands:
            $ sg = shoot_cands[0]
            $ renpy.show(get_girl_portrait(sg["id"], "lingerie"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
            "📸 Studio Photo : vous organisez un shooting avec [sg['name']]."
            menu:
                "📸 Shooting Mode (+180$, +8 Notoriété, +6 Naturisme)":
                    $ money += 180
                    $ sg["fame"] = min(100, sg["fame"] + 8)
                    $ sg["naturism"] = min(100, sg["naturism"] + 6)
                    $ academy_prestige = min(100, academy_prestige + 3)
                    $ last_event_msg = "📸 Shooting réussi avec %s (+180$, +8 Notoriété)." % sg["name"]
                "🔥 Shooting Privé VIP (+300$, +10 Corruption, +10 Naturisme)" if sg["naturism"] >= 30:
                    $ money += 300
                    $ sg["corruption"] = min(100, sg["corruption"] + 10)
                    $ sg["naturism"] = min(100, sg["naturism"] + 10)
                    $ sg["openness"] = min(100, sg["openness"] + 8)
                    $ last_event_msg = "🔥 Shooting VIP avec %s (+300$)." % sg["name"]
                "Retour":
                    pass
        else:
            "Aucune modèle disponible pour un shooting."
        $ current_screen_name = "city_map_screen"
        jump hub_loop

    $ cands = stage_girls(["street"])
    if not cands:
        "[loc['name']] : [loc['desc']] (Toutes les recrues de ville ont déjà rejoint vos établissements !)"
        $ current_screen_name = "city_map_screen"
        jump hub_loop

    $ g = cands[0]
    $ active_girl_id = g["id"]
    $ renpy.show(get_girl_portrait(g["id"], "clothed"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
    "[loc['name']] — Vous croisez [g['name']] ([g['age']] ans)."
    menu:
        "🎓 L'inviter à rejoindre Corrupted Academy (Gratuit)":
            $ recruit_girl(g["id"], "academy", 0)
            $ advance_phase()
        "🥂 La recruter directement au Venus's Club (450$)" if money >= 450:
            $ recruit_girl(g["id"], "club", 450)
            $ advance_phase()
        "🍸 Discuter et lui offrir un verre (+10 Affection, -40$)" if money >= 40:
            $ money -= 40
            $ g["affection"] = min(100, g["affection"] + 10)
            $ g["openness"] = min(100, g["openness"] + 5)
            $ last_event_msg = "🍸 Bon moment avec %s (+10 Affection)." % g["name"]
        "🗺 Retour":
            pass
    $ current_screen_name = "city_map_screen"
    jump hub_loop

label vn_group_lesson:
    scene expression "academy/bg/classroom.webp" with fade
    $ cg = stage_girls(["academy", "mother"])
    if not cg:
        "Aucune élève présente en classe."
        jump hub_loop
    $ fg = cg[0]
    $ renpy.show(get_girl_portrait(fg["id"], "auto"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
    "Vous animez un cours magistral collectif (Style actuel : [teaching_style])."
    menu:
        "📚 Lancer le cours (+Notes et progression selon style)":
            python:
                for st in cg:
                    st["grades"] = min(100, st["grades"] + 6)
                    if teaching_style == "kind":
                        st["affection"] = min(100, st["affection"] + 6)
                    elif teaching_style == "strict":
                        st["obedience"] = min(100, st["obedience"] + 7)
                    else:
                        st["corruption"] = min(100, st["corruption"] + 5)
                        st["naturism"] = min(100, st["naturism"] + 5)
                academy_prestige = min(100, academy_prestige + 3)
                total_exams_done += 1
                last_event_msg = "🏫 Cours collectif terminé (%s) pour %d élève(s)." % (teaching_style, len(cg))
            "[last_event_msg]"
        "Retour en classe":
            pass
    $ current_screen_name = "classroom_screen"
    jump hub_loop

label vn_exam_scene:
    $ g = get_girl(active_girl_id)
    if not g:
        jump hub_loop
    $ tol_left = 100
    $ arousal = 0
    $ outfit_mode = "clothed"
    scene expression "academy/bg/classroom.webp" with fade

label _exam_loop:
    $ renpy.show(get_girl_portrait(g["id"], outfit_mode), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
    $ req_txt = "Tolérance %d%% · Excitation %d%% · Notes %d · Cor %d · Nat %d · Aff %d" % (tol_left, arousal, g["grades"], g["corruption"], g["naturism"], g["affection"])
    "[g['name']] — [req_txt]"

    if tol_left <= 0:
        "🔔 La tolérance de [g['name']] pour cette séance est épuisée."
        jump _exam_end

    menu:
        "💬 Interrogation & Encouragements (-8 Tol)":
            $ act = EXAM_ACTIONS_LIST[0]
            jump _do_exam_act
        "👗 Inspection uniforme (-12 Tol)":
            $ act = EXAM_ACTIONS_LIST[1]
            jump _do_exam_act
        "🔥 Posture dénudée (Req Cor 15, Aff 5)" if g["corruption"] >= 15 and g["affection"] >= 5:
            $ act = EXAM_ACTIONS_LIST[2]
            $ outfit_mode = "lingerie"
            jump _do_exam_act
        "💆 Massage & Relâchement (Req Cor 20, Aff 15)" if g["corruption"] >= 20 and g["affection"] >= 15:
            $ act = EXAM_ACTIONS_LIST[3]
            $ outfit_mode = "lingerie"
            jump _do_exam_act
        "✋ Travaux pratiques Manuel (Req Cor 35, Aff 15)" if g["corruption"] >= 35 and g["affection"] >= 15:
            $ act = EXAM_ACTIONS_LIST[4]
            $ outfit_mode = "naked"
            jump _do_exam_act
        "💋 Examen Oral Spécialisé (Req Cor 50, Aff 20)" if g["corruption"] >= 50 and g["affection"] >= 20:
            $ act = EXAM_ACTIONS_LIST[5]
            $ outfit_mode = "naked"
            jump _do_exam_act
        "👑 Évaluation Finale Complète (Req Cor 65, Aff 25)" if g["corruption"] >= 65 and g["affection"] >= 25:
            $ act = EXAM_ACTIONS_LIST[6]
            $ outfit_mode = "naked"
            jump _do_exam_act
        "✅ Clôturer l'examen maintenant":
            jump _exam_end

label _do_exam_act:
    $ _tol_cost = int(act["tol"] * (0.8 if "pers_stamina" in owned_personal_upgrades else 1.0))
    $ tol_left = max(0, tol_left - _tol_cost)
    $ arousal = min(100, arousal + act["arousal"])
    $ g["grades"] = min(100, g["grades"] + act["grades"])
    $ g["corruption"] = min(100, g["corruption"] + act["cor"])
    $ g["naturism"] = min(100, g["naturism"] + act["nat"])
    $ _aff_bonus = 5 if "pers_charisma" in owned_personal_upgrades else 0
    $ g["affection"] = min(100, g["affection"] + act["aff"] + _aff_bonus)
    $ g["obedience"] = min(100, g["obedience"] + act["obe"])
    $ g["openness"] = max(g["openness"], int((g["corruption"] + g["naturism"]) / 2))
    "[g['name']]: « [act['reply']] »"
    jump _exam_loop

label _exam_end:
    $ g["examsCompleted"] += 1
    $ total_exams_done += 1
    $ academy_prestige = min(100, academy_prestige + 4)
    $ last_event_msg = "📝 Examen terminé avec %s (Notes %d, Cor %d, Nat %d)." % (g["name"], g["grades"], g["corruption"], g["naturism"])
    $ advance_phase()
    $ current_screen_name = "classroom_screen"
    jump hub_loop

label vn_pta_meeting:
    scene expression "academy/bg/office.webp" with fade
    $ moms = stage_girls(["mother"])
    $ mom = get_girl(active_girl_id)
    if not mom or mom["stage"] != "mother":
        $ mom = moms[0] if moms else get_girl()
    $ renpy.show(get_girl_portrait(mom["id"], "clothed"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
    "Vous recevez [mom['name']] pour une réunion du Comité des Parents (PTA). Suspicion actuelle : [pta_suspicion]%%."
    menu:
        "☕ Rassurer sur le programme scolaire (-18 suspicion PTA, +8 Affection)":
            $ pta_suspicion = max(0, pta_suspicion - 18)
            $ mom["affection"] = min(100, mom["affection"] + 8)
            $ last_event_msg = "☕ Réunion PTA réussie avec %s (Suspicion %d%%)." % (mom["name"], pta_suspicion)
        "🍷 Entretien privé suggestif (-22 suspicion, +10 Corruption Mère)" if mom["affection"] >= 25:
            $ pta_suspicion = max(0, pta_suspicion - 22)
            $ mom["corruption"] = min(100, mom["corruption"] + 10)
            $ mom["openness"] = min(100, mom["openness"] + 10)
            $ last_event_msg = "🍷 %s devient votre alliée au sein du PTA !" % mom["name"]
        "Retour":
            pass
    $ current_screen_name = "academy_office_screen"
    jump hub_loop

label vn_nicole_date:
    scene expression "club/bg/main_club.webp" with fade
    if "nicole_aniston" in girls_db:
        $ renpy.show(get_girl_portrait("nicole_aniston", "club"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
    if nicole_date_type == "tennis":
        $ nicole_affection = min(100, nicole_affection + 8)
        $ nicole_ap += 8
        "🎾 Vous disputez un match de tennis ensoleillé avec Nicole ! (+8 Affection, +8 PA)"
    elif nicole_date_type == "workout":
        $ nicole_openness = min(100, nicole_openness + 8)
        $ nicole_ap += 8
        "🏋 Séance de fitness intense avec Nicole ! (+8 Ouverture, +8 PA)"
    else:
        $ nicole_affection = min(100, nicole_affection + 12)
        $ nicole_openness = min(100, nicole_openness + 12)
        $ nicole_ap += 12
        "🍷 Soirée VIP mémorable avec Nicole Aniston ! (+12 Affection, +12 Ouverture, +12 PA)"
    $ last_event_msg = "💜 Rendez-vous avec Nicole terminé (PA : %d)." % nicole_ap
    $ current_screen_name = "club_nicole_screen"
    jump hub_loop

label vn_chat_scene:
    $ g = get_girl(active_girl_id)
    if not g:
        jump hub_loop
    scene expression ("club/bg/main_club.webp" if g["stage"] == "club" else "academy/bg/office.webp") with fade
    $ renpy.show(get_girl_portrait(g["id"], "auto"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
    $ user_msg = renpy.input("Parler à %s :" % g["name"], default="Bonjour ! Comment se passe ta journée ?", length=180)
    if user_msg:
        $ last_ai_reply = query_local_ollama(g, user_msg)
        $ g["affection"] = min(100, g["affection"] + 3)
        "[g['name']]: « [last_ai_reply] »"
    $ current_screen_name = "ai_chat_picker_screen"
    jump hub_loop
