default academy_room_id = "cafeteria"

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
    elif _res == "run_pta_vote":
        jump vn_pta_vote
    elif _res == "run_home_visit":
        jump vn_home_visit
    elif _res == "run_gloryhole":
        jump vn_gloryhole
    elif _res == "run_academy_room":
        jump vn_academy_room
    elif _res == "run_graduation":
        jump vn_graduation_ceremony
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
        "🏠 Vous êtes dans votre chambre. Vous pouvez dormir pour passer à demain matin ou passer des appels."
        menu:
            "🛏 Dormir jusqu'à demain matin":
                $ advance_phase(True)
                "[last_event_msg]"
            "📞 Appeler / Rendre visite à une Mère (Visite à domicile)":
                jump vn_home_visit
            "🗺 Retourner sur la Carte":
                pass
        $ current_screen_name = "city_map_screen"
        jump hub_loop

    if active_location_id == "academy":
        $ current_screen_name = "academy_halls_screen"
        jump hub_loop

    if active_location_id == "mall":
        $ mall_targets = stage_girls(["academy", "mother", "club"])
        $ mg = mall_targets[0] if mall_targets else get_girl()
        "🛍 Centre Commercial : vous pouvez acheter des cadeaux/tenues, aller au Coffee Shop ou aborder quelqu'un."
        menu:
            "☕ Aller au Coffee Shop avec [mg['name']] (+8 Affection, -30$)" if mg and money >= 30:
                $ money -= 30
                $ mg["affection"] = min(100, mg["affection"] + 8)
                $ last_event_msg = "☕ Moment au Coffee Shop avec %s (+8 Affection)." % mg["name"]
            "👗 Boutique : Offrir une tenue / cadeau à [mg['name']]" if mg:
                $ active_girl_id = mg["id"]
                $ academy_tab = "ubuy"
                $ current_screen_name = "academy_office_screen"
                jump hub_loop
            "👀 Chercher une nouvelle recrue dans les allées":
                jump _street_encounter
            "🗺 Retour":
                pass
        $ current_screen_name = "city_map_screen"
        jump hub_loop

    if active_location_id == "shoot_studio":
        $ shoot_cands = stage_girls(["academy", "club", "mother"])
        if shoot_cands:
            $ sg = shoot_cands[0]
            $ smode = "naked" if "rule_photo_nudity" in active_academy_rules else "lingerie"
            $ renpy.show(get_girl_portrait(sg["id"], smode), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
            $ studio_msg = "📸 Studio Photo — Vestiaire & Séances (Club Photo : %s · Nu : %s · Hardcore : %s)" % (
                "Oui" if "rule_photo_club" in active_academy_rules else "Non",
                "Oui" if "rule_photo_nudity" in active_academy_rules else "Non",
                "Oui" if "rule_photo_hardcore" in active_academy_rules else "Non"
            )
            "[studio_msg]"
            menu:
                "📸 Shooting Mode / Maillot (+200$ École, +8 Notoriété, +6 Naturisme)":
                    $ academy_funds += 200
                    $ sg["fame"] = min(100, sg["fame"] + 8)
                    $ sg["naturism"] = min(100, sg["naturism"] + 6)
                    $ academy_prestige = min(100, academy_prestige + 4)
                    $ last_event_msg = "📸 Shooting mode réussi avec %s (+200$ École)." % sg["name"]
                "🔥 Shooting Nu Artistique (+350$ Perso, +10 Naturisme, +8 Corruption)" if "rule_photo_nudity" in active_academy_rules or sg["naturism"] >= 35:
                    $ money += 350
                    $ sg["corruption"] = min(100, sg["corruption"] + 8)
                    $ sg["naturism"] = min(100, sg["naturism"] + 10)
                    $ sg["posing"] = min(100, sg["posing"] + 8)
                    $ last_event_msg = "🔥 Shooting Nu avec %s (+350$, Pose +8)." % sg["name"]
                "🎬 Tournage Vidéo Hardcore (+600$ Perso, +14 Corruption, +10 Ouverture)" if "rule_photo_hardcore" in active_academy_rules:
                    $ money += 600
                    $ sg["corruption"] = min(100, sg["corruption"] + 14)
                    $ sg["openness"] = min(100, sg["openness"] + 10)
                    $ last_event_msg = "🎬 Vidéo Studio tournée avec %s (+600$) !" % sg["name"]
                "Retour":
                    pass
        else:
            "Aucune modèle disponible pour un shooting."
        $ current_screen_name = "city_map_screen"
        jump hub_loop

label _street_encounter:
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
        "🎓 L'inscrire à Corrupted Academy (Gratuit)":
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

label vn_gloryhole:
    scene expression "academy/bg/school_hall.webp" with fade
    if "bathroom_gloryhole" not in active_academy_upgrades:
        "🚻 Les toilettes de l'école sont calmes. Aménagez le Gloryhole dans PC -> Travaux (850$) pour débloquer les rencontres secrètes !"
    else:
        $ cg = stage_girls(["academy"])
        if cg:
            $ gg = cg[0]
            $ renpy.show(get_girl_portrait(gg["id"], "lingerie"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
            "🚻 Toilettes de l'Académie — [gg['name']] s'approche discrètement du Gloryhole..."
            $ gg["corruption"] = min(100, gg["corruption"] + 8)
            $ gg["oral"] = min(100, gg["oral"] + 6)
            $ gg["openness"] = min(100, gg["openness"] + 6)
            $ last_event_msg = "🚻 Rencontre secrète avec %s (+8 Cor, +6 Oral)." % gg["name"]
            $ advance_phase()
    $ current_screen_name = "academy_halls_screen"
    jump hub_loop

label vn_academy_room:
    scene expression "academy/bg/school_hall.webp" with fade
    $ cg = stage_girls(["academy"])
    $ sec_g = [x for x in girls_db.values() if x.get("facultyRole")]
    if academy_room_id == "cafeteria" and cg:
        $ rg = cg[0]
        $ renpy.show(get_girl_portrait(rg["id"], "clothed"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
        "🍽 Cafétéria — Vous partagez une table avec [rg['name']]."
        $ rg["affection"] = min(100, rg["affection"] + 7)
        $ rg["fear"] = max(0, rg["fear"] - 4)
        $ last_event_msg = "🍽 Pause cafétéria avec %s (+7 Affection)." % rg["name"]
    elif academy_room_id == "lockers" and cg:
        $ rg = cg[0]
        $ renpy.show(get_girl_portrait(rg["id"], "lingerie"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
        "👙 Vestiaires — [rg['name']] se change pour le cours de sport..."
        $ rg["naturism"] = min(100, rg["naturism"] + 8)
        $ rg["corruption"] = min(100, rg["corruption"] + 5)
        $ last_event_msg = "👙 Vestiaires avec %s (+8 Naturisme, +5 Corruption)." % rg["name"]
    elif academy_room_id == "secretary" and sec_g:
        $ rg = sec_g[0]
        $ renpy.show(get_girl_portrait(rg["id"], "club"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
        "🗂 Secrétariat — [rg['name']] gère efficacement les dossiers de l'Académie ([rg['facultyRole']])."
        $ academy_prestige = min(100, academy_prestige + 4)
        $ rg["affection"] = min(100, rg["affection"] + 5)
        $ last_event_msg = "🗂 Visite au Secrétariat avec %s (+4 Prestige)." % rg["name"]
    else:
        "La salle est calme. Recrutez des élèves ou assignez une diplômée au Secrétariat (PC -> Travaux & Staff)."
    $ current_screen_name = "academy_halls_screen"
    jump hub_loop

label vn_graduation_ceremony:
    $ g = get_girl(active_girl_id)
    if not g:
        jump hub_loop
    scene expression "academy/bg/graduation.webp" with fade
    $ renpy.show(get_girl_portrait(g["id"], "clothed"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
    "🎓 Cérémonie de Remise des Diplômes — Corrupted Academy"
    $ _gl = grade_letter(g["grades"])
    "[g['name']] monte sur scène sous les applaudissements. Sa moyenne finale est [_gl] ([g['grades']]%%)."
    $ graduate_girl(g["id"])
    "[g['name']] : « Merci Directeur ! J'ai hâte de continuer l'aventure à vos côtés au Venus's Club... ou comme membre du Personnel ! »"
    $ current_screen_name = "club_hub_screen"
    jump hub_loop

label vn_pta_vote:
    scene expression "academy/bg/conference_room.webp" with fade
    $ r = next((x for x in ACADEMY_RULES_LIST if x["id"] == pta_candidate_rule_id), None)
    if not r:
        jump hub_loop
    $ passed, yes_v, no_v, details = pta_vote_tally(pta_candidate_rule_id)
    $ det_str = " · ".join(details)
    "⚖ Conseil PTA — Vote sur « [r['name']] »"
    "Résultats des Mères ([yes_v] Pour / [no_v] Contre) : [det_str]"
    "[last_event_msg]"
    $ current_screen_name = "academy_office_screen"
    jump hub_loop

label vn_home_visit:
    scene expression "academy/bg/bedroom.webp" with fade
    $ moms = stage_girls(["mother"])
    $ mom = get_girl(active_girl_id)
    if not mom or mom["stage"] != "mother":
        $ mom = moms[0] if moms else get_girl()
    $ renpy.show(get_girl_portrait(mom["id"], "clothed"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
    "🏠 Visite à domicile chez [mom['name']] (Affection [mom['affection']] · Corruption [mom['corruption']])."
    menu:
        "☕ Discuter des progrès scolaires (-12 suspicion PTA, +10 Affection)":
            $ pta_suspicion = max(0, pta_suspicion - 12)
            $ mom["affection"] = min(100, mom["affection"] + 10)
            $ last_event_msg = "🏠 Visite cordiale chez %s (+10 Aff, -12 PTA)." % mom["name"]
        "🍷 Séduire la Mère en privé (+12 Corruption Mère, -16 suspicion PTA)" if mom["affection"] >= 25:
            $ pta_suspicion = max(0, pta_suspicion - 16)
            $ mom["corruption"] = min(100, mom["corruption"] + 12)
            $ mom["openness"] = min(100, mom["openness"] + 10)
            $ last_event_msg = "🍷 %s est désormais entièrement de votre côté !" % mom["name"]
        "Retour":
            pass
    $ advance_phase()
    $ current_screen_name = "academy_halls_screen"
    jump hub_loop

label vn_group_lesson:
    scene expression "academy/bg/classroom.webp" with fade
    $ cg = stage_girls(["academy", "mother"])
    if not cg:
        "Aucune élève présente en classe."
        jump hub_loop
    $ fg = cg[0]
    $ sub = next((s for s in EXAM_SUBJECTS_LIST if s["id"] == selected_exam_subject), EXAM_SUBJECTS_LIST[0])
    $ renpy.show(get_girl_portrait(fg["id"], "auto"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
    "Vous animez un cours magistral de [sub['name']] (Style : [teaching_style])."
    menu:
        "📚 Donner le cours collectif":
            python:
                for st in cg:
                    st["grades"] = min(100, st["grades"] + sub["grades"])
                    st["intellect"] = min(100, st["intellect"] + sub["int"])
                    st["corruption"] = min(100, st["corruption"] + sub["cor"])
                    st["naturism"] = min(100, st["naturism"] + sub["nat"])
                    if teaching_style == "kind":
                        st["affection"] = min(100, st["affection"] + 6)
                    elif teaching_style == "strict":
                        st["obedience"] = min(100, st["obedience"] + 7)
                    else:
                        st["corruption"] = min(100, st["corruption"] + 4)
                        st["naturism"] = min(100, st["naturism"] + 4)
                academy_prestige = min(100, academy_prestige + 3)
                total_exams_done += 1
                last_event_msg = "🏫 Cours de %s (%s) terminé pour %d élève(s)." % (sub["name"], teaching_style, len(cg))
            "[last_event_msg]"
        "Retour":
            pass
    $ current_screen_name = "classroom_screen"
    jump hub_loop

label vn_exam_scene:
    $ g = get_girl(active_girl_id)
    if not g:
        jump hub_loop
    $ sub = next((s for s in EXAM_SUBJECTS_LIST if s["id"] == selected_exam_subject), EXAM_SUBJECTS_LIST[0])
    $ tol_left = 100
    $ arousal = 0
    $ outfit_mode = "clothed"
    $ force_ok = (g.get("punishment") == "force_tolerate" and g.get("punishDays", 0) > 0)
    $ has_ta = any(x.get("facultyRole") == "Assistante" for x in girls_db.values())
    scene expression "academy/bg/classroom.webp" with fade

    $ g["grades"] = min(100, g["grades"] + int(sub["grades"] / 2))
    $ g["intellect"] = min(100, g["intellect"] + sub["int"])

label _exam_loop:
    $ renpy.show(get_girl_portrait(g["id"], outfit_mode), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
    $ req_txt = "Matière: %s | Tolérance %d%% · Excitation %d%% · Note %s (%d%%) · Cor %d · Nat %d · Aff %d" % (sub["name"], tol_left, arousal, grade_letter(g["grades"]), g["grades"], g["corruption"], g["naturism"], g["affection"])
    "[g['name']] — [req_txt]"

    if tol_left <= 0:
        "🔔 La tolérance de [g['name']] pour cette séance est épuisée."
        jump _exam_end

    menu:
        "💬 [Général] Interrogation & Encouragements (-8 Tol)":
            $ act = EXAM_ACTIONS_LIST[0]
            jump _do_exam_act
        "👗 [Tenue] Inspection de l'uniforme (-12 Tol)":
            $ act = EXAM_ACTIONS_LIST[1]
            jump _do_exam_act
        "👙 [Poitrine] Exercice Topless (Cor 15, Aff 5)" if force_ok or (g["corruption"] >= 15 and g["affection"] >= 5):
            $ act = EXAM_ACTIONS_LIST[2]
            $ outfit_mode = "lingerie"
            jump _do_exam_act
        "🍑 [Fesses] Correction & Contact (Cor 20, Aff 10)" if force_ok or (g["corruption"] >= 20 and g["affection"] >= 10):
            $ act = EXAM_ACTIONS_LIST[3]
            $ outfit_mode = "lingerie"
            jump _do_exam_act
        "💆 [Jambes] Massage cuisses & épaules (Cor 20, Aff 15)" if force_ok or (g["corruption"] >= 20 and g["affection"] >= 15):
            $ act = EXAM_ACTIONS_LIST[4]
            $ outfit_mode = "lingerie"
            jump _do_exam_act
        "🔥 [Intime] Caresse intime (Cor 30, Aff 15)" if force_ok or (g["corruption"] >= 30 and g["affection"] >= 15):
            $ act = EXAM_ACTIONS_LIST[5]
            $ outfit_mode = "naked"
            jump _do_exam_act
        "✋ [Mains] Travaux pratiques Manuel (Cor 35, Aff 15)" if force_ok or (g["corruption"] >= 35 and g["affection"] >= 15):
            $ act = EXAM_ACTIONS_LIST[6]
            $ outfit_mode = "naked"
            jump _do_exam_act
        "💋 [Oral] Examen Oral Spécialisé (Cor 50, Aff 20)" if force_ok or (g["corruption"] >= 50 and g["affection"] >= 20):
            $ act = EXAM_ACTIONS_LIST[7]
            $ outfit_mode = "naked"
            jump _do_exam_act
        "👑 [Intime] Évaluation Finale Complète (Cor 65, Aff 25)" if force_ok or (g["corruption"] >= 65 and g["affection"] >= 25):
            $ act = EXAM_ACTIONS_LIST[8]
            $ outfit_mode = "naked"
            jump _do_exam_act
        "👩‍🏫 Faire intervenir l'Assistante de classe (+15 Excitation, +6 Cor)" if has_ta:
            $ arousal = min(100, arousal + 15)
            $ g["corruption"] = min(100, g["corruption"] + 6)
            "Votre Assistante encourage [g['name']] à se montrer encore plus audacieuse !"
            jump _exam_loop
        "⚖ Appliquer une Punition (Vote PTA forcé / Tolérance)" :
            $ apply_punishment(g["id"], "force_pta_vote")
            "Vous sanctionnez [g['name']] : sa mère votera désormais POUR votre prochaine loi PTA !"
            jump _exam_loop
        "✅ Clôturer l'examen maintenant":
            jump _exam_end

label _do_exam_act:
    $ _tol_cost = int(act["tol"] * (0.8 if "teaching_assistant" in active_academy_upgrades else 1.0))
    $ tol_left = max(0, tol_left - _tol_cost)
    $ arousal = min(100, arousal + act["arousal"])
    $ g["grades"] = min(100, g["grades"] + act["grades"])
    $ g["corruption"] = min(100, g["corruption"] + act["cor"])
    $ g["naturism"] = min(100, g["naturism"] + act["nat"])
    $ g["affection"] = min(100, g["affection"] + act["aff"])
    $ g["obedience"] = min(100, g["obedience"] + act["obe"])
    $ g["fear"] = max(0, g["fear"] + act["fear"])
    $ g["openness"] = max(g["openness"], int((g["corruption"] + g["naturism"]) / 2))
    if act["id"] == "hand_training":
        $ g["foreplay"] = min(100, g["foreplay"] + 8)
    elif act["id"] == "oral_exam":
        $ g["oral"] = min(100, g["oral"] + 10)
    elif act["id"] == "full_practical":
        $ g["sex"] = min(100, g["sex"] + 12)
    "[g['name']]: « [act['reply']] »"
    jump _exam_loop

label _exam_end:
    $ g["examsCompleted"] += 1
    $ total_exams_done += 1
    $ academy_prestige = min(100, academy_prestige + 4)
    $ unlock_achievement("ach_first_exam")
    $ last_event_msg = "📝 Examen %s terminé : %s [%s %d%%] (Cor %d, Nat %d)." % (sub["name"], g["name"], grade_letter(g["grades"]), g["grades"], g["corruption"], g["naturism"])
    $ advance_phase()
    $ current_screen_name = "classroom_screen"
    jump hub_loop

label vn_pta_meeting:
    scene expression "academy/bg/conference_room.webp" with fade
    $ moms = stage_girls(["mother"])
    $ mom = get_girl(active_girl_id)
    if not mom or mom["stage"] != "mother":
        $ mom = moms[0] if moms else get_girl()
    $ renpy.show(get_girl_portrait(mom["id"], "clothed"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
    "Réunion officielle du Conseil des Mères (PTA) avec [mom['name']]. Suspicion : [pta_suspicion]%%."
    menu:
        "☕ Rassurer sur les résultats scolaires (-18 suspicion PTA, +8 Affection)":
            $ pta_suspicion = max(0, pta_suspicion - 18)
            $ mom["affection"] = min(100, mom["affection"] + 8)
            $ last_event_msg = "☕ Réunion PTA réussie (Suspicion %d%%)." % pta_suspicion
        "🍷 Entretien privé (-22 suspicion, +10 Corruption Mère)" if mom["affection"] >= 25:
            $ pta_suspicion = max(0, pta_suspicion - 22)
            $ mom["corruption"] = min(100, mom["corruption"] + 10)
            $ mom["openness"] = min(100, mom["openness"] + 10)
            $ last_event_msg = "🍷 %s soutiendra vos prochaines lois PTA !" % mom["name"]
        "Retour":
            pass
    $ current_screen_name = "academy_office_screen"
    jump hub_loop

label vn_nicole_date:
    scene expression "club/bg/main_club.webp" with fade
    if "nicole_aniston" in girls_db:
        $ renpy.show(get_girl_portrait("nicole_aniston", "club"), at_list=[Transform(xalign=0.5, yalign=1.0, xysize=(700, 920), fit="contain")])
    $ d_score = 0
    $ d_patience = 3 + (2 if "p_shades" in owned_personal_date_imps else 0)
    $ d_turn = 1
    $ d_bonus = 5 if "p_eye" in owned_personal_date_imps else 0

label _date_loop:
    if d_turn > 3 or d_patience <= 0:
        jump _date_end
    "💕 Date [nicole_date_type] avec Nicole — Tour [d_turn]/3 | Score : [d_score]/60 | Patience : [d_patience]"
    menu:
        "👁 Regard complice & compliment sincère (+20 pts)" :
            $ d_score += 20 + d_bonus
            "Nicole sourit chaleureusement à votre attention !"
        "🔥 Lancer un regard osé / taquiner (+28 pts, -1 Patience)" :
            $ d_score += 28 + d_bonus
            $ d_patience -= (0 if "p_focus" in owned_personal_date_imps else 1)
            "Nicole rougit légèrement mais apprécie l'audace..."
        "🥂 Offrir un rafraîchissement (+15 pts, +1 Patience)":
            $ d_score += 15 + d_bonus
            $ d_patience += 1
            "Nicole se détend et profite du moment."
    $ d_turn += 1
    jump _date_loop

label _date_end:
    $ ap_gain = int((10 + int(d_score / 6)) * (1.5 if "p_listen" in owned_personal_date_imps else 1.0))
    $ nicole_ap += ap_gain
    $ nicole_affection = min(100, nicole_affection + 8)
    $ nicole_openness = min(100, nicole_openness + (10 if d_score >= 55 else 4))
    if d_score >= 55:
        $ unlock_achievement("ach_nicole_date")
    $ last_event_msg = "💜 Date terminé (Score %d) : +%d PA Nicole, Aff %d, Ouv %d !" % (d_score, ap_gain, nicole_affection, nicole_openness)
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
