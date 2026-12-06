# Écrans complets Venus's Club Happy Hour (clone complet avec vidéos continues, Nicole, Brokers, Investisseurs, Tenues, Missions)

default vc_mode = "hub"
default vc_tab = "club"
default vc_msg = ""
default vc_gal_girl = None
default vc_gal_vid_idx = 0
default vc_staff_sub = "list"

init -1 python:
    def vc_open_tab(tab_name):
        renpy.store.vc_tab = tab_name
        renpy.store.vc_msg = ""

    def vc_select_girl_hub(gid):
        vc_ensure_state().selected_girl_id = gid

    def vc_select_gallery_girl(gid):
        renpy.store.vc_gal_girl = gid
        renpy.store.vc_gal_vid_idx = 0

    def vc_gallery_step_vid(delta, total):
        if total > 0:
            renpy.store.vc_gal_vid_idx = (renpy.store.vc_gal_vid_idx + delta) % total

    def vc_quit_club_to_map():
        vc_act_close_club()
        renpy.store.vc_active_story = None

    def vc_health_action(action, gid=None):
        res = vc_ensure_state().clinic_action(action, gid)
        vc_set_msg(res)

    def vc_health_preference(gid, preference):
        vc_set_msg(vc_ensure_state().toggle_health_preference(gid, preference))

    def vc_health_theme(gid, theme):
        vc_set_msg(vc_ensure_state().run_health_theme(gid, theme))

    def vc_baby_care(baby_id):
        vc_set_msg(vc_ensure_state().care_for_baby(baby_id))

    def vc_imp_image(name):
        mapping = {
            "New booths": "Modular_Booths_01",
            "Security": "police_icon_1",
            "Advertisements": "Gespote_Button",
            "Booths quality": "Booth_01",
            "Better costumes": "Sexy_01",
            "Better beds": "Pillows_01",
            "Soundproofing": "Muted",
            "Broker": "powerbrokerbutton",
            "Influencers": "camgirl",
            "Investment fund": "investorbutton",
            "Investors": "Invest_01",
            "Club upgrade": "Main_Club",
            "Stripper pole": "Dance_01",
            "Glory holes": "Oral_Booth_01",
            "Fleshlights": "Pose_01",
            "Mirrors": "Coach_1",
            "Camera": "camgirl",
            "Personal coach": "Personal_coach_01",
            "Wardrobe": "Sexy_01",
            "Lounge": "Coach_1",
            "Bar": "drink",
            "Pharmacy": "pill",
            "Condom dispenser": "condom",
            "Cigarettes dispenser": "cigarette",
            "Special training": "Workout_1",
            "Prestations rooms": "Sex_Booth_01",
            "Modular booths": "Modular_Booths_01",
        }
        return vc_ui(mapping.get(name, "Modular_Booths_01"))

    def vc_pol_image(name):
        mapping = {
            "Closer dance": "Dance_closer",
            "Dance closer": "Dance_closer",
            "Topless dance": "Dance_topless",
            "Dance topless": "Dance_topless",
            "Dance": "Basic_dance",
            "Pose naked": "Pose_Naked",
            "Solo fingering": "Pose_HandMast",
            "Toys masturbation": "Pose_ToyMast",
            "Handjob": "Foreplay_Booth_01",
            "Footjob": "Foreplay_01",
            "Titsjob": "Foreplay_01",
            "Blowjob": "Oral_Booth_01",
            "Deepthroat": "Oral_01",
            "Facefuck": "Oral_01",
            "Facing vaginal": "Sex_Booth_01",
            "Back vaginal": "Sex_01",
            "Anal": "Sex_01",
            "Threesome": "Double_finish_01",
            "Threesome finish": "Double_finish_01",
            "Foursome": "Triple_finish_01",
            "Orgy": "Triple_finish_01",
            "Creampie": "Sex_01",
            "Body cumshot": "Finish_Body_01",
            "Facial": "Oral_01",
            "Swallow": "Oral_Booth_01",
            "Tits cumshot": "Finish_Tits_01",
            "Anal creampie": "Sex_Booth_01",
            "Group finish": "Triple_finish_01",
        }
        return vc_ui(mapping.get(name, "Sex_01"))

    def vc_help_icon(help_type):
        return vc_ui(help_type)

    def vc_act_label(act_key):
        for k, lbl, _, _ in VC_ACTS:
            if k == act_key:
                return lbl
        return act_key

    def vc_fin_label(fin_key):
        for k, lbl, _ in VC_FINISHERS:
            if k == fin_key:
                return lbl
        return fin_key

    def vc_fmt_time(sec):
        s = max(0, int(sec))
        return f"{s // 60:02d}:{s % 60:02d}"

