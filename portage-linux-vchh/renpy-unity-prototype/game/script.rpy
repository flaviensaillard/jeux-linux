# Prototype de gestion Ren'Py construit à partir des ressources de la build Unity.
# Les mécaniques principales sont portées par club_economy.py.

init python:
    import club_economy as economy

default game_state = {}
default recruit_pick_id = ""

define n = Character("Nicole", color="#ffb6e8")
define p = Character("Patron", color="#b9ddff")

transform dialogue_portrait_right:
    xalign 0.94
    yalign 1.0
    ysize 620
    fit "contain"

label start:
    if not game_state:
        $ game_state = economy.new_game_state()
    if not game_state.get("intro_seen", False):
        call unity_opening_dialogue
        $ game_state["intro_seen"] = True
    jump hub_loop

label unity_opening_dialogue:
    scene expression "images/unity-ui/bg_main_club.png"
    show expression "images/girls/nicole.png" as nicole at dialogue_portrait_right
    n "Je gère des clubs depuis avant ta naissance. Ça devrait aller."
    p "Je ne connais rien à la gestion. J'ai besoin d'aide."
    n "Patron, il nous faut du renfort. Pour l'instant, une seule employée s'occupe des cabines : elle va vite s'épuiser. Quand son énergie sera à zéro, elle ne pourra plus travailler."
    n "La solution est simple : recruter d'autres employées. Trois seraient un bon début. Pendant ce temps, je vais fouiller les tiroirs de ce bureau. Je suis presque sûre d'y avoir vu de l'argent."
    menu:
        "D'accord. Je vais ouvrir l'agence de recrutement.":
            p "Je vais recruter. Garde un œil sur les finances."
            n "Compris. Une fois l'équipe renforcée, reviens me voir au bureau."
        "Explique-moi d'abord comment organiser les cabines.":
            n "Prépare le planning, puis démarre la nuit. Les clients arriveront pendant le compte à rebours. Fais glisser une employée disponible sur le client de sa cabine."
            n "Surveille l'énergie et les demandes des clients. Tu peux aussi mettre le service en pause, les rassurer ou terminer la nuit plus tôt."
    hide nicole
    return

label unity_staff_recruited_dialogue:
    $ game_state["staff_recruited_story_seen"] = True
    $ game_state["money"] += 500
    show expression "images/girls/nicole.png" as nicole at dialogue_portrait_right
    n "Bien joué ! Ces nouvelles recrues vont aider le club à générer des revenus. Et j'ai trouvé l'argent dont je te parlais : cinq cents dollars oubliés dans le bureau. Les anciens propriétaires ne savaient vraiment pas gérer leurs comptes."
    n "Autre chose : nos clients ne trouvent pas encore tout ce qu'ils demandent. Il nous faut des équipements. Le bar, la pharmacie et les protections doivent être nos prochaines améliorations."
    menu:
        "Je vais améliorer le club avant la prochaine nuit.":
            p "Je m'en occupe."
            n "Parfait. Chaque nuit réussie fera grandir notre réputation."
        "Je veux d'abord consulter les politiques disponibles.":
            p "Je vais vérifier ce que les employées peuvent proposer."
            n "Bonne idée. Il faut respecter leurs limites et les règles du club."
    hide nicole
    return

label unity_nicole_late_dialogue:
    if game_state["day"] < 2:
        n "Attendons la première nuit. J'aurai des nouvelles du club après le service."
        return
    scene expression "images/unity-ui/bg_office.png"
    show expression "images/girls/nicole.png" as nicole at dialogue_portrait_right
    "Après la dernière nuit, tu fais le tour du club. La porte du bureau de Nicole est entrouverte, une faible lumière filtre dans le couloir."
    p "Salut Nicole ! Tu travailles encore si tard ? La journée a été chargée ?"
    n "Oh, salut patron. Oui, grosse journée. Je voulais terminer quelques dossiers avant de rentrer."
    p "Bien. Ne te surmène pas. Je ne voudrais pas voir apparaître des cernes sous tes beaux yeux."
    n "Tu tiens vraiment à mes yeux ? Ce n'est généralement pas cette paire-là qui attire ton regard..."
    menu:
        "Faire une plaisanterie.":
            p "J'aime toutes les paires : les bras, les jambes, les yeux... Mais tu as raison, je devrais regarder ailleurs. Tu préfères que je regarde où ?"
            n "Oh, tais-toi. Tu sais très bien de quoi je parle : tes yeux s'arrêtent toujours sur une partie bien précise de moi."
            p "Difficile de ne pas les remarquer. Mais tu es aussi belle que les autres femmes du club, peut-être même davantage."
        "La complimenter franchement.":
            p "Tu es aussi belle que les autres femmes du club, peut-être même davantage. Il y a aussi ce mystère chez toi..."
            n "C'est clairement un mensonge, mais je prends le compliment. Et je garderai mon mystère !"
    n "Dommage, j'espérais peut-être lever un peu le mystère aujourd'hui. Allez, je rentre. À demain !"
    hide nicole
    return

