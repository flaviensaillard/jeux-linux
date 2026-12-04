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
        ysize 96
        background "#0b1120e6"
        padding (14, 6)
        vbox:
            spacing 5
            hbox:
                spacing 16
                text ("Jour [game_day] · " + PHASES[phase_idx]) color "#f472b6" size 20 bold True
                text ("💵 [money]$") color "#4ade80" size 20 bold True
                text ("🎓 Prestige [academy_prestige]") color "#38bdf8" size 18
                text ("👁 PTA [pta_suspicion]%%") color ("#f87171" if pta_suspicion >= 60 else "#fbbf24") size 18
                text ("🥂 Rép [club_rep]") color "#e879f9" size 18
                text ("🎩 Connexions [connections]") color "#c084fc" size 18
                text ("💜 PA Nicole [nicole_ap]") color "#f472b6" size 18
            hbox:
                spacing 5
                textbutton "🗺 Carte" action [SetVariable("current_screen_name", "city_map_screen"), Return()] text_size 16
                textbutton "🎓 Académie" action [SetVariable("current_screen_name", "academy_office_screen"), Return()] text_size 16
                textbutton "🏫 Classe" action [SetVariable("current_screen_name", "classroom_screen"), Return()] text_size 16
                textbutton "🥂 Club" action [SetVariable("current_screen_name", "club_hub_screen"), Return()] text_size 16
                textbutton "🔥 Cabines" action [Function(spawn_booth_clients), SetVariable("current_screen_name", "club_booths_screen"), Return()] text_size 16
                textbutton "🏥 Santé" action [SetVariable("current_screen_name", "health_clinic_screen"), Return()] text_size 16
                textbutton ("⚖ Litiges (%d)" % len(lawsuits_list)) action [SetVariable("current_screen_name", "social_legal_screen"), Return()] text_size 16
                textbutton "💬 Parler" action [SetVariable("current_screen_name", "ai_chat_picker_screen"), Return()] text_size 16
                textbutton "📦 Packs" action [SetVariable("current_screen_name", "packs_manager_screen"), Return()] text_size 16
                textbutton "💾 Save" action ShowMenu("save") text_size 16 text_color "#93c5fd"
                textbutton "⏭ Phase" action Function(advance_phase) text_size 16 text_color "#fde047"
                textbutton "⚡ Cheat" action [SetVariable("current_screen_name", "cheat_console_screen"), Return()] text_size 16 text_color "#f87171"

    frame:
        xpos 14 ypos 102
        background "#020617cc"
        padding (12, 5)
        text "[last_event_msg]" size 17 color "#e2e8f0"

screen city_map_screen():
    add "academy/bg/city_map.webp" fit "cover"
    use top_hud

    for loc in CITY_LOCS:
        $ icon_path = MAP_ICON_MAP.get(loc["id"], "academy/icons/map_academy.webp")
        fixed:
            xpos loc["px"] - 64 ypos loc["py"] - 56
            xsize 168 ysize 128
            vbox:
                spacing 2
                xalign 0.5
                imagebutton:
                    idle Transform(icon_path, zoom=0.72)
                    hover Transform(icon_path, zoom=0.84)
                    xalign 0.5
                    action [SetVariable("active_location_id", loc["id"]), Return("explore_loc")]
                text loc["name"] size 15 bold True color "#ffffff" outlines [(2, "#000000", 0, 0)] xalign 0.5

    frame:
        xpos 1580 ypos 830
        xsize 310
        background "#3b0764ee"
        padding (14, 10)
        textbutton "🥂 Entrer au Venus's Club" action [SetVariable("current_screen_name", "club_hub_screen"), Return()] text_size 19 text_bold True text_color "#f9a8d4" xalign 0.5

