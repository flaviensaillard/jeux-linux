default club_pick_id = ""
default club_recruit_tab = "street"
default nicole_date_type = "bar"

screen club_nav_bar():
    frame:
        xpos 36 ypos 142 xsize 1848 ysize 56
        background "#2e1065ee" padding (10, 8)
        hbox:
            spacing 6
            text "VENUS'S CLUB" size 19 bold True color "#f472b6" yalign 0.5
            textbutton "Cabines" action [Function(spawn_booth_clients), SetVariable("current_screen_name", "club_booths_screen"), Return()] text_size 15
            textbutton "Salon" action [SetVariable("current_screen_name", "club_lounge_screen"), Return()] text_size 15
            textbutton "Recrutement" action [SetVariable("current_screen_name", "club_recruitment_screen"), Return()] text_size 15
            textbutton "Vidéos" action [SetVariable("current_screen_name", "club_videos_screen"), Return()] text_size 15
            textbutton "Politiques (26)" action [SetVariable("current_screen_name", "club_policies_screen"), Return()] text_size 15
            textbutton "Travaux (16)" action [SetVariable("current_screen_name", "club_improvements_screen"), Return()] text_size 15
            textbutton "Planning" action [SetVariable("current_screen_name", "club_planning_screen"), Return()] text_size 15
            textbutton "Garde-Robe" action [SetVariable("current_screen_name", "club_wardrobe_screen"), Return()] text_size 15
            textbutton "Nicole & Dates" action [SetVariable("current_screen_name", "club_nicole_screen"), Return()] text_size 15
            textbutton "Crime & Broker" action [SetVariable("current_screen_name", "club_crime_screen"), Return()] text_size 15

screen club_hub_screen():
    add "club/bg/main_club.webp" fit "cover"
    use top_hud
    use club_nav_bar

    $ club_roster = stage_girls(["club"])
    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae6" padding (20, 16)
        hbox:
            spacing 24
            vbox:
                spacing 10 xsize 430
                if "nicole_aniston" in girls_db:
                    add Transform(get_girl_portrait("nicole_aniston", "club"), xysize=(380, 470), fit="contain") xalign 0.5
                text "Nicole Aniston — Co-gérante" size 21 bold True color "#f472b6" xalign 0.5
                text ("Aff %d · Ouv %d · PA %d" % (nicole_affection, nicole_openness, nicole_ap)) size 17 color "#cbd5e1" xalign 0.5
                text ("Cabines : %d · Politiques : %d/26 · Placements : %d$" % (2 + club_improvements.get("new_booths", 0), len(unlocked_policies), club_investments)) size 15 color "#e2e8f0" xalign 0.5
                textbutton "Bureau de Nicole & Dates" action [SetVariable("current_screen_name", "club_nicole_screen"), Return()] text_size 17 xalign 0.5
            vbox:
                spacing 10 xsize 1340
                text ("Équipe actuelle du Venus's Club (%d)" % len(club_roster)) size 23 bold True color "#f8fafc"
                viewport:
                    scrollbars "vertical" mousewheel True ysize 720
                    vbox:
                        spacing 8
                        for g in club_roster:
                            frame:
                                background "#1e293bee" xfill True padding (12, 10)
                                hbox:
                                    spacing 14
                                    add Transform(get_girl_portrait(g["id"], "club"), xysize=(90, 90), fit="contain")
                                    vbox:
                                        spacing 3 xsize 860
                                        text (g["name"] + (" · [" + g["costume"] + "]" if g.get("costume") else "")) size 19 bold True color "#ffffff"
                                        text ("Énergie %d%% · Ouv %d · Poste : %s · Créneau Matin:%s / Soir:%s / Nuit:%s" % (g["energy"], g["openness"], g["backOfficeRole"], g["schedule"]["morning"], g["schedule"]["evening"], g["schedule"]["night"])) size 14 color "#cbd5e1"
                                        text ("Danse %d · Pose %d · Prélim %d · Oral %d · Sexe %d · Groupe %d" % (g["dancing"], g["posing"], g["foreplay"], g["oral"], g["sex"], g["group"])) size 15 color "#f472b6"
                                    vbox:
                                        spacing 4 yalign 0.5
                                        textbutton "Parler" action [SetVariable("active_girl_id", g["id"]), Return("run_chat")] text_size 15
                                        textbutton "Cabines" action [Function(spawn_booth_clients), SetVariable("current_screen_name", "club_booths_screen"), Return()] text_size 15 text_color "#f472b6"

