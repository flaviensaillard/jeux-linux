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
            text label size 15 bold True color "#ffffff" outlines [(1, "#26142b", 0, 0)]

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
            text "[game_state['money']] $" xpos 16 ypos 17 size 17 bold True color "#ffffff"
            add "images/unity-ui/icon_money.png" xpos 174 ypos 5 xsize 50 ysize 42 fit "contain"
            text "[game_state['influence']]" xpos 229 ypos 17 size 17 bold True color "#ffffff"
            add "images/unity-ui/icon_mafia.png" xpos 348 ypos 5 xsize 27 ysize 42 fit "contain"
            text "[game_state['connections']]" xpos 394 ypos 17 size 17 bold True color "#ffffff"
            add "images/unity-ui/icon_police.png" xpos 494 ypos 5 xsize 26 ysize 42 fit "contain"
            text "[game_state['reputation']]" xpos 571 ypos 17 size 17 bold True color "#ffffff"
            add "images/unity-ui/icon_popularity.png" xpos 911 ypos 6 xsize 36 ysize 40 fit "contain"
            text "[game_state['assistant_points']]" xpos 979 ypos 17 size 17 bold True color "#ffffff"
            add "images/unity-ui/icon_star_full.png" xpos 1065 ypos 6 xsize 30 ysize 40 fit "contain"
            text "[game_state['day']]" xpos 1138 ypos 17 size 17 bold True color "#ffffff"
            add "images/unity-ui/icon_day.png" xpos 1216 ypos 8 xsize 42 ysize 36 fit "contain"

