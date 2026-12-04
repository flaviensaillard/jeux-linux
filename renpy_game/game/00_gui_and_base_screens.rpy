init offset = -2

init python:
    gui.init(1920, 1080)

define gui.accent_color = "#f43f5e"
define gui.idle_color = "#cbd5e1"
define gui.idle_small_color = "#94a3b8"
define gui.hover_color = "#38bdf8"
define gui.selected_color = "#ffffff"
define gui.insensitive_color = "#64748b7f"
define gui.muted_color = "#334155"
define gui.hover_muted_color = "#1e293b"

define gui.text_color = "#f8fafc"
define gui.interface_text_color = "#f8fafc"
define gui.text_size = 30
define gui.name_text_size = 36
define gui.interface_text_size = 24
define gui.label_text_size = 30
define gui.notify_text_size = 24
define gui.title_text_size = 64

define gui.textbox_height = 228
define gui.textbox_yalign = 1.0
define gui.name_xpos = 260
define gui.name_ypos = 12
define gui.name_xalign = 0.0
define gui.dialogue_xpos = 280
define gui.dialogue_ypos = 62
define gui.dialogue_width = 1360
define gui.dialogue_text_xalign = 0.0

define gui.choice_button_width = 960
define gui.choice_button_text_size = 26

style default:
    font "DejaVuSans.ttf"
    size gui.text_size
    color gui.text_color

style button:
    background Solid("#0f172ad9")
    hover_background Solid("#be123ce6")
    selected_background Solid("#0284c7e6")
    padding (18, 10)

style button_text:
    color "#f8fafc"
    hover_color "#ffffff"
    selected_color "#ffffff"
    size 24

style game_card is frame:
    background Solid("#090d16e6")
    padding (20, 16)

style game_pill is button:
    background Solid("#1e293be6")
    hover_background Solid("#f43f5ee6")
    selected_background Solid("#0ea5e9e6")
    padding (16, 8)

style say_window is default:
    xalign 0.5
    xsize 1840
    ypos 804
    ysize gui.textbox_height
    background Frame(Solid("#070b14eb"), 0, 0)

style say_namebox is default:
    xpos gui.name_xpos
    ypos gui.name_ypos
    xpadding 24
    ypadding 6
    background Frame(Solid("#be123cf0"), 0, 0)

style say_label is default:
    color "#ffffff"
    size 30
    bold True

style say_dialogue is default:
    xpos gui.dialogue_xpos
    ypos gui.dialogue_ypos
    xsize gui.dialogue_width
    color "#f8fafc"
    size 26
    outlines [(2, "#000000", 0, 0)]

style choice_vbox is vbox:
    xalign 0.5
    ypos 380
    yanchor 0.5
    spacing 12

style choice_button is button:
    xsize 960
    ysize 64
    background Solid("#090d16ea")
    hover_background Solid("#e11d48f0")
    padding (28, 10)

style choice_button_text is button_text:
    xalign 0.5
    yalign 0.5
    size 25
    color "#ffffff"

## Écrans standards Ren'Py (say, choice, input, quick_menu, save/load, main_menu)

screen say(who, what):
    style_prefix "say"
    window:
        id "window"
        if who is not None:
            window:
                id "namebox"
                style "say_namebox"
                text who id "who"
        text what id "what"

screen choice(items):
    style_prefix "choice"
    vbox:
        for i in items:
            textbutton i.caption action i.action

screen input(prompt):
    style_prefix "input"
    window:
        background Solid("#070b14f2")
        xalign 0.5
        ypos 680
        yanchor 0.5
        xsize 1280
        ysize 200
        padding (32, 22)
        vbox:
            spacing 14
            text prompt size 25 color "#f8fafc"
            input id "input" size 28 color "#38bdf8"
            text "Appuie sur Entrée pour envoyer (ou laisse vide + Entrée pour quitter)" size 18 color "#94a3b8"

screen quick_menu():
    zorder 100
    if quick_menu:
        frame:
            xfill True
            ysize 44
            yalign 1.0
            background Solid("#04070ee8")
            padding (10, 4)
            hbox:
                xalign 0.5
                yalign 0.5
                spacing 12
                textbutton _("Historique") action ShowMenu('history') text_size 18
                textbutton _("Sauter") action Skip() text_size 18
                textbutton _("Auto") action Preference("auto-forward", "toggle") text_size 18
                textbutton _("Sauver") action ShowMenu('save') text_size 18
                textbutton _("Charger") action ShowMenu('load') text_size 18
                textbutton _("Options") action ShowMenu('preferences') text_size 18
                textbutton _("🗺 Carte") action Jump("hub_loop") text_size 18

init python:
    config.overlay_screens.append("quick_menu")

default quick_menu = True

screen notify(message):
    zorder 200
    frame:
        xalign 0.5
        ypos 90
        background Solid("#0f172af2")
        padding (28, 14)
        text "[message!tq]" size 24 color "#fde047"
    timer 3.5 action Hide('notify')

