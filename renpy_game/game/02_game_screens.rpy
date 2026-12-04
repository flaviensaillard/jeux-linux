define MAP_ICON_MAP = {
    "home": "academy/icons/map_home.webp",
    "beach": "academy/icons/map_beach.webp",
    "pier": "academy/icons/map_pier.webp",
    "park": "academy/icons/map_park.webp",
    "mall": "academy/icons/map_mall.webp",
    "bar": "academy/icons/map_sponsor_bar.webp",
    "shoot_studio": "academy/icons/map_shoot_studio.webp",
    "academy": "academy/icons/map_academy.webp",
}

screen top_hud():
    frame:
        xfill True
        ysize 98
        background "#0b1120eb"
        padding (14, 6)
        vbox:
            spacing 5
            hbox:
                spacing 14
                text ("%s J%d · %s" % (weekday_name(), game_day, PHASES[phase_idx])) color "#f472b6" size 19 bold True
                text ("Perso/Club [money]$") color "#4ade80" size 19 bold True
                text ("Caisse École [academy_funds]$") color "#38bdf8" size 18 bold True
                text ("Pres [academy_prestige]") color "#7dd3fc" size 17
                text ("PTA [pta_suspicion]%%") color ("#f87171" if pta_suspicion >= 60 else "#fbbf24") size 17
                text ("Rép [club_rep]") color "#e879f9" size 17
                text ("Inf [influence]") color "#facc15" size 17
                text ("Con [connections]") color "#c084fc" size 17
                text ("PA [nicole_ap]") color "#f472b6" size 17
            hbox:
                spacing 4
                textbutton "Carte" action [SetVariable("current_screen_name", "city_map_screen"), Return()] text_size 15
                textbutton "Salles École" action [SetVariable("current_screen_name", "academy_halls_screen"), Return()] text_size 15
                textbutton "PC Directeur" action [SetVariable("current_screen_name", "academy_office_screen"), Return()] text_size 15
                textbutton "👩‍Classe" action [SetVariable("current_screen_name", "classroom_screen"), Return()] text_size 15
                textbutton "Club" action [SetVariable("current_screen_name", "club_hub_screen"), Return()] text_size 15
                textbutton "Cabines" action [Function(spawn_booth_clients), SetVariable("current_screen_name", "club_booths_screen"), Return()] text_size 15
                textbutton "Santé" action [SetVariable("current_screen_name", "health_clinic_screen"), Return()] text_size 15
                textbutton ("Litiges(%d)" % (len(lawsuits_list) + len(conflicts_list))) action [SetVariable("current_screen_name", "social_legal_screen"), Return()] text_size 15
                textbutton "Parler" action [SetVariable("current_screen_name", "ai_chat_picker_screen"), Return()] text_size 15
                textbutton "Packs" action [SetVariable("current_screen_name", "packs_manager_screen"), Return()] text_size 15
                textbutton "Save" action ShowMenu("save") text_size 15 text_color "#93c5fd"
                textbutton "Phase" action Function(advance_phase) text_size 15 text_color "#fde047"
                textbutton "Cheat" action [SetVariable("current_screen_name", "cheat_console_screen"), Return()] text_size 15 text_color "#f87171"

    frame:
        xpos 14 ypos 104
        background "#020617cc"
        padding (12, 5)
        text last_event_msg substitute False size 16 color "#e2e8f0"

screen city_map_screen():
    add "academy/bg/city_map.webp" fit "cover"
    use top_hud

    for loc in CITY_LOCS:
        $ icon_path = MAP_ICON_MAP.get(loc["id"], "academy/icons/map_academy.webp")
        fixed:
            xpos loc["px"] - 64 ypos loc["py"] - 56
            xsize 172 ysize 130
            vbox:
                spacing 2 xalign 0.5
                imagebutton:
                    idle Transform(icon_path, zoom=0.72)
                    hover Transform(icon_path, zoom=0.84)
                    xalign 0.5
                    action [SetVariable("active_location_id", loc["id"]), Return("explore_loc")]
                text loc["name"] size 15 bold True color "#ffffff" outlines [(2, "#000000", 0, 0)] xalign 0.5

    frame:
        xpos 1580 ypos 830 xsize 310 background "#3b0764ee" padding (14, 10)
        textbutton "Entrer au Venus's Club" action [SetVariable("current_screen_name", "club_hub_screen"), Return()] text_size 19 text_bold True text_color "#f9a8d4" xalign 0.5

