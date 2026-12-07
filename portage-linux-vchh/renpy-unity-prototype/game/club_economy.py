"""Small, testable club-management simulation used by the Ren'Py prototype.

Rules are reconstructed from Assembly-CSharp.dll and Unity TextAssets. Core booth
payout and policy modifiers are reconstructed from IL. Wardrobe prices, purchase,
upgrade, equipping, and runtime effects for earnings, energy, help, reputation,
work skills, openness, booth duration, and On Standby self-training are modeled.
The broader random-event system and crime/investor services remain incomplete;
unsourced daily salary constants remain approximate.
"""
from __future__ import annotations

from copy import deepcopy
from math import floor
import random

WORK_TYPES = [
    {"id": "dance", "label": "Danse", "skill": "dancing", "category": "dance"},
    {"id": "pose", "label": "Pose", "skill": "posing", "category": "pose"},
    {"id": "foreplay", "label": "Préliminaires", "skill": "foreplay", "category": "foreplay"},
    {"id": "oral", "label": "Oral", "skill": "oral", "category": "oral"},
    {"id": "sex", "label": "Sexe", "skill": "sex", "category": "sex"},
    {"id": "group", "label": "Groupe", "skill": "group", "category": "group"},
]
WORK_LABELS = {item["id"]: item["label"] for item in WORK_TYPES}
# Costs and level caps copied from Unity's Improvement TextAssets.
UPGRADES = [
    {"id": "new_booths", "name": "Nouvelles cabines", "desc": "+1 cabine active par niveau.", "money": [500, 2000, 5000, 10000], "influence": [0, 0, 10, 10], "connections": [0, 0, 0, 10], "max": 4},
    {"id": "bar", "name": "Bar & boissons", "desc": "Débloque progressivement le service des boissons.", "money": [300, 2500, 5000, 8000, 15000], "influence": [0, 0, 0, 10, 10], "connections": [0, 0, 0, 0, 10], "max": 5},
    {"id": "cigarette_dispenser", "name": "Distributeur de cigarettes", "desc": "Débloque les cigarettes demandées par les clients.", "money": [300, 2500, 5000, 8000, 15000], "influence": [0, 0, 0, 10, 10], "connections": [0, 0, 0, 0, 10], "max": 5},
    {"id": "condom_dispenser", "name": "Distributeur de préservatifs", "desc": "Débloque des services de protection.", "money": [300, 2500, 5000, 8000, 15000], "influence": [0, 0, 0, 10, 5], "connections": [0, 0, 0, 0, 10], "max": 5},
    {"id": "pharmacy", "name": "Pharmacie / stimulants", "desc": "Débloque progressivement la pharmacie du club.", "money": [300, 2500, 5000, 8000, 15000], "influence": [0, 0, 0, 10, 10], "connections": [0, 0, 0, 0, 10], "max": 5},
    {"id": "security", "name": "Sécurité du club", "desc": "Réduit le temps d’acquisition des clients.", "money": [800, 2000, 5000, 10000], "influence": [0, 0, 10, 15], "connections": [0, 0, 0, 10], "max": 4},
    {"id": "advertisements", "name": "Publicité", "desc": "Augmente progressivement la réputation du club.", "money": [750, 3000, 6000, 10000], "influence": [0, 0, 10, 10], "connections": [0, 0, 0, 10], "max": 4},
    {"id": "lounge", "name": "Salon privé", "desc": "Débloque les leçons privées quotidiennes.", "money": [750, 4000, 8000, 15000, 20000], "influence": [0, 0, 0, 10, 10], "connections": [0, 0, 0, 0, 5], "max": 5},
    {"id": "dressing_room", "name": "Loges & repos", "desc": "Améliore la récupération d'énergie.", "money": [1000, 2500, 6000, 10000, 15000], "influence": [0, 0, 10, 10, 10], "connections": [0, 0, 0, 10, 10], "max": 5},
    {"id": "maid", "name": "Femmes de chambre", "desc": "Réduit progressivement la fatigue des prestations.", "money": [750, 3000, 6000, 12000, 20000], "influence": [0, 0, 10, 20, 30], "connections": [0, 0, 0, 0, 10], "max": 5},
    {"id": "wardrobe", "name": "Garde-robe du club", "desc": "Débloque des costumes et leurs paliers.", "money": [1000, 2000, 8000], "influence": [0, 5, 10], "connections": [0, 0, 5], "max": 3},
    {"id": "secretary", "name": "Secrétariat du club", "desc": "Renforce l'influence et les connexions quotidiennes.", "money": [750, 2500, 5000, 10000], "max": 4},
    {"id": "personal_study", "name": "Bureau d'étude personnel", "desc": "Augmente le nombre de leçons/interactions quotidiennes.", "money": [5000, 10000, 15000, 20000], "max": 4},
    {"id": "personal_coach", "name": "Coach personnel", "desc": "Débloque les compétences pour les dates avec Nicole.", "money": [1000, 5000, 10000, 15000], "max": 4},
    {"id": "waitresses_costumes", "name": "Tenues des serveuses", "desc": "Améliore l'influence et la satisfaction des clients.", "money": [2500, 5000, 5000, 5000, 7500, 10000], "max": 6},
    {"id": "level_up", "name": "Niveau du club", "desc": "Débloque les paliers d’améliorations et augmente le niveau effectif du club.", "money": [0, 3000, 10000, 15000, 20000], "influence": [0, 0, 10, 40, 40], "connections": [0, 0, 0, 0, 10], "max": 5},
    {"id": "broker", "name": "Réseau d’intermédiaires", "desc": "Débloque les courtiers.", "money": [0], "connections": [3], "max": 1},
    {"id": "kitchen", "name": "Cuisine", "desc": "+5 énergie maximale par niveau.", "money": [600, 2000, 6000, 10000, 15000], "influence": [0, 0, 10, 10, 20], "connections": [0, 0, 0, 10, 10], "max": 5},
    {"id": "investors", "name": "Investisseurs", "desc": "Débloque les investisseurs du club.", "money": [0, 0, 0, 0], "connections": [2, 3, 5, 7], "max": 4},
    {"id": "special_training", "name": "Entraînements spéciaux", "desc": "Débloque des activités de streaming et d’entraînement.", "money": [1000, 2000, 3000, 4000, 5000, 6000], "max": 6},
    {"id": "performance_rooms", "name": "Salles de prestation", "desc": "Débloque progressivement les salles pour les prestations.", "money": [0, 1000, 2000, 3000, 4000, 5000], "influence": [0, 0, 10, 20, 30, 40], "connections": [0, 0, 0, 0, 5, 10], "max": 6},
    {"id": "modular_booths", "name": "Cabines modulaires", "desc": "Débloque le choix des spécialités des cabines.", "money": [4000, 8000, 12000, 16000, 20000, 30000], "influence": [0, 10, 20, 30, 40, 60], "connections": [0, 0, 0, 3, 7, 10], "max": 6},
]
UPGRADE_BY_ID = {item["id"]: item for item in UPGRADES}

# All nine club costumes, including their cost arrays, come from Unity's Costume TextAssets.
COSTUMES = [
    {"name": "All increase", "sub_names": ["Sexy", "Topless", "Naked"], "desc": "Does everything the other costumes do.", "money": [10000, 20000, 30000], "influence": [10, 20, 50], "connections": [0, 2, 5]},
    {"name": "Interaction duration decrease", "sub_names": ["Platformer Costume", "Speedrunner Costume", "Degenerate Catgirl"], "desc": "Decreases the duration of interactions in the booth.", "money": [4000, 8000, 12000], "influence": [0, 0, 0], "connections": [0, 0, 0]},
    {"name": "Reputation increase", "sub_names": ["Swimsuit", "Bikini", "Wet shirts"], "desc": "Increases the rep, inf, and con gained from a satisfied customer.", "money": [4000, 8000, 12000], "influence": [0, 0, 0], "connections": [0, 0, 0]},
    {"name": "Interaction duration increase", "sub_names": ["Lingerie", "Corset", "Burlesque"], "desc": "Increases the duration of interactions in the booth.", "money": [4000, 8000, 12000], "influence": [0, 0, 0], "connections": [0, 0, 0]},
    {"name": "Energy lost decrease", "sub_names": ["Stewardess", "Pilot", "Soldier"], "desc": "Decreases energy lost.", "money": [4000, 8000, 12000], "influence": [0, 0, 10], "connections": [0, 0, 0]},
    {"name": "Helps increase", "sub_names": ["Leotard", "Latex", "Ropes"], "desc": "Increases the effect of bringing gifts to the client.", "money": [4000, 8000, 12000], "influence": [0, 10, 10], "connections": [0, 0, 2]},
    {"name": "Event chance increase", "sub_names": ["Nun", "Angel", "Goddess"], "desc": "Increases chances of events and internet-based self training.", "money": [4000, 8000, 12000], "influence": [0, 0, 0], "connections": [0, 0, 0]},
    {"name": "Skill gain increase", "sub_names": ["Schoolgirl", "Cheerleader", "Teacher"], "desc": "Increases skill gains during work.", "money": [4000, 8000, 12000], "influence": [0, 0, 0], "connections": [0, 0, 0]},
    {"name": "Earnings increase", "sub_names": ["Dirndl", "Bunny", "Cosplay"], "desc": "Increases earnings for working.", "money": [4000, 8000, 12000], "influence": [0, 10, 10], "connections": [0, 0, 3]},
]
COSTUME_BY_NAME = {item["name"]: item for item in COSTUMES}

