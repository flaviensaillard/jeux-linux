# Écrans de gestion jouables : hub, planning/service, équipe, recrutement,
# améliorations, politiques, lounge, bureau et galerie.

init python:
    def _money(value):
        return ("+" if value >= 0 else "") + str(value) + " $"

    def _skill_label(skill):
        return economy.WORK_LABELS.get(skill, skill.title())

    def _girl_salary(girl):
        return 50 + int(girl["popularity"] * 0.5)

    def _policy_art(policy_id):
        category = economy.POLICY_WORK_CATEGORY.get(policy_id, "dance")
        return "images/unity-ui/icon_%s.png" % category

    def _skill_art(skill):
        category = {"dancing": "dance", "posing": "pose"}.get(skill, skill)
        return "images/unity-ui/icon_%s.png" % category

    def _upgrade_art(upgrade_id):
        art = {
            "new_booths": "upgrade_booth_1", "lounge": "upgrade_lounge_basic",
            "dressing_room": "upgrade_lounge_improved", "wardrobe": "upgrade_wardrobe",
            "bar": "icon_booth_bunny", "security": "icon_police",
            "broker": "icon_powerbroker", "personal_coach": "icon_investor",
            "advertisements": "icon_popularity", "secretary": "icon_connection",
        }.get(upgrade_id, "icon_star_full")
        return "images/unity-ui/%s.png" % art

    def _night_dragged(drags, drop):
        if not drags or drop is None:
            return False
        source = drags[0].drag_name
        target = drop.drag_name
        if not source.startswith("girl:") or not target.startswith("booth:"):
            return False
        girl_id = source.split(":", 1)[1]
        booth_index = int(target.split(":", 1)[1])
        assigned = economy.assign_night_girl(game_state, girl_id, booth_index, renpy.random)
        renpy.restart_interaction()
        return assigned

    def _advance_night(state):
        still_running = economy.tick_night(state, 0.05, renpy.random)
        if not still_running:
            renpy.end_interaction("time")

    def _night_worker_available(state):
        night = state.get("night") or {}
        busy = {g.get("id") for g in state.get("staff", []) if g.get("night_booth") is not None}
        return next((g["id"] for g in state.get("staff", [])
                     if g.get("working") and g.get("id") not in busy and g.get("energy", 0) > 0), None)

    def _night_booth_art(slot):
        name = "night_booth_%02d.png" % (slot + 1) if slot < 4 else "night_booth_modular_%02d.png" % (slot + 1)
        return "images/unity-ui/" + name

    def _night_mood_art(client):
        if client["happiness"] >= 120:
            return "images/unity-ui/night_mood_happy.png"
        if client["happiness"] >= 80:
            return "images/unity-ui/night_mood_positive.png"
        if client["happiness"] >= 50:
            return "images/unity-ui/night_mood_slight_unhappy.png"
        if client["happiness"] >= 20:
            return "images/unity-ui/night_mood_unhappy.png"
        return "images/unity-ui/night_mood_very_unhappy.png"

screen unity_icon_button(label, icon, action, xpos, ypos, width=190, height=62, variant="pink"):
    button:
        xpos xpos
        ypos ypos
        xsize width
        ysize height
        background Frame("images/unity-ui/button_%s.png" % variant, 24, 22)
        hover_background Frame("images/unity-ui/button_%s.png" % variant, 24, 22)
        action action
        hbox:
            spacing 8
            xalign 0.5
            yalign 0.5
            if icon:
                add icon xsize 30 ysize 30 fit "contain"
            text label size (11 if len(label) > 18 else (12 if width < 180 else 15)) bold True color "#ffffff" outlines [(1, "#26142b", 0, 0)]

screen resource_bar():
    # Recréation du TopInfoBar Unity (référence Canvas : 1920×1080, barre de 80 px).
    frame:
        xpos 0
        ypos 0
        xsize 1280
        ysize 54
        background Solid("#111019eF")
        fixed:
            xsize 1280
            ysize 54
            add "images/unity-ui/icon_money.png" xpos 24 ypos 15 xsize 43 ysize 23 fit "contain"
            text "[game_state['money']] $" xpos 75 ypos 18 size 17 bold True color "#ffffff"
            add "images/unity-ui/icon_popularity.png" xpos 250 ypos 14 xsize 27 ysize 24 fit "contain"
            text "[game_state['reputation']]" xpos 284 ypos 18 size 17 bold True color "#ffffff"
            add "images/unity-ui/icon_mafia.png" xpos 470 ypos 12 xsize 22 ysize 29 fit "contain"
            text "[game_state['influence']]" xpos 500 ypos 18 size 17 bold True color "#ffffff"
            add "images/unity-ui/icon_connection.png" xpos 690 ypos 13 xsize 21 ysize 27 fit "contain"
            text "[game_state['connections']]" xpos 720 ypos 18 size 17 bold True color "#ffffff"
            add "images/unity-ui/icon_day.png" xpos 930 ypos 15 xsize 28 ysize 22 fit "contain"
            text "[game_state['day']]" xpos 965 ypos 18 size 17 bold True color "#ffffff"
            if game_state['day'] >= 2:
                add "images/unity-ui/icon_star_full.png" xpos 1120 ypos 14 xsize 22 ysize 22 fit "contain"
                text "[game_state['assistant_points']]" xpos 1150 ypos 18 size 17 bold True color "#ffffff"
            add "images/unity-ui/icon_sound.png" xpos 1225 ypos 15 xsize 23 ysize 23 fit "contain"