# ------------------------------------------------------------------
# ÉCRAN PRINCIPAL (HUB OU SOIRÉE EN TEMPS RÉEL)
# ------------------------------------------------------------------
screen vc_club_screen():
    modal True
    zorder 90
    python:
        st = vc_ensure_state()
        girls_list = list(st.girls.values())
        rec_girls = st.recruited_girls()
        avail_girls = st.available_girls()
        if vc_mode == "night" and st.night_shift is None:
            renpy.store.vc_mode = "hub"

    if vc_mode == "night" and st.night_shift is not None:
        use vc_night_shift_screen(st)
    else:
        $ hub_bg = vc_ui("Main_Club", "_mods/venus_club/images/club_lobby.png")
        if vc_tab == "office":
            $ hub_bg = vc_ui("Office", hub_bg)
        elif vc_tab == "backoffice":
            $ hub_bg = vc_ui("messy-office-2", hub_bg)
        elif vc_tab == "broker":
            $ hub_bg = vc_ui("Crime_Office", hub_bg)
        elif vc_tab == "health":
            $ hub_bg = vc_ui("Office", hub_bg)

        if hub_bg:
            add hub_bg xysize (1920, 1080)
        else:
            add Solid("#12091c")
        add Solid("#090412B0")

        vbox:
            xpos 0
            ypos 0
            xsize 1920
            ysize 1080
            spacing 10

            # BARRE SUPÉRIEURE (STYLE VCHH)
            frame:
                background Solid("#140922EE")
                xsize 1920
                ysize 84
                padding (22, 10)
                hbox:
                    spacing 16
                    yalign 0.5
                    $ logo_p = vc_ui("Venuss_Club_Logo")
                    if logo_p:
                        add Transform(logo_p, ysize=56, fit="contain") yalign 0.5
                    else:
                        text "VENUS'S CLUB" size 30 bold True color "#ff5fb2" yalign 0.5

                    $ crown_p = vc_ui("Crown")
                    hbox:
                        spacing 6
                        yalign 0.5
                        if crown_p:
                            add Transform(crown_p, xysize=(32, 32)) yalign 0.5
                        text "Niv.[st.club_level] | Couronnes:[st.crowns]/5" size 19 bold True color "#ffd166" yalign 0.5

                    text "Argent: $[player.cash]" size 21 bold True color "#6ee7b7" yalign 0.5
                    text "Rép:[st.reputation]" size 18 color "#f9a8d4" yalign 0.5
                    text "Inf:[st.influence]" size 18 color "#93c5fd" yalign 0.5
                    text "Con:[st.connections]" size 18 color "#fca5a5" yalign 0.5
                    text "Nicole:[st.assistant_points]pts" size 18 color "#fde68a" yalign 0.5
                    text "J[time_manager.day] ([time_manager.hour]:00)" size 17 color "#cbd5e1" yalign 0.5

                    textbutton "Carte":
                        xalign 1.0
                        yalign 0.5
                        background Solid("#7f1d1d")
                        hover_background Solid("#dc2626")
                        padding (18, 10)
                        text_color "#ffffff"
                        text_size 18
                        text_bold True
                        action [Function(vc_quit_club_to_map), Return("close")]

            # CORPS PRINCIPAL : MENU GAUCHE + CONTENU DROITE
            hbox:
                xsize 1890
                ysize 970
                xalign 0.5
                spacing 16

                frame:
                    background Solid("#120820DD")
                    xsize 320
                    ysize 960
                    padding (16, 14)
                    vbox:
                        spacing 8
                        $ btn_green = vc_ui("Venuss_Club_Green_Button")
                        $ btn_pink = vc_ui("Venuss_Club__Button_cut_no_shadow")
                        $ btn_silver = vc_ui("Venuss_Club__silver_button")

                        textbutton "OUVRIR LES CABINES\n(Lancer la soirée)":
                            xsize 288
                            ysize 82
                            background (Transform(btn_green, xysize=(288, 82)) if btn_green else Solid("#15803d"))
                            hover_background Solid("#22c55e")
                            text_color "#ffffff"
                            text_size 18
                            text_bold True
                            text_xalign 0.5
                            action Function(vc_act_open_night)

                        $ nav_items = [
                            ("club", "Hall & Missions"),
                            ("recruit", f"Recrutement ({len(avail_girls)})"),
                            ("staff", f"Personnel & Tenues ({len(rec_girls)})"),
                            ("upgrades", "Améliorations"),
                            ("policies", "Politiques du Club"),
                            ("backoffice", "Back Office"),
                            ("office", "Bureau (Nicole)"),
                            ("broker", "Power Broker & Crime"),
                            ("investors", "Investisseurs"),
                            ("health", "Santé & Familles"),
                            ("gallery", "Galerie Photos/Vidéos"),
                        ]
                        for tid, tlabel in nav_items:
                            $ is_sel = (vc_tab == tid)
                            textbutton tlabel:
                                xsize 288
                                ysize 50
                                background (Solid("#be185d") if is_sel else (Transform(btn_pink, xysize=(288, 50)) if btn_pink else Solid("#2e1845")))
                                hover_background Solid("#db2777")
                                text_color "#ffffff"
                                text_size 17
                                text_bold True
                                text_xalign 0.5
                                action Function(vc_open_tab, tid)

                        textbutton "Sync Girlpacks":
                            xsize 288
                            ysize 40
                            background (Transform(btn_silver, xysize=(288, 40)) if btn_silver else Solid("#334155"))
                            hover_background Solid("#475569")
                            text_color "#ffffff"
                            text_size 15
                            text_xalign 0.5
                            action Function(vc_act_rescan)

                        if vc_msg:
                            frame:
                                background Solid("#1e293bEE")
                                xsize 288
                                padding (10, 8)
                                text "[vc_safe_txt(vc_msg)]" size 14 color "#86efac"

                frame:
                    background Solid("#0f0719D4")
                    xsize 1544
                    ysize 960
                    padding (22, 18)
                    vbox:
                        spacing 12
                        if vc_tab == "club":
                            use vc_tab_club_home(st, rec_girls)
                        elif vc_tab == "recruit":
                            use vc_tab_recruit(st, avail_girls)
                        elif vc_tab == "staff":
                            use vc_tab_staff(st, rec_girls)
                        elif vc_tab == "upgrades":
                            use vc_tab_upgrades(st)
                        elif vc_tab == "policies":
                            use vc_tab_policies(st)
                        elif vc_tab == "backoffice":
                            use vc_tab_backoffice(st, rec_girls)
                        elif vc_tab == "office":
                            use vc_tab_office(st)
                        elif vc_tab == "broker":
                            use vc_tab_broker(st, rec_girls)
                        elif vc_tab == "investors":
                            use vc_tab_investors(st)
                        elif vc_tab == "health":
                            use vc_tab_health(st, rec_girls)
                        elif vc_tab == "gallery":
                            use vc_tab_gallery(st, girls_list)

    if vc_active_story is not None:
        use vc_story_overlay()