screen academy_halls_screen():
    add "academy/bg/school_hall.webp" fit "cover"
    use top_hud
    frame:
        xpos 40 ypos 145 xsize 1840 ysize 900 background "#0f172ae6" padding (24, 20)
        vbox:
            spacing 14
            text "Corrupted Academy — Plan des Salles de l'École" size 26 bold True color "#38bdf8"
            hbox:
                spacing 18
                frame:
                    background "#1e293bee" xsize 570 ysize 230 padding (16, 14)
                    vbox:
                        spacing 8
                        text "Bureau du Principal & PC" size 21 bold True color "#ffffff"
                        text "Règles PTA, Devoirs, Sponsors, Personnel (Faculty), UBuy, Succès & Caisse École." size 16 color "#cbd5e1"
                        textbutton "Entrer dans le Bureau ->" action [SetVariable("current_screen_name", "academy_office_screen"), Return()] text_size 17 text_color "#38bdf8"
                frame:
                    background "#1e293bee" xsize 570 ysize 230 padding (16, 14)
                    vbox:
                        spacing 8
                        text "👩‍Salle de Classe" size 21 bold True color "#ffffff"
                        text "Donner des cours collectifs ou des examens individuels selon la matière choisie." size 16 color "#cbd5e1"
                        textbutton "Entrer en Classe ->" action [SetVariable("current_screen_name", "classroom_screen"), Return()] text_size 17 text_color "#38bdf8"
                frame:
                    background "#1e293bee" xsize 570 ysize 230 padding (16, 14)
                    vbox:
                        spacing 8
                        text "Salle de Conférence PTA" size 21 bold True color "#ffffff"
                        text ("Réunion avec les Mères (Suspicion actuelle : %d%%)." % pta_suspicion) size 16 color "#cbd5e1"
                        textbutton "Ouvrir Réunion PTA ->" action Return("run_pta") text_size 17 text_color "#fbbf24"
            hbox:
                spacing 18
                frame:
                    background "#1e293bee" xsize 570 ysize 230 padding (16, 14)
                    vbox:
                        spacing 8
                        text "Toilettes de l'Académie" size 21 bold True color "#ffffff"
                        $ gh_ok = "bathroom_gloryhole" in active_academy_upgrades
                        text ("Gloryhole : " + ("Débloqué !" if gh_ok else "À aménager dans PC -> Travaux (850$).")) size 16 color "#cbd5e1"
                        textbutton "Visiter les Toilettes ->" action Return("run_gloryhole") text_size 17 text_color "#f472b6"
                frame:
                    background "#1e293bee" xsize 570 ysize 230 padding (16, 14)
                    vbox:
                        spacing 8
                        text "Infirmerie & Suivi Santé" size 21 bold True color "#ffffff"
                        text "Bilans, contraception, grossesses & lactation." size 16 color "#cbd5e1"
                        textbutton "Entrer à l'Infirmerie ->" action [SetVariable("current_screen_name", "health_clinic_screen"), Return()] text_size 17 text_color "#4ade80"
                frame:
                    background "#1e293bee" xsize 570 ysize 230 padding (16, 14)
                    vbox:
                        spacing 8
                        text "Visite à Domicile & Appels" size 21 bold True color "#ffffff"
                        text "Appeler une mère ou lui rendre visite à la maison." size 16 color "#cbd5e1"
                        textbutton "Faire une Visite à Domicile ->" action Return("run_home_visit") text_size 17 text_color "#c084fc"
            hbox:
                spacing 18
                frame:
                    background "#1e293bee" xsize 570 ysize 210 padding (16, 14)
                    vbox:
                        spacing 8
                        text "Cafétéria de l'Académie" size 21 bold True color "#ffffff"
                        text "Discuter avec les élèves pendant la pause déjeuner (+Affection)." size 16 color "#cbd5e1"
                        textbutton "Aller à la Cafétéria ->" action [SetVariable("academy_room_id", "cafeteria"), Return("run_academy_room")] text_size 17 text_color "#38bdf8"
                frame:
                    background "#1e293bee" xsize 570 ysize 210 padding (16, 14)
                    vbox:
                        spacing 8
                        text "Vestiaires & Gymnase" size 21 bold True color "#ffffff"
                        text "Observer ou contrôler la tenue de sport (+Naturisme)." size 16 color "#cbd5e1"
                        textbutton "Aller aux Vestiaires ->" action [SetVariable("academy_room_id", "lockers"), Return("run_academy_room")] text_size 17 text_color "#f472b6"
                frame:
                    background "#1e293bee" xsize 570 ysize 210 padding (16, 14)
                    vbox:
                        spacing 8
                        text "Secrétariat & Salle des Profs" size 21 bold True color "#ffffff"
                        text "Rencontrer votre Secrétaire / Personnel (Faculty) en poste." size 16 color "#cbd5e1"
                        textbutton "Aller au Secrétariat ->" action [SetVariable("academy_room_id", "secretary"), Return("run_academy_room")] text_size 17 text_color "#fde047"

