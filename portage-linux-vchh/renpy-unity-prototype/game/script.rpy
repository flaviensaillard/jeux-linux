# Prototype de gestion Ren'Py construit à partir des ressources de la build Unity.
# Les mécaniques principales sont portées par club_economy.py.

init python:
    import club_economy as economy

default game_state = {}


label start:
    if not game_state:
        $ game_state = economy.new_game_state()
    jump hub_loop

label hub_loop:
    call screen club_hub

    if _return == "planning":
        call screen planning_screen
        if _return == "run_service":
            $ economy.run_service(game_state, renpy.random)
            call screen day_report_screen
    elif _return == "team":
        call screen roster_screen
    elif _return == "recruitment":
        call screen recruitment_screen
    elif _return == "upgrades":
        call screen upgrades_screen
    elif _return == "policies":
        call screen policies_screen
    elif _return == "lounge":
        call screen lounge_screen
    elif _return == "office":
        call screen office_screen
    elif _return == "gallery":
        call screen gallery_screen

    jump hub_loop

screen main_menu():
    tag menu
    add "images/main-club.jpeg"
    add Solid("#08030b66")
    add "images/venus-logo.png" xpos 54 ypos 38 xsize 500 ysize 131

    vbox:
        xpos 72
        ypos 225
        spacing 12
        text "BIENVENUE AU CLUB" size 24 color "#ffe5fb" bold True
        null height 8
        textbutton "NOUVELLE PARTIE" style "prototype_button_pink" action Start()
        textbutton "CHARGER" style "prototype_button_silver" action ShowMenu("load")
        textbutton "OPTIONS" style "prototype_button_silver" action ShowMenu("preferences")
        textbutton "QUITTER" style "prototype_button_silver" action Quit(confirm=True)

init -2:
    style prototype_button_pink:
        background Frame("images/button-pink.png", 20, 20)
        hover_background Frame("images/button-green.png", 20, 20)
        xminimum 160
        yminimum 48
        xalign 0.5

    style prototype_button_green:
        background Frame("images/button-green.png", 20, 20)
        hover_background Frame("images/button-pink.png", 20, 20)
        xminimum 160
        yminimum 48
        xalign 0.5

    style prototype_button_silver:
        background Frame("images/button-silver.png", 20, 20)
        hover_background Frame("images/button-pink.png", 20, 20)
        xminimum 160
        yminimum 48
        xalign 0.5

    style prototype_button_pink_text is button_text:
        size 22
        bold True
        color "#ffffff"
        outlines [(2, "#300724", 0, 0)]
        xalign 0.5
        yalign 0.5

    style prototype_button_green_text is prototype_button_pink_text
    style prototype_button_silver_text is prototype_button_pink_text

    style prototype_button_compact is prototype_button_green:
        xminimum 92
        yminimum 34

    style prototype_button_compact_text is prototype_button_green_text:
        size 13