# ------------------------------------------------------------------
# SCÈNE TEMPS RÉEL DES CABINES (VIDÉOS CONTINUES + CLIENTS + CADEAUX + FINISHERS)
# ------------------------------------------------------------------
screen vc_night_shift_screen(st):
    $ ns = st.night_shift
    $ booth_bg = vc_ui("main_booth_area_01_16x9", "_mods/venus_club/images/booth_bg.png")
    if booth_bg:
        add booth_bg xysize (1920, 1080)
    else:
        add Solid("#12091c")
    add Solid("#07030D88")

    timer 0.5 repeat True action Function(vc_night_tick)

    vbox:
        xpos 0
        ypos 0
        xsize 1920
        ysize 1080
        spacing 8

        # BARRE DU HAUT : CHRONO + CONTRÔLES + ROSTER FILLES
        frame:
            background Solid("#140922F2")
            xsize 1920
            ysize 124
            padding (16, 8)
            hbox:
                spacing 16
                yalign 0.5

                vbox:
                    spacing 4
                    xsize 410
                    $ t_col = "#fca5a5" if ns.time_left < 20 else "#fde047"
                    hbox:
                        spacing 10
                        text "SOIRÉE : [vc_fmt_time(ns.time_left)]" size 25 bold True color t_col
                        if ns.theme_night:
                            text "THEME NIGHT !" size 16 bold True color "#ff5fb2" yalign 0.5
                    text "Gains ce soir : +$[ns.total_earned] | Clients : [ns.clients_served]" size 16 bold True color "#6ee7b7"
                    hbox:
                        spacing 6
                        textbutton ("Reprendre" if ns.paused else "Pause"):
                            background Solid("#334155")
                            hover_background Solid("#475569")
                            padding (10, 4)
                            text_size 14
                            text_color "#ffffff"
                            action Function(vc_night_toggle_pause)
                        textbutton ("x2" if ns.speed == 1 else "x1"):
                            background Solid("#1d4ed8")
                            hover_background Solid("#2563eb")
                            padding (10, 4)
                            text_size 14
                            text_color "#ffffff"
                            action Function(vc_night_toggle_speed)
                        textbutton "Auto-remplir":
                            background Solid("#0f766e")
                            hover_background Solid("#14b8a6")
                            padding (10, 4)
                            text_size 14
                            text_bold True
                            text_color "#ffffff"
                            action Function(vc_night_auto_fill)
                        textbutton "Fin soirée":
                            background Solid("#991b1b")
                            hover_background Solid("#dc2626")
                            padding (10, 4)
                            text_size 14
                            text_color "#ffffff"
                            action Function(vc_night_finish_now)

                vbox:
                    spacing 4
                    text "FILLES DISPONIBLES (cliquez une fille puis cliquez une cabine, ou 'Auto-remplir') :" size 14 bold True color "#f9a8d4"
                    viewport:
                        xsize 1440
                        ysize 82
                        clipping True
                        scrollbars "horizontal"
                        hbox:
                            spacing 10
                            for g in st.recruited_girls():
                                if g.broker_days_left == 0:
                                    $ b_num = ns.girl_in_any_booth(g.id)
                                    $ is_gsel = (ns.selected_girl_id == g.id)
                                    $ bg_g = Solid("#db2777") if is_gsel else (Solid("#1e293b") if b_num == 0 else Solid("#0f3d2e"))
                                    button:
                                        background bg_g
                                        hover_background Solid("#be185d")
                                        xsize 225
                                        ysize 74
                                        padding (8, 6)
                                        action Function(vc_night_select_girl, g.id)
                                        hbox:
                                            spacing 8
                                            if vc_image_exists(g.portrait):
                                                add Transform(g.portrait, xysize=(54, 60), fit="cover") yalign 0.5
                                            vbox:
                                                yalign 0.5
                                                text "[vc_safe_txt(g.name)]" size 15 bold True color "#ffffff"
                                                text "Én:[int(g.energy)]% | Open:[int(g.openness)]" size 12 color ("#86efac" if g.energy >= 30 else "#fca5a5")
                                                if b_num > 0:
                                                    text "En Cabine [b_num]" size 13 bold True color "#fde047"
                                                else:
                                                    text "Libre ([g.trait_name[:12]])" size 12 color "#cbd5e1"

        # CORPS DE LA SOIRÉE
        hbox:
            xsize 1896
            ysize 938
            xalign 0.5
            spacing 14

            # FILE D'ATTENTE DES CLIENTS
            frame:
                background Solid("#120820EA")
                xsize 370
                ysize 934
                padding (12, 12)
                vbox:
                    spacing 8
                    hbox:
                        spacing 8
                        $ wait_ico = vc_ui("waiting")
                        if wait_ico:
                            add Transform(wait_ico, xysize=(32, 32)) yalign 0.5
                        text "CLIENTS EN ATTENTE ([len(ns.waiting_clients)])" size 18 bold True color "#fde047" yalign 0.5

                    text "Cliquez un client puis cliquez une cabine prête." size 14 color "#cbd5e1"

                    viewport:
                        xsize 344
                        ysize 640
                        clipping True
                        scrollbars "vertical"
                        vbox:
                            spacing 8
                            for c in ns.waiting_clients:
                                $ is_csel = (ns.selected_client_id == c.id)
                                button:
                                    background (Solid("#2563eb") if is_csel else Solid("#1f1233"))
                                    hover_background Solid("#1d4ed8")
                                    xsize 332
                                    padding (10, 8)
                                    action Function(vc_night_select_client, c.id)
                                    hbox:
                                        spacing 10
                                        $ c_port = vc_ui("Client_Portrait_01")
                                        if c_port:
                                            add Transform(c_port, xysize=(56, 56), fit="cover") yalign 0.5
                                        $ grp_ico_name = "mafia_icon_1" if c.client_group == "CRIMINAL" else ("police_icon_1" if c.client_group == "POLITICIAN" else ("investorbutton" if c.client_group == "INVESTOR" else ""))
                                        $ grp_ico = vc_ui(grp_ico_name) if grp_ico_name else ""
                                        if grp_ico:
                                            add Transform(grp_ico, xysize=(26, 26), fit="contain") yalign 0.5
                                        vbox:
                                            spacing 2
                                            text "[vc_safe_txt(c.name)]" size 15 bold True color "#ffffff"
                                            text "[c.group_label] | x[c.multiplier]" size 13 color "#93c5fd"
                                            text "Aime: [vc_act_label(c.favorite_act)]" size 13 color "#f9a8d4"
                                            text "Finisher: [vc_fin_label(c.favorite_finisher)] ([int(c.wait_timer)]s)" size 12 color "#fde68a"

                            if not ns.waiting_clients:
                                text "De nouveaux clients arrivent..." size 15 italic True color "#94a3b8"

                    text "ÉVÉNEMENTS EN DIRECT" size 15 bold True color "#f9a8d4"
                    frame:
                        background Solid("#090410CC")
                        xsize 344
                        ysize 165
                        padding (8, 6)
                        viewport:
                            xsize 328
                            ysize 152
                            clipping True
                            scrollbars "vertical"
                            vbox:
                                spacing 3
                                for ev in ns.events_log:
                                    text "• [vc_safe_txt(ev)]" size 12 color "#cbd5e1"

            # GRILLE DES CABINES (1 À 5)
            viewport:
                xsize 1510
                ysize 934
                clipping True
                scrollbars "vertical"
                hbox:
                    box_wrap True
                    spacing 14
                    for b in ns.booths:
                        $ g = st.girls.get(b.girl_id) if b.girl_id else None
                        frame:
                            background Solid("#160b26EC")
                            xsize 488
                            ysize 456
                            padding (12, 10)
                            vbox:
                                spacing 6

                                hbox:
                                    xsize 464
                                    spacing 8
                                    text "CABINE [b.number]" size 19 bold True color "#ffd166"
                                    if g:
                                        text "• [vc_safe_txt(g.name)] ([int(g.energy)]%)" size 15 bold True color "#f9a8d4"
                                    else:
                                        text "• Vide" size 15 color "#94a3b8"
                                    if b.client:
                                        text "+$[b.earned]" size 17 bold True color "#6ee7b7" xalign 1.0

                                if b.is_empty():
                                    frame:
                                        background Solid("#0b0514AA")
                                        xsize 464
                                        ysize 370
                                        padding (16, 16)
                                        vbox:
                                            xalign 0.5
                                            yalign 0.5
                                            spacing 14
                                            $ mb_ico = vc_ui(f"Modular_Booths_0{min(6, b.number)}")
                                            if mb_ico:
                                                add Transform(mb_ico, xysize=(180, 120), fit="contain") xalign 0.5
                                            text "Cabine libre" size 18 color "#94a3b8" xalign 0.5
                                            if ns.selected_girl_id:
                                                textbutton "Placer la fille sélectionnée ici":
                                                    xalign 0.5
                                                    background Solid("#db2777")
                                                    hover_background Solid("#ec4899")
                                                    padding (16, 10)
                                                    text_size 16
                                                    text_bold True
                                                    text_color "#ffffff"
                                                    action Function(vc_night_click_booth, b.number)
                                            else:
                                                text "Sélectionnez une fille en haut ou cliquez 'Auto-remplir'." size 14 color "#cbd5e1" xalign 0.5

                                elif b.is_ready_for_client():
                                    frame:
                                        background Solid("#110820CC")
                                        xsize 464
                                        ysize 370
                                        padding (12, 12)
                                        vbox:
                                            xalign 0.5
                                            yalign 0.5
                                            spacing 10
                                            if g and vc_image_exists(g.portrait):
                                                add Transform(g.portrait, xysize=(160, 180), fit="cover") xalign 0.5
                                            text "[vc_safe_txt(g.name if g else '')] attend un client..." size 17 bold True color "#fde047" xalign 0.5
                                            hbox:
                                                xalign 0.5
                                                spacing 10
                                                if ns.selected_client_id:
                                                    textbutton "Envoyer le client ici":
                                                        background Solid("#16a34a")
                                                        hover_background Solid("#22c55e")
                                                        padding (14, 10)
                                                        text_size 16
                                                        text_bold True
                                                        text_color "#ffffff"
                                                        action Function(vc_night_click_booth, b.number)
                                                textbutton "Libérer":
                                                    background Solid("#475569")
                                                    hover_background Solid("#64748b")
                                                    padding (12, 10)
                                                    text_size 15
                                                    text_color "#ffffff"
                                                    action Function(vc_night_free_girl, b.number)

                                else:
                                    # LECTEUR VIDÉO PERSISTANT SUR CANAL DÉDIÉ (NE REDÉMARRE PAS !)
                                    hbox:
                                        spacing 10
                                        frame:
                                            background Solid("#000000")
                                            xsize 300
                                            ysize 170
                                            padding (0, 0)
                                            $ b_mov = b.get_movie_widget()
                                            if b_mov is not None:
                                                add Transform(b_mov, xysize=(300, 170), fit="contain")
                                            elif g and vc_image_exists(g.portrait):
                                                add Transform(g.portrait, xysize=(300, 170), fit="contain") xalign 0.5 yalign 0.5

                                        vbox:
                                            spacing 5
                                            xsize 154
                                            text "[vc_safe_txt(b.client.type_label)]" size 14 bold True color "#93c5fd"
                                            text "Bonheur: [int(b.client.happiness)]%" size 14 bold True color ("#86efac" if b.client.happiness >= 60 else "#fde047")
                                            bar:
                                                value int(b.client.happiness)
                                                range 100
                                                xsize 144
                                                ysize 10
                                                left_bar Solid("#22c55e" if b.client.happiness >= 60 else "#eab308")
                                                right_bar Solid("#334155")
                                            if b.finishing_key:
                                                text "FINISHER: [vc_fin_label(b.finishing_key)]" size 14 bold True color "#ff5fb2"
                                                text "([int(b.finishing_timer) + 1]s)" size 14 color "#fde047"
                                            elif not b.finished:
                                                text "Temps: [int(b.time_left)]s" size 14 bold True color "#ffffff"
                                                bar:
                                                    value max(0.0, b.duration - b.time_left)
                                                    range max(1.0, b.duration)
                                                    xsize 144
                                                    ysize 10
                                                    left_bar Solid("#ec4899")
                                                    right_bar Solid("#334155")
                                            else:
                                                text "FINISHER PRÊT !" size 15 bold True color "#ff5fb2"
                                            textbutton "Zoom / Peek":
                                                xsize 144
                                                background Solid("#7c3aed")
                                                hover_background Solid("#8b5cf6")
                                                padding (8, 6)
                                                text_size 14
                                                text_bold True
                                                text_color "#ffffff"
                                                action Function(vc_night_zoom, b.number)

                                    hbox:
                                        spacing 8
                                        xsize 464
                                        textbutton "<":
                                            xsize 46
                                            ysize 34
                                            background Solid("#334155")
                                            hover_background Solid("#475569")
                                            text_color "#ffffff"
                                            text_bold True
                                            action Function(vc_night_cycle_act, b.number, -1)
                                        frame:
                                            background Solid("#261440")
                                            xsize 356
                                            ysize 34
                                            padding (6, 4)
                                            text "Acte : [vc_act_label(b.current_act)]" size 15 bold True color "#ffffff" xalign 0.5 yalign 0.5
                                        textbutton ">":
                                            xsize 46
                                            ysize 34
                                            background Solid("#334155")
                                            hover_background Solid("#475569")
                                            text_color "#ffffff"
                                            text_bold True
                                            action Function(vc_night_cycle_act, b.number, 1)

                                    if b.finishing_key:
                                        frame:
                                            background Solid("#4a044eEE")
                                            xsize 464
                                            ysize 84
                                            padding (10, 8)
                                            hbox:
                                                spacing 12
                                                yalign 0.5
                                                text "Vidéo Finisher en cours..." size 16 bold True color "#fde047" yalign 0.5
                                                textbutton "Encaisser maintenant":
                                                    background Solid("#16a34a")
                                                    hover_background Solid("#22c55e")
                                                    padding (12, 8)
                                                    text_size 15
                                                    text_bold True
                                                    text_color "#ffffff"
                                                    action Function(vc_night_finish_collect_now, b.number)

                                    elif b.help_asked and not b.finished:
                                        frame:
                                            background Solid("#7c2d12EE")
                                            xsize 464
                                            ysize 66
                                            padding (8, 4)
                                            hbox:
                                                spacing 8
                                                yalign 0.5
                                                text "Demande [b.help_asked] ([int(b.help_timer)]s):" size 14 bold True color "#fde047" yalign 0.5
                                                for htype in ("drink", "cigarette", "pill", "condom"):
                                                    $ h_ico = vc_help_icon(htype)
                                                    button:
                                                        background (Solid("#15803d") if htype == b.help_asked else Solid("#334155"))
                                                        hover_background Solid("#22c55e")
                                                        xsize 50
                                                        ysize 50
                                                        padding (4, 4)
                                                        action Function(vc_night_help, b.number, htype)
                                                        if h_ico:
                                                            add Transform(h_ico, xysize=(40, 40), fit="contain") xalign 0.5 yalign 0.5
                                                        else:
                                                            text "[htype[:3]]" size 12 color "#ffffff" xalign 0.5 yalign 0.5

                                    elif b.finished:
                                        frame:
                                            background Solid("#3b0764EE")
                                            xsize 464
                                            ysize 168
                                            padding (8, 6)
                                            vbox:
                                                spacing 4
                                                text "Choisissez le Finisher (Favori: [vc_fin_label(b.client.favorite_finisher)]) :" size 13 bold True color "#fde68a"
                                                hbox:
                                                    box_wrap True
                                                    spacing 6
                                                    for fkey, flbl, req_pol in VC_FINISHERS:
                                                        $ f_ok = (req_pol is None or st.has_policy(req_pol) or fkey in ("Inside/Creampie", "Body/Body", "Facial/Face"))
                                                        if f_ok:
                                                            textbutton flbl:
                                                                background (Solid("#db2777") if fkey == b.client.favorite_finisher else Solid("#4c1d95"))
                                                                hover_background Solid("#ec4899")
                                                                padding (10, 5)
                                                                text_size 14
                                                                text_bold True
                                                                text_color "#ffffff"
                                                                action Function(vc_night_finisher, b.number, fkey)
                                                    if not b.extended:
                                                        textbutton "+Prolonger":
                                                            background Solid("#0369a1")
                                                            hover_background Solid("#0284c7")
                                                            padding (10, 5)
                                                            text_size 14
                                                            text_color "#ffffff"
                                                            action Function(vc_night_extend, b.number)
                                    else:
                                        text "Favori client : [vc_act_label(b.client.favorite_act)] / [vc_fin_label(b.client.favorite_finisher)]" size 13 color "#cbd5e1"

    # POPUP ZOOM CABINE EN DIRECT (RÉUTILISE LA MÊME VIDÉO SANS RECOMMENCER !)
    if ns.zoomed_booth_num is not None:
        $ zb = ns.booths[ns.zoomed_booth_num - 1]
        $ zg = st.girls.get(zb.girl_id) if zb.girl_id else None
        frame:
            background Solid("#05020AE8")
            xpos 0
            ypos 0
            xsize 1920
            ysize 1080
            padding (40, 30)
            vbox:
                xalign 0.5
                spacing 14
                hbox:
                    xsize 1600
                    spacing 20
                    text "CABINE [zb.number] — [vc_safe_txt(zg.name if zg else '')] — Acte : [vc_act_label(zb.current_act)]" size 26 bold True color "#ff5fb2"
                    if zb.client:
                        text "Bonheur [int(zb.client.happiness)]% | +$[zb.earned]" size 22 bold True color "#6ee7b7"
                    textbutton "Fermer Zoom":
                        xalign 1.0
                        background Solid("#7f1d1d")
                        hover_background Solid("#dc2626")
                        padding (16, 8)
                        text_size 18
                        text_color "#ffffff"
                        action Function(vc_night_zoom, None)

                frame:
                    background Solid("#000000")
                    xsize 1280
                    ysize 720
                    xalign 0.5
                    $ zb_mov = zb.get_movie_widget()
                    if zb_mov is not None:
                        add Transform(zb_mov, xysize=(1280, 720), fit="contain")
                    elif zg and vc_image_exists(zg.portrait):
                        add Transform(zg.portrait, xysize=(1280, 720), fit="contain") xalign 0.5 yalign 0.5

                hbox:
                    xalign 0.5
                    spacing 14
                    textbutton "< Acte précédent":
                        background Solid("#334155")
                        hover_background Solid("#475569")
                        padding (16, 10)
                        text_size 18
                        text_color "#ffffff"
                        action Function(vc_night_cycle_act, zb.number, -1)
                    textbutton "Acte suivant >":
                        background Solid("#334155")
                        hover_background Solid("#475569")
                        padding (16, 10)
                        text_size 18
                        text_color "#ffffff"
                        action Function(vc_night_cycle_act, zb.number, 1)

                    if zb.help_asked and not zb.finished:
                        for htype in ("drink", "cigarette", "pill", "condom"):
                            textbutton "Donner [htype]":
                                background (Solid("#16a34a") if htype == zb.help_asked else Solid("#475569"))
                                padding (14, 10)
                                text_size 16
                                text_color "#ffffff"
                                action Function(vc_night_help, zb.number, htype)

                    if zb.finished and not zb.finishing_key:
                        for fkey, flbl, req_pol in VC_FINISHERS:
                            $ f_ok = (req_pol is None or st.has_policy(req_pol) or fkey in ("Inside/Creampie", "Body/Body", "Facial/Face"))
                            if f_ok:
                                textbutton "Finisher: [flbl]":
                                    background Solid("#db2777")
                                    hover_background Solid("#ec4899")
                                    padding (14, 10)
                                    text_size 16
                                    text_bold True
                                    text_color "#ffffff"
                                    action Function(vc_night_finisher, zb.number, fkey)
                    elif zb.finishing_key:
                        textbutton "Encaisser maintenant":
                            background Solid("#16a34a")
                            padding (14, 10)
                            text_size 16
                            text_bold True
                            text_color "#ffffff"
                            action Function(vc_night_finish_collect_now, zb.number)

    if ns.show_recap:
        frame:
            background Solid("#090412F2")
            xpos 0
            ypos 0
            xsize 1920
            ysize 1080
            frame:
                background Solid("#1a0d2e")
                xalign 0.5
                yalign 0.5
                xsize 760
                padding (36, 32)
                vbox:
                    spacing 14
                    text "BILAN DE LA SOIRÉE" size 32 bold True color "#ffd166" xalign 0.5
                    text "Clients servis : [ns.clients_served]" size 22 color "#ffffff"
                    text "Recette nette versée à votre portefeuille : +$[ns.total_earned]" size 24 bold True color "#6ee7b7"
                    text "Réputation gagnée : +[ns.rep_earned]" size 20 color "#f9a8d4"
                    text "Influence gagnée : +[ns.inf_earned]" size 20 color "#93c5fd"
                    text "Connexions gagnées : +[ns.con_earned]" size 20 color "#fca5a5"
                    text "Points Assistante (Nicole) : +[ns.ap_earned]" size 20 color "#fde68a"
                    null height 10
                    textbutton "Encaisser et revenir au Club (+3h)":
                        xalign 0.5
                        background Solid("#16a34a")
                        hover_background Solid("#22c55e")
                        padding (24, 14)
                        text_size 20
                        text_bold True
                        text_color "#ffffff"
                        action Function(vc_night_close_recap)

