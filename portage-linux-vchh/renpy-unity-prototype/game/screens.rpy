# Écrans de gestion jouables : hub, planning/service, équipe, recrutement,
# améliorations, politiques, lounge, bureau et galerie.

init python:
    def _money(value):
        return ("+" if value >= 0 else "") + str(value) + " $"

    def _skill_label(skill):
        return economy.WORK_LABELS.get(skill, skill.title())

    def _girl_salary(girl):
        return 50 + int(girl["popularity"] * 0.5)

screen resource_bar():
    frame:
        xfill True
        ysize 58
        background Solid("#110b16e8")
        hbox:
            xfill True
            yalign 0.5
            spacing 32
            text "JOUR [game_state['day']]" size 21 bold True color "#ffe7a6"
            text "[game_state['money']] $" size 21 bold True color "#8ff3b2"
            text "RÉPUTATION [game_state['reputation']]" size 19 color "#ffb8e7"
            text "INFLUENCE [game_state['influence']]" size 18 color "#d3c5e6"
            text "CONNEXIONS [game_state['connections']]" size 18 color "#d3c5e6"

screen club_hub():
    tag game
    add "images/booth-area.jpeg"
    add Solid("#08030b55")
    use resource_bar

    frame:
        xalign 0.5
        yalign 0.5
        xsize 890
        ysize 390
        background Frame("images/button-silver.png", 24, 24)
        vbox:
            xalign 0.5
            yalign 0.5
            spacing 16
            text "LE CLUB" size 38 color "#ffffff" bold True xalign 0.5 outlines [(2, "#30132d", 1, 1)]
            text "Cabines disponibles : [economy.capacity(game_state)]    •    Employées : [len(game_state['staff'])]" size 21 color "#fff1fb" xalign 0.5
            text "[game_state['last_message']]" size 19 color "#fff1fb" xalign 0.5
            grid 3 2:
                xalign 0.5
                spacing 12
                textbutton "PLANNING & SERVICE" style "prototype_button_pink" action Return("planning")
                textbutton "ÉQUIPE" style "prototype_button_green" action Return("team")
                textbutton "RECRUTEMENT" style "prototype_button_silver" action Return("recruitment")
                textbutton "AMÉLIORATIONS" style "prototype_button_silver" action Return("upgrades")
                textbutton "POLITIQUES" style "prototype_button_silver" action Return("policies")
                textbutton "LOUNGE / LEÇONS" style "prototype_button_silver" action Return("lounge")

    hbox:
        xalign 0.5
        yalign 0.95
        spacing 12
        textbutton "BUREAU" style "prototype_button_green" action Return("office")
        textbutton "GALERIE" style "prototype_button_silver" action Return("gallery")
        textbutton "MENU" style "prototype_button_silver" action ShowMenu("main_menu")

screen planning_screen():
    modal True
    add "images/booth-area.jpeg"
    add Solid("#08030bb8")
    use resource_bar
    frame:
        xalign 0.5
        yalign 0.54
        xsize 1160
        ysize 545
        background Solid("#21162beF")
        vbox:
            spacing 12
            text "PLANNING DES CABINES" size 32 bold True color "#ffe2f7" xalign 0.5
            text "Affectez jusqu'à [economy.capacity(game_state)] employées. Chaque service fait avancer la journée." size 18 color "#eee0f0" xalign 0.5
            viewport:
                ysize 365
                scrollbars "vertical"
                mousewheel True
                vbox:
                    spacing 8
                    for girl in game_state["staff"]:
                        frame:
                            xfill True
                            ysize 80
                            background Solid("#38243b")
                            hbox:
                                spacing 16
                                add girl["portrait"] xsize 58 ysize 70 fit "contain"
                                vbox:
                                    xsize 580
                                    yalign 0.5
                                    text "[girl['name']]   •   [girl['energy']]/[girl['max_energy']] énergie" size 20 color "#ffffff" bold True
                                    text "[economy.WORK_LABELS.get(girl['work'], 'Danse')]  |  Compétence : [girl['skills'].get(economy.WORK_TYPES[0]['skill'], 0)]  |  Salaire estimé : [_girl_salary(girl)] $" size 16 color "#e6d6e8"
                                textbutton ("RETIRER" if girl["working"] else "AFFECTER") style ("prototype_button_green" if girl["working"] else "prototype_button_pink") action Function(economy.toggle_work, game_state, girl["id"])
                                textbutton "SPÉCIALITÉ" style "prototype_button_silver" action Function(economy.cycle_work, game_state, girl["id"])
            hbox:
                xalign 0.5
                spacing 18
                textbutton "RETOUR AU CLUB" style "prototype_button_silver" action Return("back")
                textbutton "OUVRIR LE CLUB / FIN DE JOURNÉE" style "prototype_button_pink" action Return("run_service")

