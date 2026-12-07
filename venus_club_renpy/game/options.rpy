define config.name = _("Venus's Club")
define gui.show_name = True
define config.version = "1.0-renpy-club"

define gui.about = _p("""
Version autonome Ren'Py du Venus's Club.
Gère les recrues du Club, les politiques, le Lounge et les vidéos locales MP4/WebM.
""")

define config.has_sound = True
define config.has_music = True
define config.has_voice = False

define config.enter_transition = dissolve
define config.exit_transition = dissolve
define config.intra_transition = dissolve
define config.after_load_transition = dissolve
define config.end_game_transition = dissolve

define config.window = "auto"
define config.save_directory = "VenusClubOnly-2026"
define config.developer = True
define config.rollback_enabled = True
define config.hard_rollback_limit = 50