# ------------------------------------------------------------------
# SOUS-ÉCRANS DU HUB CLUB
# ------------------------------------------------------------------
screen vc_tab_club_home(st, rec_girls):
    text "HALL DU VENUS'S CLUB — MISSIONS & HISTOIRE" size 27 bold True color "#ffd166"
    text "[vc_safe_txt(st.last_shift_report)]" size 17 color "#86efac"
    hbox:
        spacing 14
        text "Cabines actives : [st.max_booths()]/5 | Filles : [len(rec_girls)] | Politiques : [len(st.policies)]" size 17 color "#e2e8f0" yalign 0.5
        textbutton ("Theme Night : ACTIVE" if st.theme_night_active else "Activer Theme Night"):
            background (Solid("#db2777") if st.theme_night_active else Solid("#334155"))
            hover_background Solid("#ec4899")
            padding (12, 6)
            text_size 15
            text_color "#ffffff"
            action Function(vc_act_toggle_theme)
        textbutton "Dialogue Intro":
            background Solid("#4c1d95")
            hover_background Solid("#6d28d9")
            padding (12, 6)
            text_size 15
            text_color "#ffffff"
            action Function(vc_start_story, "nicole_intro")
        textbutton "Rencontrer Nicolette Shea (Mafia)":
            background Solid("#7f1d1d")
            hover_background Solid("#dc2626")
            padding (12, 6)
            text_size 15
            text_color "#ffffff"
            action Function(vc_start_story, "gespote_meeting")

    viewport:
        xsize 1490
        ysize 760
        clipping True
        scrollbars "vertical"
        vbox:
            spacing 10
            text "MISSIONS PRINCIPALES DU CLUB :" size 20 bold True color "#f9a8d4"
            for m in VC_MISSIONS:
                $ done = m["id"] in st.completed_missions
                $ ready = st.check_mission_ready(m["id"])
                frame:
                    background (Solid("#113322DD") if done else Solid("#1b0e2eDD"))
                    xsize 1460
                    padding (12, 10)
                    hbox:
                        xsize 1430
                        vbox:
                            xsize 1100
                            spacing 3
                            text "[vc_safe_txt(m['title'])]" size 18 bold True color ("#86efac" if done else "#ffffff")
                            text "[vc_safe_txt(m['desc'])]" size 14 color "#cbd5e1"
                            text "Objectif : [vc_safe_txt(m['req_text'])]  |  Récompense : [vc_safe_txt(m['reward_text'])]" size 14 color "#fde68a"
                        if done:
                            text "TERMINÉE" size 16 bold True color "#86efac" yalign 0.5
                        elif ready:
                            textbutton "Valider & Récompense":
                                yalign 0.5
                                background Solid("#16a34a")
                                hover_background Solid("#22c55e")
                                padding (14, 8)
                                text_size 15
                                text_bold True
                                text_color "#ffffff"
                                action Function(vc_act_claim_mission, m["id"])
                        else:
                            text "En cours" size 15 color "#94a3b8" yalign 0.5

            null height 8
            text "Équipe prête pour la soirée :" size 20 bold True color "#f9a8d4"
            hbox:
                box_wrap True
                spacing 12
                for g in rec_girls:
                    frame:
                        background Solid("#1b0e2eDD")
                        xsize 470
                        ysize 155
                        padding (12, 10)
                        hbox:
                            spacing 12
                            if vc_image_exists(g.portrait):
                                add Transform(g.portrait, xysize=(105, 132), fit="cover")
                            vbox:
                                spacing 3
                                text "[vc_safe_txt(g.name)]" size 18 bold True color "#ffffff"
                                text "Trait: [vc_safe_txt(g.trait_name)]" size 13 color "#93c5fd"
                                text "Én:[int(g.energy)]% | Open:[int(g.openness)] | Tenue:[vc_safe_txt(g.costume_name or 'Standard')]" size 13 color "#fde047"
                                text "Dance:[g.dancing] Pose:[g.posing] Oral:[g.oral] Sex:[g.sex]" size 13 color "#cbd5e1"
                                text "Photos: [len(g.images)] | Vidéos: [len(g.videos)]" size 13 color "#86efac"

