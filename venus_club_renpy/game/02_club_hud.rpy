screen top_hud():
    frame:
        xfill True
        ysize 98
        background "#0b1120eb"
        padding (14, 6)
        vbox:
            spacing 5
            hbox:
                spacing 20
                text ("%s · Jour %d · %s" % (weekday_name(), game_day, PHASES[phase_idx])) color "#f472b6" size 19 bold True
                text ("Trésorerie : [money]$") color "#4ade80" size 19 bold True
                text ("Réputation : [club_rep]") color "#e879f9" size 18
                text ("Influence : [influence]") color "#facc15" size 18
                text ("Connexions : [connections]") color "#c084fc" size 18
                text ("PA Nicole : [nicole_ap]") color "#f472b6" size 18
            hbox:
                spacing 8
                textbutton "Club" action [SetVariable("current_screen_name", "club_hub_screen"), Return()] text_size 15
                textbutton "Cabines" action [Function(spawn_booth_clients), SetVariable("current_screen_name", "club_booths_screen"), Return()] text_size 15
                textbutton "Équipe / planning" action [SetVariable("current_screen_name", "club_planning_screen"), Return()] text_size 15
                textbutton "Sauvegarder" action ShowMenu("save") text_size 15 text_color "#93c5fd"
                textbutton "Avancer la phase" action Function(advance_phase) text_size 15 text_color "#fde047"
                textbutton "Menu" action ShowMenu("preferences") text_size 15

    frame:
        xpos 14 ypos 104
        background "#020617cc"
        padding (12, 5)
        text last_event_msg substitute False size 16 color "#e2e8f0"