screen academy_office_screen():
    add "academy/bg/office.webp" fit "cover"
    use top_hud

    frame:
        xpos 40 ypos 145 xsize 1840 ysize 905
        background "#0f172ae8"
        padding (20, 16)
        vbox:
            spacing 10
            hbox:
                spacing 10
                text "🎓 Corrupted Academy — PC du Directeur" size 26 bold True color "#38bdf8"
                textbutton "👩‍🎓 Élèves & Mères" action SetVariable("academy_tab", "students") text_size 18
                textbutton "⚖ Règles & PTA" action SetVariable("academy_tab", "rules") text_size 18
                textbutton "🤝 Sponsors" action SetVariable("academy_tab", "sponsors") text_size 18
                textbutton "🛒 Boutique UBuy" action SetVariable("academy_tab", "ubuy") text_size 18
                textbutton "🎞 Visionneuse & Diplômes" action SetVariable("academy_tab", "media") text_size 18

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
                                        text (g["name"] + " (" + stage_label(g["stage"]) + ", " + str(g["age"]) + " ans)") size 21 bold True color "#f8fafc"
                                        text ("Notes %d · Affection %d · Corruption %d · Naturisme %d · Obéissance %d · Examens %d" % (g["grades"], g["affection"], g["corruption"], g["naturism"], g["obedience"], g["examsCompleted"])) size 16 color "#cbd5e1"
                                        text g["bio"] size 15 color "#94a3b8"
                                    vbox:
                                        spacing 5 yalign 0.5
                                        if g["stage"] == "academy":
                                            textbutton "📝 Examen individuel" action [SetVariable("active_girl_id", g["id"]), Return("run_exam")] text_size 16
                                            if can_graduate(g):
                                                textbutton "🎓 Diplômer -> Club" action Function(graduate_girl, g["id"]) text_size 16 text_color "#4ade80"
                                        else:
                                            textbutton "☕ Entretien Mère / PTA" action [SetVariable("active_girl_id", g["id"]), Return("run_pta")] text_size 16 text_color "#fbbf24"
                                        textbutton "💬 Parler" action [SetVariable("active_girl_id", g["id"]), Return("run_chat")] text_size 16

            elif academy_tab == "rules":
                hbox:
                    spacing 24
                    vbox:
                        spacing 8 xsize 1180
                        text "Règles de l'Académie (impactent toutes les élèves + suspicion PTA)" size 20 bold True color "#f8fafc"
                        viewport:
                            scrollbars "vertical" mousewheel True ysize 720
                            vbox:
                                spacing 8
                                for r in ACADEMY_RULES_LIST:
                                    $ active_r = r["id"] in active_academy_rules
                                    frame:
                                        background ("#064e3b88" if active_r else "#1e293bee") xfill True padding (12, 10)
                                        hbox:
                                            spacing 12
                                            vbox:
                                                xsize 920
                                                text r["name"] size 19 bold True color "#ffffff"
                                                text r["desc"] size 16 color "#cbd5e1"
                                                text ("Requis Prestige %d · Suspicion PTA +%d" % (r["reqPres"], r["pta"])) size 15 color "#94a3b8"
                                            if active_r:
                                                text "✅ VOTÉE" color "#4ade80" bold True yalign 0.5
                                            else:
                                                textbutton ("Voter (%d$)" % r["cost"]) action Function(buy_academy_rule, r["id"]) text_size 17 yalign 0.5
                    vbox:
                        spacing 12 xsize 580
                        frame:
                            background "#1e293bee" xfill True padding (16, 14)
                            vbox:
                                spacing 8
                                text "👁 Conseil des Mères (PTA)" size 22 bold True color "#fbbf24"
                                text ("Suspicion actuelle : %d / 100" % pta_suspicion) size 20 color ("#f87171" if pta_suspicion >= 60 else "#e2e8f0")
                                text "Si la suspicion dépasse 80%%, une inspection bloque de nouvelles règles. Rencontrez les mères en réunion PTA pour calmer les esprits !" size 16 color "#cbd5e1"
                                textbutton "🤝 Convoquer une Réunion PTA (-18 suspicion)" action Return("run_pta") text_size 18 text_color "#4ade80"

            elif academy_tab == "sponsors":
                viewport:
                    scrollbars "vertical" mousewheel True ysize 760
                    vbox:
                        spacing 10
                        text "🏫 Travaux & Bâtiments de l'Académie" size 21 bold True color "#38bdf8"
                        for u in ACADEMY_UPGRADES_LIST:
                            $ u_done = u["id"] in active_academy_upgrades
                            frame:
                                background ("#064e3b88" if u_done else "#1e293bee") xfill True padding (12, 10)
                                hbox:
                                    spacing 12
                                    vbox:
                                        xsize 1200
                                        text u["name"] size 19 bold True color "#ffffff"
                                        text u["desc"] size 16 color "#cbd5e1"
                                    if u_done:
                                        text "✅ CONSTRUIT" color "#4ade80" bold True yalign 0.5
                                    else:
                                        textbutton ("Construire (%d$)" % u["cost"]) action Function(buy_academy_upgrade, u["id"]) text_size 17 yalign 0.5

                        text "🤝 Contrats Sponsors Hebdomadaires" size 21 bold True color "#fde047"
                        for sp in ACADEMY_SPONSORS_LIST:
                            $ signed = sp["id"] in active_sponsors
                            frame:
                                background ("#064e3b88" if signed else "#1e293bee") xfill True padding (12, 10)
                                hbox:
                                    spacing 12
                                    vbox:
                                        xsize 1200
                                        text sp["name"] size 19 bold True color "#ffffff"
                                        text sp["desc"] size 16 color "#cbd5e1"
                                        text ("Requis Prestige %d · +%d$/semaine" % (sp["reqPres"], sp["pay"])) size 15 color "#38bdf8"
                                    if signed:
                                        text "✅ ACTIF" color "#4ade80" bold True yalign 0.5
                                    else:
                                        textbutton "Signer Contrat" action Function(sign_sponsor, sp["id"]) text_size 17 yalign 0.5

                        text "⭐ Compétences Personnelles du Directeur" size 21 bold True color "#f472b6"
                        for p in PERSONAL_UPGRADES_LIST:
                            $ p_done = p["id"] in owned_personal_upgrades
                            frame:
                                background ("#064e3b88" if p_done else "#1e293bee") xfill True padding (12, 10)
                                hbox:
                                    spacing 12
                                    vbox:
                                        xsize 1200
                                        text p["name"] size 19 bold True color "#ffffff"
                                        text p["desc"] size 16 color "#cbd5e1"
                                    if p_done:
                                        text "✅ ACQUIS" color "#4ade80" bold True yalign 0.5
                                    else:
                                        textbutton ("Acquérir (%d$)" % p["cost"]) action Function(buy_personal_upgrade, p["id"]) text_size 17 yalign 0.5

            elif academy_tab == "ubuy":
                hbox:
                    spacing 16
                    text "Destinataire :" size 19 bold True color "#f8fafc" yalign 0.5
                    for g in stage_girls(["academy", "mother", "club"])[:8]:
                        textbutton g["name"] action SetVariable("active_girl_id", g["id"]) text_size 15 text_color ("#f472b6" if g["id"] == active_girl_id else "#cbd5e1")
                $ target_g = get_girl()
                if target_g:
                    text ("Cible actuelle : %s (Affection %d · Corruption %d · Naturisme %d)" % (target_g["name"], target_g["affection"], target_g["corruption"], target_g["naturism"])) size 18 color "#fde047"
                vbox:
                    spacing 10
                    for it in UBUY_ITEMS_LIST:
                        frame:
                            background "#1e293bee" xfill True padding (14, 12)
                            hbox:
                                spacing 14
                                vbox:
                                    xsize 1200
                                    text it["name"] size 20 bold True color "#ffffff"
                                    text it["desc"] size 17 color "#cbd5e1"
                                textbutton ("Offrir (%d$)" % it["cost"]) action Function(buy_ubuy_gift, active_girl_id, it["id"]) text_size 18

            elif academy_tab == "media":
                text "🎞 Élèves prêtes pour la Cérémonie de Diplôme & Visionneuse Vidéos" size 21 bold True color "#f472b6"
                viewport:
                    scrollbars "vertical" mousewheel True ysize 710
                    vbox:
                        spacing 8
                        for gid in girls_order:
                            $ g = girls_db[gid]
                            $ vids = get_girl_videos(gid)
                            frame:
                                background "#1e293bee" xfill True padding (12, 10)
                                hbox:
                                    spacing 12
                                    text g["name"] size 19 bold True color "#ffffff" xsize 250
                                    text stage_label(g["stage"]) size 16 color "#38bdf8" xsize 180
                                    text ("%d vidéo(s) locale(s)" % len(vids)) size 15 color "#94a3b8" xsize 740
                                    if vids:
                                        textbutton "▶ Lire Vidéo" action [SetVariable("active_video_path", vids[0]), Return("play_video")] text_size 16 text_color "#f472b6"
                                    if can_graduate(g):
                                        textbutton "🎓 Diplômer" action Function(graduate_girl, g["id"]) text_size 16 text_color "#4ade80"