screen vc_tab_recruit(st, avail_girls):
    text "RECRUTEMENT DES FILLES" size 28 bold True color "#ffd166"
    viewport:
        xsize 1490
        ysize 820
        clipping True
        scrollbars "vertical"
        vbox:
            spacing 12
            for g in avail_girls:
                frame:
                    background Solid("#1b0e2eDD")
                    xsize 1460
                    padding (14, 12)
                    hbox:
                        spacing 16
                        if vc_image_exists(g.portrait):
                            add Transform(g.portrait, xysize=(110, 136), fit="cover")
                        vbox:
                            spacing 4
                            xsize 980
                            text "[vc_safe_txt(g.name)] — Trait: [vc_safe_txt(g.trait_name)]" size 21 bold True color "#ffffff"
                            text "Coût: $[g.money_cost()] | Rép:[g.rep_cost()] | Inf:[g.inf_cost()] | Con:[g.con_cost()]" size 16 color "#fde047"
                            text "Dance:[g.dancing] Pose:[g.posing] Oral:[g.oral] Sex:[g.sex] | Médias: [len(g.images)] img / [len(g.videos)] vid" size 15 color "#cbd5e1"
                            if g.bio:
                                text "[vc_safe_txt(g.bio[:160])]" size 14 color "#94a3b8"
                        textbutton "Recruter":
                            yalign 0.5
                            background Solid("#16a34a")
                            hover_background Solid("#22c55e")
                            padding (20, 12)
                            text_size 18
                            text_bold True
                            text_color "#ffffff"
                            action Function(vc_act_recruit, g.id)
            if not avail_girls:
                text "Toutes les filles disponibles ont déjà été recrutées !" size 20 color "#86efac"