screen academy_office_screen():
    add "academy/bg/office.webp" fit "cover"
    use top_hud

    frame:
        xpos 40 ypos 145 xsize 1840 ysize 905 background "#0f172ae8" padding (20, 14)
        vbox:
            spacing 10
            hbox:
                spacing 12
                text "PC du Directeur" size 24 bold True color "#38bdf8" yalign 0.5
                for tid, tico, tlab in [
                    ("students", "academy/icons/pc_student.webp", "Élèves & Devoirs"),
                    ("rules", "academy/icons/pc_management_menu.webp", "Vote PTA & Règles"),
                    ("sponsors", "academy/icons/pc_sponsors.webp", "Travaux, Staff & Sponsors"),
                    ("ubuy", "academy/icons/pc_ubuy.webp", "UBuy & Punitions"),
                    ("media", "academy/icons/pc_achievements.webp", "Diplômes, Succès & Vidéos"),
                ]:
                    hbox:
                        spacing 4
                        imagebutton idle Transform(tico, xysize=(36, 36), fit="contain") hover Transform(tico, xysize=(42, 42), fit="contain") action SetVariable("academy_tab", tid)
                        textbutton tlab action SetVariable("academy_tab", tid) text_size 16 text_color ("#fde047" if academy_tab == tid else "#e2e8f0") yalign 0.5

            if academy_tab == "students":
                $ aca_list = stage_girls(["academy", "mother"])
                viewport:
                    scrollbars "vertical" mousewheel True ysize 785
                    vbox:
                        spacing 8
                        for g in aca_list:
                            frame:
                                background "#1e293bee" xfill True padding (12, 10)
                                hbox:
                                    spacing 14
                                    add Transform(get_girl_portrait(g["id"]), xysize=(96, 96), fit="contain")
                                    vbox:
                                        spacing 3 xsize 1020
                                        text ("%s (%s, %d ans) — Note : %s (%d%%)" % (g["name"], stage_label(g["stage"]), g["age"], grade_letter(g["grades"]), g["grades"])) size 20 bold True color "#f8fafc"
                                        text ("Aff %d · Cor %d · Nat %d · Obé %d · Peur %d · Int %d · Examens %d" % (g["affection"], g["corruption"], g["naturism"], g["obedience"], g["fear"], g["intellect"], g["examsCompleted"])) size 15 color "#cbd5e1"
                                        if g["stage"] == "academy":
                                            hbox:
                                                spacing 6
                                                text "Devoirs :" size 14 color "#94a3b8" yalign 0.5
                                                for hw in HOMEWORK_SUBJECTS_LIST:
                                                    textbutton hw["id"] action Function(set_girl_homework, g["id"], hw["id"]) text_size 13 text_color ("#4ade80" if g["homework"] == hw["id"] else "#64748b")
                                    vbox:
                                        spacing 4 yalign 0.5
                                        if g["stage"] == "academy":
                                            textbutton "Examen" action [SetVariable("active_girl_id", g["id"]), Return("run_exam")] text_size 15
                                            if can_graduate(g):
                                                textbutton "Diplômer -> Club" action [SetVariable("active_girl_id", g["id"]), Return("run_graduation")] text_size 15 text_color "#4ade80"
                                        else:
                                            textbutton "Visite / PTA" action [SetVariable("active_girl_id", g["id"]), Return("run_home_visit")] text_size 15 text_color "#fbbf24"
                                        textbutton "Parler" action [SetVariable("active_girl_id", g["id"]), Return("run_chat")] text_size 15

            elif academy_tab == "rules":
                hbox:
                    spacing 22
                    vbox:
                        spacing 8 xsize 1200
                        text "Règles de l'Académie (Vote réel au Conseil des Mères PTA)" size 20 bold True color "#f8fafc"
                        viewport:
                            scrollbars "vertical" mousewheel True ysize 730
                            vbox:
                                spacing 8
                                for r in ACADEMY_RULES_LIST:
                                    $ active_r = r["id"] in active_academy_rules
                                    frame:
                                        background ("#064e3b88" if active_r else "#1e293bee") xfill True padding (12, 10)
                                        hbox:
                                            spacing 12
                                            vbox:
                                                xsize 900
                                                text r["name"] size 18 bold True color "#ffffff"
                                                text r["desc"] size 15 color "#cbd5e1"
                                                text ("Prestige req : %d · Difficulté vote PTA : %d" % (r["reqPres"], r["diff"])) size 14 color "#94a3b8"
                                            if active_r:
                                                text "OK · VOTÉE" color "#4ade80" bold True yalign 0.5
                                            else:
                                                textbutton ("Proposer au Vote (%d$ École)" % r["cost"]) action [SetVariable("pta_candidate_rule_id", r["id"]), Return("run_pta_vote")] text_size 15 yalign 0.5
                    vbox:
                        spacing 12 xsize 560
                        frame:
                            background "#1e293bee" xfill True padding (16, 14)
                            vbox:
                                spacing 8
                                text "Conseil des Mères (PTA)" size 22 bold True color "#fbbf24"
                                text ("Suspicion actuelle : %d / 100" % pta_suspicion) size 20 color ("#f87171" if pta_suspicion >= 60 else "#e2e8f0")
                                text "Chaque règle est soumise au vote réel des Mères ! Augmentez leur affection ou utilisez la punition 'Vote PTA forcé' sur leur fille pour faire passer les lois audacieuses." size 15 color "#cbd5e1"
                                textbutton "Réunion PTA (-18 suspicion)" action Return("run_pta") text_size 17 text_color "#4ade80"
                                textbutton "Visite à domicile d'une Mère" action Return("run_home_visit") text_size 17 text_color "#c084fc"

            elif academy_tab == "sponsors":
                viewport:
                    scrollbars "vertical" mousewheel True ysize 785
                    vbox:
                        spacing 10
                        hbox:
                            spacing 12
                            text ("Trésorerie : Caisse École %d$ · Compte Perso %d$" % (academy_funds, money)) size 19 bold True color "#fde047" yalign 0.5
                            textbutton "Prélever Salaire (+500$ Perso)" action Function(transfer_funds, "to_player", 500) text_size 15
                            textbutton "Financer l'École (+500$ École)" action Function(transfer_funds, "to_academy", 500) text_size 15

                        text "Travaux & Salles de l'Académie" size 20 bold True color "#38bdf8"
                        for u in ACADEMY_UPGRADES_LIST:
                            $ u_done = u["id"] in active_academy_upgrades
                            frame:
                                background ("#064e3b88" if u_done else "#1e293bee") xfill True padding (10, 8)
                                hbox:
                                    spacing 12
                                    vbox:
                                        xsize 1200
                                        text u["name"] size 18 bold True color "#ffffff"
                                        text u["desc"] size 15 color "#cbd5e1"
                                    if u_done:
                                        text "OK · CONSTRUIT" color "#4ade80" bold True yalign 0.5
                                    else:
                                        textbutton ("Construire (%d$ École)" % u["cost"]) action Function(buy_academy_upgrade, u["id"]) text_size 16 yalign 0.5

                        text "👩‍Personnel Académique (Faculty — Diplômées)" size 20 bold True color "#c084fc"
                        $ alumni = stage_girls(["club"])
                        for g in alumni:
                            frame:
                                background "#1e293bee" xfill True padding (10, 8)
                                hbox:
                                    spacing 8
                                    text ("%s (Poste : %s)" % (g["name"], g.get("facultyRole") or "Aucun")) size 16 color "#ffffff" xsize 450 yalign 0.5
                                    for rname in ["Secrétaire", "Assistante", "Infirmière", "Prof Art", "Prof Musique"]:
                                        textbutton rname action Function(assign_faculty_role, g["id"], rname) text_size 14 text_color ("#4ade80" if g.get("facultyRole") == rname else "#cbd5e1")

                        text "Contrats Sponsors Hebdomadaires" size 20 bold True color "#fde047"
                        for sp in ACADEMY_SPONSORS_LIST:
                            $ signed = sp["id"] in active_sponsors
                            frame:
                                background ("#064e3b88" if signed else "#1e293bee") xfill True padding (10, 8)
                                hbox:
                                    spacing 12
                                    vbox:
                                        xsize 1200
                                        text sp["name"] size 18 bold True color "#ffffff"
                                        text ("%s (Requis Prestige %d)" % (sp["desc"], sp["reqPres"])) size 15 color "#cbd5e1"
                                    if signed:
                                        text "OK · ACTIF" color "#4ade80" bold True yalign 0.5
                                    else:
                                        textbutton "Signer Contrat" action Function(sign_sponsor, sp["id"]) text_size 16 yalign 0.5

            elif academy_tab == "ubuy":
                hbox:
                    spacing 12
                    text "Cible :" size 18 bold True color "#f8fafc" yalign 0.5
                    for g in stage_girls(["academy", "mother", "club"])[:8]:
                        textbutton g["name"] action SetVariable("active_girl_id", g["id"]) text_size 15 text_color ("#f472b6" if g["id"] == active_girl_id else "#cbd5e1")
                $ target_g = get_girl()
                if target_g:
                    text ("Cible : %s (Aff %d · Cor %d · Nat %d · Peur %d)" % (target_g["name"], target_g["affection"], target_g["corruption"], target_g["naturism"], target_g["fear"])) size 17 color "#fde047"
                hbox:
                    spacing 22
                    vbox:
                        spacing 8 xsize 960
                        text "Boutique UBuy (Cadeaux & Tenues)" size 20 bold True color "#38bdf8"
                        for it in UBUY_ITEMS_LIST:
                            frame:
                                background "#1e293bee" xfill True padding (12, 10)
                                hbox:
                                    spacing 10
                                    vbox:
                                        xsize 680
                                        text it["name"] size 18 bold True color "#ffffff"
                                        text it["desc"] size 15 color "#cbd5e1"
                                    textbutton ("Offrir (%d$)" % it["cost"]) action Function(buy_ubuy_gift, active_girl_id, it["id"]) text_size 16
                    vbox:
                        spacing 8 xsize 800
                        text "Punitions Disciplinaires (Élève)" size 20 bold True color "#f87171"
                        for p in PUNISHMENTS_LIST:
                            frame:
                                background "#1e293bee" xfill True padding (12, 10)
                                hbox:
                                    spacing 10
                                    vbox:
                                        xsize 520
                                        text p["name"] size 18 bold True color "#ffffff"
                                        text p["desc"] size 15 color "#cbd5e1"
                                    textbutton "Appliquer" action Function(apply_punishment, active_girl_id, p["id"]) text_size 16 text_color "#f87171"

            elif academy_tab == "media":
                hbox:
                    spacing 22
                    vbox:
                        spacing 8 xsize 1020
                        text "Cérémonie de Diplômes & Visionneuse Vidéos" size 21 bold True color "#f472b6"
                        viewport:
                            scrollbars "vertical" mousewheel True ysize 730
                            vbox:
                                spacing 8
                                for gid in girls_order:
                                    $ g = girls_db[gid]
                                    $ vids = get_girl_videos(gid)
                                    frame:
                                        background "#1e293bee" xfill True padding (10, 8)
                                        hbox:
                                            spacing 10
                                            text g["name"] size 18 bold True color "#ffffff" xsize 230
                                            text ("%s · %s" % (stage_label(g["stage"]), grade_letter(g["grades"]))) size 15 color "#38bdf8" xsize 200
                                            text ("%d vidéo(s)" % len(vids)) size 15 color "#94a3b8" xsize 180
                                            if vids:
                                                textbutton "▶ Lire Vidéo" action [SetVariable("active_video_path", vids[0]), Return("play_video")] text_size 15 text_color "#f472b6"
                                            if can_graduate(g):
                                                textbutton "Diplômer" action [SetVariable("active_girl_id", g["id"]), Return("run_graduation")] text_size 15 text_color "#4ade80"
                    vbox:
                        spacing 8 xsize 740
                        text ("Succès Débloqués (%d/%d)" % (len(unlocked_achievements), len(ACHIEVEMENTS_LIST))) size 21 bold True color "#fde047"
                        for ac in ACHIEVEMENTS_LIST:
                            $ ok_ac = ac["id"] in unlocked_achievements
                            frame:
                                background ("#064e3b88" if ok_ac else "#1e293bee") xfill True padding (10, 8)
                                vbox:
                                    text (("OK · " if ok_ac else "Verrou · ") + ac["name"]) size 17 bold True color ("#4ade80" if ok_ac else "#94a3b8")
                                    text ac["desc"] size 14 color "#cbd5e1"