screen classroom_screen():
    add "academy/bg/classroom.webp" fit "cover"
    use top_hud

    $ class_girls = stage_girls(["academy", "mother"])
    $ start_idx = classroom_page * 4
    $ page_girls = class_girls[start_idx:start_idx + 4]

    frame:
        xpos 36 ypos 142 xsize 1848 ysize 74
        background "#0f172ae6" padding (16, 10)
        hbox:
            spacing 14
            text "🏫 Salle de Classe" size 24 bold True color "#38bdf8" yalign 0.5
            text "Style :" size 18 color "#cbd5e1" yalign 0.5
            textbutton "💛 Bienveillant" action SetVariable("teaching_style", "kind") text_size 16 text_color ("#4ade80" if teaching_style == "kind" else "#94a3b8")
            textbutton "📏 Strict" action SetVariable("teaching_style", "strict") text_size 16 text_color ("#38bdf8" if teaching_style == "strict" else "#94a3b8")
            textbutton "🔥 Suggestif" action SetVariable("teaching_style", "suggestive") text_size 16 text_color ("#f472b6" if teaching_style == "suggestive" else "#94a3b8")
            textbutton "📚 Cours Magistral Collectif" action Return("run_group_lesson") text_size 17 text_color "#fde047"
            if start_idx > 0:
                textbutton "◀" action SetVariable("classroom_page", classroom_page - 1) text_size 18
            if start_idx + 4 < len(class_girls):
                textbutton "▶" action SetVariable("classroom_page", classroom_page + 1) text_size 18

    if not class_girls:
        frame:
            xalign 0.5 yalign 0.5 background "#0f172ae6" padding (28, 22)
            text "Aucune élève actuellement inscrite. Recrutez sur la Carte ou via Packs !" size 22 color "#f8fafc"
    else:
        hbox:
            xalign 0.5 ypos 228 spacing 26
            for g in page_girls:
                frame:
                    background "#0f172ad9" xsize 430 ysize 815 padding (14, 12)
                    vbox:
                        spacing 6 xalign 0.5
                        add Transform(get_girl_portrait(g["id"]), xysize=(370, 560), fit="contain") xalign 0.5
                        text g["name"] size 23 bold True color "#ffffff" xalign 0.5
                        text ("Notes %d · Aff %d · Cor %d · Nat %d" % (g["grades"], g["affection"], g["corruption"], g["naturism"])) size 16 color "#cbd5e1" xalign 0.5
                        hbox:
                            spacing 8 xalign 0.5
                            textbutton "📝 Examen" action [SetVariable("active_girl_id", g["id"]), Return("run_exam")] text_size 17 text_color "#38bdf8"
                            textbutton "💬 Parler" action [SetVariable("active_girl_id", g["id"]), Return("run_chat")] text_size 17 text_color "#f472b6"
                            if can_graduate(g):
                                textbutton "🎓 Diplômer" action Function(graduate_girl, g["id"]) text_size 17 text_color "#4ade80"

