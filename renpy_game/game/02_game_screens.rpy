## HUD supérieur permanent pendant les écrans de jeu
screen player_hud(active_tab="map"):
    zorder 50
    frame:
        xfill True
        ysize 72
        background Solid("#070b14e8")
        padding (20, 10)
        hbox:
            xfill True
            yalign 0.5
            hbox:
                spacing 18
                yalign 0.5
                text "Jour [day] · [PHASES[phase_idx]]" size 22 bold True color "#f8fafc"
                text "[money]$" size 22 bold True color "#34d399"
                text "PTA [prestige]" size 20 bold True color "#38bdf8"
                text "Rép [reputation]" size 20 bold True color "#fb7185"

            hbox:
                xalign 1.0
                spacing 6
                yalign 0.5
                textbutton "🗺 Carte" action [SetVariable("current_screen_name", "city_map_screen"), Return()] style ("game_pill" if active_tab != "map" else "button") text_size 17
                textbutton "🎓 Bureau" action [SetVariable("current_screen_name", "academy_office_screen"), Return()] style ("game_pill" if active_tab != "academy" else "button") text_size 17
                textbutton "🏫 Classe" action [SetVariable("current_screen_name", "classroom_screen"), Return()] style ("game_pill" if active_tab != "classroom" else "button") text_size 17
                textbutton "🥂 Club" action [SetVariable("current_screen_name", "club_hub_screen"), Return()] style ("game_pill" if active_tab != "club" else "button") text_size 17
                textbutton "🔥 Cabines" action [SetVariable("current_screen_name", "club_booths_screen"), Return()] style ("game_pill" if active_tab != "booths" else "button") text_size 17
                textbutton "🏥 Santé" action [SetVariable("current_screen_name", "health_clinic_screen"), Return()] style ("game_pill" if active_tab != "health" else "button") text_size 17
                textbutton "⚖ Litiges" action [SetVariable("current_screen_name", "social_legal_screen"), Return()] style ("game_pill" if active_tab != "legal" else "button") text_size 17
                textbutton "💬 Parler" action [SetVariable("current_screen_name", "ai_chat_picker_screen"), Return()] style ("game_pill" if active_tab != "chat" else "button") text_size 17
                textbutton "📦 Packs" action [SetVariable("current_screen_name", "packs_manager_screen"), Return()] style ("game_pill" if active_tab != "packs" else "button") text_size 17
                textbutton "⏭ Phase" action [Function(advance_phase_step), If(pending_birth_girl_id, true=Jump("vn_birth_choice"))] style "game_pill" text_size 17
                textbutton "⚡ Cheat" action Show("cheat_console_screen") style "game_pill" text_size 17

## 1. CARTE DE LA VILLE INTERACTIVE (avec vraies icônes visibles)
screen city_map_screen():
    tag game_screen
    add Solid("#050811")
    add "academy/bg/city_map.webp" xsize 1920 ysize 1080 fit "cover"
    use player_hud("map")

    ## Boutons icônes visibles et cliquables sur la carte
    for loc in CITY_LOCS:
        button:
            xpos loc["px"]
            ypos loc["py"]
            xanchor 0.5
            yanchor 0.5
            background Solid("#090d16d9")
            hover_background Solid("#0284c7f0")
            padding (16, 10)
            hovered SetVariable("hovered_tip", loc["name"] + " — " + loc["desc"])
            unhovered SetVariable("hovered_tip", "Clique sur un lieu pour explorer ou entrer au Club.")
            action [SetVariable("current_loc_id", loc["id"]), Jump("vn_explore_location")]
            hbox:
                spacing 10
                yalign 0.5
                frame:
                    background Solid(loc["color"])
                    xsize 18
                    ysize 18
                    padding (0, 0)
                text loc["name"] size 22 bold True color "#ffffff"

    ## Entrée directe Salle de Classe sur la carte
    button:
        xpos 1610
        ypos 650
        xanchor 0.5
        yanchor 0.5
        background Solid("#0369a1e8")
        hover_background Solid("#0284c7f5")
        padding (18, 10)
        hovered SetVariable("hovered_tip", "Salle de Classe — Faire cours et passer les examens privés.")
        action [SetVariable("current_screen_name", "classroom_screen"), Return()]
        text "🏫 Salle de Classe (Cours)" size 20 bold True color "#ffffff"

    ## Entrée directe Venus's Club sur la carte
    button:
        xpos 1360
        ypos 760
        xanchor 0.5
        yanchor 0.5
        background Solid("#881337e8")
        hover_background Solid("#e11d48f5")
        padding (20, 12)
        hovered SetVariable("hovered_tip", "Venus's Club — Gérer les cabines, recruter et parler avec Nicole.")
        action [SetVariable("current_screen_name", "club_hub_screen"), Return()]
        hbox:
            spacing 12
            yalign 0.5
            add "club/ui/logo.webp" ysize 44 fit "contain"
            text "Entrer au Venus's Club" size 22 bold True color "#ffffff"

    ## Info-bulle en bas
    frame:
        xalign 0.5
        ypos 965
        xsize 1100
        background Solid("#070b14e6")
        padding (24, 12)
        text "[hovered_tip]" xalign 0.5 size 22 color "#e2e8f0"