screen club_hub():
    tag game
    add "images/unity-ui/bg_main_club.png" xysize (1280, 720)
    use resource_bar

    # Scene ClubScene : positions/tailles basées sur les RectTransform Unity, ramenées en 1280×720.
    use unity_icon_button("PLANNING DES CABINES", "images/unity-ui/icon_dance.png", Return("planning"), 530, 74, 218, 160, "blue")
    use unity_icon_button("RECRUTER", "images/unity-ui/icon_popularity.png", Return("recruitment"), 822, 66, 130, 65, "pink")
    use unity_icon_button("ÉQUIPE", "images/unity-ui/icon_popularity.png", Return("team"), 822, 138, 130, 65, "silver")
    use unity_icon_button("AMÉLIORATIONS", "images/unity-ui/upgrade_booth_1.png", Return("upgrades"), 112, 66, 174, 67, "pink")
    use unity_icon_button("NOUVELLES POLITIQUES", "images/unity-ui/icon_dance.png", Return("policies"), 112, 159, 174, 67, "silver")
    use unity_icon_button("POLITIQUES ADOPTÉES", "images/unity-ui/icon_star_full.png", Return("policies"), 332, 159, 174, 67, "green")
    use unity_icon_button("GARDE-ROBE", "images/unity-ui/upgrade_wardrobe.png", Return("gallery"), 112, 251, 174, 67, "silver")
    use unity_icon_button("GESTION", "images/unity-ui/icon_popularity.png", Return("office"), 112, 345, 174, 67, "green")
    use unity_icon_button("AMÉLIORATIONS ACHETÉES", "images/unity-ui/icon_connection.png", Return("upgrades"), 332, 251, 174, 67, "silver")
    use unity_icon_button("BUREAU", "images/unity-ui/icon_connection.png", Return("office"), 911, 251, 166, 67, "silver")
    use unity_icon_button("SALON PRIVÉ", "images/unity-ui/upgrade_lounge_basic.png", Return("lounge"), 332, 66, 174, 67, "green")
    use unity_icon_button("INTERACTIONS", "images/unity-ui/icon_booth_bunny.png", Return("interactions"), 720, 251, 130, 67, "silver")
    use unity_icon_button("PERSONNEL", "images/unity-ui/icon_star_full.png", Return("interactions"), 1086, 251, 150, 67, "blue")

    hbox:
        xpos 18
        ypos 659
        spacing 7
        textbutton "SAUVEGARDER" style "prototype_button_compact" action ShowMenu("save")
        textbutton "MENU" style "prototype_button_compact" action ShowMenu("main_menu")
        textbutton "CHARGER" style "prototype_button_compact" action ShowMenu("load")
    text "[game_state['last_message']]" xpos 26 ypos 625 size 14 color "#ffffff" outlines [(1, "#000000", 0, 0)]
    text "[economy.capacity(game_state)] CABINES   •   [len(game_state['staff'])] EMPLOYÉES" xpos 292 ypos 336 size 17 bold True color "#ffffff" outlines [(1, "#000000", 0, 0)]

screen planning_screen():
    modal True
    add "images/booth-area.jpeg" xysize (1280, 720)
    add Solid("#05070a77")
    use resource_bar
    frame:
        xpos 24
        ypos 63
        xsize 1232
        ysize 610
        background Solid("#101017d9")
        vbox:
            spacing 10
            hbox:
                spacing 12
                add "images/unity-ui/button_blue.png" xsize 58 ysize 38 fit "contain"
                text "PLANIFICATION DES CABINES" size 27 bold True color "#ffffff" yalign 0.5 outlines [(2, "#101019", 1, 1)]
                text "CABINES : [economy.capacity(game_state)]" size 16 bold True color "#ffffff" yalign 0.5
            hbox:
                spacing 5
                for work in economy.available_work_types(game_state):
                    button:
                        xsize 185
                        ysize 54
                        background Frame("images/unity-ui/button_silver.png", 20, 18)
                        action Function(economy.cycle_work, game_state, game_state["staff"][0]["id"] if game_state["staff"] else "")
                        hbox:
                            spacing 5
                            xalign 0.5
                            yalign 0.5
                            add "images/unity-ui/icon_%s.png" % work["id"] xsize 28 ysize 28 fit "contain"
                            text work["label"] size 13 bold True color "#ffffff"
            hbox:
                spacing 10
                if game_state["staff"]:
                    $ selected = game_state["staff"][0]
                    frame:
                        xsize 220
                        ysize 370
                        background Frame("images/unity-ui/planning_panel.png", 28, 18)
                        vbox:
                            spacing 8
                            add selected["portrait"] xsize 178 ysize 265 fit "contain" xalign 0.5
                            text selected["name"] size 18 bold True color "#ffffff" xalign 0.5
                            text "Énergie [selected['energy']] / [selected['max_energy']]" size 14 color "#ffffff" xalign 0.5
                            text "Popularité [selected['popularity']] • Ouverture [selected['openness']]" size 13 color "#eeeeee" xalign 0.5
                viewport:
                    xsize 980
                    ysize 370
                    scrollbars "vertical"
                    mousewheel True
                    vbox:
                        spacing 7
                        for girl in game_state["staff"]:
                            $ work_skill = next((w["skill"] for w in economy.WORK_TYPES if w["id"] == girl["work"]), "dancing")
                            frame:
                                xfill True
                                ysize 91
                                background Frame("images/unity-ui/planning_panel.png", 28, 18)
                                hbox:
                                    spacing 10
                                    add girl["portrait"] xsize 61 ysize 78 fit "contain"
                                    add "images/unity-ui/icon_%s.png" % girl["work"] xsize 35 ysize 35 fit "contain" yalign 0.5
                                    vbox:
                                        xsize 445
                                        yalign 0.5
                                        text "[girl['name']] • [economy.WORK_LABELS.get(girl['work'], 'Danse')]" size 17 color "#ffffff" bold True
                                        text "Compétence [girl['skills'].get(work_skill, 0)] • Énergie [girl['energy']] • Paie estimée [_girl_salary(girl)] $" size 13 color "#eeeeee"
                                    textbutton ("RETIRER" if girl["working"] else "AFFECTER") style ("prototype_button_green" if girl["working"] else "prototype_button_pink") action Function(economy.toggle_work, game_state, girl["id"])
                                    textbutton "SUIVANT" style "prototype_button_silver" action Function(economy.cycle_work, game_state, girl["id"])
            hbox:
                xalign 0.5
                spacing 15
                textbutton "RETOUR AU CLUB" style "prototype_button_silver" action Return("back")
                textbutton "TOUTES AU REPOS" style "prototype_button_silver" action Function(economy.rest_all, game_state)
                textbutton "TOUTES AU TRAVAIL" style "prototype_button_green" action Function(economy.work_all, game_state)
                textbutton "DÉMARRER LA NUIT" style "prototype_button_blue" action Return("run_service")

