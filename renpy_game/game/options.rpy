define config.name = _("Corrupted Academy x Venus's Club")
define gui.show_name = True
define config.version = "2.0-renpy"

define gui.about = _p("""
Version Ren'Py unifiée de Corrupted Academy & Venus's Club.
Lit automatiquement vos fiches girlpacks/*/fiche.json et vos vidéos locales.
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
define config.save_directory = "CorruptedClubUnified-2026"
define config.developer = True
define config.rollback_enabled = True
define config.hard_rollback_limit = 50