screen club_booths_screen():
    add "club/bg/booth_area.webp" fit "cover"
    use top_hud
    use club_nav_bar

    $ club_roster = stage_girls(["club"])
    if not club_pick_id and club_roster:
        $ club_pick_id = club_roster[0]["id"]

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 10
            hbox:
                spacing 12
                text "Cabines du Club — Service en Direct" size 23 bold True color "#f472b6"
                textbutton "Nouveaux Clients" action Function(spawn_booth_clients) text_size 16
            hbox:
                spacing 8
                text "Fille :" size 16 color "#cbd5e1" yalign 0.5
                for g in club_roster:
                    textbutton ("%s (%d%%⚡|Ouv %d)" % (g["name"], g["energy"], g["openness"])) action SetVariable("club_pick_id", g["id"]) text_size 14 text_color ("#f472b6" if g["id"] == club_pick_id else "#94a3b8")

            viewport:
                scrollbars "vertical" mousewheel True ysize 680
                vbox:
                    spacing 10
                    for b_idx in sorted(booth_clients.keys()):
                        $ cl = booth_clients[b_idx]
                        frame:
                            background "#1e293bee" xfill True padding (14, 12)
                            hbox:
                                spacing 14
                                vbox:
                                    xsize 980 spacing 4
                                    text ("Cabine #%d — Client %s | Acte : %s (Compétence : %s)" % (b_idx, cl["type"], cl["act"], cl["skill"])) size 19 bold True color "#ffffff"
                                    text ("Base %d$ · Bonheur client : %d%% · Réputation +%d" % (cl["pay"], cl["happiness"], cl["repGain"])) size 15 color "#4ade80"
                                    if cl.get("helpType"):
                                        $ hstatus = "OK · Servi" if cl.get("helpResolved") else ("(!) Demande : " + cl["helpType"])
                                        text ("Service Annexe : " + hstatus) size 15 color ("#4ade80" if cl.get("helpResolved") else "#fbbf24")
                                vbox:
                                    spacing 6 yalign 0.5
                                    if cl.get("helpType") and not cl.get("helpResolved"):
                                        textbutton ("Servir (" + cl["helpType"] + " +55$)") action Function(resolve_booth_help, b_idx) text_size 15 text_color "#fbbf24"
                                    if club_pick_id:
                                        textbutton "💃 Assigner en Cabine" action Function(start_booth_service, b_idx, club_pick_id) text_size 16 text_color "#f472b6"

    if pending_finisher_booth != -1 and pending_finisher_booth in booth_clients:
        $ fcl = booth_clients[pending_finisher_booth]
        $ fg = get_girl(fcl.get("assigned_gid"))
        frame:
            xalign 0.5 yalign 0.5 xsize 900 background "#1e1b4bf5" padding (28, 22)
            vbox:
                spacing 10
                text ("Finisher — Cabine #%d (%s)" % (pending_finisher_booth, fg["name"] if fg else "")) size 23 bold True color "#f472b6"
                text ("Prestation : %s. Choisissez la conclusion (+30%% pourboire) :" % fcl["act"]) size 16 color "#e2e8f0"
                for fin in available_finishers():
                    $ ok_f, rsn = girl_consents_to_act(fg, fin["id"]) if (fg and fin["id"] != "none_finish") else (True, "")
                    if ok_f:
                        textbutton ("OK · " + fin["name"] + (" ((!) Risque grossesse)" if fin["id"] in ("creampie", "group_finish") and fg and not fg["contraception"] else "")) action Function(complete_booth_service, pending_finisher_booth, fin["id"]) text_size 17 text_color "#4ade80"
                    else:
                        text ("Verrou · %s — %s" % (fin["name"], rsn)) size 15 color "#94a3b8"
                textbutton "Annuler" action SetVariable("pending_finisher_booth", -1) text_size 15