screen club_hub():
    tag game
    add "images/unity-ui/bg_main_club.png" xysize (1280, 720)
    use resource_bar

    # Scene ClubScene : positions/tailles basées sur les RectTransform Unity, ramenées en 1280×720.
    use unity_icon_button("NEW PLANNING", None, Return("planning"), 530, 74, 218, 160, "blue")
    use unity_icon_button("RECRUIT GIRLS", None, Return("recruitment"), 822, 66, 130, 65, "pink")
    use unity_icon_button("STAFF", None, Return("team"), 822, 138, 130, 65, "silver")
    use unity_icon_button("IMPROVEMENTS", None, Return("upgrades"), 112, 66, 174, 67, "pink")
    use unity_icon_button("NEW POLICIES", None, Return("policies"), 112, 159, 174, 67, "silver")
    use unity_icon_button("POLICIES BOUGHT", None, Return("policies"), 332, 159, 174, 67, "green")
    use unity_icon_button("WARDROBE", None, Return("gallery"), 112, 251, 174, 67, "silver")
    use unity_icon_button("OFFICE", None, Return("office"), 911, 251, 166, 67, "silver")
    use unity_icon_button("LOUNGE", None, Return("lounge"), 332, 66, 174, 67, "green")
    use unity_icon_button("INTERACTION", None, Return("lounge"), 720, 251, 130, 67, "silver")

    hbox:
        xpos 18
        ypos 659
        spacing 10
        imagebutton idle "images/unity-ui/label_save.png" action ShowMenu("save") xsize 86 ysize 35
        imagebutton idle "images/unity-ui/label_menu.png" action ShowMenu("main_menu") xsize 90 ysize 35
        imagebutton idle "images/unity-ui/label_load.png" action ShowMenu("load") xsize 86 ysize 35
    text "[game_state['last_message']]" xpos 26 ypos 625 size 14 color "#ffffff" outlines [(1, "#000000", 0, 0)]
    text "[economy.capacity(game_state)] CABINES   •   [len(game_state['staff'])] GIRLS" xpos 292 ypos 336 size 17 bold True color "#ffffff" outlines [(1, "#000000", 0, 0)]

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
                text "NEW GIRL PLANNING" size 27 bold True color "#ffffff" yalign 0.5 outlines [(2, "#101019", 1, 1)]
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
                textbutton "TO CLUB" style "prototype_button_silver" action Return("back")
                textbutton "ALL REST" style "prototype_button_silver" action Function(economy.rest_all, game_state)
                textbutton "START DAY" style "prototype_button_blue" action Return("run_service")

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
        text "DAILY REPORT" size 25 bold True color "#332331" xalign 0.5
        text "JOUR [game_state['last_report']['day_completed']]" size 17 bold True color "#4d3848" xalign 0.5
        null height 4
        hbox:
            spacing 7
            add "images/unity-ui/icon_money.png" xsize 30 ysize 20 fit "contain"
            text "[game_state['last_report']['gross']] $" size 17 bold True color "#253d21"
            text "− [game_state['last_report']['payroll']] $" size 15 color "#633d42"
        text "NET : [_money(game_state['last_report']['net'])]" size 19 bold True color "#2e512a" xalign 0.5
        hbox:
            spacing 8
            add "images/unity-ui/icon_popularity.png" xsize 24 ysize 20 fit "contain"
            text "RÉPUTATION +[game_state['last_report']['reputation_gain']]" size 15 bold True color "#423347"
        text "CLIENTS : [game_state['last_report']['served']] • SATISFAITS : [game_state['last_report']['satisfied']]" size 13 color "#423347" xalign 0.5
        null height 4
        for item in game_state["last_report"]["staff"]:
            text "[item['name']] • [item['clients']] clients • [item['gross']] $" size 13 color "#493946"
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
                                spacing 18
                                add girl["portrait"] xsize 78 ysize 94 fit "contain"
                                add "images/unity-ui/icon_popularity.png" xsize 28 ysize 24 fit "contain" yalign 0.5
                                vbox:
                                    xsize 875
                                    spacing 3
                                    text "[girl['name']]  •  [girl['age']] ans  •  Popularité [girl['popularity']]  •  Ouverture [girl['openness']]" size 19 color "#ffffff" bold True
                                    text "Énergie [girl['energy']]/[girl['max_energy']]  •  Coût journalier estimé [_girl_salary(girl)] $  •  XP travail [girl['work_xp']]" size 16 color "#d9cbe0"
                                    text "Danse [girl['skills']['dancing']]   Pose [girl['skills']['posing']]   Préliminaires [girl['skills']['foreplay']]   Oral [girl['skills']['oral']]   Sexe [girl['skills']['sex']]" size 15 color "#f2d6ea"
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
                    text "RECRUITMENT AGENCY" size 25 bold True color "#ffffff" outlines [(2, "#170a16", 1, 1)]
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
                            text "PERFORMANCE SKILLS" size 16 bold True color "#ffffff"
                            text "DANSE [candidate['skills']['dancing']]     POSE [candidate['skills']['posing']]     FOREPLAY [candidate['skills']['foreplay']]" size 15 color "#ffffff"
                            text "ORAL [candidate['skills']['oral']]     SEX [candidate['skills']['sex']]     GROUP [candidate['skills']['group']]" size 15 color "#ffffff"
                    frame:
                        xfill True
                        background Solid("#19121eea")
                        hbox:
                            spacing 12
                            add "images/unity-ui/icon_money.png" xsize 40 ysize 24 fit "contain" yalign 0.5
                            text "HIRE COST  [candidate['hire_cost']] $" size 20 bold True color "#ffffff" yalign 0.5
                            textbutton "HIRE GIRL" style "prototype_button_green" action Function(economy.recruit, game_state, candidate["id"])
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
                        textbutton "PREVIOUS GIRL" style "prototype_button_silver" action SetVariable("recruit_pick_id", game_state["candidates"][(max(0, [g['id'] for g in game_state['candidates']].index(recruit_pick_id) - 1))]["id"])
                        textbutton "NEXT GIRL" style "prototype_button_blue" action SetVariable("recruit_pick_id", game_state["candidates"][([g['id'] for g in game_state['candidates']].index(recruit_pick_id) + 1) % len(game_state['candidates'])]["id"])
                        textbutton "TO CLUB" style "prototype_button_pink" action Return()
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
                text "NO CANDIDATES AVAILABLE" size 24 color "#ffffff" xalign 0.5
                textbutton "TO CLUB" style "prototype_button_pink" action Return() xalign 0.5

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
                                    text "MAX" size 19 color "#ffe7a6" yalign 0.5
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
            text "LOUNGE — FORMATION" size 32 bold True color "#ffe2f7" xalign 0.5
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
            text "OFFICE" size 28 bold True color "#ffffff" xalign 0.5 outlines [(2, "#08070d", 1, 1)]
            text "CLUB MANAGEMENT" size 16 color "#eeeeee" xalign 0.5
            hbox:
                spacing 18
                add "images/unity-ui/icon_popularity.png" xsize 56 ysize 48 fit "contain"
                vbox:
                    yalign 0.5
                    text "STAFF / ACTIVE BOOTHS" size 15 bold True color "#ffffff"
                    text "[len(game_state['staff'])] employées • [economy.capacity(game_state)] cabines" size 18 color "#ffffff"
            hbox:
                spacing 18
                add "images/unity-ui/icon_booth_bunny.png" xsize 56 ysize 52 fit "contain"
                vbox:
                    yalign 0.5
                    text "CUSTOMERS SERVED" size 15 bold True color "#ffffff"
                    text "[game_state['total_clients']]" size 18 color "#ffffff"
            hbox:
                spacing 18
                add "images/unity-ui/icon_dance.png" xsize 56 ysize 52 fit "contain"
                vbox:
                    yalign 0.5
                    text "POLICIES / UPGRADES" size 15 bold True color "#ffffff"
                    text "[len(game_state['policies'])] policies • [sum(game_state['upgrades'].values())] upgrade levels" size 18 color "#ffffff"
            hbox:
                spacing 18
                add "images/unity-ui/icon_money.png" xsize 56 ysize 36 fit "contain"
                vbox:
                    yalign 0.5
                    text "ESTIMATED DAILY PAYROLL" size 15 bold True color "#ffffff"
                    text "[sum([_girl_salary(g) for g in game_state['staff']])] $" size 18 color "#ffffff"
            textbutton "TO CLUB" style "prototype_button_pink" action Return() xalign 0.5

screen gallery_screen():
    modal True
    add "images/unity-ui/bg_lounge.png" xysize (1280, 720)
    add Solid("#08030b55")
    frame:
        xalign 0.5
        yalign 0.52
        xsize 1050
        ysize 545
        background Solid("#21162bef")
        vbox:
            spacing 10
            text "GALERIE DE L'ÉQUIPE" size 32 bold True color "#ffe2f7" xalign 0.5
            viewport:
                ysize 445
                scrollbars "vertical"
                mousewheel True
                grid 4 2:
                    spacing 16
                    for girl in game_state["staff"]:
                        frame:
                            xsize 235
                            ysize 200
                            background Frame("images/unity-ui/planning_panel.png", 28, 18)
                            vbox:
                                spacing 5
                                add girl["portrait"] xsize 205 ysize 150 fit "contain" xalign 0.5
                                text "[girl['name']]" size 17 color "#ffffff" xalign 0.5
            textbutton "RETOUR" style "prototype_button_pink" action Return() xalign 0.5