label hub_loop:
    call screen club_hub

    if _return == "planning":
        call screen planning_screen
        if _return == "run_service":
            $ night_started = economy.start_night(game_state, renpy.random)
            if night_started:
                call screen service_screen
                $ economy.end_night(game_state, early=(_return == "early"), rng=renpy.random)
                call screen day_report_screen
    elif _return == "team":
        call screen roster_screen
    elif _return == "recruitment":
        call screen recruitment_screen
        if len(game_state["staff"]) >= 3 and not game_state.get("staff_recruited_story_seen", False):
            call unity_staff_recruited_dialogue
    elif _return == "upgrades":
        call screen upgrades_screen
    elif _return == "policies":
        call screen policies_screen
    elif _return == "lounge":
        call screen lounge_screen
    elif _return == "office":
        call screen office_screen
    elif _return == "interactions":
        call screen interactions_screen
        if _return == "talk_nicole":
            call unity_nicole_late_dialogue
    elif _return == "gallery":
        call screen gallery_screen

    jump hub_loop

screen main_menu():
    tag menu
    add "images/unity-ui/bg_main_club.png" xysize (1280, 720)
    add Solid("#09070b44")
    add "images/unity-ui/logo.png" xpos 52 ypos 42 xsize 480 ysize 125 fit "contain"
    add "images/unity-ui/label_main_menu.png" xpos 76 ypos 218 xsize 300 ysize 182 fit "contain"

    vbox:
        xpos 72
        ypos 420
        spacing 9
        textbutton "NOUVELLE PARTIE" style "prototype_button_pink" action Start()
        textbutton "CONTINUER" style "prototype_button_green" action Start()
        textbutton "CHARGER" style "prototype_button_silver" action ShowMenu("load")
        textbutton "OPTIONS" style "prototype_button_silver" action ShowMenu("preferences")
        textbutton "QUITTER" style "prototype_button_silver" action Quit(confirm=True)

init -2:
    style default:
        font "images/unity-ui/unity_font.ttf"

    style prototype_button_pink:
        background Frame("images/unity-ui/button_pink.png", 20, 20)
        hover_background Frame("images/unity-ui/button_green.png", 20, 20)
        xminimum 160
        yminimum 48
        xalign 0.5

    style prototype_button_green:
        background Frame("images/unity-ui/button_green.png", 20, 20)
        hover_background Frame("images/unity-ui/button_pink.png", 20, 20)
        xminimum 160
        yminimum 48
        xalign 0.5

    style prototype_button_blue:
        background Frame("images/unity-ui/button_blue.png", 20, 20)
        hover_background Frame("images/unity-ui/button_green.png", 20, 20)
        xminimum 160
        yminimum 48
        xalign 0.5

    style prototype_button_silver:
        background Frame("images/unity-ui/button_silver.png", 20, 20)
        hover_background Frame("images/unity-ui/button_pink.png", 20, 20)
        xminimum 160
        yminimum 48
        xalign 0.5

    style prototype_button_pink_text is button_text:
        font "images/unity-ui/unity_font.ttf"
        size 22
        bold True
        color "#ffffff"
        outlines [(2, "#300724", 0, 0)]
        xalign 0.5
        yalign 0.5

    style prototype_button_green_text is prototype_button_pink_text
    style prototype_button_blue_text is prototype_button_pink_text
    style prototype_button_silver_text is prototype_button_pink_text

    style prototype_button_compact is prototype_button_green:
        xminimum 92
        yminimum 34

    style prototype_button_compact_text is prototype_button_green_text:
        size 13