screen club_lounge_screen():
    add "club/bg/main_club.webp" fit "cover"
    use top_hud
    use club_nav_bar

    $ club_roster = stage_girls(["club"])
    $ max_l = club_improvements.get("lounge", 0) + club_improvements.get("personal_study", 0)
    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 10
            text ("Salon Privé (Lounge) — Leçons du jour : %d / %d" % (lounge_lessons_today, max_l)) size 23 bold True color "#38bdf8"
            if max_l == 0:
                text "Construisez « Salon Privé (Lounge) » dans Travaux (750$) pour entraîner vos recrues sur les 6 compétences !" size 18 color "#fbbf24"
            viewport:
                scrollbars "vertical" mousewheel True ysize 710
                vbox:
                    spacing 8
                    for g in club_roster:
                        frame:
                            background "#1e293bee" xfill True padding (12, 10)
                            vbox:
                                spacing 6
                                text ("%s (Ouv %d) — Dan %d · Pos %d · Pré %d · Ora %d · Sex %d · Grp %d" % (g["name"], g["openness"], g["dancing"], g["posing"], g["foreplay"], g["oral"], g["sex"], g["group"])) size 18 bold True color "#ffffff"
                                hbox:
                                    spacing 8
                                    for sk, slab in [("dancing", "+10 Danse"), ("posing", "+10 Pose"), ("foreplay", "+10 Prélim"), ("oral", "+10 Oral"), ("sex", "+10 Sexe"), ("group", "+10 Groupe")]:
                                        textbutton slab action Function(train_club_girl_lounge, g["id"], sk) text_size 15 text_color "#4ade80"

screen club_recruitment_screen():
    add "club/bg/office.webp" fit "cover"
    use top_hud
    use club_nav_bar

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 10
            hbox:
                spacing 12
                text "Recrutement du Club — 3 modes" size 24 bold True color "#f472b6"
                textbutton "Recrues disponibles" action SetVariable("club_recruit_tab", "street") text_size 17
                textbutton "Mode Mystère" action SetVariable("club_recruit_tab", "mystery") text_size 17
                textbutton "Loterie GirlPacks (250$)" action SetVariable("club_recruit_tab", "lottery") text_size 17

            if club_recruit_tab == "street":
                $ cands = stage_girls(["street"])
                viewport:
                    scrollbars "vertical" mousewheel True ysize 710
                    vbox:
                        spacing 8
                        for g in cands:
                            frame:
                                background "#1e293bee" xfill True padding (12, 10)
                                hbox:
                                    spacing 14
                                    add Transform(get_girl_portrait(g["id"]), xysize=(90, 90), fit="contain")
                                    vbox:
                                        xsize 1050
                                        text g["name"] size 20 bold True color "#ffffff"
                                        text g["bio"] size 16 color "#cbd5e1"
                                    textbutton "Embaucher au Club (450$)" action Function(recruit_girl, g["id"], "club", 450) text_size 16 text_color "#f472b6"

            elif club_recruit_tab == "mystery":
                text "Recrutement à l'aveugle : profil brouillé à tarif réduit (300$)." size 18 color "#cbd5e1"
                textbutton "🎲 Tirer un dossier Mystère (300$)" action Function(mystery_recruit_action) text_size 20 text_color "#fde047"

            elif club_recruit_tab == "lottery":
                text "Loterie du Club : tentez de recruter immédiatement une candidate ou de gagner Connexions/Influence (250$)." size 18 color "#cbd5e1"
                textbutton "Lancer la Loterie (250$)" action Function(lottery_recruit_action) text_size 20 text_color "#f472b6"