screen vc_tab_staff(st, rec_girls):
    text "PERSONNEL, LEÇONS & TENUES (WARDROBE)" size 28 bold True color "#ffd166"
    viewport:
        xsize 1490
        ysize 820
        clipping True
        scrollbars "vertical"
        vbox:
            spacing 12
            for g in rec_girls:
                frame:
                    background Solid("#1b0e2eDD")
                    xsize 1460
                    padding (14, 12)
                    vbox:
                        spacing 8
                        hbox:
                            spacing 16
                            if vc_image_exists(g.portrait):
                                add Transform(g.portrait, xysize=(110, 136), fit="cover")
                            vbox:
                                spacing 4
                                xsize 860
                                text "[vc_safe_txt(g.name)] — Énergie [int(g.energy)]% | Openness [int(g.openness)]" size 21 bold True color "#ffffff"
                                text "Trait : [vc_safe_txt(g.trait_name)] — [vc_safe_txt(g.trait_desc)]" size 14 color "#93c5fd"
                                text "Dance:[g.dancing] | Pose:[g.posing] | Fore:[g.foreplay] | Oral:[g.oral] | Sex:[g.sex] | Pop:[g.popularity]" size 15 color "#cbd5e1"
                                text "Tenue : [vc_safe_txt(g.costume_name or 'Aucune')] | Back Office : [g.backoffice_job]" size 15 color "#fde047"
                            vbox:
                                spacing 6
                                yalign 0.5
                                textbutton "Donner une leçon ($150)":
                                    xsize 280
                                    background Solid("#2563eb")
                                    hover_background Solid("#3b82f6")
                                    padding (12, 8)
                                    text_size 15
                                    text_color "#ffffff"
                                    action Function(vc_act_lesson, g.id)
                                textbutton "Négociateur (-5 Inf, +15 Open)":
                                    xsize 280
                                    background Solid("#991b1b")
                                    hover_background Solid("#dc2626")
                                    padding (12, 8)
                                    text_size 15
                                    text_color "#ffffff"
                                    action Function(vc_act_negotiator, g.id)
                        hbox:
                            box_wrap True
                            spacing 6
                            text "Tenues :" size 14 bold True color "#f9a8d4" yalign 0.5
                            for c in VC_COSTUMES[:6]:
                                $ cname = c["name"]
                                $ owned = cname in st.unlocked_costumes
                                $ worn = (g.costume_name == cname)
                                $ ccost = int(c["pricesMoney"][0])
                                textbutton ("[vc_safe_txt(c['subNames'][0])]" if owned else "[vc_safe_txt(c['subNames'][0])] ($[ccost])"):
                                    background (Solid("#db2777") if worn else (Solid("#0f766e") if owned else Solid("#334155")))
                                    padding (10, 5)
                                    text_size 13
                                    text_color "#ffffff"
                                    action Function(vc_act_equip_costume, g.id, cname)

screen vc_tab_upgrades(st):
    text "AMÉLIORATIONS DU CLUB (BUILDER)" size 28 bold True color "#ffd166"
    viewport:
        xsize 1490
        ysize 820
        clipping True
        scrollbars "vertical"
        vbox:
            spacing 10
            for imp in VC_IMPROVEMENTS:
                $ lvl = st.improvement_level(imp["name"])
                $ max_lvl = int(imp.get("maxLevel", 1))
                $ ok, msg = st.can_buy_improvement(imp)
                $ ico = vc_imp_image(imp["name"])
                frame:
                    background Solid("#1b0e2eDD")
                    xsize 1460
                    padding (12, 10)
                    hbox:
                        spacing 14
                        if ico:
                            add Transform(ico, xysize=(110, 74), fit="cover") yalign 0.5
                        vbox:
                            xsize 960
                            spacing 4
                            text "[vc_safe_txt(imp['name'])] (Niv. [lvl]/[max_lvl])" size 20 bold True color "#ffffff"
                            text "[vc_safe_txt(imp.get('description', ''))]" size 15 color "#cbd5e1"
                        if lvl >= max_lvl:
                            text "MAX" size 18 bold True color "#86efac" yalign 0.5
                        else:
                            textbutton "Acheter ([vc_safe_txt(msg)])":
                                yalign 0.5
                                background (Solid("#2563eb") if ok else Solid("#334155"))
                                hover_background Solid("#3b82f6")
                                padding (14, 10)
                                text_size 16
                                text_color "#ffffff"
                                action Function(vc_act_buy_imp, imp["name"])

screen vc_tab_policies(st):
    text "POLITIQUES DU CLUB (ACTES & FINISHERS)" size 28 bold True color "#ffd166"
    viewport:
        xsize 1490
        ysize 820
        clipping True
        scrollbars "vertical"
        vbox:
            spacing 10
            for pol in VC_POLICIES:
                $ active = st.has_policy(pol["name"])
                $ ok, msg = st.can_buy_policy(pol)
                $ pico = vc_pol_image(pol["name"])
                frame:
                    background (Solid("#113322DD") if active else Solid("#1b0e2eDD"))
                    xsize 1460
                    padding (12, 10)
                    hbox:
                        spacing 14
                        if pico:
                            add Transform(pico, xysize=(110, 74), fit="cover") yalign 0.5
                        vbox:
                            xsize 960
                            spacing 4
                            text "[vc_safe_txt(pol['name'])] (Openness min: [pol.get('minOpenness', 0)])" size 20 bold True color ("#86efac" if active else "#ffffff")
                            text "[vc_safe_txt(pol.get('description', ''))]" size 15 color "#cbd5e1"
                        if active:
                            text "ACTIVE" size 18 bold True color "#86efac" yalign 0.5
                        else:
                            textbutton "Adopter ([vc_safe_txt(msg)])":
                                yalign 0.5
                                background (Solid("#db2777") if ok else Solid("#334155"))
                                hover_background Solid("#ec4899")
                                padding (14, 10)
                                text_size 16
                                text_color "#ffffff"
                                action Function(vc_act_buy_pol, pol["name"])

screen vc_tab_backoffice(st, rec_girls):
    text "BACK OFFICE (GESTION QUOTIDIENNE)" size 28 bold True color "#ffd166"
    text "Assignez une fille à un poste de soutien actif entre deux journées." size 17 color "#cbd5e1"
    viewport:
        xsize 1490
        ysize 780
        clipping True
        scrollbars "vertical"
        vbox:
            spacing 12
            for g in rec_girls:
                frame:
                    background Solid("#1b0e2eDD")
                    xsize 1460
                    padding (12, 10)
                    vbox:
                        spacing 8
                        text "[vc_safe_txt(g.name)] (Spécialité conseillée : [g.trait_job]) — Poste actuel : [g.backoffice_job]" size 19 bold True color "#ffffff"
                        hbox:
                            box_wrap True
                            spacing 8
                            textbutton "Aucun":
                                background (Solid("#db2777") if g.backoffice_job == "NONE" else Solid("#334155"))
                                padding (12, 6)
                                text_size 15
                                text_color "#ffffff"
                                action Function(vc_act_set_bo_job, g.id, "NONE")
                            for jid, jlbl, jdesc in VC_BACKOFFICE_JOBS:
                                textbutton jlbl:
                                    background (Solid("#16a34a") if g.backoffice_job == jid else Solid("#334155"))
                                    hover_background Solid("#22c55e")
                                    padding (12, 6)
                                    text_size 15
                                    text_color "#ffffff"
                                    action Function(vc_act_set_bo_job, g.id, jid)