screen classroom_screen():
    add "academy/bg/classroom.webp" fit "cover"
    use top_hud

    $ class_girls = stage_girls(["academy", "mother"])
    $ start_idx = classroom_page * 4
    $ page_girls = class_girls[start_idx:start_idx + 4]

    frame:
        xpos 36 ypos 142 xsize 1848 ysize 86
        background "#0f172ae6" padding (14, 8)
        vbox:
            spacing 4
            hbox:
                spacing 12
                text "👩‍Salle de Classe" size 21 bold True color "#38bdf8" yalign 0.5
                text "Style :" size 16 color "#cbd5e1" yalign 0.5
                textbutton "Bienveillant" action SetVariable("teaching_style", "kind") text_size 15 text_color ("#4ade80" if teaching_style == "kind" else "#94a3b8")
                textbutton "Strict" action SetVariable("teaching_style", "strict") text_size 15 text_color ("#38bdf8" if teaching_style == "strict" else "#94a3b8")
                textbutton "Suggestif" action SetVariable("teaching_style", "suggestive") text_size 15 text_color ("#f472b6" if teaching_style == "suggestive" else "#94a3b8")
                textbutton "Cours Magistral Collectif" action Return("run_group_lesson") text_size 16 text_color "#fde047"
                if start_idx > 0:
                    textbutton "◀" action SetVariable("classroom_page", classroom_page - 1) text_size 17
                if start_idx + 4 < len(class_girls):
                    textbutton "▶" action SetVariable("classroom_page", classroom_page + 1) text_size 17
            hbox:
                spacing 10
                text "Matière de l'examen :" size 16 color "#cbd5e1" yalign 0.5
                for sub in EXAM_SUBJECTS_LIST:
                    $ sub_ok = (sub["reqRule"] is None) or (sub["reqRule"] in active_academy_rules)
                    if sub_ok:
                        textbutton sub["name"] action SetVariable("selected_exam_subject", sub["id"]) text_size 15 text_color ("#fde047" if selected_exam_subject == sub["id"] else "#cbd5e1")
                    else:
                        text ("Verrou · " + sub["name"]) size 14 color "#64748b" yalign 0.5

    if not class_girls:
        frame:
            xalign 0.5 yalign 0.5 background "#0f172ae6" padding (28, 22)
            text "Aucune élève actuellement inscrite. Recrutez sur la Carte ou via Packs !" size 22 color "#f8fafc"
    else:
        hbox:
            xalign 0.5 ypos 236 spacing 26
            for g in page_girls:
                frame:
                    background "#0f172ad9" xsize 430 ysize 805 padding (14, 12)
                    vbox:
                        spacing 6 xalign 0.5
                        add Transform(get_girl_portrait(g["id"]), xysize=(370, 550), fit="contain") xalign 0.5
                        text ("%s (%s %d%%)" % (g["name"], grade_letter(g["grades"]), g["grades"])) size 22 bold True color "#ffffff" xalign 0.5
                        text ("Aff %d · Cor %d · Nat %d · Peur %d" % (g["affection"], g["corruption"], g["naturism"], g["fear"])) size 15 color "#cbd5e1" xalign 0.5
                        hbox:
                            spacing 8 xalign 0.5
                            textbutton "Examen" action [SetVariable("active_girl_id", g["id"]), Return("run_exam")] text_size 16 text_color "#38bdf8"
                            textbutton "Parler" action [SetVariable("active_girl_id", g["id"]), Return("run_chat")] text_size 16 text_color "#f472b6"
                            if can_graduate(g):
                                textbutton "Diplômer" action [SetVariable("active_girl_id", g["id"]), Return("run_graduation")] text_size 16 text_color "#4ade80"

