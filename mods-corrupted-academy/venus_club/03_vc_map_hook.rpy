# Intégration du mod Venus's Club sur la carte et les cycles de Corrupted Academy

init 1 python:
    database_map_locations["venus_club"] = {
        "unlock_requirements": "True",
        "visit_requirements": "vc_is_club_hours()",
        "button_image": "_mods/venus_club/images/vc_map_button.png",
        "button_coords": (1680, 180),
        "available_tooltip": "Aller au Venus's Club",
        "unavailable_tooltip": "Venus's Club - Fermé (03h-07h)",
        "unavailable_notification": "Le Venus's Club est fermé entre 03h00 et 07h00.",
        "location_label": "show_venus_club",
    }

    database_travel_times["venus_club"] = {
        "academy": 10,
        "home": 10,
        "bar": 5,
        "beach": 15,
        "mall": 10,
        "park": 10,
        "pier": 10,
        "shoot_studio": 10,
    }
    for _loc_id, _tmap in database_travel_times.items():
        if _loc_id != "venus_club" and "venus_club" not in _tmap:
            _tmap["venus_club"] = 10

    database_daily_updates["venus_club_daily"] = vc_daily_hook
    database_after_load_updates["venus_club_after_load"] = vc_ensure_state

label show_venus_club:
    $ leave_after_speaking = False
    $ girl_hud_girls.clear()
    $ selected_girl = None
    $ global_current_location_label = "show_venus_club"

    hide screen girl_hud
    if not renpy.get_screen("player_hud"):
        show screen player_hud()

    $ vc_ensure_state()

    $ _vc_res = renpy.call_screen("vc_club_screen", _layer="master")
    if isinstance(_vc_res, tuple) and _vc_res[0] == "play_video":
        $ _vpath = _vc_res[1]
        if _vpath and vc_image_exists(_vpath):
            $ renpy.movie_cutscene(_vpath)
        else:
            $ renpy.notify("Vidéo introuvable : " + str(_vpath))
        jump show_venus_club
    jump show_map_navigation_menu