screen vc_tab_office(st):
    text "BUREAU DE NICOLE — POINTS : [st.assistant_points] | OPENNESS : [st.assistant_openness]%" size 27 bold True color "#ffd166"
    hbox:
        spacing 20
        vbox:
            spacing 10
            xsize 260
            $ nic_p = st.nicole_portrait()
            if nic_p:
                add Transform(nic_p, xysize=(250, 340), fit="cover")
            textbutton "Échanger $100 -> 20 Pts":
                xsize 250
                background Solid("#0f766e")
                hover_background Solid("#14b8a6")
                padding (12, 8)
                text_size 15
                text_color "#ffffff"
                action Function(vc_act_exchange_ap)
            textbutton "Date : Bar avec Nicole":
                xsize 250
                background Solid("#be185d")
                hover_background Solid("#db2777")
                padding (12, 8)
                text_size 15
                text_color "#ffffff"
                action Function(vc_start_story, "nicole_date_bar")
            textbutton "Date : Match de Tennis":
                xsize 250
                background Solid("#1d4ed8")
                hover_background Solid("#2563eb")
                padding (12, 8)
                text_size 15
                text_color "#ffffff"
                action Function(vc_start_story, "nicole_date_tennis")
            textbutton "Scène : Soirée tardive":
                xsize 250
                background Solid("#4c1d95")
                hover_background Solid("#6d28d9")
                padding (12, 8)
                text_size 15
                text_color "#ffffff"
                action Function(vc_start_story, "nicole_late_night")

        vbox:
            spacing 10
            text "Boutique de Nicole (Tenues, Dates & Progression) :" size 20 bold True color "#f9a8d4"
            viewport:
                xsize 1200
                ysize 760
                clipping True
                scrollbars "vertical"
                vbox:
                    spacing 8
                    for ai in VC_ASSISTANT_ITEMS:
                        $ alvl = int(st.assistant_items.get(ai["name"], 0))
                        $ amax = int(ai.get("maxLevel", 1))
                        $ costs = ai.get("priceAssistantPoints") or [50]
                        $ cost = int(costs[min(alvl, len(costs) - 1)])
                        frame:
                            background Solid("#1b0e2eDD")
                            xsize 1160
                            padding (12, 8)
                            hbox:
                                xsize 1130
                                vbox:
                                    xsize 880
                                    text "[vc_safe_txt(ai['name'])] (Niv. [alvl]/[amax])" size 18 bold True color "#ffffff"
                                    text "[vc_safe_txt(ai.get('description', ''))]" size 14 color "#cbd5e1"
                                if alvl >= amax:
                                    text "MAX" size 16 bold True color "#86efac" yalign 0.5
                                else:
                                    textbutton "Débloquer ([cost] pts)":
                                        yalign 0.5
                                        background (Solid("#db2777") if st.assistant_points >= cost else Solid("#334155"))
                                        padding (12, 8)
                                        text_size 15
                                        text_color "#ffffff"
                                        action Function(vc_act_buy_assistant, ai["name"])

screen vc_tab_broker(st, rec_girls):
    text "CRIME OFFICE (MAFIA GESPOTE) & 3 POWER BROKERS" size 28 bold True color "#fca5a5"
    viewport:
        xsize 1490
        ysize 820
        clipping True
        scrollbars "vertical"
        vbox:
            spacing 12
            text "CONTRATS POWER BROKERS (envoyez une fille pendant 2 jours pour de grosses récompenses) :" size 19 bold True color "#fde047"
            for br in VC_BROKERS:
                frame:
                    background Solid("#2a0f1dDD")
                    xsize 1460
                    padding (12, 10)
                    vbox:
                        spacing 6
                        text "[vc_safe_txt(br['title'])] (Coût : [br['rep_cost']] Réputation | Durée : [br['days']] jours)" size 19 bold True color "#fca5a5"
                        text "[vc_safe_txt(br['desc'])]" size 15 color "#cbd5e1"
                        hbox:
                            box_wrap True
                            spacing 8
                            for g in rec_girls[:6]:
                                if g.broker_days_left > 0:
                                    text "[vc_safe_txt(g.name)] (en mission: [g.broker_days_left]j)" size 14 color "#fde047" yalign 0.5
                                else:
                                    textbutton "Envoyer [vc_safe_txt(g.name)]":
                                        background Solid("#991b1b")
                                        hover_background Solid("#dc2626")
                                        padding (10, 6)
                                        text_size 14
                                        text_color "#ffffff"
                                        action Function(vc_act_send_broker, g.id, br["id"])

            null height 8
            text "SERVICES DE LA FAMILLE GESPOTE (livraisons automatiques en cabine, Coach, Masseur) :" size 19 bold True color "#f9a8d4"
            for sv in VC_CRIME_SERVICES:
                if sv["name"] != "Test":
                    $ on = bool(st.crime_services.get(sv["name"], False))
                    frame:
                        background (Solid("#3f121dDD") if on else Solid("#1b0e2eDD"))
                        xsize 1460
                        padding (12, 10)
                        hbox:
                            xsize 1430
                            vbox:
                                xsize 1120
                                text "[vc_safe_txt(sv['name'])]" size 19 bold True color ("#86efac" if on else "#ffffff")
                                text "[vc_safe_txt(sv.get('description', ''))] ($[sv.get('pricePerDayMoney', 0)]/jour | Inf/Con req: [sv.get('priceToAccess', 0)])" size 14 color "#cbd5e1"
                            textbutton ("ACTIF (Couper)" if on else "Activer"):
                                yalign 0.5
                                background (Solid("#15803d") if on else Solid("#991b1b"))
                                padding (16, 10)
                                text_size 15
                                text_color "#ffffff"
                                action Function(vc_act_toggle_svc, sv["name"])

screen vc_tab_investors(st):
    text "INVESTISSEURS DU CLUB (REVENUS PASSIFS QUOTIDIENS)" size 28 bold True color "#ffd166"
    viewport:
        xsize 1490
        ysize 820
        clipping True
        scrollbars "vertical"
        vbox:
            spacing 12
            for inv in VC_INVESTORS:
                $ active = inv["id"] in st.active_investors
                $ ok = st.check_investor(inv)
                $ i_ico = vc_ui(inv["img"])
                frame:
                    background (Solid("#113322DD") if active else Solid("#1b0e2eDD"))
                    xsize 1460
                    padding (14, 12)
                    hbox:
                        spacing 16
                        if i_ico:
                            add Transform(i_ico, xysize=(140, 100), fit="cover") yalign 0.5
                        vbox:
                            xsize 940
                            spacing 4
                            text "[vc_safe_txt(inv['name'])]" size 21 bold True color ("#86efac" if active else "#ffffff")
                            text "Condition : [vc_safe_txt(inv['req_label'])]" size 16 color "#fde047"
                            text "Avantage : [vc_safe_txt(inv['bonus_desc'])]" size 15 color "#cbd5e1"
                        if active:
                            text "PARTENAIRE ACTIF" size 17 bold True color "#86efac" yalign 0.5
                        else:
                            textbutton "Signer le contrat":
                                yalign 0.5
                                background (Solid("#16a34a") if ok else Solid("#334155"))
                                hover_background Solid("#22c55e")
                                padding (16, 10)
                                text_size 16
                                text_color "#ffffff"
                                action Function(vc_act_activate_investor, inv["id"])