screen health_clinic_screen():
    add "academy/bg/conference_room.webp" fit "cover"
    use top_hud
    frame:
        xpos 40 ypos 145 xsize 1840 ysize 900 background "#0f172ae8" padding (22, 18)
        vbox:
            spacing 10
            text "Infirmerie, Contraception & Maternité" size 26 bold True color "#34d399"
            viewport:
                scrollbars "vertical" mousewheel True ysize 795
                vbox:
                    spacing 8
                    for gid in girls_order:
                        $ g = girls_db[gid]
                        frame:
                            background "#1e293bee" xfill True padding (12, 10)
                            hbox:
                                spacing 12
                                text g["name"] size 19 bold True color "#ffffff" xsize 250
                                text ("Contraception : " + ("OUI" if g["contraception"] else "NON")) size 16 color "#cbd5e1" xsize 210
                                text ("Grossesse : " + (("%d/10j" % g["pregnantDays"]) if g["pregnantDays"] > 0 else "Non")) size 16 color "#f472b6" xsize 170
                                text ("Lactation : " + ("OUI" if g["lactating"] else "Non")) size 16 color "#fde047" xsize 150
                                text ("Santé : " + g["sti"]) size 16 color "#4ade80" xsize 160
                                textbutton "Bilan" action Function(run_health_check, gid) text_size 16
                                textbutton "Contraception (60$)" action Function(toggle_contraception, gid) text_size 16