# Policy TextAssets drive thresholds and prerequisites; the booth reuses their
# exact act flags while keeping the prototype's six grouped work categories.
POLICIES = [
    {"id": "dance", "name": "Danse standard", "desc": "Autorise les danses classiques en cabine.", "money": 0, "openness": 0.0, "category": "dance"},
    {"id": "dance_closer", "name": "Danse rapprochée", "desc": "Autorise les danses très proches.", "money": 1000, "openness": 5.5, "category": "dance"},
    {"id": "dance_topless", "name": "Danse seins nus", "desc": "Autorise la danse topless.", "money": 2000, "openness": 11.0, "category": "dance"},
    {"id": "pose_naked", "name": "Pose nue", "desc": "Autorise les poses intégralement nues.", "money": 2000, "openness": 16.600000381469727, "category": "pose"},
    {"id": "solo_fingering", "name": "Caresse solo", "desc": "Autorise les caresses intimes en solo.", "money": 3000, "openness": 22.100000381469727, "category": "pose"},
    {"id": "toys_masturbation", "name": "Accessoires / jouets", "desc": "Autorise l'utilisation de jouets intimes.", "money": 4000, "openness": 27.600000381469727, "category": "pose"},
    {"id": "handjob", "name": "Stimulation manuelle", "desc": "Autorise les préliminaires manuels.", "money": 3000, "openness": 33.20000076293945, "category": "foreplay"},
    {"id": "body_cumshot", "name": "Finition corps", "desc": "Débloque la finition sur le corps.", "money": 4000, "openness": 33.20000076293945, "category": "foreplay"},
    {"id": "footjob", "name": "Stimulation avec les pieds", "desc": "Autorise les préliminaires avec les pieds.", "money": 4000, "openness": 38.70000076293945, "category": "foreplay"},
    {"id": "titsjob", "name": "Stimulation avec les seins", "desc": "Autorise les préliminaires avec la poitrine.", "money": 5000, "openness": 44.20000076293945, "category": "foreplay"},
    {"id": "tits_cumshot", "name": "Finition poitrine", "desc": "Débloque la finition poitrine.", "money": 4000, "openness": 44.20000076293945, "category": "foreplay"},
    {"id": "blowjob", "name": "Oral (fellation)", "desc": "Autorise les prestations orales.", "money": 4000, "openness": 49.79999923706055, "category": "oral"},
    {"id": "facial", "name": "Finition visage", "desc": "Débloque la finition faciale.", "money": 3000, "openness": 49.79999923706055, "category": "oral"},
    {"id": "deepthroat", "name": "Gorge profonde", "desc": "Autorise les prestations orales intenses.", "money": 5000, "openness": 55.29999923706055, "category": "oral"},
    {"id": "facefuck", "name": "Oral rythmé", "desc": "Autorise la variante orale dynamique.", "money": 6000, "openness": 60.79999923706055, "category": "oral"},
    {"id": "swallow", "name": "Finition orale", "desc": "Débloque la finition orale complète.", "money": 4000, "openness": 60.79999923706055, "category": "oral"},
    {"id": "facing_vaginal", "name": "Vaginal (face à face)", "desc": "Autorise les rapports de face.", "money": 5000, "openness": 66.4000015258789, "category": "sex"},
    {"id": "back_vaginal", "name": "Vaginal (de dos)", "desc": "Autorise les rapports de dos.", "money": 6000, "openness": 71.9000015258789, "category": "sex"},
    {"id": "creampie", "name": "Finition interne", "desc": "Débloque la finition interne.", "money": 5000, "openness": 71.9000015258789, "category": "sex"},
    {"id": "anal", "name": "Anal", "desc": "Autorise les prestations anales.", "money": 6000, "openness": 77.4000015258789, "category": "sex"},
    {"id": "threesome", "name": "Trio", "desc": "Autorise les prestations en trio.", "money": 6000, "openness": 83.0, "category": "group"},
    {"id": "anal_creampie", "name": "Finition anale interne", "desc": "Débloque la finition anale interne.", "money": 6000, "openness": 83.0, "category": "group"},
    {"id": "foursome", "name": "Quatuor", "desc": "Autorise les séances VIP à quatre.", "money": 7000, "openness": 88.5, "category": "group"},
    {"id": "threesome_finish", "name": "Finition double", "desc": "Débloque la finition spéciale trio.", "money": 7000, "openness": 88.5, "category": "group"},
    {"id": "orgy", "name": "Orgie VIP", "desc": "Autorise les événements de groupe.", "money": 8000, "openness": 94.0, "category": "group"},
    {"id": "group_finish", "name": "Finition groupe", "desc": "Débloque la finition de groupe.", "money": 15000, "openness": 94.0, "category": "group"},
]
POLICY_BY_ID = {item["id"]: item for item in POLICIES}

# Unity Policy TextAssets predecessor chains; these are prerequisites, not just UI hints.
UNITY_POLICY_PREDECESSORS = {
    "dance": (), "dance_closer": ("dance",), "dance_topless": ("dance_closer",),
    "pose_naked": ("dance_closer",),
    "solo_fingering": ("pose_naked", "dance_topless"),
    "toys_masturbation": ("solo_fingering",), "handjob": ("solo_fingering",),
    "body_cumshot": ("handjob",), "footjob": ("handjob", "toys_masturbation"),
    "titsjob": ("footjob",), "tits_cumshot": ("titsjob",),
    "blowjob": ("footjob",), "facial": ("blowjob",),
    "deepthroat": ("blowjob", "titsjob"), "facefuck": ("deepthroat",),
    "swallow": ("facefuck",), "facing_vaginal": ("deepthroat",),
    "back_vaginal": ("facing_vaginal", "facefuck"), "creampie": ("facing_vaginal",),
    "anal": ("back_vaginal",), "threesome": ("back_vaginal",),
    "anal_creampie": ("anal", "creampie"), "foursome": ("threesome", "anal"),
    "threesome_finish": ("threesome",), "orgy": ("foursome",),
    "group_finish": ("foursome", "threesome_finish"),
}

# Decompiled from GirlClass.CanDoPerformance / AcceptsPerformance and the
# GlobalNumericVariables constructor. These map Unity's detailed acts to the
# six grouped activities used by this prototype.
UNITY_PERFORMANCE_POLICIES = {
    "dance": ("dance", "dance_closer", "dance_topless"),
    "pose": ("pose_naked", "solo_fingering", "toys_masturbation"),
    "foreplay": ("handjob", "footjob", "titsjob"),
    "oral": ("blowjob", "deepthroat", "facefuck"),
    "sex": ("facing_vaginal", "back_vaginal", "anal"),
    "group": ("threesome", "foursome", "orgy"),
}
# FavoriteSexAct checks the most advanced bought room together with that act's
# base policy, then rolls from Dance through that room's work enum.
UNITY_FAVORITE_ACT_ROOM_GATE = (
    (6, "threesome"), (5, "facing_vaginal"), (4, "blowjob"),
    (3, "handjob"), (2, "pose_naked"),
)
UNITY_MIN_OPENNESS_BY_WORK = {
    "dance": 0.0, "pose": 16.600000381469727,
    "foreplay": 33.20000076293945, "oral": 49.79999923706055,
    "sex": 66.4000015258789, "group": 83.0,
}
UNITY_PERFORMANCE_POWER_EXCEPTIONS = {
    "dance": (2, 3), "pose": (2, 3), "foreplay": (4, 5),
    "oral": (4, 5), "sex": (6, 7), "group": (6, 7),
}
UNITY_POWER_10_OPENNESS_OFFSET = 16.600000381469727


def _girl(gid, name, age, portrait, stats, openness, popularity, hire_cost=300,
          power=0, performance_acts=None):
    return {
        "id": gid,
        "name": name,
        "age": age,
        "portrait": portrait,
        "skills": dict(stats),
        "openness": openness,
        "popularity": popularity,
        "power": power,
        "performance_acts": set(performance_acts or ()),
        "energy": 100,
        "max_energy": 100,
        "working": False,
        "work": "dance",
        "work_xp": 0,
        "morning_occupation": 0,
        "hire_cost": hire_cost,
    }