screen health_clinic_screen():
    add "academy/bg/conference_room.webp" fit "cover"
    use top_hud
    frame:
        xpos 40 ypos 145 xsize 1840 ysize 900 background "#0f172ae8" padding (22, 18)
        vbox:
            spacing 10
            text "🏥 Clinique, Contraception & Maternité" size 26 bold True color "#34d399"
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
                                textbutton "🩺 Bilan (80$)" action Function(run_health_check, gid) text_size 16
                                textbutton "💊 Contraception (60$)" action Function(toggle_contraception, gid) text_size 16

screen social_legal_screen():
    add "club/bg/crime_office.webp" fit "cover"
    use top_hud
    frame:
        xpos 40 ypos 145 xsize 1840 ysize 900 background "#0f172ae8" padding (22, 18)
        vbox:
            spacing 14
            text "⚖ Litiges Juridiques & Plaintes Clients" size 26 bold True color "#fbbf24"
            if not lawsuits_list:
                text "Aucun procès ni plainte en cours. La sécurité de votre Club protège vos activités !" size 18 color "#cbd5e1"
            for law in lawsuits_list:
                frame:
                    background "#1e293bee" xfill True padding (14, 12)
                    hbox:
                        spacing 14
                        text ("%s — Amende %d$ (Reste %d jours)" % (law["title"], law["fine"], law["daysLeft"])) size 19 color "#ffffff" xsize 900
                        textbutton ("Payer %d$" % law["fine"]) action Function(resolve_lawsuit, law["id"], "settle") text_size 17
                        textbutton "Classer (10 Connexions)" action Function(resolve_lawsuit, law["id"], "influence") text_size 17 text_color "#c084fc"

            text "⚡ Tensions & Conflits entre Filles" size 24 bold True color "#f472b6"
            if not conflicts_list:
                text "Bonne entente générale dans les loges et sur le campus." size 18 color "#cbd5e1"
            for cf in conflicts_list:
                frame:
                    background "#1e293bee" xfill True padding (14, 12)
                    hbox:
                        spacing 14
                        text cf["title"] size 19 color "#ffffff" xsize 900
                        textbutton "🕊 Médiation (Gratuit)" action Function(resolve_conflict, cf["id"], "mediate") text_size 17 text_color "#4ade80"
                        textbutton "🎁 Cadeau d'apaisement (150$)" action Function(resolve_conflict, cf["id"], "gift") text_size 17 text_color "#fde047"

