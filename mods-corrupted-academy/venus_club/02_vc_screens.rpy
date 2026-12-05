# Interface intégrée du mod Venus's Club (1920x1080, style Corrupted Academy)

default vc_tab = "club"
default vc_msg = ""
default vc_gallery_index = 0
default vc_preview_image = ""

init -1 python:
    def vc_ui_action_result(res):
        ok, msg = res
        renpy.store.vc_msg = msg
        renpy.notify(msg)

    def vc_set_role(gid, new_role):
        st = vc_ensure_state()
        g = st.girls.get(gid)
        if g:
            g.role = new_role
            renpy.notify(f"{g.name} assignée au poste : {new_role}")

screen vc_club_screen():
    tag menu
    modal True

    python:
        st = vc_ensure_state()
        recruited = st.recruited_girls()
        avail = st.available_girls()
        sel = st.girls.get(st.selected_girl_id) if st.selected_girl_id else (recruited[0] if recruited else None)

        bg_map = {
            "club": "_mods/venus_club/images/main_club.webp",
            "staff": "_mods/venus_club/images/booth_area.webp",
            "recruit": "_mods/venus_club/images/back_office.webp",
            "improvements": "_mods/venus_club/images/office.webp",
            "policies": "_mods/venus_club/images/crime_office.webp",
            "broker": "_mods/venus_club/images/powerbroker.webp",
        }
        cur_bg = bg_map.get(vc_tab, "_mods/venus_club/images/main_club.webp")

    add cur_bg size (1920, 1080)
    add Solid("#0b0714cc")

    # Barre supérieure (HUD intégré avec l'argent du joueur)
    frame:
        pos (20, 16)
        xysize (1880, 84)
        background Frame(Solid("#181024ee"), 2, 2)
        padding (24, 14)

        hbox:
            spacing 32
            yalign 0.5

            text "VENUS'S CLUB" size 34 bold True color "#ff52b8" yalign 0.5
            text "Niv. [st.club_level]" size 22 bold True color "#ffe0f4" yalign 0.5
            text "Argent : $[player.cash]" size 24 bold True color "#7dff9b" yalign 0.5
            text "Réputation : [st.reputation]" size 21 color "#ffd166" yalign 0.5
            text "Influence : [st.influence]" size 21 color "#70d6ff" yalign 0.5
            text "Connexions : [st.connections]" size 21 color "#c77dff" yalign 0.5
            text "Cabines : " + str(st.max_booths()) size 21 color "#ffffff" yalign 0.5

        textbutton "Retour à la carte":
            align (1.0, 0.5)
            xysize (250, 52)
            background Solid("#5a1846")
            hover_background Solid("#9d2477")
            text_size 21
            text_color "#ffffff"
            text_align (0.5, 0.5)
            action Return("map")

    # Barre d'onglets
    hbox:
        pos (20, 112)
        spacing 12

        for tab_id, tab_lbl in [
            ("club", "Accueil & Soirée"),
            ("staff", "Équipe & Médias (" + str(len(recruited)) + ")"),
            ("recruit", "Recrutement (" + str(len(avail)) + ")"),
            ("improvements", "Salles & Évolutions"),
            ("policies", "Politiques (" + str(len(st.policies)) + "/" + str(len(VC_POLICIES)) + ")"),
            ("broker", "Broker & Nicole"),
        ]:
            textbutton tab_lbl:
                xysize (295, 52)
                background (Solid("#c92a8c") if vc_tab == tab_id else Solid("#251836ee"))
                hover_background Solid("#9d2477")
                text_size 20
                text_bold True
                text_color "#ffffff"
                text_align (0.5, 0.5)
                action [SetVariable("vc_tab", tab_id), SetVariable("vc_msg", "")]

    # Zone principale
    frame:
        pos (20, 178)
        xysize (1880, 875)
        background Solid("#140d20e8")
        padding (26, 22)

        if vc_tab == "club":
            hbox:
                spacing 28

                vbox:
                    xsize 860
                    spacing 18

                    text "Gestion du Venus's Club" size 30 bold True color "#ff79c6"
                    text "Le Club partage directement le portefeuille ($[player.cash]) et l'horloge de ta partie de Corrupted Academy." size 20 color "#e6d9f2"

                    frame:
                        xfill True
                        background Solid("#221536")
                        padding (20, 18)
                        vbox:
                            spacing 10
                            text "État actuel du Club" size 24 bold True color "#ffd166"
                            text "Soirées organisées : [st.total_shifts]  |  Revenus cumulés : $[st.total_revenue]" size 20 color "#ffffff"
                            text ("Personnel recruté : " + str(len(recruited)) + " / " + str(st.max_staff()) + " places") size 20 color "#ffffff"
                            text ("Cabines actives : " + str(st.max_booths()) + "  |  Politiques actives : " + str(len(st.policies))) size 20 color "#ffffff"
                            text "Points d'assistante (Nicole) : [st.assistant_points]" size 20 color "#a8dadc"

                    hbox:
                        spacing 16
                        textbutton "Ouvrir le Club (+3h)":
                            xysize (360, 68)
                            background Solid("#b51773")
                            hover_background Solid("#e02492")
                            text_size 24
                            text_bold True
                            text_color "#ffffff"
                            text_align (0.5, 0.5)
                            action Function(lambda: vc_ui_action_result(st.run_shift()))

                        textbutton "Rescanner Girlpacks & Élèves":
                            xysize (360, 68)
                            background Solid("#2d2248")
                            hover_background Solid("#4a3775")
                            text_size 20
                            text_color "#ffffff"
                            text_align (0.5, 0.5)
                            action [Function(st.scan_girlpacks), Notify("Girlpacks et élèves synchronisés !")]

                    if vc_msg:
                        frame:
                            xfill True
                            background Solid("#2b1c3d")
                            padding (16, 12)
                            text vc_msg substitute False size 19 color "#9ef0b8"

                vbox:
                    xsize 940
                    spacing 14
                    text "Dernier rapport de soirée" size 26 bold True color "#70d6ff"
                    frame:
                        xfill True
                        ysize 430
                        background Solid("#1d132e")
                        padding (20, 18)
                        viewport:
                            scrollbars "vertical"
                            mousewheel True
                            text st.last_shift_report substitute False size 20 color "#f3eafc"

                    text "Filles en poste actuellement" size 22 bold True color "#ffd166"
                    viewport:
                        ysize 240
                        scrollbars "vertical"
                        mousewheel True
                        vbox:
                            spacing 6
                            for g in recruited:
                                hbox:
                                    spacing 12
                                    text g.name substitute False size 19 bold True color "#ffffff" xsize 280
                                    text "Poste : [g.role]" size 19 color "#ff99d6" xsize 180
                                    text "Énergie : [g.energy]%" size 19 color "#7dff9b" xsize 150
                                    text ("Moy. comp. : " + str(g.avg_skill())) size 19 color "#ffd166"

        elif vc_tab == "staff":
            hbox:
                spacing 24

                # Colonne gauche : liste staff
                vbox:
                    xsize 430
                    spacing 10
                    text "Personnel recruté" size 24 bold True color "#ff79c6"
                    viewport:
                        ysize 760
                        scrollbars "vertical"
                        mousewheel True
                        vbox:
                            spacing 8
                            for g in recruited:
                                textbutton vc_safe_txt(g.name + " [" + g.role + "]  " + str(g.energy) + "%"):
                                    xfill True
                                    ysize 54
                                    background (Solid("#b51773") if (sel and sel.id == g.id) else Solid("#251836"))
                                    hover_background Solid("#721f58")
                                    text_size 18
                                    text_color "#ffffff"
                                    action [SetField(st, "selected_girl_id", g.id), SetVariable("vc_gallery_index", 0)]

                # Colonne droite : fiche fille + médias réels
                if sel:
                    vbox:
                        xsize 1360
                        spacing 14

                        hbox:
                            spacing 24

                            # Portrait
                            frame:
                                xysize (300, 380)
                                background Solid("#0f0919")
                                if vc_image_exists(sel.portrait):
                                    add Image(sel.portrait) fit "contain" align (0.5, 0.5)
                                else:
                                    text "Aucun portrait" align (0.5, 0.5) size 20 color "#aaa"

                            # Infos, poste et entraînements
                            vbox:
                                xsize 1020
                                spacing 10

                                text sel.name substitute False size 30 bold True color "#ffffff"
                                text ("Énergie : " + str(sel.energy) + "/100  |  Ouverture : " + str(sel.openness) + "  |  Popularité : " + str(sel.popularity)) size 20 color "#ffd166"
                                text ("Danse : " + str(sel.dancing) + "  |  Pose : " + str(sel.posing) + "  |  Prélim. : " + str(sel.foreplay) + "  |  Oral : " + str(sel.oral) + "  |  Sexe : " + str(sel.sex) + "  |  Groupe : " + str(sel.group)) size 19 color "#a8dadc"

                                if sel.bio:
                                    frame:
                                        xfill True
                                        ysize 90
                                        background Solid("#1d132e")
                                        padding (12, 8)
                                        viewport:
                                            scrollbars "vertical"
                                            mousewheel True
                                            text sel.bio substitute False size 16 color "#dfd3ee"

                                text "Assigner un poste :" size 19 bold True color "#ff99d6"
                                hbox:
                                    spacing 10
                                    for rname in ("Stage", "Booths", "Bar", "Advertiser", "Rest"):
                                        textbutton rname:
                                            xysize (145, 42)
                                            background (Solid("#c92a8c") if sel.role == rname else Solid("#2a1c3f"))
                                            hover_background Solid("#721f58")
                                            text_size 18
                                            text_color "#ffffff"
                                            text_align (0.5, 0.5)
                                            action Function(vc_set_role, sel.id, rname)

                                text "Entraîner (+6 comp., -$100, -20 énergie, 30 min) :" size 19 bold True color "#7dff9b"
                                hbox:
                                    spacing 10
                                    for s_id, s_lbl in [("dancing", "Danse"), ("posing", "Pose"), ("foreplay", "Prélim."), ("oral", "Oral"), ("sex", "Sexe")]:
                                        textbutton s_lbl:
                                            xysize (145, 42)
                                            background Solid("#1b4332")
                                            hover_background Solid("#2d6a4f")
                                            text_size 18
                                            text_color "#ffffff"
                                            text_align (0.5, 0.5)
                                            action Function(lambda gid=sel.id, sn=s_id: vc_ui_action_result(st.train_girl(gid, sn)))

                        # Médias réels (photos & vidéos du Girlpack)
                        hbox:
                            spacing 24
                            vbox:
                                xsize 660
                                spacing 8
                                text ("Photos du Girlpack (" + str(len(sel.images)) + ")") size 21 bold True color "#70d6ff"
                                viewport:
                                    ysize 340
                                    scrollbars "vertical"
                                    mousewheel True
                                    vbox:
                                        spacing 6
                                        if not sel.images:
                                            text "Aucune photo externe trouvée pour ce profil." size 17 color "#999"
                                        for img_p in sel.images[:40]:
                                            textbutton vc_safe_txt(os.path.basename(img_p)):
                                                xfill True
                                                ysize 38
                                                background Solid("#241938")
                                                hover_background Solid("#4a3375")
                                                text_size 17
                                                text_color "#ffffff"
                                                action Show("vc_image_popup", img_path=img_p)

                            vbox:
                                xsize 660
                                spacing 8
                                text ("Vidéos de performance (" + str(len(sel.videos)) + ")") size 21 bold True color "#ff79c6"
                                viewport:
                                    ysize 340
                                    scrollbars "vertical"
                                    mousewheel True
                                    vbox:
                                        spacing 6
                                        if not sel.videos:
                                            text "Aucune vidéo trouvée. Liez VenusClub-Linux/Girlpacks via installer-mod-club.sh." size 17 color "#999"
                                        for vid_p in sel.videos[:50]:
                                            textbutton vc_safe_txt(os.path.basename(vid_p)):
                                                xfill True
                                                ysize 38
                                                background Solid("#36152c")
                                                hover_background Solid("#721f58")
                                                text_size 17
                                                text_color "#ffffff"
                                                action Return(("play_video", vid_p))

        elif vc_tab == "recruit":
            vbox:
                spacing 14
                text "Filles disponibles au recrutement (Girlpacks Venus's Club + Élèves de l'Académie)" size 25 bold True color "#ff79c6"
                viewport:
                    ysize 760
                    scrollbars "vertical"
                    mousewheel True
                    vbox:
                        spacing 10
                        if not avail:
                            text "Toutes les filles disponibles ont déjà été recrutées !" size 21 color "#7dff9b"
                        for g in avail:
                            frame:
                                xfill True
                                background Solid("#221536")
                                padding (16, 12)
                                hbox:
                                    spacing 18
                                    if vc_image_exists(g.portrait):
                                        add Image(g.portrait) fit "contain" xysize (90, 110)
                                    vbox:
                                        xsize 1250
                                        spacing 4
                                        text g.name substitute False size 22 bold True color "#ffffff"
                                        text ("Coût : $" + str(g.money_cost()) + "  |  Rép. req : " + str(g.rep_cost()) + "  |  Vidéos : " + str(len(g.videos)) + "  |  Photos : " + str(len(g.images))) size 18 color "#ffd166"
                                        if g.bio:
                                            text g.bio[:180].replace("\n", " ") substitute False size 16 color "#cbbce0"
                                    textbutton "Recruter":
                                        yalign 0.5
                                        xysize (220, 54)
                                        background Solid("#b51773")
                                        hover_background Solid("#e02492")
                                        text_size 20
                                        text_bold True
                                        text_color "#ffffff"
                                        text_align (0.5, 0.5)
                                        action Function(lambda gid=g.id: vc_ui_action_result(st.recruit_girl(gid)))

        elif vc_tab == "improvements":
            vbox:
                spacing 12
                text "Salles & Améliorations du Club (données officielles VCHH v9.5.0.1)" size 25 bold True color "#ff79c6"
                viewport:
                    ysize 760
                    scrollbars "vertical"
                    mousewheel True
                    vbox:
                        spacing 10
                        for imp in VC_IMPROVEMENTS:
                            python:
                                lvl = st.improvement_level(imp["name"])
                                max_l = int(imp.get("maxLevel", 1))
                                can_b, cost_lbl = st.can_buy_improvement(imp)
                                d_desc = imp.get("description", "")
                                if isinstance(imp.get("detailedDescription"), list) and lvl < len(imp["detailedDescription"]):
                                    d_desc = imp["detailedDescription"][lvl]
                            frame:
                                xfill True
                                background Solid("#221536")
                                padding (16, 12)
                                hbox:
                                    spacing 18
                                    vbox:
                                        xsize 1440
                                        spacing 4
                                        text (imp["name"] + "  (Niveau " + str(lvl) + "/" + str(max_l) + ")") substitute False size 22 bold True color ("#7dff9b" if lvl >= max_l else "#ffffff")
                                        text d_desc substitute False size 17 color "#dfd3ee"
                                    textbutton vc_safe_txt("Max" if lvl >= max_l else "Améliorer\n" + cost_lbl):
                                        yalign 0.5
                                        xysize (280, 62)
                                        background (Solid("#2d6a4f") if lvl >= max_l else (Solid("#b51773") if can_b else Solid("#3a2c4a")))
                                        hover_background Solid("#e02492")
                                        text_size 18
                                        text_color "#ffffff"
                                        text_align (0.5, 0.5)
                                        action Function(lambda it=imp: vc_ui_action_result(st.buy_improvement(it)))

        elif vc_tab == "policies":
            vbox:
                spacing 12
                text "Politiques du Club (débloque des performances et augmente les revenus)" size 25 bold True color "#ff79c6"
                viewport:
                    ysize 760
                    scrollbars "vertical"
                    mousewheel True
                    vbox:
                        spacing 10
                        for pol in VC_POLICIES:
                            python:
                                active_p = st.has_policy(pol["name"])
                                can_p, p_lbl = st.can_buy_policy(pol)
                                preds = ", ".join(pol.get("predecessorsName") or [])
                            frame:
                                xfill True
                                background Solid("#221536")
                                padding (16, 12)
                                hbox:
                                    spacing 18
                                    vbox:
                                        xsize 1440
                                        spacing 4
                                        text pol["name"] substitute False size 22 bold True color ("#7dff9b" if active_p else "#ffffff")
                                        text pol.get("detailedDescription", pol.get("description", "")) substitute False size 17 color "#dfd3ee"
                                        if preds:
                                            text ("Prérequis : " + preds) substitute False size 16 color "#ffd166"
                                    textbutton vc_safe_txt("Active" if active_p else "Adopter\n" + p_lbl):
                                        yalign 0.5
                                        xysize (280, 62)
                                        background (Solid("#2d6a4f") if active_p else (Solid("#b51773") if can_p else Solid("#3a2c4a")))
                                        hover_background Solid("#e02492")
                                        text_size 18
                                        text_color "#ffffff"
                                        text_align (0.5, 0.5)
                                        action Function(lambda pl=pol: vc_ui_action_result(st.buy_policy(pl)))

        elif vc_tab == "broker":
            hbox:
                spacing 24

                # Colonne gauche : Power Broker / Services criminels
                vbox:
                    xsize 900
                    spacing 10
                    text "Power Broker — Services spéciaux" size 24 bold True color "#ff79c6"
                    if not st.broker_unlocked():
                        text "Astuce : débloquez l'amélioration 'Broker' ou atteignez 10 d'Influence." size 18 color "#ffd166"
                    viewport:
                        ysize 730
                        scrollbars "vertical"
                        mousewheel True
                        vbox:
                            spacing 10
                            for svc in VC_CRIME_SERVICES:
                                python:
                                    is_on = bool(st.crime_services.get(svc["name"], False))
                                frame:
                                    xfill True
                                    background Solid("#221536")
                                    padding (14, 10)
                                    hbox:
                                        spacing 14
                                        vbox:
                                            xsize 640
                                            spacing 4
                                            text svc["name"] substitute False size 20 bold True color ("#7dff9b" if is_on else "#ffffff")
                                            text svc.get("description", "") substitute False size 16 color "#dfd3ee"
                                            text ("Coût/jour : $" + str(svc.get("pricePerDayMoney", 0)) + " | Accès : Inf/Con " + str(svc.get("priceToAccess", 0))) size 16 color "#ffd166"
                                        textbutton ("Actif (Couper)" if is_on else "Activer"):
                                            yalign 0.5
                                            xysize (190, 48)
                                            background (Solid("#2d6a4f") if is_on else Solid("#5a1846"))
                                            hover_background Solid("#9d2477")
                                            text_size 18
                                            text_color "#ffffff"
                                            text_align (0.5, 0.5)
                                            action Function(lambda sv=svc: vc_ui_action_result(st.toggle_crime_service(sv)))

                # Colonne droite : Assistante Nicole
                vbox:
                    xsize 900
                    spacing 10
                    text "Assistante Nicole — Points disponibles : [st.assistant_points]" size 24 bold True color "#70d6ff"
                    text VC_NICOLE_BIO substitute False size 16 color "#dfd3ee"
                    viewport:
                        ysize 680
                        scrollbars "vertical"
                        mousewheel True
                        vbox:
                            spacing 10
                            for item in VC_ASSISTANT_ITEMS:
                                python:
                                    alvl = int(st.assistant_items.get(item["name"], 0))
                                    amax = int(item.get("maxLevel", 1))
                                    acosts = item.get("priceAssistantPoints") or [50]
                                    acost = int(acosts[min(alvl, len(acosts) - 1)])
                                frame:
                                    xfill True
                                    background Solid("#221536")
                                    padding (14, 10)
                                    hbox:
                                        spacing 14
                                        vbox:
                                            xsize 640
                                            spacing 4
                                            text (item["name"] + " (" + str(alvl) + "/" + str(amax) + ")") substitute False size 20 bold True color ("#7dff9b" if alvl >= amax else "#ffffff")
                                            text item.get("description", "") substitute False size 16 color "#dfd3ee"
                                        textbutton ("Max" if alvl >= amax else str(acost) + " Pts"):
                                            yalign 0.5
                                            xysize (190, 48)
                                            background (Solid("#2d6a4f") if alvl >= amax else Solid("#1d3557"))
                                            hover_background Solid("#457b9d")
                                            text_size 18
                                            text_color "#ffffff"
                                            text_align (0.5, 0.5)
                                            action Function(lambda ai=item: vc_ui_action_result(st.buy_assistant_item(ai)))


screen vc_image_popup(img_path):
    modal True
    add Solid("#000000e6")
    add Image(img_path) fit "contain" align (0.5, 0.5) xysize (1760, 960)
    textbutton "Fermer":
        align (0.97, 0.04)
        xysize (160, 50)
        background Solid("#9d2477")
        text_size 20
        text_color "#ffffff"
        text_align (0.5, 0.5)
        action Hide("vc_image_popup")