# Profile-specific act flags and Power are imported from the Unity Girlpack JSON.
# Starting skill/openness values remain prototype values, not a Unity save state.
CHARACTER_CATALOG = [
    _girl("coco_lovelock", "Coco Lovelock", 23, "images/girls/coco_lovelock.png",
          {"dancing": 53, "posing": 34, "foreplay": 28, "oral": 28, "sex": 30, "group": 5}, 29, 37,
          300, power=1, performance_acts=(
              "dance", "dance_closer", "dance_topless", "pose_naked", "solo_fingering",
              "toys_masturbation", "handjob", "footjob", "titsjob", "blowjob", "deepthroat",
              "facefuck", "facing_vaginal", "back_vaginal", "anal", "threesome", "foursome", "orgy")),
    _girl("lily_rader", "Lily Rader", 22, "images/girls/lily_rader.png",
          {"dancing": 53, "posing": 28, "foreplay": 30, "oral": 30, "sex": 32, "group": 5}, 30, 36,
          300, performance_acts=(
              "dance", "dance_closer", "dance_topless", "pose_naked", "solo_fingering",
              "toys_masturbation", "handjob", "footjob", "titsjob", "blowjob", "deepthroat",
              "facefuck", "facing_vaginal", "back_vaginal", "anal", "threesome", "foursome", "orgy")),
    _girl("piper_perri", "Piper Perri", 25, "images/girls/piper_perri.png",
          {"dancing": 58, "posing": 35, "foreplay": 32, "oral": 32, "sex": 34, "group": 6}, 33, 41,
          300, power=20, performance_acts=(
              "dance", "dance_closer", "dance_topless", "pose_naked", "solo_fingering",
              "toys_masturbation", "handjob", "footjob", "titsjob", "blowjob", "deepthroat",
              "facefuck", "facing_vaginal", "back_vaginal", "threesome", "foursome", "orgy")),
    _girl("elsa_jean", "Elsa Jean", 23, "images/girls/elsa_jean.png",
          {"dancing": 48, "posing": 16, "foreplay": 18, "oral": 18, "sex": 19, "group": 4}, 18, 27,
          600, power=25, performance_acts=(
              "dance", "dance_closer", "dance_topless", "pose_naked", "solo_fingering",
              "toys_masturbation", "handjob", "footjob", "blowjob", "deepthroat", "facefuck",
              "facing_vaginal", "back_vaginal", "anal", "threesome", "foursome", "orgy")),
    _girl("alecia_fox", "Alecia Fox", 23, "images/girls/alecia_fox.png",
          {"dancing": 70, "posing": 62, "foreplay": 54, "oral": 54, "sex": 55, "group": 55}, 56, 60,
          5400, performance_acts=(
              "dance", "dance_closer", "dance_topless", "pose_naked", "solo_fingering",
              "toys_masturbation", "handjob", "footjob", "blowjob", "facing_vaginal",
              "back_vaginal", "anal", "threesome", "foursome", "orgy")),
    _girl("alex_tanner", "Alex Tanner", 26, "images/girls/alex_tanner.png",
          {"dancing": 66, "posing": 48, "foreplay": 46, "oral": 46, "sex": 47, "group": 40}, 46, 52,
          3000, performance_acts=(
              "dance", "dance_closer", "dance_topless", "pose_naked", "solo_fingering",
              "toys_masturbation", "handjob", "footjob", "blowjob", "deepthroat", "facefuck",
              "facing_vaginal", "back_vaginal", "threesome", "foursome", "orgy")),
    _girl("alice_pink", "Alice Pink", 21, "images/girls/alice_pink.png",
          {"dancing": 60, "posing": 50, "foreplay": 43, "oral": 43, "sex": 45, "group": 35}, 43, 48,
          3000, performance_acts=(
              "dance", "dance_closer", "dance_topless", "pose_naked", "solo_fingering",
              "toys_masturbation", "handjob", "footjob", "titsjob", "blowjob", "deepthroat",
              "facefuck", "facing_vaginal", "back_vaginal", "anal", "threesome", "foursome")),
]


def new_game_state():
    # La séquence d'ouverture Unity commence avec une seule employée.
    staff = deepcopy(CHARACTER_CATALOG[:1])
    candidates = deepcopy(CHARACTER_CATALOG[1:])
    return {
        "day": 1,
        "money": 1200,
        "reputation": 25,
        "influence": 0,
        "connections": 0,
        "club_level": 0,
        "assistant_points": 0,
        "staff": staff,
        "candidates": candidates,
        "upgrades": {item["id"]: 0 for item in UPGRADES},
        "booth_specialties": [0] * 6,
        "costumes_owned": {},
        "currently_used_costume": None,
        "currently_used_costume_level": -1,
        "policies": ["dance"],
        "investment_levels": {},
        "lessons_used": 0,
        "total_clients": 0,
        "last_message": "Le club est prêt. Organisez les équipes avant d'ouvrir les cabines.",
        "last_report": None,
    }


def capacity(state):
    return 2 + int(state["upgrades"].get("new_booths", 0))


def available_work_types(state):
    enabled_policy_ids = set(state["policies"])
    enabled_categories = {
        work_id for work_id, policy_ids in UNITY_PERFORMANCE_POLICIES.items()
        if enabled_policy_ids.intersection(policy_ids)
    }
    return [item for item in WORK_TYPES if item["id"] in enabled_categories]


def _can_do_performance(state, girl, work_id):
    enabled_policies = set(state["policies"])
    acts = girl.get("performance_acts")
    if acts is None:  # Legacy-save fallback; new catalog entries use Unity act flags.
        skill_key = next(item["skill"] for item in WORK_TYPES if item["id"] == work_id)
        has_allowed_act = (
            int(girl.get("skills", {}).get(skill_key, 0)) > 0
            and bool(enabled_policies.intersection(UNITY_PERFORMANCE_POLICIES[work_id]))
        )
    else:
        has_allowed_act = bool(set(acts).intersection(enabled_policies).intersection(
            UNITY_PERFORMANCE_POLICIES[work_id]))
    return has_allowed_act or int(girl.get("power", 0)) in UNITY_PERFORMANCE_POWER_EXCEPTIONS[work_id]


def _accepts_performance(state, girl, work_id):
    """Mirror GirlClass.AcceptsPerformance with the extracted numeric constants."""
    if not _can_do_performance(state, girl, work_id):
        return False
    if work_id == "dance":
        return True

    # InvestmentsClass.TotalValue(15) is -1 per level; AcceptsPerformance
    # subtracts that value from its openness offset, reducing the threshold.
    investment_value = _unity_investment_total_value(state, 15)
    openness_offset = UNITY_POWER_10_OPENNESS_OFFSET if int(girl.get("power", 0)) == 10 else 0.0
    openness_offset -= investment_value
    threshold = UNITY_MIN_OPENNESS_BY_WORK[work_id] - openness_offset
    if float(girl.get("openness", 0)) >= threshold:
        return True
    return int(girl.get("power", 0)) in UNITY_PERFORMANCE_POWER_EXCEPTIONS[work_id]


def next_upgrade_cost(state, upgrade_id):
    item = UPGRADE_BY_ID[upgrade_id]
    level = int(state["upgrades"].get(upgrade_id, 0))
    if level >= item["max"]:
        return None
    return {
        "money": item["money"][level],
        "influence": item.get("influence", [0] * item["max"])[level],
        "connections": item.get("connections", [0] * item["max"])[level],
    }


def buy_upgrade(state, upgrade_id):
    cost = next_upgrade_cost(state, upgrade_id)
    if cost is None:
        state["last_message"] = "Cette amélioration est déjà au niveau maximal."
        return False
    if any(state[currency] < amount for currency, amount in cost.items()):
        state["last_message"] = "Fonds insuffisants pour cette amélioration."
        return False
    for currency, amount in cost.items():
        state[currency] -= amount
    state["upgrades"][upgrade_id] = int(state["upgrades"].get(upgrade_id, 0)) + 1
    if upgrade_id == "kitchen":
        for girl in state["staff"]:
            girl["max_energy"] = 100 + 5 * state["upgrades"]["kitchen"]
    elif upgrade_id == "level_up":
        level = state["upgrades"]["level_up"]
        # Unity invokes BuildImprovementsModifiers once per purchased level.
        # Each invocation increments CLUB_LEVEL; tiers 4+ instead set it to 7.
        state["club_level"] = 7 if level >= UPGRADE_BY_ID["level_up"]["max"] - 1 \
            else int(state.get("club_level", 0)) + level
    state["last_message"] = "%s passe au niveau %d." % (
        UPGRADE_BY_ID[upgrade_id]["name"], state["upgrades"][upgrade_id])
    return True


def buy_policy(state, policy_id):
    policy = POLICY_BY_ID[policy_id]
    if policy_id in state["policies"]:
        state["last_message"] = "Cette règle est déjà adoptée."
        return False
    if max((g["openness"] for g in state["staff"]), default=0) < policy["openness"]:
        state["last_message"] = "Aucune employée n'atteint encore le seuil d'ouverture requis."
        return False
    missing = [POLICY_BY_ID[item]["name"] for item in UNITY_POLICY_PREDECESSORS[policy_id]
               if item not in state["policies"]]
    if missing:
        state["last_message"] = "Règles préalables manquantes : %s." % ", ".join(missing)
        return False
    if state["money"] < policy["money"]:
        state["last_message"] = "Fonds insuffisants pour adopter cette règle."
        return False
    state["money"] -= policy["money"]
    state["policies"].append(policy_id)
    state["last_message"] = "Règle adoptée : %s." % policy["name"]
    return True


def recruit(state, girl_id):
    girl = next((g for g in state["candidates"] if g["id"] == girl_id), None)
    if girl is None:
        state["last_message"] = "Cette candidate n'est plus disponible."
        return False
    if state["money"] < girl["hire_cost"]:
        state["last_message"] = "Fonds insuffisants pour recruter %s." % girl["name"]
        return False
    state["money"] -= girl["hire_cost"]
    new_girl = deepcopy(girl)
    new_girl["working"] = False
    new_girl["work"] = available_work_types(state)[0]["id"]
    state["staff"].append(new_girl)
    state["candidates"] = [g for g in state["candidates"] if g["id"] != girl_id]
    state["last_message"] = "%s rejoint l'équipe." % girl["name"]
    return True


def dismiss(state, girl_id):
    girl = next((g for g in state["staff"] if g["id"] == girl_id), None)
    if girl is None:
        return False
    state["staff"] = [g for g in state["staff"] if g["id"] != girl_id]
    state["last_message"] = "%s quitte l'équipe." % girl["name"]
    return True


def rest_all(state):
    """Unity RestAllGirls equivalent: clear every staff work assignment."""
    released = sum(bool(girl["working"]) for girl in state["staff"])
    for girl in state["staff"]:
        girl["working"] = False
    state["last_message"] = "Les affectations de travail ont été effacées."
    return released


def work_all(state):
    """Assign eligible staff to open booths, matching the Unity ALL WORK control."""
    available_slots = max(0, capacity(state) - sum(bool(g["working"]) for g in state["staff"]))
    assigned = 0
    for girl in state["staff"]:
        if assigned >= available_slots:
            break
        if girl["working"] or girl["energy"] <= 0:
            continue
        types = available_work_types(state)
        if not types:
            continue
        if girl["work"] not in {item["id"] for item in types}:
            girl["work"] = types[0]["id"]
        girl["working"] = True
        assigned += 1
    state["last_message"] = "%d employée(s) affectée(s) au planning." % assigned
    return assigned