screen service_screen():
    modal True
    add "images/booth-area.jpeg" xysize (1280, 720)
    add Solid("#07030bc9")
    use resource_bar
    $ night = game_state["night"]
    timer 0.05 repeat True action Function(_advance_night, game_state)

    frame:
        xpos 18
        ypos 62
        xsize 1244
        ysize 52
        background Frame("images/unity-ui/button_silver.png", 22, 18)
        hbox:
            xfill True
            yalign 0.5
            spacing 14
            text "NUIT [game_state['day']]" size 18 bold True color "#ffffff" outlines [(1, "#17101d", 0, 0)]
            add "images/unity-ui/icon_day.png" xsize 28 ysize 26 fit "contain"
            text "TEMPS RESTANT" size 16 bold True color "#ffffff"
            text "[int(night['remaining'])] s" size 22 bold True color "#fff2a8"
            bar:
                value (night["duration"] - night["remaining"])
                range night["duration"]
                xsize 430
                ysize 18
                yalign 0.5
            text "CLIENT SUIVANT : [max(0, int(night['spawn_in']))] s" size 14 color "#ffffff" yalign 0.5
            textbutton ("REPRENDRE" if night["paused"] else "PAUSE") style "prototype_button_silver" action Function(economy.toggle_night_pause, game_state)
            textbutton "TERMINER LA NUIT" style "prototype_button_pink" action Return("early")

    frame:
        xpos 16
        ypos 124
        xsize 228
        ysize 524
        background Frame("images/unity-ui/planning_panel.png", 28, 18)
        vbox:
            spacing 6
            text "ÉQUIPE EN SERVICE" size 17 bold True color "#ffffff" xalign 0.5
            text "Glissez une employée sur un client." size 12 color "#fff0fa" xalign 0.5
            null height 385
            text "Les cabines grisées ne sont pas construites." size 11 color "#ded5e4" xalign 0.5 textalign 0.5

    # Une seule draggroup réunit le roster et les six cibles de cabine : le dépôt
    # d'une fille sur le client est donc un vrai drag-and-drop Ren'Py.
    draggroup:
        for index, girl in enumerate(game_state["staff"][:6]):
            $ booth_busy = girl.get("night_booth")
            drag:
                drag_name ("girl:%s" % girl["id"])
                draggable (girl["working"] and booth_busy is None and girl["energy"] > 0 and not night["paused"])
                droppable False
                drag_raise True
                dragged _night_dragged
                xpos 26
                ypos (180 + index * 76)
                frame:
                    xsize 206
                    ysize 70
                    background Frame("images/unity-ui/button_%s.png" % ("green" if girl["working"] and booth_busy is None else "silver"), 18, 16)
                    hbox:
                        spacing 7
                        add girl["portrait"] xsize 48 ysize 60 fit "contain" yalign 0.5
                        vbox:
                            xsize 142
                            yalign 0.5
                            text "[girl['name']]" size 13 bold True color "#ffffff"
                            text "ÉNERGIE [girl['energy']] / [girl['max_energy']]" size 11 color "#fff4fa"
                            if booth_busy is not None:
                                text "EN CABINE [booth_busy + 1]" size 10 color "#ffe8a0"
                            elif girl["working"]:
                                text "GLISSER VERS UN CLIENT" size 9 color "#d9ffd9"
                            else:
                                text "HORS PLANNING" size 10 color "#e1dce5"

        for index, booth in enumerate(night["booths"]):
            $ client = booth["client"]
            $ available_girl_id = _night_worker_available(game_state)
            $ assigned_girl = next((g for g in game_state["staff"] if client and g["id"] == client["girl_id"]), None)
            drag:
                drag_name ("booth:%d" % index)
                draggable False
                droppable (booth["active"] and client is not None and not client["girl_id"] and not night["paused"])
                xpos (256 + (index % 3) * 329)
                ypos (124 + (index // 3) * 264)
                frame:
                    xsize 317
                    ysize 250
                    background Frame("images/unity-ui/button_%s.png" % ("silver" if booth["active"] else "silver"), 20, 17)
                    if not booth["active"]:
                        vbox:
                            xalign 0.5
                            yalign 0.5
                            add "images/unity-ui/icon_star_empty.png" xsize 56 ysize 56 fit "contain" xalign 0.5
                            text "CABINE VERROUILLÉE" size 14 bold True color "#ffffff" xalign 0.5
                            text "À construire dans les améliorations" size 11 color "#ffffff" xalign 0.5
                    else:
                        hbox:
                            spacing 8
                            add _night_booth_art(index) xsize 105 ysize 215 fit "contain" yalign 0.5
                            vbox:
                                xsize 188
                                spacing 5
                                text "CABINE [index + 1]" size 15 bold True color "#ffffff"
                                if client is None:
                                    add "images/unity-ui/icon_day.png" xsize 29 ysize 29 fit "contain"
                                    text "EN ATTENTE D'UN CLIENT" size 11 color "#ffffff"
                                    text "Prochaine arrivée dans [int(night['spawn_in'])] s" size 10 color "#e7d9ec"
                                    if index < game_state["upgrades"].get("modular_booths", 0):
                                        textbutton "SPÉCIALITÉ : [economy.booth_specialty_label(game_state, index)]" style "prototype_button_compact" action Function(economy.cycle_booth_specialty, game_state, index)
                                elif client["girl_id"] and assigned_girl:
                                    hbox:
                                        spacing 5
                                        add assigned_girl["portrait"] xsize 40 ysize 50 fit "contain"
                                        add "images/unity-ui/night_client.png" xsize 34 ysize 42 fit "contain"
                                        add _night_mood_art(client) xsize 26 ysize 26 fit "contain" yalign 0.5
                                    text "[assigned_girl['name']] • [client['name']]" size 11 bold True color "#ffffff"
                                    text "[economy.WORK_LABELS[client['wants']]] • [int(client['session_left'])] s" size 11 color "#fff0b8"
                                    bar:
                                        value (20.0 - client["session_left"])
                                        range 20.0
                                        xsize 170
                                        ysize 10
                                    text "+[client['earnings']] $" size 11 bold True color "#bdffb5"
                                    if client["attention"]:
                                        text "[client['dialogue']] ([int(client['help_remaining'])] s)" size 9 color "#fff1af" xmaximum 178
                                        hbox:
                                            spacing 3
                                            for help_type in economy.available_night_help(game_state):
                                                textbutton economy.NIGHT_HELP_LABELS[help_type] style "prototype_button_compact" action Function(economy.help_night_client, game_state, index, help_type, renpy.random)
                                        if not economy.available_night_help(game_state):
                                            text "SERVICE NON DÉBLOQUÉ" size 9 color "#ffc0c0"
                                elif client is not None:
                                    hbox:
                                        spacing 6
                                        add "images/unity-ui/night_client.png" xsize 48 ysize 58 fit "contain"
                                        vbox:
                                            xsize 128
                                            text "[client['name']]" size 13 bold True color "#ffffff"
                                            text "DEMANDE : [economy.WORK_LABELS[client['wants']]]" size 10 color "#fff1af"
                                            add _night_mood_art(client) xsize 24 ysize 24 fit "contain"
                                    text "[client['dialogue']]" size 10 color "#ffffff" xmaximum 178
                                    if client["attention"]:
                                        hbox:
                                            spacing 3
                                            for help_type in economy.available_night_help(game_state):
                                                textbutton economy.NIGHT_HELP_LABELS[help_type] style "prototype_button_compact" action Function(economy.help_night_client, game_state, index, help_type, renpy.random)
                                        if not economy.available_night_help(game_state):
                                            text "SERVICE NON DÉBLOQUÉ" size 9 color "#ffc0c0"
                                    elif available_girl_id:
                                        text "TEMPS RESTANT : [int(client['session_left'])] s" size 10 color "#ffe8a0"
                                        textbutton "AFFECTER [next(g['name'] for g in game_state['staff'] if g['id'] == available_girl_id)]" style "prototype_button_green" action Function(economy.assign_night_girl, game_state, available_girl_id, index, renpy.random)
                                    else:
                                        text "TEMPS RESTANT : [int(client['session_left'])] s" size 10 color "#ffe8a0"
                                        text "DÉPOSEZ UNE EMPLOYÉE ICI" size 10 bold True color "#ffe7a6"

    frame:
        xpos 256
        ypos 655
        xsize 988
        ysize 45
        background Frame("images/unity-ui/button_silver.png", 20, 16)
        hbox:
            spacing 8
            add "images/unity-ui/icon_booth_bunny.png" xsize 26 ysize 26 fit "contain" yalign 0.5
            text "[night['message']]" size 13 bold True color "#ffffff" yalign 0.5

    if night["paused"]:
        frame:
            xalign 0.5
            yalign 0.5
            xsize 420
            ysize 110
            background Frame("images/unity-ui/button_blue.png", 28, 22)
            text "NUIT EN PAUSE" size 28 bold True color "#ffffff" xalign 0.5 yalign 0.5

screen day_report_screen():
    modal True
    add "images/booth-area.jpeg" xysize (1280, 720)
    add Solid("#08030b88")
    add "images/unity-ui/report_paper.png" xpos 426 ypos 66 xsize 428 ysize 588 fit "contain"
    vbox:
        xpos 485
        ypos 106
        xsize 310
        spacing 8
        text "BILAN DE LA NUIT" size 25 bold True color "#332331" xalign 0.5
        text "JOUR [game_state['last_report']['day_completed']]" size 17 bold True color "#4d3848" xalign 0.5
        null height 4
        hbox:
            spacing 7
            add "images/unity-ui/icon_money.png" xsize 30 ysize 20 fit "contain"
            text "[game_state['last_report']['gross']] $" size 17 bold True color "#253d21"
            text "− [game_state['last_report']['payroll']] $" size 15 color "#633d42"
        text "BÉNÉFICE NET : [_money(game_state['last_report']['net'])]" size 19 bold True color "#2e512a" xalign 0.5
        hbox:
            spacing 8
            add "images/unity-ui/icon_popularity.png" xsize 24 ysize 20 fit "contain"
            text "RÉPUTATION +[game_state['last_report']['reputation_gain']]" size 15 bold True color "#423347"
        text "CLIENTS SERVIS : [game_state['last_report']['served']] • SATISFAITS : [game_state['last_report']['satisfied']]" size 13 color "#423347" xalign 0.5
        if game_state['last_report'].get('morning_training'):
            text "ENTRAÎNEMENTS MATINAUX : [len(game_state['last_report']['morning_training'])] progrès" size 13 bold True color "#3b5a35" xalign 0.5
        null height 4
        for item in game_state["last_report"]["staff"]:
            text "[item['name']] • [item['clients']] clients servis • [item['gross']] $" size 13 color "#493946"
        null height 8
        textbutton "CONTINUER" style "prototype_button_pink" action Return() xalign 0.5

screen roster_screen():
    modal True
    add "images/lounge.jpeg"
    add Solid("#08030b9c")
    use resource_bar
    frame:
        xalign 0.5
        yalign 0.54
        xsize 1130
        ysize 535
        background Solid("#21162beF")
        vbox:
            spacing 12
            text "ÉQUIPE DU CLUB" size 32 bold True color "#ffe2f7" xalign 0.5
            viewport:
                ysize 425
                scrollbars "vertical"
                mousewheel True
                vbox:
                    spacing 8
                    for girl in game_state["staff"]:
                        frame:
                            xfill True
                            ysize 105
                            background Frame("images/unity-ui/planning_panel.png", 28, 18)
                            hbox:
                                spacing 14
                                add girl["portrait"] xsize 78 ysize 94 fit "contain"
                                add "images/unity-ui/icon_popularity.png" xsize 28 ysize 24 fit "contain" yalign 0.5
                                vbox:
                                    xsize 715
                                    spacing 3
                                    text "[girl['name']]  •  [girl['age']] ans  •  Popularité [girl['popularity']]  •  Ouverture [girl['openness']]" size 18 color "#ffffff" bold True
                                    text "Énergie [girl['energy']]/[girl['max_energy']]  •  Coût journalier estimé [_girl_salary(girl)] $  •  XP travail [girl['work_xp']]" size 15 color "#d9cbe0"
                                    text "Danse [girl['skills']['dancing']]   Pose [girl['skills']['posing']]   Préliminaires [girl['skills']['foreplay']]   Oral [girl['skills']['oral']]   Sexe [girl['skills']['sex']]" size 14 color "#f2d6ea"
                                    if girl.get("morning_occupation", 0) == 1:
                                        text "ACTIVITÉ MATINALE : EN ATTENTE" size 14 bold True color "#ffe7a6"
                                    else:
                                        text "ACTIVITÉ MATINALE : AU REPOS" size 14 bold True color "#d9cbe0"
                                vbox:
                                    spacing 4
                                    yalign 0.5
                                    textbutton ("AU REPOS" if girl.get("morning_occupation", 0) == 1 else "EN ATTENTE") style "prototype_button_compact" action Function(economy.toggle_standby, game_state, girl["id"]) sensitive economy.can_toggle_standby(game_state, girl["id"])
                                    textbutton "LIBÉRER" style "prototype_button_silver" action Function(economy.dismiss, game_state, girl["id"])
            textbutton "RETOUR" style "prototype_button_pink" action Return() xalign 0.5

screen recruitment_screen():
    modal True
    add "images/unity-ui/bg_main_club.png" xysize (1280, 720)
    add Solid("#05040a88")
    use resource_bar
    if game_state["candidates"]:
        if not recruit_pick_id or not any(g["id"] == recruit_pick_id for g in game_state["candidates"]):
            $ recruit_pick_id = game_state["candidates"][0]["id"]
        $ candidate = next(g for g in game_state["candidates"] if g["id"] == recruit_pick_id)
        frame:
            xpos 32
            ypos 68
            xsize 1216
            ysize 594
            background Solid("#101017df")
            hbox:
                spacing 18
                add candidate["portrait"] xsize 375 ysize 495 fit "contain"
                vbox:
                    xsize 780
                    spacing 9
                    text "AGENCE DE RECRUTEMENT" size 25 bold True color "#ffffff" outlines [(2, "#170a16", 1, 1)]
                    text candidate["name"] size 35 bold True color "#fff0fa"
                    hbox:
                        spacing 8
                        add "images/unity-ui/icon_popularity.png" xsize 36 ysize 31 fit "contain"
                        text "POPULARITÉ [candidate['popularity']]" size 16 bold True color "#ffffff" yalign 0.5
                        add "images/unity-ui/icon_connection.png" xsize 26 ysize 32 fit "contain"
                        text "OUVERTURE [candidate['openness']]" size 16 bold True color "#ffffff" yalign 0.5
                    text "[candidate['age']] ans • Énergie [candidate['energy']] / [candidate['max_energy']]" size 17 color "#eeeeee"
                    frame:
                        xfill True
                        background Frame("images/unity-ui/planning_panel.png", 26, 18)
                        vbox:
                            spacing 4
                            text "COMPÉTENCES DE PRESTATION" size 16 bold True color "#ffffff"
                            text "DANSE [candidate['skills']['dancing']]     POSE [candidate['skills']['posing']]     PRÉLIMINAIRES [candidate['skills']['foreplay']]" size 15 color "#ffffff"
                            text "ORAL [candidate['skills']['oral']]     SEXE [candidate['skills']['sex']]     GROUPE [candidate['skills']['group']]" size 15 color "#ffffff"
                    frame:
                        xfill True
                        background Solid("#19121eea")
                        hbox:
                            spacing 12
                            add "images/unity-ui/icon_money.png" xsize 40 ysize 24 fit "contain" yalign 0.5
                            text "COÛT DU RECRUTEMENT : [candidate['hire_cost']] $" size 20 bold True color "#ffffff" yalign 0.5
                            textbutton "RECRUTER" style "prototype_button_green" action Function(economy.recruit, game_state, candidate["id"])
                    text "CANDIDATES" size 15 bold True color "#eac2e0"
                    hbox:
                        spacing 8
                        for girl in game_state["candidates"]:
                            button:
                                xsize 105
                                ysize 79
                                background Frame("images/unity-ui/button_%s.png" % ("pink" if girl["id"] == recruit_pick_id else "silver"), 18, 16)
                                action SetVariable("recruit_pick_id", girl["id"])
                                add girl["portrait"] xsize 78 ysize 68 fit "contain" xalign 0.5 yalign 0.5
                    hbox:
                        spacing 12
                        textbutton "PRÉCÉDENTE" style "prototype_button_silver" action SetVariable("recruit_pick_id", game_state["candidates"][(max(0, [g['id'] for g in game_state['candidates']].index(recruit_pick_id) - 1))]["id"])
                        textbutton "SUIVANTE" style "prototype_button_blue" action SetVariable("recruit_pick_id", game_state["candidates"][([g['id'] for g in game_state['candidates']].index(recruit_pick_id) + 1) % len(game_state['candidates'])]["id"])
                        textbutton "RETOUR AU CLUB" style "prototype_button_pink" action Return()
    else:
        frame:
            xalign 0.5
            yalign 0.5
            xsize 600
            ysize 180
            background Frame("images/unity-ui/planning_panel.png", 28, 20)
            vbox:
                xalign 0.5
                yalign 0.5
                text "AUCUNE CANDIDATE DISPONIBLE" size 24 color "#ffffff" xalign 0.5
                textbutton "RETOUR AU CLUB" style "prototype_button_pink" action Return() xalign 0.5

screen upgrades_screen():
    modal True
    add "images/unity-ui/bg_office.png" xysize (1280, 720)
    add Solid("#08030b77")
    use resource_bar
    frame:
        xalign 0.5
        yalign 0.54
        xsize 1110
        ysize 545
        background Solid("#21162bef")
        vbox:
            spacing 10
            text "AMÉLIORATIONS" size 32 bold True color "#ffe2f7" xalign 0.5
            viewport:
                ysize 435
                scrollbars "vertical"
                mousewheel True
                vbox:
                    spacing 8
                    for upgrade in economy.UPGRADES:
                        $ level = game_state["upgrades"].get(upgrade["id"], 0)
                        $ cost = economy.next_upgrade_cost(game_state, upgrade["id"])
                        frame:
                            xfill True
                            ysize 83
                            background Frame("images/unity-ui/planning_panel.png", 28, 18)
                            hbox:
                                spacing 12
                                add _upgrade_art(upgrade["id"]) xsize 62 ysize 73 fit "contain" yalign 0.5
                                vbox:
                                    xsize 470
                                    yalign 0.5
                                    text "[upgrade['name']] — niveau [level]/[upgrade['max']]" size 19 color "#ffffff" bold True
                                    text "[upgrade['desc']]" size 15 color "#ddcfe3"
                                if cost is None:
                                    text "MAXIMUM" size 19 color "#ffe7a6" yalign 0.5
                                else:
                                    vbox:
                                        xsize 390
                                        yalign 0.5
                                        text "[cost['money']] $  •  [cost['influence']] influence  •  [cost['connections']] connexions" size 15 color "#f2d6ea"
                                        textbutton "AMÉLIORER" style "prototype_button_green" action Function(economy.buy_upgrade, game_state, upgrade["id"])
            textbutton "RETOUR" style "prototype_button_pink" action Return() xalign 0.5

screen policies_screen():
    modal True
    add "images/unity-ui/bg_office.png" xysize (1280, 720)
    add Solid("#08030b77")
    use resource_bar
    frame:
        xalign 0.5
        yalign 0.54
        xsize 1090
        ysize 540
        background Solid("#21162bef")
        vbox:
            spacing 10
            text "POLITIQUES DU CLUB" size 32 bold True color "#ffe2f7" xalign 0.5
            text "Les seuils d'ouverture conditionnent l'adoption. Catalogue des 26 politiques, adapté de la base Ren'Py existante." size 17 color "#e7d9ec" xalign 0.5
            viewport:
                ysize 405
                scrollbars "vertical"
                mousewheel True
                vbox:
                    spacing 8
                    for policy in economy.POLICIES:
                        $ already = policy["id"] in game_state["policies"]
                        $ enough_openness = max([g["openness"] for g in game_state["staff"]] or [0]) >= policy["openness"]
                        frame:
                            xfill True
                            ysize 76
                            background Frame("images/unity-ui/planning_panel.png", 28, 18)
                            hbox:
                                spacing 10
                                add _policy_art(policy["id"]) xsize 44 ysize 44 fit "contain" yalign 0.5
                                vbox:
                                    xsize 445
                                    yalign 0.5
                                    text "[policy['name']] — ouverture requise : [policy['openness']]" size 18 color "#ffffff" bold True
                                    text "[policy['desc']]" size 15 color "#ddcfe3"
                                if already:
                                    text "ADOPTÉE" size 17 color "#8ff3b2" yalign 0.5
                                else:
                                    vbox:
                                        xsize 335
                                        yalign 0.5
                                        text "[policy['money']] $" size 15 color "#f2d6ea"
                                        textbutton ("ADOPTER" if enough_openness else "OUVERTURE INSUFFISANTE") style ("prototype_button_green" if enough_openness else "prototype_button_silver") action Function(economy.buy_policy, game_state, policy["id"])
            textbutton "RETOUR" style "prototype_button_pink" action Return() xalign 0.5

screen lounge_screen():
    modal True
    add "images/unity-ui/bg_lounge.png" xysize (1280, 720)
    add Solid("#08030b66")
    use resource_bar
    frame:
        xalign 0.5
        yalign 0.53
        xsize 1150
        ysize 545
        background Solid("#21162bef")
        vbox:
            spacing 10
            text "SALON PRIVÉ — FORMATION" size 32 bold True color "#ffe2f7" xalign 0.5
            text "Niveau lounge : [game_state['upgrades'].get('lounge', 0)]  •  Leçons utilisées : [game_state['lessons_used']]" size 18 color "#e7d9ec" xalign 0.5
            if game_state["upgrades"].get("lounge", 0) < 1:
                text "Le Lounge doit être construit dans les améliorations avant de pouvoir organiser des leçons." size 18 color "#ffe7a6" xalign 0.5
            viewport:
                ysize 395
                scrollbars "vertical"
                mousewheel True
                vbox:
                    spacing 8
                    for girl in game_state["staff"]:
                        frame:
                            xfill True
                            ysize 96
                            background Frame("images/unity-ui/planning_panel.png", 28, 18)
                            hbox:
                                spacing 14
                                add girl["portrait"] xsize 65 ysize 86 fit "contain"
                                vbox:
                                    xsize 255
                                    yalign 0.5
                                    text "[girl['name']]" size 19 color "#ffffff" bold True
                                    text "Énergie [girl['energy']]" size 15 color "#ddcfe3"
                                for skill in ["dancing", "posing", "foreplay", "oral", "sex", "group"]:
                                    vbox:
                                        xsize 112
                                        yalign 0.5
                                        add _skill_art(skill) xsize 25 ysize 25 fit "contain" xalign 0.5
                                        text "[_skill_label(skill)] [girl['skills'][skill]]" size 13 color "#ffffff" xalign 0.5
                                        textbutton "+2 / 100 $" style "prototype_button_compact" action Function(economy.train, game_state, girl["id"], skill)
            textbutton "RETOUR" style "prototype_button_pink" action Return() xalign 0.5

screen interactions_screen():
    modal True
    add "images/unity-ui/bg_office.png" xysize (1280, 720)
    add Solid("#08030b88")
    use resource_bar
    frame:
        xpos 90
        ypos 86
        xsize 1100
        ysize 560
        background Frame("images/unity-ui/planning_panel.png", 36, 24)
        hbox:
            spacing 24
            add "images/girls/nicole.png" xsize 370 ysize 510 fit "contain" yalign 0.5
            vbox:
                xsize 650
                yalign 0.5
                spacing 16
                text "INTERACTIONS DU CLUB" size 29 bold True color "#ffffff" xalign 0.5
                text "Nicole est restée tard au bureau après le service. Passe la voir pour discuter." size 19 color "#f5e8f2" xalign 0.5 textalign 0.5
                frame:
                    xfill True
                    ysize 125
                    background Frame("images/unity-ui/button_silver.png", 24, 20)
                    text "« Tu tiens vraiment à mes yeux ? Ce n'est généralement pas cette paire-là qui attire ton regard… »" size 19 color "#ffffff" xalign 0.5 yalign 0.5 textalign 0.5 xmaximum 570
                if game_state["day"] < 2:
                    text "La conversation se débloque après votre première nuit." size 16 color "#ffe7a6" xalign 0.5
                textbutton "PARLER À NICOLE" style "prototype_button_pink" action Return("talk_nicole") xalign 0.5
                textbutton "RETOUR AU CLUB" style "prototype_button_silver" action Return() xalign 0.5

screen office_screen():
    modal True
    add "images/unity-ui/bg_office.png" xysize (1280, 720)
    add Solid("#08030b55")
    use resource_bar
    frame:
        xalign 0.5
        yalign 0.53
        xsize 920
        ysize 510
        background Frame("images/unity-ui/planning_panel.png", 36, 24)
        vbox:
            spacing 10
            text "BUREAU" size 28 bold True color "#ffffff" xalign 0.5 outlines [(2, "#08070d", 1, 1)]
            text "GESTION DU CLUB" size 16 color "#eeeeee" xalign 0.5
            hbox:
                spacing 18
                add "images/unity-ui/icon_popularity.png" xsize 56 ysize 48 fit "contain"
                vbox:
                    yalign 0.5
                    text "ÉQUIPE / CABINES ACTIVES" size 15 bold True color "#ffffff"
                    text "[len(game_state['staff'])] employées • [economy.capacity(game_state)] cabines" size 18 color "#ffffff"
            hbox:
                spacing 18
                add "images/unity-ui/icon_booth_bunny.png" xsize 56 ysize 52 fit "contain"
                vbox:
                    yalign 0.5
                    text "CLIENTS SERVIS" size 15 bold True color "#ffffff"
                    text "[game_state['total_clients']]" size 18 color "#ffffff"
            hbox:
                spacing 18
                add "images/unity-ui/icon_dance.png" xsize 56 ysize 52 fit "contain"
                vbox:
                    yalign 0.5
                    text "POLITIQUES / AMÉLIORATIONS" size 15 bold True color "#ffffff"
                    text "[len(game_state['policies'])] politiques • [sum(game_state['upgrades'].values())] niveaux d’amélioration" size 18 color "#ffffff"
            hbox:
                spacing 18
                add "images/unity-ui/icon_money.png" xsize 56 ysize 36 fit "contain"
                vbox:
                    yalign 0.5
                    text "MASSE SALARIALE ESTIMÉE PAR JOUR" size 15 bold True color "#ffffff"
                    text "[sum([_girl_salary(g) for g in game_state['staff']])] $" size 18 color "#ffffff"
            textbutton "RETOUR AU CLUB" style "prototype_button_pink" action Return() xalign 0.5

screen gallery_screen():
    modal True
    add "images/unity-ui/bg_lounge.png" xysize (1280, 720)
    add Solid("#08030b88")
    frame:
        xpos 32
        ypos 34
        xsize 1216
        ysize 652
        background Solid("#21162bef")
        vbox:
            spacing 8
            text "GARDE-ROBE" size 30 bold True color "#ffe2f7" xalign 0.5
            text "ARGENT [game_state['money']] $  •  INFLUENCE [game_state['influence']]  •  CONNEXIONS [game_state['connections']]" size 15 bold True color "#ffffff" xalign 0.5
            text "Choisis une tenue pour voir ses paliers. Une tenue équipée conserve son niveau lors des améliorations." size 14 color "#eeeeee"
            viewport:
                ysize 552
                scrollbars "vertical"
                mousewheel True
                vbox:
                    spacing 7
                    for costume in economy.COSTUMES:
                        $ costume_name = costume["name"]
                        $ owned_level = game_state["costumes_owned"].get(costume_name, 0)
                        $ next_cost = economy.costume_next_cost(game_state, costume_name)
                        $ equipped = game_state.get("currently_used_costume") == costume_name
                        frame:
                            xfill True
                            ysize 94
                            background Frame("images/unity-ui/planning_panel.png", 28, 18)
                            hbox:
                                xfill True
                                spacing 12
                                vbox:
                                    xsize 730
                                    yalign 0.5
                                    text costume_name size 19 bold True color "#ffffff"
                                    text costume["desc"] size 13 color "#eeeeee"
                                    text "Palier [owned_level] / 3" + (" • PROCHAIN : " + costume["sub_names"][owned_level] if next_cost else " • MAXIMUM ATTEINT") size 13 color "#ffe2f7"
                                if next_cost:
                                    vbox:
                                        xsize 205
                                        yalign 0.5
                                        text "[next_cost['money']] $  •  [next_cost['influence']] influence  •  [next_cost['connections']] connexions" size 12 color "#ffffff"
                                        $ can_afford = all(game_state.get(currency, 0) >= amount for currency, amount in next_cost.items())
                                        textbutton ("AMÉLIORER" if owned_level else "ACHETER") style ("prototype_button_green" if can_afford else "prototype_button_silver") action Confirm("Confirmer l'achat / l'amélioration de « [costume_name] » ?", Function(economy.buy_or_upgrade_costume, game_state, costume_name)) sensitive can_afford
                                if owned_level:
                                    textbutton ("ÉQUIPÉ" if equipped else "ÉQUIPER") style ("prototype_button_blue" if not equipped else "prototype_button_silver") action Function(economy.equip_costume, game_state, costume_name) sensitive not equipped
            textbutton "RETOUR" style "prototype_button_pink" action Return() xalign 0.5