screen social_legal_screen():
    add "club/bg/crime_office.webp" fit "cover"
    use top_hud
    frame:
        xpos 40 ypos 145 xsize 1840 ysize 900 background "#0f172ae8" padding (22, 18)
        vbox:
            spacing 14
            text "Litiges Juridiques & Plaintes Clients" size 26 bold True color "#fbbf24"
            if not lawsuits_list:
                text "Aucun procès ni plainte en cours." size 18 color "#cbd5e1"
            for law in lawsuits_list:
                frame:
                    background "#1e293bee" xfill True padding (14, 12)
                    hbox:
                        spacing 14
                        text ("%s — Amende %d$ (Reste %d jours)" % (law["title"], law["fine"], law["daysLeft"])) size 19 color "#ffffff" xsize 900
                        textbutton ("Payer %d$" % law["fine"]) action Function(resolve_lawsuit, law["id"], "settle") text_size 17
                        textbutton "Classer (10 Connexions)" action Function(resolve_lawsuit, law["id"], "influence") text_size 17 text_color "#c084fc"

            text "Tensions & Conflits entre Filles" size 24 bold True color "#f472b6"
            if not conflicts_list:
                text "Bonne entente générale dans les loges et sur le campus." size 18 color "#cbd5e1"
            for cf in conflicts_list:
                frame:
                    background "#1e293bee" xfill True padding (14, 12)
                    hbox:
                        spacing 14
                        text cf["title"] size 19 color "#ffffff" xsize 900
                        textbutton "Médiation (Gratuit)" action Function(resolve_conflict, cf["id"], "mediate") text_size 17 text_color "#4ade80"
                        textbutton "Cadeau d'apaisement (150$)" action Function(resolve_conflict, cf["id"], "gift") text_size 17 text_color "#fde047"