screen confirm(message, yes_action, no_action):
    modal True
    zorder 250
    add Solid("#000000aa")
    frame:
        xalign 0.5
        yalign 0.5
        background Solid("#0f172af5")
        padding (44, 34)
        vbox:
            spacing 28
            text _(message) size 28 xalign 0.5 color "#ffffff"
            hbox:
                xalign 0.5
                spacing 24
                textbutton _("Oui") action yes_action
                textbutton _("Non") action no_action

screen main_menu():
    tag menu
    add Solid("#05070e")
    hbox:
        add "academy/gui/main_menu.webp" xsize 960 ysize 1080 fit "cover"
        add "club/bg/main_club.webp" xsize 960 ysize 1080 fit "cover"
    add Solid("#00000088")

    ## Portrait vedette à droite
    add "academy/girls/elsa_jean/clothed.webp":
        xalign 0.88
        yalign 1.0
        ysize 980
        fit "contain"

    ## Panneau menu principal à gauche (style Ren'Py classique)
    frame:
        xpos 80
        yalign 0.5
        xsize 640
        background Solid("#090d16e6")
        padding (40, 36)
        vbox:
            spacing 18
            add "club/ui/logo.webp" ysize 110 fit "contain"
            text "CORRUPTED ACADEMY × VENUS'S CLUB" size 26 bold True color "#38bdf8"
            text "Édition Unifiée Ren'Py — Avec GirlPacks & Ollama IA" size 20 color "#cbd5e1"
            null height 10
            textbutton _("▶  Continuer / Nouvelle Partie") action Start() xfill True
            textbutton _("💾  Charger une sauvegarde") action ShowMenu("load") xfill True
            textbutton _("⚙  Préférences") action ShowMenu("preferences") xfill True
            textbutton _("✕  Quitter") action Quit(confirm=False) xfill True

screen game_menu(title):
    tag menu
    add Solid("#05070e")
    add "academy/gui/game_menu.webp" xsize 1920 ysize 1080 fit "cover"
    add Solid("#05070ecc")
    frame:
        xpos 60
        ypos 60
        xsize 360
        background Solid("#0f172ae6")
        padding (24, 24)
        vbox:
            spacing 14
            text title size 34 bold True color "#fb7185"
            null height 10
            textbutton _("Sauvegarder") action ShowMenu("save") xfill True
            textbutton _("Charger") action ShowMenu("load") xfill True
            textbutton _("Préférences") action ShowMenu("preferences") xfill True
            textbutton _("Historique") action ShowMenu("history") xfill True
            textbutton _("Menu Principal") action MainMenu() xfill True
            null height 16
            textbutton _("← Retour au jeu") action Return() xfill True

screen save():
    tag menu
    use game_menu(_("Sauvegarder"))
    use file_slots_grid("save")

screen load():
    tag menu
    use game_menu(_("Charger"))
    use file_slots_grid("load")

screen file_slots_grid(kind):
    frame:
        xpos 460
        ypos 60
        xsize 1380
        ysize 940
        background Solid("#090d16d9")
        padding (30, 30)
        grid 3 2 spacing 20:
            for i in range(1, 7):
                $ slot_name = str(i)
                button:
                    xsize 420
                    ysize 260
                    action (FileSave(slot_name) if kind == "save" else FileLoad(slot_name))
                    vbox:
                        spacing 8
                        add FileScreenshot(slot_name) xsize 380 ysize 180
                        text (FileTime(slot_name, empty=_("Emplacement vide")) + " - " + FileSaveName(slot_name)) size 18 color "#e2e8f0"

screen preferences():
    tag menu
    use game_menu(_("Préférences"))
    frame:
        xpos 460
        ypos 60
        xsize 1380
        ysize 940
        background Solid("#090d16d9")
        padding (40, 40)
        vbox:
            spacing 24
            text _("Affichage") size 30 bold True color "#38bdf8"
            hbox:
                spacing 16
                textbutton _("Fenêtré") action Preference("display", "window")
                textbutton _("Plein Écran") action Preference("display", "fullscreen")
            text _("Vitesse du texte") size 30 bold True color "#38bdf8"
            bar value Preference("text speed") xsize 600
            text _("Volume Général") size 30 bold True color "#38bdf8"
            bar value Preference("main volume") xsize 600
            text _("Musique / Effets") size 26 bold True color "#38bdf8"
            bar value Preference("music volume") xsize 600
            bar value Preference("sound volume") xsize 600

screen history():
    tag menu
    use game_menu(_("Historique des dialogues"))
    viewport:
        xpos 460
        ypos 60
        xsize 1380
        ysize 940
        scrollbars "vertical"
        mousewheel True
        vbox:
            spacing 14
            for h in _history_list:
                frame:
                    background Solid("#0f172ae6")
                    padding (18, 12)
                    xfill True
                    vbox:
                        if h.who:
                            text h.who size 22 bold True color "#fb7185"
                        text h.what size 22 color "#f8fafc"