def toggle_work(state, girl_id):
    girl = next((g for g in state["staff"] if g["id"] == girl_id), None)
    if girl is None:
        return False
    if girl["working"]:
        girl["working"] = False
        state["last_message"] = "%s est retirée du planning de travail." % girl["name"]
        return True
    if girl["energy"] <= 0:
        state["last_message"] = "%s manque d'énergie pour travailler." % girl["name"]
        return False
    if sum(bool(g["working"]) for g in state["staff"]) >= capacity(state):
        state["last_message"] = "Toutes les cabines disponibles sont déjà affectées."
        return False
    types = available_work_types(state)
    if not types:
        state["last_message"] = "Aucune spécialité n'est encore débloquée."
        return False
    girl["working"] = True
    if girl["work"] not in {item["id"] for item in types}:
        girl["work"] = types[0]["id"]
    state["last_message"] = "%s est affectée à une cabine." % girl["name"]
    return True


def cycle_work(state, girl_id):
    girl = next((g for g in state["staff"] if g["id"] == girl_id), None)
    if girl is None:
        return False
    types = available_work_types(state)
    if len(types) < 2:
        state["last_message"] = "Débloquez d'autres salles et règles pour changer de spécialité."
        return False
    ids = [item["id"] for item in types]
    index = ids.index(girl["work"]) if girl["work"] in ids else -1
    girl["work"] = ids[(index + 1) % len(ids)]
    state["last_message"] = "%s : spécialité %s." % (girl["name"], WORK_LABELS[girl["work"]])
    return True


def can_toggle_standby(state, girl_id):
    girl = next((g for g in state["staff"] if g["id"] == girl_id), None)
    if girl is None or int(girl.get("morning_occupation", 0)) == 1:
        return girl is not None
    return sum(int(g.get("morning_occupation", 0)) == 1 for g in state["staff"]) < UNITY_MAX_MORNING_STANDBY


def toggle_standby(state, girl_id):
    """Switch the Unity morning occupation between Resting (0) and Standby (1)."""
    girl = next((g for g in state["staff"] if g["id"] == girl_id), None)
    if girl is None:
        return False
    if int(girl.get("morning_occupation", 0)) != 1 and not can_toggle_standby(state, girl_id):
        state["last_message"] = "Le maximum Unity de huit employées en attente est atteint."
        return False
    girl["morning_occupation"] = 0 if int(girl.get("morning_occupation", 0)) == 1 else 1
    label = "en attente" if girl["morning_occupation"] == 1 else "au repos"
    state["last_message"] = "%s est maintenant %s le matin." % (girl["name"], label)
    return True


def train(state, girl_id, skill):
    lounge_level = int(state["upgrades"].get("lounge", 0))
    if lounge_level < 1:
        state["last_message"] = "Construisez d'abord le Lounge pour ouvrir les leçons."
        return False
    if state["lessons_used"] >= lounge_level:
        state["last_message"] = "Toutes les leçons disponibles aujourd'hui ont été utilisées."
        return False
    girl = next((g for g in state["staff"] if g["id"] == girl_id), None)
    if girl is None or skill not in girl["skills"]:
        return False
    if state["money"] < 100:
        state["last_message"] = "Il faut 100 $ pour organiser cette leçon."
        return False
    if girl["energy"] < 10:
        state["last_message"] = "%s est trop fatiguée pour suivre une leçon." % girl["name"]
        return False
    state["money"] -= 100
    girl["skills"][skill] = min(100, girl["skills"][skill] + 2)
    girl["energy"] = max(0, girl["energy"] - 10)
    state["lessons_used"] += 1
    state["last_message"] = "%s progresse en %s (+2)." % (girl["name"], WORK_LABELS.get(skill, skill))
    return True