screen ai_chat_picker_screen():
    add "academy/bg/office.webp" fit "cover"
    use top_hud
    frame:
        xpos 40 ypos 145 xsize 1840 ysize 900 background "#0f172ae8" padding (22, 18)
        vbox:
            spacing 12
            text "Choisir une interlocutrice (Dialogue RP / Ollama local)" size 26 bold True color "#f472b6"
            viewport:
                scrollbars "vertical" mousewheel True ysize 795
                vbox:
                    spacing 8
                    for gid in girls_order:
                        $ g = girls_db[gid]
                        frame:
                            background "#1e293bee" xfill True padding (12, 10)
                            hbox:
                                spacing 14
                                add Transform(get_girl_portrait(gid), xysize=(78, 78), fit="contain")
                                text g["name"] size 20 bold True color "#ffffff" xsize 280 yalign 0.5
                                text stage_label(g["stage"]) size 16 color "#38bdf8" xsize 190 yalign 0.5
                                text ("Aff %d · Cor %d · Ouv %d" % (g["affection"], g["corruption"], g["openness"])) size 16 color "#cbd5e1" xsize 620 yalign 0.5
                                textbutton "Discuter" action [SetVariable("active_girl_id", gid), Return("run_chat")] text_size 18 yalign 0.5

screen packs_manager_screen():
    add "academy/bg/office.webp" fit "cover"
    use top_hud
    frame:
        xpos 40 ypos 145 xsize 1840 ysize 900 background "#0f172ae8" padding (22, 18)
        vbox:
            spacing 10
            hbox:
                spacing 20
                text "Packs externes (Venus's Club Girlpacks & Corrupted Academy Mods)" size 25 bold True color "#38bdf8"
                textbutton "Rescanner maintenant" action Function(sync_girls_from_disk) text_size 18 text_color "#4ade80"
            text "Dossiers scannes : girlpacks_club/, mods_academy/, ~/Games/ et ~/Telechargements/." size 17 color "#cbd5e1"
            hbox:
                spacing 24
                frame:
                    background "#1e293bee" xsize 880 ysize 740 padding (14, 12)
                    vbox:
                        spacing 8
                        text ("Girlpacks Venus's Club (%d)" % len(ext_club_packs)) size 20 bold True color "#f472b6"
                        viewport:
                            scrollbars "vertical" mousewheel True ysize 675
                            vbox:
                                spacing 4
                                for p in ext_club_packs:
                                    text ("• %s (%d videos) — %s" % (p["name"], p["videos"], p["source"])) size 16 color "#e2e8f0"
                frame:
                    background "#1e293bee" xsize 880 ysize 740 padding (14, 12)
                    vbox:
                        spacing 8
                        text ("Mods Corrupted Academy (%d)" % len(ext_academy_mods)) size 20 bold True color "#38bdf8"
                        viewport:
                            scrollbars "vertical" mousewheel True ysize 675
                            vbox:
                                spacing 4
                                if not ext_academy_mods:
                                    text "Aucun mod detecte. Placez vos mods (avec manifest.json) dans mods_academy/ ou downloaded_mods/." size 16 color "#94a3b8"
                                for m in ext_academy_mods:
                                    text ("• %s — %s" % (m["name"], m["source"])) size 16 color "#e2e8f0"