screen day_report_screen():
    modal True
    add "images/booth-area.jpeg"
    add Solid("#08030bc9")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 930
        ysize 570
        background Solid("#21162bf2")
        vbox:
            spacing 14
            xfill True
            text "RAPPORT — JOUR [game_state['last_report']['day_completed']]" size 34 bold True color "#ffe2f7" xalign 0.5
            text "[game_state['last_report']['served']] clients servis    •    [game_state['last_report']['satisfied']] satisfaits" size 22 color "#ffffff" xalign 0.5
            hbox:
                xalign 0.5
                spacing 38
                text "Recettes : [_money(game_state['last_report']['gross'])]" size 21 color "#8ff3b2"
                text "Salaires : -[game_state['last_report']['payroll']] $" size 21 color "#ffb8c0"
                text "Net : [_money(game_state['last_report']['net'])]" size 21 color "#ffe7a6"
            text "Réputation +[game_state['last_report']['reputation_gain']]    •    Prochain jour : [game_state['day']]" size 19 color "#e5d8ec" xalign 0.5
            viewport:
                ysize 330
                scrollbars "vertical"
                mousewheel True
                vbox:
                    spacing 8
                    for item in game_state["last_report"]["staff"]:
                        frame:
                            xfill True
                            background Solid("#38243b")
                            hbox:
                                xfill True
                                text "[item['name']] — [item['work']]" size 18 color "#ffffff"
                                text "[item['clients']] clients / [item['satisfied']] satisfaits / [item['gross']] $" size 17 color "#d5c7dc" xalign 1.0
            textbutton "CONTINUER" style "prototype_button_pink" action Return()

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
                            background Solid("#38243b")
                            hbox:
                                spacing 18
                                add girl["portrait"] xsize 78 ysize 94 fit "contain"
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
    add "images/lounge.jpeg"
    add Solid("#08030ba8")
    use resource_bar
    frame:
        xalign 0.5
        yalign 0.54
        xsize 1120
        ysize 535
        background Solid("#21162bef")
        vbox:
            spacing 12
            text "RECRUTEMENT" size 32 bold True color "#ffe2f7" xalign 0.5
            text "Les fiches et tarifs viennent des données de personnages disponibles; la liste est volontairement limitée au prototype." size 17 color "#e7d9ec" xalign 0.5
            viewport:
                ysize 390
                scrollbars "vertical"
                mousewheel True
                vbox:
                    spacing 8
                    for girl in game_state["candidates"]:
                        frame:
                            xfill True
                            ysize 98
                            background Solid("#38243b")
                            hbox:
                                spacing 16
                                add girl["portrait"] xsize 68 ysize 88 fit "contain"
                                vbox:
                                    xsize 810
                                    yalign 0.5
                                    text "[girl['name']]  •  [girl['age']] ans  •  Popularité [girl['popularity']]  •  Recrutement [girl['hire_cost']] $" size 19 color "#ffffff" bold True
                                    text "Danse [girl['skills']['dancing']]  |  Ouverture [girl['openness']]  |  Énergie [girl['energy']]" size 16 color "#e6d6e8"
                                textbutton "RECRUTER" style "prototype_button_green" action Function(economy.recruit, game_state, girl["id"])
            textbutton "RETOUR" style "prototype_button_pink" action Return() xalign 0.5