screen ai_chat_picker_screen():
    add "academy/bg/office.webp" fit "cover"
    use top_hud
    frame:
        xpos 40 ypos 145 xsize 1840 ysize 900 background "#0f172ae8" padding (22, 18)
        vbox:
            spacing 12
            text "💬 Choisir une interlocutrice (Dialogue RP / IA locale)" size 26 bold True color "#f472b6"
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
                                text ("Affection %d · Corruption %d · Ouverture %d" % (g["affection"], g["corruption"], g["openness"])) size 16 color "#cbd5e1" xsize 620 yalign 0.5
                                textbutton "💬 Discuter" action [SetVariable("active_girl_id", gid), Return("run_chat")] text_size 18 yalign 0.5

screen packs_manager_screen():
    add "academy/bg/office.webp" fit "cover"
    use top_hud
    frame:
        xpos 40 ypos 145 xsize 1840 ysize 900 background "#0f172ae8" padding (22, 18)
        vbox:
            spacing 10
            hbox:
                spacing 20
                text "📦 Packs externes (Venus's Club Girlpacks & Corrupted Academy Mods)" size 25 bold True color "#38bdf8"
                textbutton "🔄 Rescanner maintenant" action Function(sync_girls_from_disk) text_size 18 text_color "#4ade80"
            text "Déposez vos Girlpacks Venus's Club dans 'girlpacks_club/' et vos Mods Corrupted Academy dans 'mods_academy/' (ou vos dossiers ~/Games/)." size 17 color "#cbd5e1"
            hbox:
                spacing 24
                frame:
                    background "#1e293bee" xsize 880 ysize 720 padding (14, 12)
                    vbox:
                        spacing 6
                        text ("🥂 Girlpacks Venus's Club (%d)" % len(ext_club_packs)) size 20 bold True color "#f472b6"
                        for p in ext_club_packs:
                            text ("• %s (%d vidéos) — %s" % (p["name"], p["videos"], p["source"])) size 16 color "#e2e8f0"
                frame:
                    background "#1e293bee" xsize 880 ysize 720 padding (14, 12)
                    vbox:
                        spacing 6
                        text ("🎓 Mods Corrupted Academy (%d)" % len(ext_academy_mods)) size 20 bold True color "#38bdf8"
                        for m in ext_academy_mods:
                            text ("• %s — %s" % (m["name"], m["source"])) size 16 color "#e2e8f0"

screen cheat_console_screen():
    add "academy/bg/office.webp" fit "cover"
    use top_hud
    frame:
        xalign 0.5 yalign 0.5 xsize 980 background "#0f172af2" padding (28, 24)
        vbox:
            spacing 12
            text "⚡ Console Test / Cheat Unifiée" size 26 bold True color "#f87171"
            hbox:
                spacing 10
                textbutton "+10 000 $" action SetVariable("money", money + 10000) text_size 18
                textbutton "+50 Connexions" action SetVariable("connections", connections + 50) text_size 18
                textbutton "+50 PA Nicole" action SetVariable("nicole_ap", nicole_ap + 50) text_size 18
                textbutton "PTA = 0%%" action SetVariable("pta_suspicion", 0) text_size 18
            hbox:
                spacing 10
                textbutton "+25 Prestige & Rép" action [SetVariable("academy_prestige", min(100, academy_prestige + 25)), SetVariable("club_rep", min(100, club_rep + 25))] text_size 18
                textbutton "Débloquer toutes les 26 Politiques" action Function(cheat_unlock_all_policies) text_size 18
                textbutton "Max Stats & Énergie" action Function(cheat_max_all_girls) text_size 18
            textbutton "Fermer" action [SetVariable("current_screen_name", "city_map_screen"), Return()] text_size 18

init python:
    def cheat_unlock_all_policies():
        global last_event_msg
        for p in CLUB_POLICIES_LIST:
            if p["id"] not in unlocked_policies:
                unlocked_policies.append(p["id"])
        spawn_booth_clients()
        last_event_msg = "⚡ Les 26 Politiques du Club sont toutes débloquées !"

    def cheat_max_all_girls():
        global last_event_msg
        for g in girls_db.values():
            g["affection"] = 95
            g["corruption"] = 95
            g["naturism"] = 95
            g["obedience"] = 95
            g["grades"] = 95
            g["openness"] = 95
            g["energy"] = 100
        last_event_msg = "⚡ Toutes les filles sont à 95+ stats et 100%% énergie !"