screen club_videos_screen():
    add "club/bg/booth_area.webp" fit "cover"
    use top_hud
    use club_nav_bar

    $ video_girls = [g for g in girls_db.values() if int(g.get("age", 0)) >= 18 and g.get("ext_video_dir")]
    $ video_girls.sort(key=lambda g: g.get("name", "").lower())
    if not club_video_pick_id and video_girls:
        $ club_video_pick_id = video_girls[0]["id"]
        $ club_video_page = 0
    $ selected_video_girl = get_girl(club_video_pick_id)
    $ selected_videos = get_girl_videos(club_video_pick_id) if selected_video_girl else []
    $ video_page_count = max(1, (len(selected_videos) + 39) // 40)

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 12
            hbox:
                spacing 12
                text "Vidéos des GirlPacks — Lecture Ren'Py" size 23 bold True color "#f472b6"
                textbutton "Actualiser" action [Function(refresh_club_video_cache), SetVariable("club_video_page", 0)] text_size 15
            hbox:
                spacing 8
                text "Pack :" size 16 color "#cbd5e1" yalign 0.5
                for vg in video_girls:
                    textbutton vg["name"] action [SetVariable("club_video_pick_id", vg["id"]), SetVariable("club_video_page", 0)] text_size 14 text_color ("#f472b6" if vg["id"] == club_video_pick_id else "#94a3b8")
            if not video_girls:
                text "Aucun dossier vidéo de GirlPack trouvé. Les profils et fichiers locaux seront détectés au lancement." size 18 color "#fbbf24"
            elif not selected_videos:
                text ("Aucune vidéo trouvée pour %s." % selected_video_girl["name"]) size 18 color "#fbbf24"
            else:
                hbox:
                    spacing 10
                    text ("%s — %d vidéos (page %d/%d)" % (selected_video_girl["name"], len(selected_videos), club_video_page + 1, video_page_count)) size 18 bold True color "#ffffff" yalign 0.5
                    if club_video_page > 0:
                        textbutton "← Précédent" action SetVariable("club_video_page", club_video_page - 1) text_size 15
                    if club_video_page + 1 < video_page_count:
                        textbutton "Suivant →" action SetVariable("club_video_page", club_video_page + 1) text_size 15
                viewport:
                    scrollbars "vertical" mousewheel True ysize 630
                    vbox:
                        spacing 6
                        for video_path in selected_videos[club_video_page * 40:(club_video_page + 1) * 40]:
                            frame:
                                background "#1e293bee" xfill True padding (10, 7)
                                hbox:
                                    spacing 10
                                    text os.path.basename(video_path) size 15 color "#e2e8f0" xsize 1420 yalign 0.5
                                    textbutton "▶ Lire" action [SetVariable("active_girl_id", selected_video_girl["id"]), SetVariable("active_video_path", video_path), Return("play_video")] text_size 16 text_color "#4ade80"


screen club_policies_screen():
    add "club/bg/office.webp" fit "cover"
    use top_hud
    use club_nav_bar

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 10
            hbox:
                spacing 10
                text ("Les 26 Politiques du Club (%d/26)" % len(unlocked_policies)) size 23 bold True color "#f472b6"
                for cid, clab in [("all", "Toutes"), ("dance", "Danse"), ("pose", "Pose"), ("foreplay", "Préliminaires"), ("oral", "Oral"), ("sex", "Sexe"), ("group", "Groupe"), ("finisher", "Finishers")]:
                    textbutton clab action SetVariable("policy_filter_cat", cid) text_size 15 text_color ("#fde047" if policy_filter_cat == cid else "#cbd5e1")
            viewport:
                scrollbars "vertical" mousewheel True ysize 715
                vbox:
                    spacing 8
                    for pol in CLUB_POLICIES_LIST:
                        if policy_filter_cat == "all" or pol["cat"] == policy_filter_cat:
                            $ active = pol["id"] in unlocked_policies
                            frame:
                                background ("#064e3b88" if active else "#1e293bee") xfill True padding (12, 10)
                                hbox:
                                    spacing 14
                                    vbox:
                                        xsize 1280
                                        text ("%s (%s)" % (pol["name"], pol["cat"].upper())) size 18 bold True color "#ffffff"
                                        text ("%s (Ouverture min : %d · Compétence : %s)" % (pol["desc"], pol["minOpen"], pol["skill"])) size 15 color "#cbd5e1"
                                    if active:
                                        text "OK · ACTIVE" color "#4ade80" bold True yalign 0.5
                                    else:
                                        textbutton ("Débloquer (%d$)" % pol["cost"]) action Function(buy_policy, pol["id"]) text_size 16 yalign 0.5

screen club_improvements_screen():
    add "club/bg/office.webp" fit "cover"
    use top_hud
    use club_nav_bar

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 10
            text "Travaux & 16 Améliorations du Venus's Club" size 23 bold True color "#38bdf8"
            viewport:
                scrollbars "vertical" mousewheel True ysize 735
                vbox:
                    spacing 8
                    for imp in CLUB_IMPROVEMENTS_LIST:
                        $ lvl = club_improvements.get(imp["id"], 0)
                        $ maxed = lvl >= imp["max"]
                        frame:
                            background ("#064e3b88" if maxed else "#1e293bee") xfill True padding (12, 10)
                            hbox:
                                spacing 14
                                vbox:
                                    xsize 1260
                                    text ("%s (Niveau %d / %d)" % (imp["name"], lvl, imp["max"])) size 19 bold True color "#ffffff"
                                    text imp["effect"] size 15 color "#cbd5e1"
                                    if not maxed:
                                        text ("Prochain palier : %s" % imp["subs"][lvl]) size 14 color "#fde047"
                                if maxed:
                                    text "OK · MAX" color "#4ade80" bold True yalign 0.5
                                else:
                                    textbutton ("Construire (%d$)" % imp["prices"][lvl]) action Function(buy_club_improvement, imp["id"]) text_size 16 yalign 0.5

screen club_planning_screen():
    add "club/bg/back_office.webp" fit "cover"
    use top_hud
    use club_nav_bar

    $ club_roster = stage_girls(["club"])
    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 10
            text "Planning (Matin / Soir / Nuit) & 7 Postes Back-Office" size 23 bold True color "#c084fc"
            viewport:
                scrollbars "vertical" mousewheel True ysize 730
                vbox:
                    spacing 10
                    for g in club_roster:
                        frame:
                            background "#1e293bee" xfill True padding (12, 10)
                            vbox:
                                spacing 5
                                text ("%s — Énergie %d%% — Poste BO : %s" % (g["name"], g["energy"], g["backOfficeRole"])) size 18 bold True color "#ffffff"
                                hbox:
                                    spacing 6
                                    text "Back-Office :" size 14 color "#94a3b8" yalign 0.5
                                    for r in BACKOFFICE_ROLES:
                                        textbutton r["name"] action Function(set_girl_bo_role, g["id"], r["id"]) text_size 14 text_color ("#4ade80" if g["backOfficeRole"] == r["id"] else "#cbd5e1")
                                hbox:
                                    spacing 12
                                    for slot, slabel in [("morning", "Matin"), ("evening", "Soir"), ("night", "Nuit")]:
                                        textbutton ("%s : %s" % (slabel, g["schedule"][slot])) action Function(toggle_schedule_slot, g["id"], slot) text_size 14 text_color "#fde047"

screen club_wardrobe_screen():
    add "club/bg/office.webp" fit "cover"
    use top_hud
    use club_nav_bar

    $ club_roster = stage_girls(["club"])
    if not club_pick_id and club_roster:
        $ club_pick_id = club_roster[0]["id"]

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        vbox:
            spacing 10
            text ("Garde-Robe (9 Costumes x 3 Paliers) — Niveau Garde-Robe : %d/3" % club_improvements.get("wardrobe", 0)) size 23 bold True color "#f472b6"
            hbox:
                spacing 10
                text "Équiper sur :" size 16 color "#cbd5e1" yalign 0.5
                for g in club_roster:
                    textbutton g["name"] action SetVariable("club_pick_id", g["id"]) text_size 15 text_color ("#f472b6" if g["id"] == club_pick_id else "#94a3b8")
            viewport:
                scrollbars "vertical" mousewheel True ysize 680
                vbox:
                    spacing 8
                    for cos in CLUB_COSTUMES_LIST:
                        $ tier = owned_costumes.get(cos["id"], 0)
                        $ fg = get_girl(club_pick_id)
                        $ eq = fg and fg.get("costume") == cos["id"]
                        frame:
                            background ("#064e3b88" if eq else "#1e293bee") xfill True padding (12, 10)
                            hbox:
                                spacing 12
                                vbox:
                                    xsize 1120
                                    text ("%s — Palier %d/3 (%s)" % (cos["name"], tier, " / ".join(cos["subs"]))) size 18 bold True color "#ffffff"
                                    text cos["bonus"] size 15 color "#4ade80"
                                if tier < 3:
                                    textbutton ("Débloquer Palier %d (%d$)" % (tier + 1, cos["costs"][tier])) action Function(buy_costume_tier, cos["id"]) text_size 15
                                if tier > 0 and club_pick_id:
                                    textbutton ("Retirer" if eq else "Équiper") action Function(equip_costume, club_pick_id, cos["id"]) text_size 15 text_color ("#fde047" if eq else "#38bdf8")

screen club_nicole_screen():
    add "club/bg/office.webp" fit "cover"
    use top_hud
    use club_nav_bar

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        hbox:
            spacing 20
            vbox:
                spacing 8 xsize 920
                text ("Missions du Club & Déblocages PA de Nicole (PA : %d)" % nicole_ap) size 21 bold True color "#f472b6"
                viewport:
                    scrollbars "vertical" mousewheel True ysize 735
                    vbox:
                        spacing 8
                        for m in NICOLE_MISSIONS_LIST:
                            $ done = m["id"] in claimed_missions
                            frame:
                                background ("#064e3b88" if done else "#1e293bee") xfill True padding (10, 8)
                                hbox:
                                    spacing 10
                                    vbox:
                                        xsize 640
                                        text m["name"] size 17 bold True color "#ffffff"
                                        text ("+%d$ & +%d PA" % (m["rewardMoney"], m["rewardAP"])) size 14 color "#cbd5e1"
                                    if done:
                                        text "OK · REÇU" color "#4ade80" bold True
                                    else:
                                        textbutton "Réclamer" action Function(claim_nicole_mission, m["id"]) text_size 15

                        text "Déblocages Compétences, Dates & Tenues de Nicole :" size 18 bold True color "#fde047"
                        for it in NICOLE_UNLOCKS_LIST:
                            $ cur = nicole_unlocks.get(it["id"], 0)
                            $ mx = cur >= it["max"]
                            frame:
                                background ("#064e3b88" if mx else "#1e293bee") xfill True padding (10, 8)
                                hbox:
                                    spacing 10
                                    vbox:
                                        xsize 640
                                        text ("%s (%d/%d)" % (it["name"], cur, it["max"])) size 16 bold True color "#ffffff"
                                        text it["desc"] size 14 color "#cbd5e1"
                                    if mx:
                                        text "OK · MAX" color "#4ade80" bold True
                                    else:
                                        textbutton ("Débloquer (%d PA)" % it["costs"][cur]) action Function(buy_nicole_unlock, it["id"]) text_size 15
            vbox:
                spacing 10 xsize 860
                text "Mini-Jeux Rendez-vous (Dates) avec Nicole" size 21 bold True color "#f472b6"
                text ("Affection %d · Ouverture %d" % (nicole_affection, nicole_openness)) size 17 color "#cbd5e1"
                textbutton "Date au Café / Bar (Disponible)" action [SetVariable("nicole_date_type", "bar"), Return("run_nicole_date")] text_size 17 text_color "#4ade80"
                if nicole_unlocks.get("nic_date_tennis", 0) > 0:
                    textbutton "Date Match de Tennis" action [SetVariable("nicole_date_type", "tennis"), Return("run_nicole_date")] text_size 17 text_color "#4ade80"
                else:
                    text "Verrou · Date Tennis (30 PA à gauche)" size 16 color "#94a3b8"
                if nicole_unlocks.get("nic_date_baseball", 0) > 0:
                    textbutton "Date Baseball / Sport" action [SetVariable("nicole_date_type", "baseball"), Return("run_nicole_date")] text_size 17 text_color "#4ade80"
                else:
                    text "Verrou · Date Baseball (45 PA à gauche)" size 16 color "#94a3b8"

                text "Boutique Coach Personnel (Bonus de Dates)" size 20 bold True color "#38bdf8"
                for p in PERSONAL_DATE_IMPS:
                    $ pdone = p["id"] in owned_personal_date_imps
                    frame:
                        background ("#064e3b88" if pdone else "#1e293bee") xfill True padding (10, 8)
                        hbox:
                            spacing 10
                            vbox:
                                xsize 580
                                text p["name"] size 17 bold True color "#ffffff"
                                text p["desc"] size 14 color "#cbd5e1"
                            if pdone:
                                text "OK · ACQUIS" color "#4ade80" bold True
                            else:
                                textbutton ("Acheter (%d$)" % p["cost"]) action Function(buy_personal_date_imp, p["id"]) text_size 15

screen club_crime_screen():
    add "club/bg/powerbroker.webp" fit "cover"
    use top_hud
    use club_nav_bar

    frame:
        xpos 36 ypos 210 xsize 1848 ysize 840 background "#0f172ae8" padding (20, 16)
        hbox:
            spacing 24
            vbox:
                spacing 8 xsize 1120
                text "Crime Services (10 Services)" size 22 bold True color "#f87171"
                viewport:
                    scrollbars "vertical" mousewheel True ysize 735
                    vbox:
                        spacing 8
                        for srv in CRIME_SERVICES_LIST:
                            $ active = srv["id"] in active_crime_services
                            frame:
                                background ("#064e3b88" if active else "#1e293bee") xfill True padding (10, 8)
                                hbox:
                                    spacing 12
                                    vbox:
                                        xsize 820
                                        text srv["name"] size 18 bold True color "#ffffff"
                                        text ("%s (Frais : %d$/jour)" % (srv["desc"], srv["fee"])) size 14 color "#cbd5e1"
                                    if active:
                                        text "OK · ACTIF" color "#4ade80" bold True yalign 0.5
                                    else:
                                        textbutton ("Activer (%d$)" % srv["cost"]) action Function(buy_crime_service, srv["id"]) text_size 15 yalign 0.5
            vbox:
                spacing 12 xsize 640
                frame:
                    background "#1e293bee" xfill True padding (16, 14)
                    vbox:
                        spacing 10
                        text "Power Broker & Placements" size 22 bold True color "#c084fc"
                        text ("Rép %d · Influence %d · Connexions %d · Placements %d$" % (club_rep, influence, connections, club_investments)) size 16 color "#e2e8f0"
                        if club_improvements.get("broker", 0) == 0:
                            text "Débloquez « Réseau Power Broker » dans Travaux (1500$) !" size 16 color "#fbbf24"
                        else:
                            textbutton "Convertir 10 Réputation -> +12 Connexions" action Function(power_broker_action, "rep_to_con") text_size 16 text_color "#c084fc"
                            textbutton "Convertir 10 Influence -> +450$" action Function(power_broker_action, "inf_to_cash") text_size 16 text_color "#4ade80"
                            textbutton "Investir 1000$ (+8%%/jour)" action Function(power_broker_action, "invest_1000") text_size 16
                            textbutton "Retirer 1000$" action Function(power_broker_action, "withdraw_1000") text_size 16

init python:
    def toggle_schedule_slot(gid, slot):
        g = get_girl(gid)
        if not g:
            return
        opts = ["work", "back_office", "rest"]
        cur = g["schedule"].get(slot, "work")
        g["schedule"][slot] = opts[(opts.index(cur) + 1) % len(opts)]

    def set_girl_bo_role(gid, role_id):
        global last_event_msg
        g = get_girl(gid)
        if g:
            g["backOfficeRole"] = role_id
            last_event_msg = "%s affectée au poste : %s." % (g["name"], role_id)

    def mystery_recruit_action():
        global money, last_event_msg
        if money < 300:
            last_event_msg = "300$ requis."
            return
        pool = stage_girls(["street"])
        if not pool:
            last_event_msg = "Plus aucune candidate disponible !"
            return
        g = random.choice(pool)
        money -= 300
        g["stage"] = "club"
        g["energy"] = 100
        last_event_msg = "Surprise ! %s vient d'être recrutée au Club !" % g["name"]

    def lottery_recruit_action():
        global money, connections, influence, last_event_msg
        if money < 250:
            last_event_msg = "250$ requis."
            return
        money -= 250
        pool = stage_girls(["street"])
        if pool and random.random() < 0.65:
            g = random.choice(pool)
            g["stage"] = "club"
            g["energy"] = 100
            last_event_msg = "JACKPOT Loterie ! %s rejoint le Venus's Club !" % g["name"]
        else:
            connections += 8
            influence += 5
            last_event_msg = "Loterie : +8 Connexions & +5 Influence gagnées !"