screen cheat_console_screen():
    add "academy/bg/office.webp" fit "cover"
    use top_hud
    frame:
        xalign 0.5 yalign 0.5 xsize 1040 background "#0f172af2" padding (28, 24)
        vbox:
            spacing 12
            text "Console Test / Cheat Unifiée" size 26 bold True color "#f87171"
            hbox:
                spacing 10
                textbutton "+10 000 $ Perso" action SetVariable("money", money + 10000) text_size 17
                textbutton "+10 000 $ École" action SetVariable("academy_funds", academy_funds + 10000) text_size 17
                textbutton "+50 Inf & Con" action [SetVariable("influence", influence + 50), SetVariable("connections", connections + 50)] text_size 17
                textbutton "+100 PA Nicole" action SetVariable("nicole_ap", nicole_ap + 100) text_size 17
                textbutton "PTA = 0%%" action SetVariable("pta_suspicion", 0) text_size 17
            hbox:
                spacing 10
                textbutton "+30 Prestige & Rép" action [SetVariable("academy_prestige", min(100, academy_prestige + 30)), SetVariable("club_rep", min(100, club_rep + 30))] text_size 17
                textbutton "Débloquer 26 Politiques" action Function(cheat_unlock_all_policies) text_size 17
                textbutton "Max Stats & Compétences" action Function(cheat_max_all_girls) text_size 17
            textbutton "Fermer" action [SetVariable("current_screen_name", "city_map_screen"), Return()] text_size 18

init python:
    def set_girl_homework(gid, hw_id):
        g = get_girl(gid)
        if g:
            g["homework"] = hw_id

    def cheat_unlock_all_policies():
        global last_event_msg
        for p in CLUB_POLICIES_LIST:
            if p["id"] not in unlocked_policies:
                unlocked_policies.append(p["id"])
        spawn_booth_clients()
        last_event_msg = "Les 26 Politiques du Club sont toutes débloquées !"

    def cheat_max_all_girls():
        global last_event_msg
        for g in girls_db.values():
            for k in ("affection", "corruption", "naturism", "obedience", "grades", "intellect", "openness", "dancing", "posing", "foreplay", "oral", "sex", "group"):
                g[k] = 95
            g["fear"] = 0
            g["energy"] = 100
        last_event_msg = "Toutes les filles sont à 95 stats/compétences et 100%% énergie !"