screen upgrades_screen():
    modal True
    add "images/office.jpeg"
    add Solid("#08030bc0")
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
                            background Solid("#38243b")
                            hbox:
                                spacing 18
                                vbox:
                                    xsize 560
                                    yalign 0.5
                                    text "[upgrade['name']] — niveau [level]/[upgrade['max']]" size 19 color "#ffffff" bold True
                                    text "[upgrade['desc']]" size 15 color "#ddcfe3"
                                if cost is None:
                                    text "MAX" size 19 color "#ffe7a6" yalign 0.5
                                else:
                                    vbox:
                                        xsize 480
                                        yalign 0.5
                                        text "[cost['money']] $  •  [cost['influence']] influence  •  [cost['connections']] connexions" size 15 color "#f2d6ea"
                                        textbutton "AMÉLIORER" style "prototype_button_green" action Function(economy.buy_upgrade, game_state, upgrade["id"])
            textbutton "RETOUR" style "prototype_button_pink" action Return() xalign 0.5

screen policies_screen():
    modal True
    add "images/office.jpeg"
    add Solid("#08030bc0")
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
                            background Solid("#38243b")
                            hbox:
                                spacing 14
                                vbox:
                                    xsize 720
                                    yalign 0.5
                                    text "[policy['name']] — ouverture requise : [policy['openness']]" size 18 color "#ffffff" bold True
                                    text "[policy['desc']]" size 15 color "#ddcfe3"
                                if already:
                                    text "ADOPTÉE" size 17 color "#8ff3b2" yalign 0.5
                                else:
                                    vbox:
                                        yalign 0.5
                                        text "[policy['money']] $" size 15 color "#f2d6ea"
                                        textbutton ("ADOPTER" if enough_openness else "OUVERTURE INSUFFISANTE") style ("prototype_button_green" if enough_openness else "prototype_button_silver") action Function(economy.buy_policy, game_state, policy["id"])
            textbutton "RETOUR" style "prototype_button_pink" action Return() xalign 0.5

screen lounge_screen():
    modal True
    add "images/lounge.jpeg"
    add Solid("#08030baf")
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
                            background Solid("#38243b")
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
                                        text "[_skill_label(skill)] [girl['skills'][skill]]" size 13 color "#ffffff" xalign 0.5
                                        textbutton "+2 / 100 $" style "prototype_button_compact" action Function(economy.train, game_state, girl["id"], skill)
            textbutton "RETOUR" style "prototype_button_pink" action Return() xalign 0.5

screen office_screen():
    modal True
    add "images/office.jpeg"
    add Solid("#08030ba8")
    use resource_bar
    frame:
        xalign 0.5
        yalign 0.52
        xsize 840
        ysize 490
        background Solid("#21162bef")
        vbox:
            spacing 18
            text "BUREAU DU CLUB" size 34 bold True color "#ffe2f7" xalign 0.5
            text "Un point rapide sur l'état de l'établissement." size 19 color "#e7d9ec" xalign 0.5
            null height 8
            text "Équipe : [len(game_state['staff'])] employées    •    Cabines : [economy.capacity(game_state)]" size 21 color "#ffffff" xalign 0.5
            text "Clients servis depuis le début : [game_state['total_clients']]" size 21 color "#ffffff" xalign 0.5
            text "Politiques actives : [len(game_state['policies'])]    •    Améliorations : [sum(game_state['upgrades'].values())] niveaux" size 19 color "#f1d7ee" xalign 0.5
            text "Masse salariale estimée par jour : [sum([_girl_salary(g) for g in game_state['staff']])] $" size 19 color "#f1d7ee" xalign 0.5
            textbutton "RETOUR AU CLUB" style "prototype_button_pink" action Return() xalign 0.5

screen gallery_screen():
    modal True
    add "images/lounge.jpeg"
    add Solid("#08030bb8")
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
                            background Solid("#38243b")
                            vbox:
                                spacing 5
                                add girl["portrait"] xsize 205 ysize 150 fit "contain" xalign 0.5
                                text "[girl['name']]" size 17 color "#ffffff" xalign 0.5
            textbutton "RETOUR" style "prototype_button_pink" action Return() xalign 0.5
