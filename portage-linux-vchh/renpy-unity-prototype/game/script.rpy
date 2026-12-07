# Prototype visuel Ren'Py construit à partir des ressources de la build Unity.
# Il s'agit d'une maquette de navigation, pas d'une reproduction complète.

default prototype_room = "club"

label start:
    $ prototype_room = "club"
    while True:
        if prototype_room == "lounge":
            call screen lounge_room
        elif prototype_room == "office":
            call screen office_room
        else:
            call screen club_hub

        if _return in ("club", "lounge", "office"):
            $ prototype_room = _return
        else:
            $ prototype_room = "club"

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

screen club_hub():
    add "images/main-club.jpeg"
    add Solid("#08030b36")
    frame:
        xpos 0
        ypos 0
        xfill True
        ysize 70
        background Solid("#0b0713dd")
        hbox:
            xfill True
            yalign 0.5
            spacing 44
            text "VENUS'S CLUB" size 26 bold True color "#ffb8f3"
            text "JOUR 01" size 19 bold True color "#f8edf8"
            text "TRÉSOR 1 200" size 19 bold True color "#f8edf8"
            text "RÉPUTATION 0" size 19 bold True color "#f8edf8"

    frame:
        xpos 28
        ypos 96
        xsize 350
        ysize 558
        padding (20, 22)
        background Solid("#08050ee0")
        vbox:
            spacing 10
            text "VOTRE CLUB" size 29 bold True color "#ffe1fa"
            text "Choisissez où aller" size 19 color "#e9dfea"
            null height 12
            textbutton "PLANNING" style "prototype_button_pink" action Return("club")
            textbutton "PERSONNEL" style "prototype_button_silver" action Return("club")
            textbutton "GALERIE" style "prototype_button_silver" action Return("club")
            textbutton "LOUNGE" style "prototype_button_green" action Return("lounge")
            textbutton "BUREAU" style "prototype_button_silver" action Return("office")

    frame:
        xpos 395
        ypos 548
        xsize 850
        ysize 82
        background Solid("#08050ec2")
        text "La soirée commence. Préparez l’équipe et développez votre club." size 20 color "#fff7ff" xalign 0.5 yalign 0.5

screen lounge_room():
    add "images/lounge.jpeg"
    add Solid("#08030b28")
    frame:
        xpos 0
        ypos 0
        xfill True
        ysize 70
        background Solid("#0b0713dd")
        hbox:
            xfill True
            yalign 0.5
            spacing 64
            text "LOUNGE" size 28 bold True color "#ffb8f3"
            text "JOUR 01" size 19 bold True color "#f8edf8"
            text "TRÉSOR 1 200" size 19 bold True color "#f8edf8"

    frame:
        xpos 45
        ypos 112
        xsize 455
        ysize 530
        padding (24, 24)
        background Solid("#08050ee0")
        vbox:
            spacing 13
            text "ESPACE DÉTENTE" size 31 bold True color "#ffe1fa"
            text "Une pause entre deux journées" size 20 color "#e9dfea"
            null height 15
            text "Dans le lounge" size 25 bold True color "#fff1fc"
            text "Prototype de navigation Ren'Py" size 18 color "#e4dce8"
            null height 24
            textbutton "SE REPOSER" style "prototype_button_green" action Return("lounge")
            textbutton "ALLER AU BUREAU" style "prototype_button_silver" action Return("office")
            textbutton "RETOUR AU CLUB" style "prototype_button_pink" action Return("club")

screen office_room():
    add "images/office.jpeg"
    add Solid("#08030b32")
    frame:
        xpos 0
        ypos 0
        xfill True
        ysize 70
        background Solid("#0b0713dd")
        hbox:
            xfill True
            yalign 0.5
            spacing 64
            text "BUREAU" size 28 bold True color "#ffb8f3"
            text "JOUR 01" size 19 bold True color "#f8edf8"
            text "TRÉSOR 1 200" size 19 bold True color "#f8edf8"

    frame:
        xpos 812
        ypos 80
        xsize 440
        ysize 560
        padding (24, 22)
        background Solid("#08050ed8")
        vbox:
            spacing 13
            text "VOTRE BUREAU" size 28 bold True color "#ffe1fa"
            text "Gérez le club et ses améliorations." size 18 color "#e9dfea"
            null height 30
            textbutton "AMÉLIORATIONS" style "prototype_button_pink" action Return("office")
            textbutton "PERSONNEL" style "prototype_button_silver" action Return("office")
            textbutton "LOUNGE" style "prototype_button_green" action Return("lounge")
            textbutton "RETOUR AU CLUB" style "prototype_button_silver" action Return("club")

init -2:
    style prototype_button_pink:
        background Frame("images/button-pink.png", 20, 20)
        hover_background Frame("images/button-green.png", 20, 20)
        xsize 420
        ysize 70
        xalign 0.5
        text_style "prototype_button_text"

    style prototype_button_green:
        background Frame("images/button-green.png", 20, 20)
        hover_background Frame("images/button-pink.png", 20, 20)
        xsize 420
        ysize 70
        xalign 0.5
        text_style "prototype_button_text"

    style prototype_button_silver:
        background Frame("images/button-silver.png", 20, 20)
        hover_background Frame("images/button-pink.png", 20, 20)
        xsize 420
        ysize 70
        xalign 0.5
        text_style "prototype_button_text"

    style prototype_button_text:
        size 24
        bold True
        color "#ffffff"
        outlines [(2, "#300724", 0, 0)]
        xalign 0.5
        yalign 0.5