screen vc_tab_health(st, rec_girls):
    text "SANTÉ, MATERNITÉ & FAMILLES" size 28 bold True color "#f9a8d4"
    text "Les suivis médicaux et thèmes de campagne sont facultatifs ; chaque thème requiert l'accord explicite de la fille concernée." size 15 color "#cbd5e1"
    hbox:
        spacing 10
        textbutton ("Ouvrir la clinique ($1 500)" if not st.clinic_level else "Clinique ouverte"):
            background Solid("#0f766e")
            hover_background Solid("#14b8a6")
            padding (12, 8)
            text_size 15
            text_color "#ffffff"
            action Function(vc_health_action, "clinic")
        if st.clinic_level:
            textbutton ("Prévention : ON" if st.contraception_active else "Activer prévention"):
                background Solid("#2563eb")
                hover_background Solid("#3b82f6")
                padding (12, 8)
                text_size 15
                text_color "#ffffff"
                action Function(vc_health_action, "contraception")
        textbutton ("Ouvrir la crèche ($2 500)" if not st.nursery_level else "Crèche ouverte"):
            background Solid("#7e22ce")
            hover_background Solid("#9333ea")
            padding (12, 8)
            text_size 15
            text_color "#ffffff"
            action Function(vc_health_action, "nursery")

    viewport:
        xsize 1490
        ysize 755
        clipping True
        scrollbars "vertical"
        vbox:
            spacing 10
            if st.babies:
                text "CRÈCHE — [len(st.babies)] bébé(s)" size 21 bold True color "#fde68a"
                for baby in st.babies:
                    frame:
                        background Solid("#2b1c35EE")
                        xsize 1450
                        padding (10, 8)
                        hbox:
                            spacing 14
                            text "[vc_safe_txt(baby['name'])] · [baby['days_old']] jour(s) · Santé : [baby['health']]/100" size 17 color "#ffffff" yalign 0.5
                            textbutton ("Soins du jour ($50)" if st.nursery_level else "Soins du jour ($100)"):
                                background Solid("#0f766e")
                                hover_background Solid("#14b8a6")
                                padding (10, 6)
                                text_size 14
                                text_color "#ffffff"
                                action Function(vc_baby_care, baby['id'])
            text "SUIVI DES FILLES RECRUTÉES" size 21 bold True color "#f9a8d4"
            for g in rec_girls:
                $ preg_state = (f"Grossesse : jour {g.pregnancy_days}/7" if g.pregnancy_days > 0 else (f"Post-partum : {g.postpartum_days} jour(s) de repos" if g.postpartum_days > 0 else "Pas de grossesse en cours"))
                $ sti_state = (", ".join(g.sti_infections) if g.sti_tested and g.sti_infections else ("aucune infection détectée" if g.sti_tested else "dépistage à jour"))
                frame:
                    background Solid("#1b0e2eEE")
                    xsize 1450
                    padding (12, 10)
                    vbox:
                        spacing 6
                        text "[vc_safe_txt(g.name)] — [preg_state] | Allaitement : [g.lactation_days] jour(s) restant(s) | IST : [sti_state]" size 16 bold True color "#ffffff"
                        text "Fertilité : [ 'activée' if g.fertility_enabled else 'désactivée' ] · Congé maternité : [ 'oui' if g.maternity_leave else 'non' ] · Suivis prénataux : [getattr(g, 'prenatal_visits', 0)]" size 14 color "#cbd5e1"
                        hbox:
                            box_wrap True
                            spacing 6
                            if st.clinic_level:
                                textbutton "Dépister ($100)":
                                    background Solid("#1d4ed8")
                                    padding (8, 5)
                                    text_size 13
                                    text_color "#ffffff"
                                    action Function(vc_health_action, "test", g.id)
                                if g.sti_tested and g.sti_infections:
                                    textbutton "Traiter ($[350 * len(g.sti_infections)])":
                                        background Solid("#15803d")
                                        padding (8, 5)
                                        text_size 13
                                        text_color "#ffffff"
                                        action Function(vc_health_action, "treat", g.id)
                                if g.pregnancy_days > 0:
                                    textbutton "Suivi prénatal ($200)":
                                        background Solid("#7e22ce")
                                        padding (8, 5)
                                        text_size 13
                                        text_color "#ffffff"
                                        action Function(vc_health_action, "prenatal", g.id)
                            textbutton ("Fertilité : ON" if g.fertility_enabled else "Activer suivi fertilité"):
                                background Solid("#9a3412")
                                padding (8, 5)
                                text_size 13
                                text_color "#ffffff"
                                action Function(vc_health_preference, g.id, "fertility")
                            textbutton ("Fétichisme grossesse : ON" if g.pregnancy_theme_opt_in else "Opt-in fétichisme grossesse"):
                                background Solid("#be185d")
                                padding (8, 5)
                                text_size 13
                                text_color "#ffffff"
                                action Function(vc_health_preference, g.id, "pregnancy_theme")
                            textbutton ("Fétichisme lactation : ON" if g.lactation_theme_opt_in else "Opt-in fétichisme lactation"):
                                background Solid("#be185d")
                                padding (8, 5)
                                text_size 13
                                text_color "#ffffff"
                                action Function(vc_health_preference, g.id, "lactation_theme")
                            textbutton ("Fétichisme post-accouchement : ON" if g.postpartum_theme_opt_in else "Opt-in fétichisme post-accouchement"):
                                background Solid("#be185d")
                                padding (8, 5)
                                text_size 13
                                text_color "#ffffff"
                                action Function(vc_health_preference, g.id, "postpartum_theme")
                        hbox:
                            spacing 6
                            if g.pregnancy_days > 0 and g.pregnancy_theme_opt_in:
                                textbutton "Campagne grossesse ($150)":
                                    background Solid("#7e22ce")
                                    padding (8, 5)
                                    text_size 13
                                    text_color "#ffffff"
                                    action Function(vc_health_theme, g.id, "pregnancy")
                            if g.lactation_days > 0 and g.lactation_theme_opt_in:
                                textbutton "Campagne lactation ($150)":
                                    background Solid("#7e22ce")
                                    padding (8, 5)
                                    text_size 13
                                    text_color "#ffffff"
                                    action Function(vc_health_theme, g.id, "lactation")
                            if g.postpartum_days > 0 and g.postpartum_theme_opt_in:
                                textbutton "Campagne post-partum ($150)":
                                    background Solid("#7e22ce")
                                    padding (8, 5)
                                    text_size 13
                                    text_color "#ffffff"
                                    action Function(vc_health_theme, g.id, "postpartum")
            if st.health_log:
                text "NOTES DE SANTÉ" size 19 bold True color "#fde68a"
                for note in st.health_log[:8]:
                    text "• [vc_safe_txt(note)]" size 14 color "#cbd5e1"

screen vc_tab_gallery(st, girls_list):
    python:
        cur_g = None
        if vc_gal_girl:
            cur_g = st.girls.get(vc_gal_girl)
        if not cur_g and girls_list:
            cur_g = girls_list[0]
        total_v = len(cur_g.videos) if cur_g else 0
        cur_vid = cur_g.videos[vc_gal_vid_idx % total_v] if (cur_g and total_v > 0) else ""
        gal_mov = vc_get_gallery_movie(cur_vid)

    text "GALERIE PHOTOS & VIDÉOS DES GIRLPACKS" size 28 bold True color "#ffd166"
    hbox:
        spacing 14
        frame:
            background Solid("#1b0e2eDD")
            xsize 280
            ysize 810
            padding (10, 10)
            viewport:
                xsize 260
                ysize 790
                clipping True
                scrollbars "vertical"
                vbox:
                    spacing 6
                    for g in girls_list:
                        textbutton "[vc_safe_txt(g.name)]":
                            xsize 248
                            background (Solid("#db2777") if (cur_g and cur_g.id == g.id) else Solid("#2e1845"))
                            padding (10, 8)
                            text_size 16
                            text_color "#ffffff"
                            action Function(vc_select_gallery_girl, g.id)

        frame:
            background Solid("#1b0e2eDD")
            xsize 1190
            ysize 810
            padding (12, 12)
            if cur_g:
                viewport:
                    xsize 1166
                    ysize 786
                    clipping True
                    scrollbars "vertical"
                    vbox:
                        spacing 12
                        text "[vc_safe_txt(cur_g.name)] — [len(cur_g.images)] photos, [total_v] vidéos" size 20 bold True color "#f9a8d4"
                        if gal_mov is not None:
                            hbox:
                                spacing 12
                                textbutton "< Vidéo préc.":
                                    background Solid("#334155")
                                    hover_background Solid("#475569")
                                    padding (12, 6)
                                    text_size 15
                                    text_color "#ffffff"
                                    action Function(vc_gallery_step_vid, -1, total_v)
                                text "Vidéo [(vc_gal_vid_idx % total_v) + 1] / [total_v]" size 16 bold True color "#fde047" yalign 0.5
                                textbutton "Vidéo suiv. >":
                                    background Solid("#334155")
                                    hover_background Solid("#475569")
                                    padding (12, 6)
                                    text_size 15
                                    text_color "#ffffff"
                                    action Function(vc_gallery_step_vid, 1, total_v)
                            add gal_mov
                        hbox:
                            box_wrap True
                            spacing 10
                            for imgp in cur_g.images[:18]:
                                if vc_image_exists(imgp):
                                    add Transform(imgp, xysize=(270, 200), fit="cover")