def run_service(state, rng=None):
    rng = rng or random
    workers = [g for g in state["staff"] if g["working"]]
    if not workers:
        state["last_message"] = "Aucune employée n'est affectée. Ouvrez le planning avant le service."
        return None
    work_types = {item["id"]: item for item in WORK_TYPES}
    results = []
    total_gross = 0
    satisfied = 0
    clients_total = 0
    for girl in workers:
        work = work_types.get(girl["work"], WORK_TYPES[0])
        skill = int(girl["skills"].get(work["skill"], 0))
        quality = max(0, min(100, int(skill * 0.60 + girl["popularity"] * 0.25 + girl["openness"] * 0.15)))
        clients = max(1, min(3 + state["upgrades"].get("new_booths", 0), 1 + skill // 50))
        girl_gross = 0
        girl_satisfied = 0
        for _ in range(clients):
            score = max(0, min(100, quality + rng.randint(-8, 8) + state["reputation"] // 20))
            ok = score >= 45
            if ok:
                girl_satisfied += 1
                satisfied += 1
                per_client = 55 + score * 2 + 12 * state["upgrades"].get("bar", 0)
            else:
                per_client = 25 + score
            girl_gross += int(per_client)
        clients_total += clients
        total_gross += girl_gross
        girl["energy"] = max(0, girl["energy"] - (18 + 4 * clients))
        girl["work_xp"] += clients
        if girl_satisfied:
            girl["popularity"] = min(100, girl["popularity"] + 1)
        results.append({"id": girl["id"], "name": girl["name"], "clients": clients,
                        "satisfied": girl_satisfied, "gross": girl_gross,
                        "energy": girl["energy"], "work": WORK_LABELS[girl["work"]]})

    # Unity uses BASIC_GIRL_DAY_COST + floor(popularity * multiplier).
    # The formula is confirmed from GirlClass.DaySalary; constants are approximated.
    payroll = sum(50 + floor(g["popularity"] * 0.5) for g in state["staff"])
    for girl in state["staff"]:
        if not girl["working"]:
            recovery = 20 + 5 * state["upgrades"].get("dressing_room", 0)
            girl["energy"] = min(girl["max_energy"], girl["energy"] + recovery)
        girl["working"] = False
    rep_gain = satisfied + int(satisfied * 0.10 * state["upgrades"].get("advertisements", 0))
    net = total_gross - payroll
    state["money"] += net
    state["reputation"] += rep_gain
    state["total_clients"] += clients_total
    state["day"] += 1
    state["lessons_used"] = 0
    report = {
        "served": clients_total,
        "satisfied": satisfied,
        "gross": total_gross,
        "payroll": payroll,
        "net": net,
        "reputation_gain": rep_gain,
        "staff": results,
        "day_completed": state["day"] - 1,
    }
    state["last_report"] = report
    state["last_message"] = "Service terminé : %d clients, résultat net %s $." % (clients_total, "+" if net >= 0 else "") + str(net)
    return report


# Timings relevés dans la logique Unity (BoothGameBehavior / BoothGameClientEnd).
# Awake attend 2 s avant le premier client; les suivants utilisent 5 ± 2 s.
# Chaque nouveau booth ajoute 30 s au compte à rebours global (TextAsset Unity).
UNITY_NIGHT_SECONDS = 60.0
UNITY_NEW_BOOTH_BONUS_SECONDS = 30.0
UNITY_CLIENT_FIRST_SECONDS = 2.0
UNITY_CLIENT_INTERVAL_SECONDS = 5.0
UNITY_CLIENT_INTERVAL_JITTER = 2.0
UNITY_BOOTH_SECONDS = 20.0
UNITY_FINISH_WINDOW_SECONDS = 15.0
UNITY_HELP_REQUEST_SECONDS = 5.0
UNITY_HELP_REQUEST_JITTER = 3.0
UNITY_ASK_HELP_SECONDS = 10.0
UNITY_CLIENT_HAPPINESS_MIN = 30.0
UNITY_CLIENT_HAPPINESS_MAX = 60.0
UNITY_HELP_HAPPINESS_BOOST = 20.0
UNITY_HELP_IMPROVEMENT_HAPPINESS_BOOST = 10.0
UNITY_MAX_CLIENT_HAPPINESS_UPGRADE_BONUS = 50.0
UNITY_MAX_CLIENT_HAPPINESS_UPGRADES = (
    "bar", "cigarette_dispenser", "pharmacy", "condom_dispenser",
)
UNITY_HELP_UPGRADE_BY_TYPE = {
    "cigarettes": "cigarette_dispenser", "boissons": "bar",
    "préservatif": "condom_dispenser", "stimulants": "pharmacy",
}
UNITY_WRONG_HELP_HAPPINESS_LOSS = 20.0
UNITY_EARN_TICK_SECONDS = 1.0
UNITY_ENERGY_LOSS_PER_EARN_TICK = 1.0
UNITY_MAID_ENERGY_LOSS_REDUCTION = 0.05
UNITY_OPENNESS_GAIN_PER_EARN_TICK = 0.07
UNITY_OPENNESS_GAIN_INVESTMENT_TYPE = 11
UNITY_OPENNESS_CAP_BY_WORK = {
    "dance": "foreplay", "pose": "oral",
    "foreplay": "sex", "oral": "group",
}
UNITY_BASE_EARNINGS = {
    "dance": 12, "pose": 13, "foreplay": 14,
    "oral": 15, "sex": 16, "group": 17,
}
# StaticFunctions.BuildPoliciessModifiers maps exactly these bought policy names
# to +1 base earnings and +0.1 PoliciesMultiplier for their act family.
UNITY_EARNINGS_INVESTMENT_TYPE = {
    "dance": 0, "pose": 1, "foreplay": 2,
    "oral": 3, "sex": 4, "group": 5,
}
UNITY_POLICY_EARNINGS_BONUSES = {
    "dance": ("dance_closer", "dance_topless"),
    "pose": ("solo_fingering", "toys_masturbation"),
    "foreplay": ("footjob", "titsjob"),
    "oral": ("deepthroat", "facefuck"),
    "sex": ("anal", "back_vaginal"),
    "group": ("foursome", "orgy"),
}
UNITY_POLICY_HAPPINESS_MULTIPLIER_BASE = 0.8
UNITY_POLICY_HAPPINESS_INCREASE = 0.1
UNITY_INVESTMENT_INCOME_VALUE_PER_LEVEL = 0.025
UNITY_EARN_SKILL_MULTIPLIER = 0.15
UNITY_EARN_POPULARITY_MULTIPLIER = 0.1
UNITY_EARN_HAPPINESS_MULTIPLIER = 0.1
UNITY_EARN_CLIENT_MULTIPLIER_BASE = 0.3
UNITY_EARN_CLIENT_MULTIPLIER_PER_TYPE = 0.01
UNITY_HAPPINESS_GAIN_MULTIPLIER = 0.025
UNITY_HAPPINESS_BASE_GAIN = 0.2
UNITY_STAT_GAIN_CHANCE_THRESHOLD = 90
UNITY_CLIENT_HAPPINESS_TRANSFER_RATIO = 0.006
UNITY_REPUTATION_MAX = 100.0
UNITY_REPUTATION_INVESTMENT_TYPE = 9
# EarnReputation's IL switch differs from BaseMoneyAmount for foreplay: act 3
# reads investment selector 0, not selector 2.
UNITY_REPUTATION_ACT_INVESTMENT_TYPE = {
    "dance": 0, "pose": 1, "foreplay": 0,
    "oral": 3, "sex": 4, "group": 5,
}
# Exact float arrays used by Investments/GlobalNumericVariables. The All
# Increase values differ from the costume TextAsset's prose (which says +20/40/60%).
UNITY_REPUTATION_COSTUME_MULTIPLIERS = {
    "Reputation increase": (1.5, 2.0, 2.5),
    "All increase": (1.1, 1.2, 1.3),
}
# Runtime float/int arrays initialized by GlobalNumericVariables in the Unity IL.
UNITY_EARNINGS_COSTUME_MULTIPLIERS = {
    "Earnings increase": (1.15, 1.30, 1.45),
    "All increase": (1.05, 1.10, 1.15),
}
UNITY_HELP_COSTUME_MULTIPLIERS = {
    "Helps increase": (1.5, 2.0, 2.5),
    "All increase": (1.5, 2.0, 2.5),
}
UNITY_ENERGY_COSTUME_MULTIPLIERS = {
    "Energy lost decrease": (0.8, 0.6, 0.4),
    "All increase": (0.95, 0.90, 0.85),
}
UNITY_SKILL_COSTUME_THRESHOLD_REDUCTIONS = {
    "Skill gain increase": (15, 20, 25),
    "All increase": (3, 5, 7),
}
UNITY_OPENNESS_COSTUME_BONUSES = {
    "Skill gain increase": (0.02, 0.03, 0.04),
    "All increase": (0.006, 0.01, 0.014),
}
UNITY_INTERACTION_DURATION_COSTUME_MULTIPLIERS = {
    "Interaction duration increase": (1.25, 1.5, 1.75),
    "Interaction duration decrease": (0.8, 0.66, 0.57),
    "All increase": (1.125, 1.25, 1.375),
}
# SelfTrain applies different formulas: the event costume uses (value - 5),
# while All increase multiplies by its naked effect array as-is.
UNITY_EVENT_SELF_TRAIN_EFFECTS = {
    "Event chance increase": (2.0, 3.0, 4.0),
    "All increase": (3.0, 6.0, 9.0),
}
UNITY_SELF_TRAIN_SKILLS = ("dancing", "posing", "foreplay", "oral", "sex", "group")
UNITY_EDUCATION_VALUE = 2
UNITY_MAX_MORNING_STANDBY = 8
UNITY_FINISHER_POPULARITY_GAIN = 1.0
UNITY_FINISHER_POPULARITY_INVESTMENT_TYPE = 12
UNITY_FINISHER_HAPPINESS_BOOST = 100.0
UNITY_FINISHER_MONEY_POPULARITY_MULTIPLIER = 0.1
UNITY_FINISHER_MONEY_HAPPINESS_MULTIPLIER = 0.1


def _night_log(night, text):
    night["message"] = text
    night["events"].append(text)
    night["events"] = night["events"][-4:]


def start_night(state, rng=None):
    """Start the Unity BoothGame clock and booth roster."""
    rng = rng or random
    if state.get("night", {}).get("running"):
        return False
    workers = [girl for girl in state["staff"] if girl.get("working")]
    if not workers:
        state["last_message"] = "Aucune employée n'est affectée aux cabines. Ouvrez d'abord le planning."
        return False
    for girl in workers:
        if girl["energy"] <= 0:
            state["last_message"] = "%s n'a pas assez d'énergie pour la nuit." % girl["name"]
            return False
        girl.pop("night_booth", None)
    state["night"] = {
        "running": True,
        "paused": False,
        "duration": UNITY_NIGHT_SECONDS + UNITY_NEW_BOOTH_BONUS_SECONDS * int(state["upgrades"].get("new_booths", 0)),
        "remaining": UNITY_NIGHT_SECONDS + UNITY_NEW_BOOTH_BONUS_SECONDS * int(state["upgrades"].get("new_booths", 0)),
        "elapsed": 0.0,
        "spawn_in": UNITY_CLIENT_FIRST_SECONDS,
        "arrivals": 0,
        "served": 0,
        "satisfied": 0,
        "missed": 0,
        "gross": 0,
        "reputation_gain": 0.0,
        "earnings_by_girl": {girl["id"]: 0 for girl in workers},
        "clients_by_girl": {girl["id"]: 0 for girl in workers},
        "events": ["La nuit commence : %d secondes pour gérer les cabines." % int(
            UNITY_NIGHT_SECONDS + UNITY_NEW_BOOTH_BONUS_SECONDS * int(state["upgrades"].get("new_booths", 0)))],
        "message": "Glissez une employée disponible sur un client en attente.",
        "booths": [{"booth_index": i, "client": None, "active": i < capacity(state)} for i in range(6)],
        "early_end": False,
    }
    state["last_message"] = "La nuit est ouverte : %d secondes au compteur." % int(state["night"]["duration"])
    return True


def _unity_client_type(state, rng):
    """SelectClientType's default path; crime-service modifiers are not modelled."""
    # Without a subscribed crime service Unity leaves the reputation term at zero
    # and selects from Range(0, 60), then floors the result by 30.
    return max(0, floor(rng.uniform(0.0, 60.0) / 30.0))


def _unity_investment_total_value(state, investment_type):
    """Reproduce InvestmentsClass.TotalValue for the aggregate levels in state."""
    # IL aliases these legacy selector values before the switch.
    normalized_type = {0: 1, 2: 3, 4: 5}.get(int(investment_type), int(investment_type))
    levels = sum(int(level) for kind, level
                 in state.get("investment_levels", {}).items()
                 if int(kind) == normalized_type)
    per_level = {
        1: UNITY_INVESTMENT_INCOME_VALUE_PER_LEVEL,
        3: UNITY_INVESTMENT_INCOME_VALUE_PER_LEVEL,
        5: UNITY_INVESTMENT_INCOME_VALUE_PER_LEVEL,
        6: UNITY_INVESTMENT_INCOME_VALUE_PER_LEVEL,
        7: UNITY_INVESTMENT_INCOME_VALUE_PER_LEVEL,
        8: 0.05,
        9: UNITY_INVESTMENT_INCOME_VALUE_PER_LEVEL,
        10: 1.0,
        11: 0.005,
        12: 0.2,
        13: 20.0,
        14: 3.0,
        15: -1.0,
        17: 5.0,
    }
    if normalized_type == 16:
        # The IL returns 1 * 0.9 once for each level, not a linear sum.
        return 0.9 ** levels
    return per_level.get(normalized_type, 0.0) * levels


def _unity_client_happiness_max(state):
    bonus = _unity_investment_total_value(state, 13)
    for upgrade_id in UNITY_MAX_CLIENT_HAPPINESS_UPGRADES:
        upgrade = UPGRADE_BY_ID[upgrade_id]
        if int(state.get("upgrades", {}).get(upgrade_id, 0)) >= upgrade["max"]:
            bonus += UNITY_MAX_CLIENT_HAPPINESS_UPGRADE_BONUS
    return 200.0 + bonus


def _add_unity_client_happiness(state, client, amount):
    client["happiness"] = min(
        _unity_client_happiness_max(state),
        max(0.0, float(client.get("happiness", 0)) + float(amount)),
    )
    return client["happiness"]


def _unity_help_happiness_amount(state, help_type):
    upgrade_id = UNITY_HELP_UPGRADE_BY_TYPE[help_type]
    level = int(state.get("upgrades", {}).get(upgrade_id, 0))
    max_level = UPGRADE_BY_ID[upgrade_id]["max"]
    extra_levels = max(0, min(level - 1, max_level - 2))
    amount = UNITY_HELP_HAPPINESS_BOOST + (
        UNITY_HELP_IMPROVEMENT_HAPPINESS_BOOST * extra_levels)
    return amount * _unity_costume_effect(state, UNITY_HELP_COSTUME_MULTIPLIERS, 1.0)


def _unity_openness_gain(state, girl, work):
    cap_work = UNITY_OPENNESS_CAP_BY_WORK.get(work["id"])
    if cap_work and float(girl.get("openness", 0)) >= UNITY_MIN_OPENNESS_BY_WORK[cap_work]:
        return 0.0
    gain = UNITY_OPENNESS_GAIN_PER_EARN_TICK + _unity_investment_total_value(
        state, UNITY_OPENNESS_GAIN_INVESTMENT_TYPE)
    gain += _unity_costume_effect(state, UNITY_OPENNESS_COSTUME_BONUSES, 0.0)
    if int(girl.get("power", 0)) == 18:
        gain *= 2.0
    return max(0.0, gain)


def _unity_earnings_tick(state, girl, client, work, rng):
    """Core BoothGameClientEnd.EarnMoney formula, omitting unavailable game systems."""
    power = int(girl.get("power", 0))
    client_type = int(client.get("client_type", 0))
    if power == 11:
        upgrade_client = rng.random() < 0.05
        if upgrade_client and client_type < 26:
            client_type += 1
            client["client_type"] = client_type

    policy_ids = set(state.get("policies", ()))
    base_amount = UNITY_BASE_EARNINGS[work["id"]]
    base_amount += sum(policy_id in policy_ids
                       for policy_id in UNITY_POLICY_EARNINGS_BONUSES[work["id"]])
    # BaseMoneyAmount selects the investment bucket by favoriteSexAct.
    base_amount += _unity_investment_total_value(
        state, UNITY_EARNINGS_INVESTMENT_TYPE[work["id"]])
    skill = float(girl.get("skills", {}).get(work["skill"], 0))
    base_amount += skill * UNITY_EARN_SKILL_MULTIPLIER
    base_amount += float(girl.get("popularity", 0)) * UNITY_EARN_POPULARITY_MULTIPLIER
    base_amount += float(client.get("happiness", 0)) * UNITY_EARN_HAPPINESS_MULTIPLIER
    multiplier = UNITY_EARN_CLIENT_MULTIPLIER_BASE + (
        UNITY_EARN_CLIENT_MULTIPLIER_PER_TYPE * client_type)
    if int(client.get("client_group", 0)) >= 1 and power == 15:
        multiplier += 0.25
    amount = int(round(base_amount * multiplier))
    earnings_costume_multiplier = _unity_costume_effect(
        state, UNITY_EARNINGS_COSTUME_MULTIPLIERS, 1.0)
    amount = int(round(amount * earnings_costume_multiplier))
    if power == 21:
        amount = int(round(amount * (0.0, 0.75, 1.25, 1.5, 2.0)[rng.randrange(0, 5)]))
    elif power == 18:
        amount //= 2
    elif power == 25:
        amount *= 2
    return amount


def _unity_session_duration(state):
    """BoothGameClient.Start applies the active costume multiplier to its timer."""
    return UNITY_BOOTH_SECONDS * _unity_costume_effect(
        state, UNITY_INTERACTION_DURATION_COSTUME_MULTIPLIERS, 1.0)


def _unity_energy_loss(state, girl):
    maid_level = int(state.get("upgrades", {}).get("maid", 0))
    loss = UNITY_ENERGY_LOSS_PER_EARN_TICK * (
        1.0 - UNITY_MAID_ENERGY_LOSS_REDUCTION * maid_level)
    loss *= _unity_costume_effect(state, UNITY_ENERGY_COSTUME_MULTIPLIERS, 1.0)
    if int(girl.get("power", 0)) == 9:
        loss *= 0.5
    return max(0.0, loss)


def _unity_skill_gain(girl, work, rng, state=None):
    """Apply Unity's work-XP threshold, costume boost, and power 1 modifier."""
    threshold = UNITY_STAT_GAIN_CHANCE_THRESHOLD
    if state is not None:
        threshold -= _unity_costume_effect(
            state, UNITY_SKILL_COSTUME_THRESHOLD_REDUCTIONS, 0)
    roll = rng.randrange(0, 100) - threshold
    if int(girl.get("power", 0)) == 1:
        # IL: (roll - 10) / (0.75 + 0.5 * JobValue(3)); the
        # corresponding assistant job is absent here, so JobValue(3) is zero.
        roll = int(round((roll - 10) / 0.75))
    if roll <= 0:
        return False
    stats = girl.setdefault("skills", {})
    stats[work["skill"]] = min(100, int(stats.get(work["skill"], 0)) + 1)
    girl["work_xp"] = int(girl.get("work_xp", 0)) + 1
    return True


def _unity_happiness_gain(state, girl, client, work):
    policy_ids = set(state.get("policies", ()))
    multiplier = UNITY_POLICY_HAPPINESS_MULTIPLIER_BASE + (
        UNITY_POLICY_HAPPINESS_INCREASE * sum(
            policy_id in policy_ids for policy_id in UNITY_POLICY_EARNINGS_BONUSES[work["id"]]))
    skill = int(girl.get("skills", {}).get(work["skill"], 0))
    gain = (0.5 * (int(girl.get("popularity", 0)) * 3 // 2 + skill)
            * UNITY_HAPPINESS_GAIN_MULTIPLIER * multiplier + UNITY_HAPPINESS_BASE_GAIN)
    power = int(girl.get("power", 0))
    if power == 10:
        gain *= 2.0
    elif power == 11:
        gain *= 1.0 + 0.1 * int(client.get("client_group", 0))
    elif power == 25:
        gain *= 2.0
    _add_unity_client_happiness(state, client, gain)
    return gain


def _unity_good_finisher_money_gain(state, girl, client, work):
    """GoodFinisherChosen payout and happiness change from the extracted IL."""
    before = float(client.get("happiness", 0.0))
    rounded_target = round(before + UNITY_FINISHER_HAPPINESS_BOOST)
    _add_unity_client_happiness(state, client, UNITY_FINISHER_HAPPINESS_BOOST)
    # The IL subtracts the rounded, capped result from the rounded target. This
    # is overflow beyond the happiness cap, not the amount actually gained.
    happiness_bonus = max(0, rounded_target - round(float(client["happiness"])))
    base_amount = UNITY_BASE_EARNINGS[work["id"]] + _unity_investment_total_value(
        state, UNITY_EARNINGS_INVESTMENT_TYPE[work["id"]])
    base_amount += float(girl.get("popularity", 0)) * UNITY_FINISHER_MONEY_POPULARITY_MULTIPLIER
    base_amount += float(client["happiness"]) * UNITY_FINISHER_MONEY_HAPPINESS_MULTIPLIER
    amount = int(round(base_amount * happiness_bonus))
    if int(girl.get("power", 0)) == 25:
        amount *= 2
    amount += happiness_bonus * int(state.get("club_level", 0))
    return amount


def _unity_finisher_popularity_gain(state, girl, rng):
    """FinisherButtonsCommon's guaranteed plus fractional popularity increment."""
    value = 2.0 + _unity_investment_total_value(
        state, UNITY_FINISHER_POPULARITY_INVESTMENT_TYPE)
    if int(girl.get("power", 0)) == 12:
        value *= 2.0
    guaranteed = floor(value) * UNITY_FINISHER_POPULARITY_GAIN
    fraction = value - floor(value)
    bonus = 1 if fraction > 0.0 and rng.uniform(0.0, 1.0) < fraction else 0
    old_popularity = int(girl.get("popularity", 0))
    girl["popularity"] = min(100, old_popularity + int(guaranteed) + bonus)
    return girl["popularity"] - old_popularity


def _equipped_costume_name_level(state):
    costume = state.get("currently_used_costume") or {}
    if isinstance(costume, dict):
        return costume.get("name"), int(costume.get("currentLevel", -1))
    return costume, int(state.get("currently_used_costume_level", -1))


def _unity_costume_effect(state, effect_catalog, default=None):
    name, level = _equipped_costume_name_level(state)
    effects = effect_catalog.get(name, ())
    if 0 <= level < len(effects):
        return effects[level]
    return default


def _unity_self_train(state, girl, rng=None):
    """Reproduce GirlClass.SelfTrain for an employee with On Standby occupation."""
    if int(girl.get("morning_occupation", 0)) != 1:
        return None
    rng = rng or random
    job_value_3 = float(state.get("job_values", {}).get("3", 0.0))
    value = rng.uniform(0.0, 8.0) + 0.75 * job_value_3
    if int(girl.get("power", 0)) == 27:
        value += 1.5
    name, level = _equipped_costume_name_level(state)
    costume_effects = UNITY_EVENT_SELF_TRAIN_EFFECTS.get(name, ())
    if 0 <= level < len(costume_effects):
        if name == "Event chance increase":
            value *= costume_effects[level] - 5.0
        else:  # All increase uses NAKED_EVENT_CHANCE_INCREASE_COSTUME_EFFECT directly.
            value *= costume_effects[level]

    # Unity keeps the sentinel 7 for a nonnegative value; a negative value
    # rolls a training stat from 1..6, then EVENT_LEVEL gates the result.
    selected = 7 if value >= 0.0 else rng.randrange(1, 7)
    event_level = int(state.get("upgrades", {}).get("special_training", 0))
    if selected > event_level:
        return None
    skill = UNITY_SELF_TRAIN_SKILLS[selected - 1]
    girl.setdefault("skills", {})[skill] = min(
        100, int(girl["skills"].get(skill, 0)) + UNITY_EDUCATION_VALUE)
    if skill == "group" and int(girl.get("power", 0)) == 27:
        girl["click_bait"] = 3
        girl["energy"] = min(float(girl.get("max_energy", 100)),
                             float(girl.get("energy", 0)) + 1000.0) + 5.0
    return skill


def _unity_daily_standby_training(state, rng=None):
    rng = rng or random
    results = []
    for girl in state["staff"]:
        skill = _unity_self_train(state, girl, rng)
        if skill is not None:
            results.append({"girl_id": girl["id"], "name": girl["name"], "skill": skill,
                            "amount": UNITY_EDUCATION_VALUE})
    return results


def _unity_reputation_gain(state, girl, client, work):
    """EarnReputation formula, including the runtime costume multiplier arrays."""
    act_multiplier = 1.0 + _unity_investment_total_value(
        state, UNITY_REPUTATION_ACT_INVESTMENT_TYPE[work["id"]])
    multiplier = UNITY_CLIENT_HAPPINESS_TRANSFER_RATIO * act_multiplier
    multiplier *= 1.0 + _unity_investment_total_value(
        state, UNITY_REPUTATION_INVESTMENT_TYPE)
    costume_multiplier = _unity_costume_effect(
        state, UNITY_REPUTATION_COSTUME_MULTIPLIERS, 1.0)
    multiplier *= costume_multiplier
    power = int(girl.get("power", 0))
    if power == 12:
        multiplier *= 1.5
    elif power == 25:
        multiplier *= 2.0
    return float(client.get("happiness", 0)) * multiplier


def booth_specialty_label(state, booth_index):
    specialties = state.get("booth_specialties", ())
    specialty = int(specialties[booth_index]) if booth_index < len(specialties) else 0
    return "Automatique" if specialty == 0 else WORK_LABELS[WORK_TYPES[specialty - 1]["id"]]


def costume_next_cost(state, costume_name):
    """Return the next Unity wardrobe purchase/upgrade cost, or None at max level."""
    costume = COSTUME_BY_NAME[costume_name]
    level = state["costumes_owned"].get(costume_name, 0)
    if level >= len(costume["money"]):
        return None
    return {key: costume[key][level] for key in ("money", "influence", "connections")}


def buy_or_upgrade_costume(state, costume_name):
    """Buy a costume or upgrade its current level after checking all currencies."""
    cost = costume_next_cost(state, costume_name)
    if cost is None:
        return False
    if any(state.get(currency, 0) < amount for currency, amount in cost.items()):
        return False
    for currency, amount in cost.items():
        state[currency] -= amount
    state["costumes_owned"][costume_name] = state["costumes_owned"].get(costume_name, 0) + 1
    if state.get("currently_used_costume") == costume_name:
        state["currently_used_costume_level"] = state["costumes_owned"][costume_name] - 1
    return True


def equip_costume(state, costume_name):
    """Unity allows equipping only an owned costume; level is its purchased level."""
    level = state["costumes_owned"].get(costume_name, 0)
    if level <= 0:
        return False
    state["currently_used_costume"] = costume_name
    state["currently_used_costume_level"] = level - 1
    return True


def cycle_booth_specialty(state, booth_index):
    """Cycle a modular booth through Work.NONE and the six Unity Work values."""
    modular_level = int(state.get("upgrades", {}).get("modular_booths", 0))
    if booth_index < 0 or booth_index >= min(6, modular_level):
        state["last_message"] = "Cette cabine n’est pas encore modulaire."
        return False
    specialties = state.setdefault("booth_specialties", [0] * 6)
    while len(specialties) < 6:
        specialties.append(0)
    specialties[booth_index] = (int(specialties[booth_index]) + 1) % (len(WORK_TYPES) + 1)
    state["last_message"] = "Cabine %d : spécialité %s." % (
        booth_index + 1, booth_specialty_label(state, booth_index))
    return True


def _unity_favorite_sex_act(state, rng, booth_index=None):
    """Reproduce booth specialty override and Client.FavoriteSexAct range."""
    if booth_index is not None:
        specialties = state.get("booth_specialties", ())
        if 0 <= booth_index < len(specialties) and int(specialties[booth_index]) != 0:
            return WORK_TYPES[int(specialties[booth_index]) - 1]
    room_level = int(state.get("upgrades", {}).get("performance_rooms", 0))
    policy_ids = set(state.get("policies", ()))
    max_act = 1  # Unity returns Work.DANCE when no room/policy gate is eligible.
    for required_room, policy_id in UNITY_FAVORITE_ACT_ROOM_GATE:
        if room_level >= required_room and policy_id in policy_ids:
            max_act = required_room
            break
    # Unity Random.Range(1, upper) is max-exclusive; Work includes NONE at 0,
    # so range(1, max_act + 1) produces exactly the available actual acts.
    return WORK_TYPES[rng.randrange(1, max_act + 1) - 1]


def _spawn_night_client(state, rng):
    night = state["night"]
    free_booth = next((i for i, booth in enumerate(night["booths"])
                       if booth["active"] and booth["client"] is None), None)
    if free_booth is None:
        return False
    client_type = _unity_client_type(state, rng)
    work = _unity_favorite_sex_act(state, rng, free_booth)
    night["arrivals"] += 1
    dialogue = {
        "dance": "Bonsoir… j'aimerais commencer par une danse.",
        "pose": "Je voudrais une pose suggestive, s'il vous plaît.",
        "foreplay": "J'aimerais une prestation de préliminaires.",
        "oral": "Je cherche une prestation orale.",
        "sex": "Je voudrais réserver une cabine pour une prestation intime.",
        "group": "Je cherche une prestation de groupe.",
    }.get(work["id"], "Bonsoir, je voudrais réserver une cabine.")
    client = {
        "id": night["arrivals"],
        "name": "Client %02d" % night["arrivals"],
        "dialogue": dialogue,
        "client_type": client_type,
        "client_group": 0,
        "wants": work["id"],
        "waited": 0.0,
        "attention": False,
        "girl_id": None,
        "session_left": _unity_session_duration(state),
        "earn_tick": 0.0,
        "help_request_in": None,
        "help_remaining": 0.0,
        "help_type": None,
        "earnings": 0,
        "helped": False,
        "happiness": rng.uniform(UNITY_CLIENT_HAPPINESS_MIN, UNITY_CLIENT_HAPPINESS_MAX),
    }
    night["booths"][free_booth]["client"] = client
    _night_log(night, "%s arrive : il demande %s." % (client["name"], work["label"].lower()))
    return True


def assign_night_girl(state, girl_id, booth_index, rng=None):
    night = state.get("night")
    if not night or not night.get("running") or night.get("paused"):
        return False
    if booth_index < 0 or booth_index >= len(night["booths"]):
        return False
    booth = night["booths"][booth_index]
    client = booth.get("client")
    if not booth["active"] or not client or client["girl_id"]:
        night["message"] = "Cette cabine n'attend aucun service."
        return False
    girl = next((g for g in state["staff"] if g["id"] == girl_id), None)
    if girl is None or not girl.get("working"):
        night["message"] = "Cette employée n'est pas inscrite au planning de la nuit."
        return False
    if any(g.get("night_booth") is not None for g in state["staff"] if g["id"] == girl_id):
        night["message"] = "%s est déjà occupée dans une autre cabine." % girl["name"]
        return False
    if girl["energy"] <= 0:
        night["message"] = "%s n'a plus d'énergie pour cette prestation." % girl["name"]
        return False
    work = next((item for item in WORK_TYPES if item["id"] == client["wants"]), WORK_TYPES[0])
    if not _can_do_performance(state, girl, work["id"]):
        night["message"] = "%s ne peut pas effectuer cette prestation selon ses aptitudes et les règles du club." % girl["name"]
        return False
    if not _accepts_performance(state, girl, work["id"]):
        required = max(0.0, UNITY_MIN_OPENNESS_BY_WORK[work["id"]]
                       - (UNITY_POWER_10_OPENNESS_OFFSET if int(girl.get("power", 0)) == 10 else 0.0)
                       + _unity_investment_total_value(state, 15))
        night["message"] = "%s n'a pas assez d'ouverture : %.1f requis." % (
            girl["name"], required)
        return False
    client["girl_id"] = girl_id
    # Le compte à rebours client démarre à son arrivée, pas au dépôt de l'employée.
    client["earn_tick"] = 0.0
    rng = rng or random
    client["help_request_in"] = rng.uniform(
        UNITY_HELP_REQUEST_SECONDS - UNITY_HELP_REQUEST_JITTER,
        UNITY_HELP_REQUEST_SECONDS + UNITY_HELP_REQUEST_JITTER,
    )
    client["help_remaining"] = 0.0
    client["help_type"] = rng.choice(("cigarettes", "boissons", "stimulants", "préservatif"))
    girl["night_booth"] = booth_index
    _night_log(night, "%s rejoint %s en cabine %d. La prestation dure 20 secondes." % (
        girl["name"], client["name"], booth_index + 1))
    return True


def toggle_night_pause(state):
    night = state.get("night")
    if not night or not night.get("running"):
        return False
    night["paused"] = not night.get("paused", False)
    night["message"] = "Service en pause." if night["paused"] else "Le service reprend."
    return night["paused"]


NIGHT_HELP_UPGRADES = {
    "cigarettes": "cigarette_dispenser",
    "boissons": "bar",
    "stimulants": "pharmacy",
    "préservatif": "condom_dispenser",
}
NIGHT_HELP_LABELS = {"cigarettes": "CIGARETTES", "boissons": "BOISSON",
                     "stimulants": "STIMULANT", "préservatif": "PRÉSERVATIF"}


def available_night_help(state):
    """Unity only enables the matching consumable button after its improvement."""
    return [kind for kind, upgrade in NIGHT_HELP_UPGRADES.items()
            if int(state.get("upgrades", {}).get(upgrade, 0)) > 0]


def help_night_client(state, booth_index, supplied, rng=None):
    night = state.get("night")
    if not night or not night.get("running") or booth_index < 0 or booth_index >= len(night["booths"]):
        return False
    client = night["booths"][booth_index].get("client")
    if not client or not client["attention"] or not client.get("girl_id"):
        return False
    if supplied not in available_night_help(state):
        return False
    if supplied == client["help_type"]:
        _add_unity_client_happiness(
            state, client, _unity_help_happiness_amount(state, supplied))
        client["dialogue"] = "Merci, c'est exactement ce qu'il me fallait."
        _night_log(night, "Vous apportez %s à %s." % (supplied, client["name"]))
    else:
        _add_unity_client_happiness(state, client, -UNITY_WRONG_HELP_HAPPINESS_LOSS)
        client["dialogue"] = "Ce n'est pas ce que j'avais demandé."
        _night_log(night, "%s reçoit le mauvais service auxiliaire." % client["name"])
    client["attention"] = False
    client["help_remaining"] = 0.0
    client["help_request_in"] = (rng or random).uniform(
        UNITY_HELP_REQUEST_SECONDS - UNITY_HELP_REQUEST_JITTER,
        UNITY_HELP_REQUEST_SECONDS + UNITY_HELP_REQUEST_JITTER,
    )
    return True


def ignore_night_client(state, booth_index):
    night = state.get("night")
    if not night or not night.get("running") or booth_index < 0 or booth_index >= len(night["booths"]):
        return False
    client = night["booths"][booth_index].get("client")
    if not client or not client["attention"] or client.get("girl_id"):
        return False
    client["attention"] = False
    client["happiness"] = max(0.0, client["happiness"] - 20.0)
    client["dialogue"] = "D'accord… je vais attendre encore un instant."
    _night_log(night, "Vous laissez %s patienter." % client["name"])
    return True


def _complete_night_session(state, booth_index, rng):
    night = state["night"]
    booth = night["booths"][booth_index]
    client = booth["client"]
    girl = next((g for g in state["staff"] if g["id"] == client["girl_id"]), None)
    if girl is None:
        booth["client"] = None
        return
    work = next(item for item in WORK_TYPES if item["id"] == client["wants"])
    skill = int(girl["skills"].get(work["skill"], 0))
    quality = max(0, min(100, int(skill * .60 + girl["popularity"] * .25 + girl["openness"] * .15)))
    night["served"] += 1
    night["clients_by_girl"][girl["id"]] = night["clients_by_girl"].get(girl["id"], 0) + 1
    # The prototype auto-selects the good finisher. Its payment occurs before
    # FinisherButtonsCommon applies the popularity reward; optional finisher
    # buttons and client-group branches remain outside this simulation.
    finisher_pay = _unity_good_finisher_money_gain(state, girl, client, work)
    client["earnings"] += finisher_pay
    night["gross"] += finisher_pay
    night["earnings_by_girl"][girl["id"]] = (
        night["earnings_by_girl"].get(girl["id"], 0) + finisher_pay)
    _unity_finisher_popularity_gain(state, girl, rng)
    night["reputation_gain"] += _unity_reputation_gain(state, girl, client, work)
    if quality + rng.randint(-8, 8) >= 45:
        night["satisfied"] += 1
        _night_log(night, "%s est satisfait de la prestation de %s." % (client["name"], girl["name"]))
    else:
        _night_log(night, "%s quitte la cabine sans être pleinement satisfait." % client["name"])
    girl.pop("night_booth", None)
    booth["client"] = None


def tick_night(state, seconds=0.25, rng=None):
    """Advance the live night using Unity's 5±2s arrival / 20s booth timings."""
    rng = rng or random
    night = state.get("night")
    if not night or not night.get("running") or night.get("paused"):
        return bool(night and night.get("running"))
    remaining_step = max(0.0, float(seconds))
    while remaining_step > 1e-8 and night["remaining"] > 1e-8:
        client_timers = [booth["client"]["session_left"] for booth in night["booths"] if booth["client"]]
        help_timers = [booth["client"]["help_request_in"] for booth in night["booths"]
                       if booth["client"] and booth["client"]["girl_id"]
                       and booth["client"]["help_request_in"] is not None
                       and not booth["client"]["attention"]]
        can_spawn = any(booth["active"] and booth["client"] is None for booth in night["booths"])
        boundaries = [remaining_step, 0.25, night["remaining"]] + client_timers + help_timers
        if can_spawn and night["spawn_in"] > 1e-8:
            boundaries.append(night["spawn_in"])
        step = max(1e-6, min(boundaries))
        night["remaining"] = max(0.0, night["remaining"] - step)
        night["elapsed"] += step
        if can_spawn:
            night["spawn_in"] = max(0.0, night["spawn_in"] - step)
        remaining_step -= step
        for booth in night["booths"]:
            client = booth["client"]
            if not client:
                continue
            client["session_left"] = max(0.0, client["session_left"] - step)
            if not client["girl_id"]:
                client["waited"] += step
                if client["session_left"] <= 1e-8:
                    night["missed"] += 1
                    _night_log(night, "%s quitte le club sans employée." % client["name"])
                    booth["client"] = None
                continue
            if client["help_request_in"] is not None and not client["attention"]:
                client["help_request_in"] = max(0.0, client["help_request_in"] - step)
                if client["help_request_in"] <= 1e-8:
                    client["attention"] = True
                    client["help_remaining"] = UNITY_ASK_HELP_SECONDS
                    client["dialogue"] = "Pourriez-vous m'apporter [request] ?".replace("[request]", client["help_type"])
                    _night_log(night, "%s demande : %s." % (client["name"], client["help_type"]))
            elif client["attention"]:
                client["help_remaining"] = max(0.0, client["help_remaining"] - step)
                if client["help_remaining"] <= 1e-8:
                    client["attention"] = False
                    client["help_request_in"] = rng.uniform(
                        UNITY_HELP_REQUEST_SECONDS - UNITY_HELP_REQUEST_JITTER,
                        UNITY_HELP_REQUEST_SECONDS + UNITY_HELP_REQUEST_JITTER,
                    )
            client["earn_tick"] += step
            girl = next((g for g in state["staff"] if g["id"] == client["girl_id"]), None)
            work = next(item for item in WORK_TYPES if item["id"] == client["wants"])
            while client["earn_tick"] >= UNITY_EARN_TICK_SECONDS and girl:
                client["earn_tick"] -= UNITY_EARN_TICK_SECONDS
                if girl["energy"] <= 0:
                    continue
                pay = _unity_earnings_tick(state, girl, client, work, rng)
                client["earnings"] += pay
                night["gross"] += pay
                night["earnings_by_girl"][girl["id"]] = night["earnings_by_girl"].get(girl["id"], 0) + pay
                if _unity_skill_gain(girl, work, rng, state=state):
                    _unity_happiness_gain(state, girl, client, work)
                energy_loss = _unity_energy_loss(state, girl)
                girl["energy"] = max(0.0, girl["energy"] - energy_loss)
                openness_gain = _unity_openness_gain(state, girl, work)
                girl["openness"] = min(100.0, girl["openness"] + openness_gain)
            if client["session_left"] <= 1e-8:
                _complete_night_session(state, booth["booth_index"], rng)
        # Unity only advances/generates when a booth is free. If full, the
        # expired generator timer stays at zero and a client appears as soon as
        # a booth opens again.
        if night["spawn_in"] <= 1e-8 and any(b["active"] and b["client"] is None for b in night["booths"]):
            _spawn_night_client(state, rng)
            night["spawn_in"] = rng.uniform(
                UNITY_CLIENT_INTERVAL_SECONDS - UNITY_CLIENT_INTERVAL_JITTER,
                UNITY_CLIENT_INTERVAL_SECONDS + UNITY_CLIENT_INTERVAL_JITTER,
            )
        if step <= 1e-6:
            break
    if night["remaining"] <= 1e-8:
        night["running"] = False
        night["remaining"] = 0.0
        _night_log(night, "La nuit est terminée. Préparez le bilan du club.")
    return night["running"]


def end_night(state, early=False, rng=None):
    night = state.get("night")
    if not night or night.get("finalized"):
        return None
    night["running"] = False
    night["paused"] = False
    night["early_end"] = bool(early)
    for booth in night["booths"]:
        client = booth.get("client")
        if client:
            if client["girl_id"]:
                girl = next((g for g in state["staff"] if g["id"] == client["girl_id"]), None)
                if girl:
                    girl.pop("night_booth", None)
            night["missed"] += 1
            booth["client"] = None
    payroll = sum(50 + floor(g["popularity"] * 0.5) for g in state["staff"])
    for girl in state["staff"]:
        if not night["clients_by_girl"].get(girl["id"], 0):
            girl["energy"] = min(girl["max_energy"], girl["energy"] + 25)
        girl["working"] = False
        girl.pop("night_booth", None)
    rep_gain = float(night.get("reputation_gain", 0.0))
    net = int(night["gross"] - payroll)
    state["money"] += net
    state["reputation"] = min(UNITY_REPUTATION_MAX,
                               float(state["reputation"]) + rep_gain)
    state["total_clients"] += night["served"]
    morning_training = _unity_daily_standby_training(state, rng or random)
    state["day"] += 1
    state["lessons_used"] = 0
    report = {
        "served": night["served"],
        "satisfied": night["satisfied"],
        "missed": night["missed"],
        "gross": int(night["gross"]),
        "payroll": payroll,
        "net": net,
        "reputation_gain": rep_gain,
        "morning_training": morning_training,
        "staff": [
            {"id": girl["id"], "name": girl["name"],
             "clients": night["clients_by_girl"].get(girl["id"], 0),
             "gross": night["earnings_by_girl"].get(girl["id"], 0),
             "energy": girl["energy"], "work": WORK_LABELS.get(girl["work"], "Danse")}
            for girl in state["staff"]
        ],
        "day_completed": state["day"] - 1,
        "night_seconds": round(night["elapsed"], 1),
    }
    night["finalized"] = True
    state["last_report"] = report
    state["last_message"] = "Nuit terminée : %d clients servis, résultat net %s%d $." % (
        report["served"], "+" if net >= 0 else "", net)
    return report