## 2. BUREAU DU PRINCIPAL (CORRUPTED ACADEMY)
screen academy_office_screen():
    tag game_screen
    add Solid("#050811")
    add "academy/bg/office.webp" xsize 1920 ysize 1080 fit "cover"
    add Solid("#05081199")
    use player_hud("academy")

    ## Dock d'icônes PC d'origine à gauche
    frame:
        xpos 40
        ypos 100
        xsize 360
        ysize 920
        background Solid("#090d16e6")
        padding (20, 20)
        vbox:
            spacing 16
            text "BUREAU DU PRINCIPAL" size 24 bold True color "#38bdf8"
            text "Sélectionne une élève à droite pour un Examen VN ou une Cérémonie." size 18 color "#cbd5e1"
            null height 8

            button:
                xfill True
                action [SetVariable("current_screen_name", "classroom_screen"), Return()]
                hbox:
                    spacing 12
                    add "academy/icons/pc_class_assignment.webp" xsize 48 ysize 48
                    text "Aller en Classe (Cours)" yalign 0.5 size 20 bold True

            button:
                xfill True
                action [SetVariable("current_screen_name", "academy_office_screen"), Return()]
                hbox:
                    spacing 12
                    add "academy/icons/pc_student.webp" xsize 48 ysize 48
                    text "Élèves & Mères" yalign 0.5 size 20 bold True

            button:
                xfill True
                action Jump("vn_graduation_list")
                hbox:
                    spacing 12
                    add "academy/icons/pc_management_menu.webp" xsize 48 ysize 48
                    text "Cérémonie Diplômes" yalign 0.5 size 20 bold True

            button:
                xfill True
                action Jump("vn_studio_shoot")
                hbox:
                    spacing 12
                    add "academy/icons/pc_sponsors.webp" xsize 48 ysize 48
                    text "Studio & Sponsors" yalign 0.5 size 20 bold True

            button:
                xfill True
                action [SetVariable("current_screen_name", "health_clinic_screen"), Return()]
                hbox:
                    spacing 12
                    add "academy/icons/pc_player_stats.webp" xsize 48 ysize 48
                    text "Infirmerie & Congés" yalign 0.5 size 20 bold True

            button:
                xfill True
                action [SetVariable("current_screen_name", "packs_manager_screen"), Return()]
                hbox:
                    spacing 12
                    add "academy/icons/pc_student_application.webp" xsize 48 ysize 48
                    text "Mods & GirlPacks" yalign 0.5 size 20 bold True

            null height 16
            text "Astuce : Dès 55% Notes, 35% Corruption et 2 examens, une élève peut être diplômée vers le Venus's Club !" size 17 color "#fde047"

    ## Grille des élèves & mères
    viewport:
        xpos 430
        ypos 100
        xsize 1450
        ysize 920
        scrollbars "vertical"
        mousewheel True
        vbox:
            spacing 18
            $ acad_list = [g for g in girls if g["stage"] in ("academy", "mother", "street")]
            text "Effectif Corrupted Academy ([len(acad_list)])" size 26 bold True color "#ffffff"
            grid 3 max(1, (len(acad_list) + 2) // 3) spacing 18:
                for g in acad_list:
                    frame:
                        xsize 460
                        ysize 270
                        background Solid("#0f172ae8")
                        padding (14, 14)
                        hbox:
                            spacing 14
                            add get_girl_portrait(g, "academy") xsize 145 ysize 235 fit "cover"
                            vbox:
                                spacing 6
                                text g["fullName"] size 22 bold True color "#ffffff"
                                text "[g['stage'].upper()] · [g['age']] ans" size 16 color "#94a3b8"
                                text "Notes [g['grades']]% · Corrup [g['corruption']]%" size 16 color "#38bdf8"
                                text "Aff [g['affection']]% · Obé [g['obedience']]% · Exam [g['examsTaken']]" size 16 color "#cbd5e1"
                                if g["pregnant"]:
                                    text "Enceinte J[g['pregnancyDay']]/10" size 15 bold True color "#f472b6"
                                null height 4
                                hbox:
                                    spacing 8
                                    textbutton "📝 Examen VN" action [SetVariable("selected_girl_id", g["id"]), Jump("vn_exam_scene")] text_size 16
                                    textbutton "💬 Parler" action [SetVariable("selected_girl_id", g["id"]), Jump("vn_ai_chat")] text_size 16
                                if is_eligible_graduation(g):
                                    textbutton "🎓 Diplômer → Club" action [SetVariable("selected_girl_id", g["id"]), Jump("vn_graduate_now")] text_size 16
                for _pad in range((3 - len(acad_list) % 3) % 3):
                    null

## 3. HALL DU VENUS'S CLUB
screen club_hub_screen():
    tag game_screen
    add Solid("#050811")
    add "club/bg/main_club.webp" xsize 1920 ysize 1080 fit "cover"
    add Solid("#07050eb0")
    ## Nicole Aniston en grand à droite
    add "club/girls/nicole_aniston/portrait.webp":
        xpos 1460
        yalign 1.0
        ysize 920
        fit "contain"
    use player_hud("club")

    vbox:
        xpos 50
        ypos 105
        xsize 1380
        spacing 20

        frame:
            xfill True
            background Solid("#110919e6")
            padding (24, 18)
            hbox:
                xfill True
                yalign 0.5
                hbox:
                    spacing 20
                    add "club/ui/logo.webp" ysize 66 fit "contain"
                    vbox:
                        $ club_girls = [g for g in girls if g["stage"] == "club"]
                        $ alum_count = len([g for g in girls if g["stage"] == "alumni"])
                        text "HALL DU VENUS'S CLUB" size 26 bold True color "#fb7185"
                        text "[len(club_girls)] hôtesses actives · [booth_count] cabines · [alum_count] diplômées prêtes" size 19 color "#e2e8f0"
                textbutton "🔥 OUVRIR LES CABINES" action [SetVariable("current_screen_name", "club_booths_screen"), Return()] xalign 1.0 text_size 22

        grid 3 2 spacing 18:
            button:
                xsize 445
                ysize 170
                action [SetVariable("current_screen_name", "club_booths_screen"), Return()]
                vbox:
                    spacing 8
                    text "🔥 Salle des Cabines ([booth_count])" size 24 bold True color "#fb7185"
                    text "Assigne tes filles aux clients VIP / Mafia / Police, sers les boissons et encaisse." size 17 color "#cbd5e1"
            button:
                xsize 445
                ysize 170
                action [SetVariable("current_screen_name", "club_recruitment_screen"), Return()]
                vbox:
                    spacing 8
                    text "🤝 Recrutement & Diplômées" size 24 bold True color "#fbbf24"
                    text "Engage les diplômées (-50% à -75%) et les recrues du Club." size 17 color "#cbd5e1"
            button:
                xsize 445
                ysize 170
                action [SetVariable("current_screen_name", "club_policies_screen"), Return()]
                vbox:
                    spacing 8
                    text "📜 Politiques & Travaux" size 24 bold True color "#c084fc"
                    text "Débloque les services (Oral, Complet...) et achète jusqu'à 6 cabines." size 17 color "#cbd5e1"
            button:
                xsize 445
                ysize 170
                action [SetVariable("current_screen_name", "health_clinic_screen"), Return()]
                vbox:
                    spacing 8
                    text "🏥 Infirmerie & Grossesses" size 24 bold True color "#34d399"
                    text "Contraception, grossesses (10j), lactation, dépistage MST et congés." size 17 color "#cbd5e1"
            button:
                xsize 445
                ysize 170
                action [SetVariable("current_screen_name", "social_legal_screen"), Return()]
                vbox:
                    spacing 8
                    text "⚖ Conflits & Litiges" size 24 bold True color "#fb923c"
                    text "Médiation des rivalités et défense contre les poursuites." size 17 color "#cbd5e1"
            button:
                xsize 445
                ysize 170
                action [SetVariable("current_screen_name", "ai_chat_picker_screen"), Return()]
                vbox:
                    spacing 8
                    text "💬 Salon Privé IA (Ollama)" size 24 bold True color "#38bdf8"
                    text "Parle librement avec n'importe quelle fille grâce à Ollama local." size 17 color "#cbd5e1"

        ## Bandeau équipe Club en bas
        frame:
            xfill True
            background Solid("#090d16e6")
            padding (18, 14)
            vbox:
                spacing 10
                $ club_girls_list = [g for g in girls if g["stage"] == "club"]
                text "Équipe du Club ([len(club_girls_list)])" size 20 bold True color "#fda4af"
                hbox:
                    spacing 14
                    for g in club_girls_list[:7]:
                        button:
                            xsize 175
                            ysize 210
                            action [SetVariable("selected_girl_id", g["id"]), Jump("vn_ai_chat")]
                            vbox:
                                spacing 6
                                add get_girl_portrait(g, "club") xsize 140 ysize 135 fit "cover"
                                text g["firstName"] size 17 bold True color "#ffffff"
                                text "Ouv [g['openness']]% · Én [g['energy']]%" size 14 color "#34d399"

## 4. CABINES DU VENUS'S CLUB
screen club_booths_screen():
    tag game_screen
    add Solid("#050811")
    add "club/bg/booth_area.webp" xsize 1920 ysize 1080 fit "cover"
    add Solid("#05070ecc")
    use player_hud("booths")

    $ active_club_girls = [g for g in girls if g["stage"] == "club" and g["onLeaveDays"] == 0 and g["energy"] >= 15]
    $ club_pick_id = selected_girl_id if any(g["id"] == selected_girl_id for g in active_club_girls) else (active_club_girls[0]["id"] if active_club_girls else None)

    vbox:
        xpos 40
        ypos 95
        xsize 1840
        spacing 16

        frame:
            xfill True
            background Solid("#0f172ae8")
            padding (18, 12)
            hbox:
                xfill True
                yalign 0.5
                text "SALLE DES CABINES ([booth_count] cabines ouvertes)" size 24 bold True color "#fb7185"
                hbox:
                    xalign 1.0
                    spacing 12
                    textbutton "🔄 Nouveaux clients" action SetVariable("booths", spawn_booth_clients(booth_count)) text_size 18
                    if booth_count < 6:
                        textbutton "➕ +1 Cabine (1200$)" action If(money >= 1200, true=[SetVariable("money", money - 1200), SetVariable("booth_count", booth_count + 1), SetVariable("booths", spawn_booth_clients(booth_count + 1))], false=Notify("Pas assez d'argent (1200$ requis)")) text_size 18

        hbox:
            spacing 20
            ## Colonne gauche : sélection de la fille
            frame:
                xsize 470
                ysize 820
                background Solid("#090d16eb")
                padding (16, 16)
                vbox:
                    spacing 10
                    text "1. Sélectionne une hôtesse :" size 20 bold True color "#38bdf8"
                    viewport:
                        ysize 740
                        scrollbars "vertical"
                        mousewheel True
                        vbox:
                            spacing 10
                            for g in active_club_girls:
                                button:
                                    xfill True
                                    selected (club_pick_id == g["id"])
                                    action SetVariable("selected_girl_id", g["id"])
                                    hbox:
                                        spacing 12
                                        add get_girl_portrait(g, "club") xsize 64 ysize 72 fit "cover"
                                        vbox:
                                            text g["fullName"] size 19 bold True
                                            text "Ouv [g['openness']]% · Énergie [g['energy']]%" size 15 color "#34d399"
                                            if g["pregnant"]:
                                                text "Enceinte (+35% VIP)" size 14 color "#f472b6"

            ## Grille des cabines à droite
            viewport:
                xsize 1350
                ysize 820
                scrollbars "vertical"
                mousewheel True
                grid 2 max(1, (len(booths) + 1) // 2) spacing 18:
                    for b in booths:
                        frame:
                            xsize 655
                            ysize 260
                            background Solid("#0f172ae8")
                            padding (18, 16)
                            vbox:
                                spacing 10
                                hbox:
                                    xfill True
                                    text "Cabine #[b['booth']] · [b['clientName']] ([b['clientType']])" size 21 bold True color "#fde047"
                                    text "[b['payout']]$" xalign 1.0 size 21 bold True color "#34d399"
                                text "Demande : [b['actLabel']] · Finisher : [b['finisher']]" size 17 color "#cbd5e1"

                                if b["status"] == "done":
                                    text "✅ Prestation terminée et encaissée !" size 19 bold True color "#34d399"
                                elif not b["girlId"]:
                                    if club_pick_id:
                                        text "Aucune hôtesse assignée." size 17 color "#94a3b8"
                                        textbutton "Assigner l'hôtesse sélectionnée" action [SetDict(b, "girlId", club_pick_id), SetDict(b, "status", "active")] text_size 18
                                    else:
                                        text "Aucune hôtesse disponible (recrute ou repose l'équipe)." size 16 color "#fb7185"
                                else:
                                    $ bgirl = next((x for x in girls if x["id"] == b["girlId"]), None)
                                    $ bname = bgirl["fullName"] if bgirl else b["girlId"]
                                    text "En cabine avec : [bname]" size 19 bold True color "#fb7185"
                                    hbox:
                                        spacing 10
                                        if not b["drinkServed"]:
                                            textbutton "🍸 Servir cocktail (+25%)" action SetDict(b, "drinkServed", True) text_size 16
                                        textbutton "🎬 Voir / Terminer & Encaisser" action [Function(resolve_booth, b), SetVariable("selected_girl_id", b["girlId"]), Jump("vn_booth_clip")] text_size 16
                    if len(booths) % 2 == 1:
                        null

## 5. RECRUTEMENT & VIVIER DIPLÔMÉES
screen club_recruitment_screen():
    tag game_screen
    add Solid("#050811")
    add "club/bg/powerbroker.webp" xsize 1920 ysize 1080 fit "cover"
    add Solid("#05070ecc")
    use player_hud("club")

    frame:
        xpos 50
        ypos 100
        xsize 1820
        ysize 930
        background Solid("#090d16eb")
        padding (24, 20)
        vbox:
            spacing 16
            hbox:
                xfill True
                text "RECRUTEMENT DU VENUS'S CLUB (Diplômées & Filles disponibles)" size 26 bold True color "#fbbf24"
                textbutton "← Retour Club" action [SetVariable("current_screen_name", "club_hub_screen"), Return()] xalign 1.0 text_size 18
            viewport:
                ysize 800
                scrollbars "vertical"
                mousewheel True
                $ pool = [g for g in girls if g["stage"] in ("alumni", "club_pool", "street")]
                grid 3 max(1, (len(pool) + 2) // 3) spacing 18:
                    for g in pool:
                        $ cost = compute_club_recruit_cost(g)
                        frame:
                            xsize 575
                            ysize 240
                            background Solid("#111827eb")
                            padding (14, 14)
                            hbox:
                                spacing 14
                                add get_girl_portrait(g, "club") xsize 130 ysize 205 fit "cover"
                                vbox:
                                    spacing 6
                                    text g["fullName"] size 22 bold True color "#ffffff"
                                    if g["alumniDiscount"]:
                                        text "🎓 DIPLÔMÉE (-50% à -75%)" size 16 bold True color "#34d399"
                                    else:
                                        text "Origine : [g['stage']]" size 16 color "#94a3b8"
                                    text "Ouverture [g['openness']]% · Endurance [g['stamina']]%" size 16 color "#f472b6"
                                    null height 6
                                    textbutton "Engager ([cost]$)" action If(money >= cost, true=[SetVariable("money", money - cost), SetDict(g, "stage", "club"), Notify(g["fullName"] + " rejoint le Venus's Club !")], false=Notify("Fonds insuffisants")) text_size 17
                    for _p in range((3 - len(pool) % 3) % 3):
                        null

## 6. POLITIQUES DU CLUB
screen club_policies_screen():
    tag game_screen
    add Solid("#050811")
    add "club/bg/office.webp" xsize 1920 ysize 1080 fit "cover"
    add Solid("#05070ecc")
    use player_hud("club")

    frame:
        xpos 60
        ypos 100
        xsize 1800
        ysize 920
        background Solid("#090d16eb")
        padding (28, 24)
        vbox:
            spacing 16
            hbox:
                xfill True
                text "POLITIQUES DU VENUS'S CLUB" size 26 bold True color "#c084fc"
                textbutton "← Retour Club" action [SetVariable("current_screen_name", "club_hub_screen"), Return()] xalign 1.0 text_size 18
            grid 2 3 spacing 18:
                for pol in CLUB_POLICIES_LIST:
                    $ is_on = pol["id"] in unlocked_policies
                    frame:
                        xsize 850
                        ysize 200
                        background Solid("#111827eb")
                        padding (20, 16)
                        vbox:
                            spacing 10
                            text pol["name"] size 23 bold True color ("#34d399" if is_on else "#ffffff")
                            text pol["desc"] size 18 color "#cbd5e1"
                            if is_on:
                                text "✅ Politique active" size 18 bold True color "#34d399"
                            else:
                                textbutton "Débloquer ([pol['cost']]$)" action If(money >= pol["cost"], true=[SetVariable("money", money - pol["cost"]), Function(unlocked_policies.append, pol["id"]), Notify("Politique activée : " + pol["name"])], false=Notify("Pas assez d'argent")) text_size 18

## 7. INFIRMERIE, CONTRACEPTION, GROSSESSES & CONGÉS
screen health_clinic_screen():
    tag game_screen
    add Solid("#050811")
    add "academy/bg/office.webp" xsize 1920 ysize 1080 fit "cover"
    add Solid("#05070ed6")
    use player_hud("health")

    frame:
        xpos 40
        ypos 95
        xsize 1840
        ysize 935
        background Solid("#090d16eb")
        padding (24, 20)
        vbox:
            spacing 14
            hbox:
                xfill True
                text "INFIRMERIE : Contraception, Grossesses (10j), Lactation, MST & Congés" size 25 bold True color "#34d399"
                text "Bébés : Club [babies_in_club] · Académie [babies_in_academy] · Adoptés [babies_adopted]" xalign 1.0 size 19 color "#f472b6"
            viewport:
                ysize 820
                scrollbars "vertical"
                mousewheel True
                vbox:
                    spacing 12
                    for g in girls:
                        frame:
                            xfill True
                            background Solid("#111827eb")
                            padding (14, 12)
                            hbox:
                                spacing 18
                                yalign 0.5
                                add get_girl_portrait(g, "auto") xsize 72 ysize 84 fit "cover"
                                vbox:
                                    xsize 340
                                    text g["fullName"] size 20 bold True
                                    text "Contraception: [g['contraception']] · Naissances: [g['births']]" size 15 color "#cbd5e1"
                                    if g["pregnant"]:
                                        text "🤰 Enceinte Jour [g['pregnancyDay']]/10" size 16 bold True color "#f472b6"
                                    if g["lactating"]:
                                        text "🍼 Lactation active (+gains VIP)" size 15 color "#38bdf8"
                                    if g["sti"]:
                                        text "⚠ MST détectée (traitement requis)" size 15 bold True color "#f87171"
                                    if g["onLeaveDays"] > 0:
                                        text "🏖 En congé ([g['onLeaveDays']]j restants)" size 15 color "#fde047"
                                hbox:
                                    spacing 8
                                    yalign 0.5
                                    textbutton "💊 Pilule" action SetDict(g, "contraception", "pill") text_size 15
                                    textbutton "🛡 Préservatif" action SetDict(g, "contraception", "condom") text_size 15
                                    textbutton "🏥 Soigner MST (150$)" action If(g["sti"] and money >= 150, true=[SetVariable("money", money - 150), SetDict(g, "sti", False), Notify("Traitement réussi")], false=Notify("Aucun soin requis / fonds")) text_size 15
                                    textbutton "🏖 Congé 2j" action SetDict(g, "onLeaveDays", 2) text_size 15

## 8. CONFLITS & LITIGES JURIDIQUES
screen social_legal_screen():
    tag game_screen
    add Solid("#050811")
    add "club/bg/crime_office.webp" xsize 1920 ysize 1080 fit "cover"
    add Solid("#05070ed6")
    use player_hud("legal")

    frame:
        xpos 60
        ypos 100
        xsize 1800
        ysize 920
        background Solid("#090d16eb")
        padding (28, 22)
        vbox:
            spacing 18
            text "CONFLITS ENTRE FILLES & LITIGES JURIDIQUES (Risque légal : [legal_risk]%)" size 26 bold True color "#fb923c"
            if len(conflicts) == 0:
                text "✅ Aucun conflit actif dans l'équipe !" size 22 color "#34d399"
            else:
                for c in conflicts:
                    frame:
                        xfill True
                        background Solid("#1e293beb")
                        padding (18, 14)
                        hbox:
                            xfill True
                            yalign 0.5
                            vbox:
                                text "Conflit : [c['g1']] ↔ [c['g2']] — [c['reason']]" size 21 bold True color "#fde047"
                                text "Gravité : [c['severity']]%" size 17 color "#cbd5e1"
                            hbox:
                                xalign 1.0
                                spacing 10
                                textbutton "🎁 Cadeau d'apaisement (200$)" action If(money >= 200, true=[SetVariable("money", money - 200), Function(conflicts.remove, c), Notify("Conflit résolu !")], false=Notify("Fonds insuffisants")) text_size 17
                                textbutton "⚖ Régler le litige (-risque)" action [SetVariable("legal_risk", max(0, legal_risk - 10)), Function(conflicts.remove, c)] text_size 17

## 9. CONSOLE CHEAT (Alt+T ou bouton HUD)
screen cheat_console_screen():
    modal True
    zorder 150
    add Solid("#000000b8")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 820
        background Solid("#090d16f5")
        padding (32, 28)
        vbox:
            spacing 16
            hbox:
                xfill True
                text "⚡ CONSOLE CHEAT REN'PY" size 26 bold True color "#fde047"
                textbutton "✕ Fermer" action Hide("cheat_console_screen") xalign 1.0 text_size 18
            grid 2 3 spacing 14:
                textbutton "+5 000 $" action [SetVariable("money", money + 5000), Notify("+5 000$ ajoutés")] xfill True
                textbutton "+25 Prestige & Rép" action [SetVariable("prestige", prestige + 25), SetVariable("reputation", reputation + 25)] xfill True
                textbutton "Max Énergie & Stats (toutes)" action Function(lambda: [g.update({"energy": 100, "grades": 90, "corruption": 80, "openness": 85, "examsTaken": max(3, g["examsTaken"])}) for g in girls]) xfill True
                textbutton "Débloquer toutes Politiques" action Function(lambda: [unlocked_policies.append(p["id"]) for p in CLUB_POLICIES_LIST if p["id"] not in unlocked_policies]) xfill True
                textbutton "6 Cabines Max" action [SetVariable("booth_count", 6), SetVariable("booths", spawn_booth_clients(6))] xfill True
                textbutton "Soigner toutes MST" action Function(lambda: [g.update({"sti": False}) for g in girls]) xfill True

## 10. SALLE DE CLASSE VIVANTE : ÉLÈVES PRÉSENTES + COURS COLLECTIF + EXAMEN INDIVIDUEL
screen classroom_screen():
    tag game_screen
    add Solid("#050811")
    add "academy/bg/classroom.webp" xsize 1920 ysize 1080 fit "cover"
    use player_hud("classroom")

    $ class_girls = [g for g in girls if g["stage"] in ("academy", "mother", "street")]
    $ if not class_girls: class_girls = list(girls)
    $ total_pages = max(1, (len(class_girls) + 5) // 6)
    $ safe_page = min(class_page, total_pages - 1)
    $ page_girls = class_girls[safe_page * 6 : safe_page * 6 + 6]

    ## Barre supérieure de la Salle de Classe
    frame:
        xpos 40
        ypos 88
        xsize 1840
        background Solid("#090d16d9")
        padding (22, 14)
        hbox:
            xfill True
            yalign 0.5
            vbox:
                text "🏫 SALLE DE CLASSE ([len(class_girls)] élèves & mères présentes)" size 24 bold True color "#38bdf8"
                text "Clique sur une élève pour un cours particulier / examen, ou lance le cours magistral." size 17 color "#e2e8f0"
            hbox:
                xalign 1.0
                spacing 12
                yalign 0.5
                if total_pages > 1:
                    textbutton "◀ Page" action SetVariable("class_page", max(0, safe_page - 1)) text_size 17
                    text "[safe_page + 1]/[total_pages]" yalign 0.5 size 18 color "#cbd5e1"
                    textbutton "Page ▶" action SetVariable("class_page", min(total_pages - 1, safe_page + 1)) text_size 17
                textbutton "📚 Faire le Cours du Jour (Toute la classe)" action Jump("vn_group_lesson") text_size 19
                textbutton "← Bureau" action [SetVariable("current_screen_name", "academy_office_screen"), Return()] text_size 18

    ## Élèves directement présentes debout devant la classe !
    hbox:
        xalign 0.5
        ypos 220
        spacing 22
        for g in page_girls:
            button:
                xsize 285
                ysize 760
                background Solid("#00000033")
                hover_background Solid("#0ea5e955")
                padding (8, 8)
                action [SetVariable("selected_girl_id", g["id"]), Jump("vn_exam_scene")]
                vbox:
                    xalign 0.5
                    spacing 8
                    add get_girl_portrait(g, "academy") xalign 0.5 xsize 255 ysize 560 fit "contain"
                    frame:
                        xfill True
                        background Solid("#090d16eb")
                        padding (12, 10)
                        vbox:
                            spacing 4
                            text g["fullName"] size 20 bold True color "#ffffff" xalign 0.5
                            text "Notes [g['grades']]/100 · Corrup [g['corruption']]/100" size 15 color "#38bdf8" xalign 0.5
                            if is_eligible_graduation(g):
                                text "🎓 Prête pour le Diplôme !" size 15 bold True color "#34d399" xalign 0.5
                            else:
                                text "Cliquer pour faire cours →" size 14 color "#fde047" xalign 0.5

## 11. CHOIX DU PERSONNAGE POUR DISCUTER (SALON PRIVÉ)
screen ai_chat_picker_screen():
    tag game_screen
    add Solid("#050811")
    add "academy/bg/bedroom.webp" xsize 1920 ysize 1080 fit "cover"
    add Solid("#05081199")
    use player_hud("chat")

    frame:
        xpos 50
        ypos 100
        xsize 1820
        ysize 930
        background Solid("#090d16e8")
        padding (28, 24)
        vbox:
            spacing 16
            hbox:
                xfill True
                text "💬 SALON PRIVÉ — Choisis avec qui discuter ([len(girls)] personnages)" size 26 bold True color "#f472b6"
                textbutton "🗺 Carte" action [SetVariable("current_screen_name", "city_map_screen"), Return()] xalign 1.0 text_size 18
            viewport:
                ysize 800
                scrollbars "vertical"
                mousewheel True
                grid 4 max(1, (len(girls) + 3) // 4) spacing 16:
                    for g in girls:
                        button:
                            xsize 420
                            ysize 220
                            action [SetVariable("selected_girl_id", g["id"]), Jump("vn_ai_chat")]
                            hbox:
                                spacing 14
                                add get_girl_portrait(g, "auto") xsize 115 ysize 190 fit "contain"
                                vbox:
                                    spacing 6
                                    text g["fullName"] size 20 bold True color "#ffffff"
                                    text "[g['stage'].upper()]" size 15 color "#94a3b8"
                                    text "Affection [g['affection']]%" size 16 color "#34d399"
                                    text "Messages : [len(g['chatHistory'])]" size 15 color "#c084fc"
                    for _p in range((4 - len(girls) % 4) % 4):
                        null

## 12. GESTION DES GIRLPACKS & MODS EXTERNES
screen packs_manager_screen():
    tag game_screen
    add Solid("#050811")
    add "academy/bg/office.webp" xsize 1920 ysize 1080 fit "cover"
    add Solid("#050811c0")
    use player_hud("packs")

    frame:
        xpos 80
        ypos 110
        xsize 1760
        ysize 900
        background Solid("#090d16f0")
        padding (36, 30)
        vbox:
            spacing 20
            hbox:
                xfill True
                text "📦 GIRLPACKS VENUS'S CLUB & MODS CORRUPTED-MODS.ACADEMY" size 26 bold True color "#fde047"
                textbutton "🔄 Recharger mes Packs maintenant" action [Function(sync_girls_from_disk), Notify("Packs rechargés !")] xalign 1.0 text_size 18

            text "Packs chargés : [pack_scan_summary['base']] de base · [pack_scan_summary['club_packs']] GirlPack(s) Club · [pack_scan_summary['academy_mods']] Mod(s) Academy" size 21 bold True color "#34d399"

            grid 2 1 spacing 24:
                frame:
                    xsize 820
                    ysize 520
                    background Solid("#111827eb")
                    padding (24, 20)
                    vbox:
                        spacing 12
                        text "1. Où mettre tes GirlPacks Venus's Club" size 22 bold True color "#fb7185"
                        text "Décompresse simplement chaque dossier de fille (ex: Coco Lovelock/, Elsa Jean/ contenant JSON_data/, images/, videos/) dans l'un de ces dossiers :" size 18 color "#e2e8f0"
                        text "• Dossier du jeu : CorruptedClub_RenPy/girlpacks_club/" size 18 bold True color "#38bdf8"
                        text "• Ou ton dossier d'origine : ~/Games/Club-liberté/Girlpacks/" size 18 color "#cbd5e1"
                        text "Le jeu détecte automatiquement Preview.jpg, portrait*.png/webp, JSON_data et tes vidéos pour les rendre recrutables au Club." size 17 color "#94a3b8"

                frame:
                    xsize 820
                    ysize 520
                    background Solid("#111827eb")
                    padding (24, 20)
                    vbox:
                        spacing 12
                        text "2. Où mettre tes packs corrupted-mods.academy" size 22 bold True color "#38bdf8"
                        text "Décompresse les archives téléchargées sur corrupted-mods.academy (contenant manifest.json, images et vidéos) dans l'un de ces dossiers :" size 18 color "#e2e8f0"
                        text "• Dossier du jeu : CorruptedClub_RenPy/mods_academy/" size 18 bold True color "#38bdf8"
                        text "• Ou directement dans : ~/Games/CorruptedSchool/downloaded_mods/" size 18 color "#cbd5e1"
                        text "Le jeu scanne automatiquement manifest.json, ajoute les nouvelles élèves/mères en Salle de Classe et charge leurs vidéos locales." size 17 color "#94a3b8"

            textbutton "← Retour à la Carte" action [SetVariable("current_screen_name", "city_map_screen"), Return()] text_size 20
