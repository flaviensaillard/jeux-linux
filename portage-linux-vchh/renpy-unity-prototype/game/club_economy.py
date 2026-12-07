"""Small, testable club-management simulation used by the Ren'Py prototype.

Rules are reconstructed from Assembly-CSharp.dll and Unity's Improvement/Policy
TextAssets. Values not present in the extracted public data (notably the numeric
salary constants and booth payout formula) are explicitly approximate.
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
POLICY_WORK_CATEGORY = {
    "dance": "dance", "dance_closer": "dance", "dance_topless": "dance",
    "pose_naked": "pose", "solo_fingering": "pose", "toys_masturbation": "pose",
    "handjob": "foreplay", "body_cumshot": "foreplay", "footjob": "foreplay",
    "titsjob": "foreplay", "tits_cumshot": "foreplay",
    "blowjob": "oral", "facial": "oral", "deepthroat": "oral",
    "facefuck": "oral", "swallow": "oral",
    "facing_vaginal": "sex", "back_vaginal": "sex", "creampie": "sex", "anal": "sex",
    "threesome": "group", "anal_creampie": "group", "foursome": "group",
    "threesome_finish": "group", "orgy": "group", "group_finish": "group",
}

# Prices, names and level caps mirror the existing Venus's Club catalog. Kitchen
# is included from the Unity TextAsset data; its listed prices are prototype estimates.
UPGRADES = [
    {"id": "new_booths", "name": "Nouvelles cabines", "desc": "+1 cabine active par niveau.", "money": [500, 2000, 5000, 10000], "max": 4},
    {"id": "bar", "name": "Bar & boissons", "desc": "Débloque progressivement le service des boissons.", "money": [300, 2500, 5000, 8000, 15000], "max": 5},
    {"id": "condom_dispenser", "name": "Distributeur de préservatifs", "desc": "Débloque des services de protection.", "money": [400, 1800, 4000, 8000], "max": 4},
    {"id": "pharmacy", "name": "Pharmacie / stimulants", "desc": "Débloque progressivement la pharmacie du club.", "money": [800, 2500, 6000, 12000], "max": 4},
    {"id": "security", "name": "Sécurité du club", "desc": "Réduit les incidents et plaintes.", "money": [800, 2000, 5000, 10000], "max": 4},
    {"id": "advertisements", "name": "Publicité", "desc": "Augmente progressivement la réputation du club.", "money": [750, 3000, 6000, 10000], "max": 4},
    {"id": "lounge", "name": "Salon privé (Lounge)", "desc": "Débloque les leçons privées quotidiennes.", "money": [750, 4000, 8000, 15000, 20000], "max": 5},
    {"id": "dressing_room", "name": "Loges & repos", "desc": "Améliore la récupération d'énergie.", "money": [1000, 2500, 6000, 10000, 15000], "max": 5},
    {"id": "maid", "name": "Femmes de chambre", "desc": "Réduit progressivement la fatigue des prestations.", "money": [750, 3000, 6000, 12000, 20000], "max": 5},
    {"id": "wardrobe", "name": "Garde-robe du club", "desc": "Débloque des costumes et leurs paliers.", "money": [600, 2500, 6000], "max": 3},
    {"id": "secretary", "name": "Secrétariat du club", "desc": "Renforce l'influence et les connexions quotidiennes.", "money": [750, 2500, 5000, 10000], "max": 4},
    {"id": "personal_study", "name": "Bureau d'étude personnel", "desc": "Augmente le nombre de leçons/interactions quotidiennes.", "money": [600, 2000, 5000], "max": 3},
    {"id": "personal_coach", "name": "Coach personnel", "desc": "Débloque les compétences pour les dates avec Nicole.", "money": [800, 2400, 5500], "max": 3},
    {"id": "waitresses_costumes", "name": "Tenues des serveuses", "desc": "Améliore l'influence et la satisfaction des clients.", "money": [1500, 3500, 6500, 10000], "max": 4},
    {"id": "level_up", "name": "Licence club premium", "desc": "Augmente progressivement les pourboires VIP.", "money": [2000, 6000, 12000], "max": 3},
    {"id": "broker", "name": "Réseau Power Broker", "desc": "Débloque les placements et échanges de ressources.", "money": [1500], "max": 1},
    {"id": "kitchen", "name": "Cuisine", "desc": "+5 énergie maximale par niveau (donnée Unity).", "money": [600, 2000, 6000, 10000, 15000], "max": 5},
]
UPGRADE_BY_ID = {item["id"]: item for item in UPGRADES}

# 26 policies mirror the existing Ren'Py catalog; openness is the Unity gate
# confirmed for CanDoPerformance / AcceptsPerformance. Performing specific acts
# is aggregated into six work specialities for this lightweight management loop.
POLICIES = [
    {"id": "dance", "name": "Danse standard", "desc": "Autorise les danses classiques en cabine.", "money": 0, "openness": 0, "category": "dance"},
    {"id": "dance_closer", "name": "Danse rapprochée", "desc": "Autorise les danses très proches.", "money": 1000, "openness": 6, "category": "dance"},
    {"id": "dance_topless", "name": "Danse topless", "desc": "Autorise la danse topless.", "money": 2000, "openness": 11, "category": "dance"},
    {"id": "pose_naked", "name": "Pose nue", "desc": "Autorise les poses intégralement nues.", "money": 2000, "openness": 17, "category": "pose"},
    {"id": "solo_fingering", "name": "Caresse solo", "desc": "Autorise les caresses intimes en solo.", "money": 3000, "openness": 22, "category": "pose"},
    {"id": "toys_masturbation", "name": "Accessoires / jouets", "desc": "Autorise l'utilisation de jouets intimes.", "money": 4000, "openness": 28, "category": "pose"},
    {"id": "handjob", "name": "Handjob", "desc": "Autorise les préliminaires manuels.", "money": 3000, "openness": 33, "category": "foreplay"},
    {"id": "body_cumshot", "name": "Finition corps", "desc": "Débloque la finition sur le corps.", "money": 4000, "openness": 33, "category": "foreplay"},
    {"id": "footjob", "name": "Footjob", "desc": "Autorise les préliminaires avec les pieds.", "money": 4000, "openness": 39, "category": "foreplay"},
    {"id": "titsjob", "name": "Titsjob", "desc": "Autorise les préliminaires avec la poitrine.", "money": 5000, "openness": 44, "category": "foreplay"},
    {"id": "tits_cumshot", "name": "Finition poitrine", "desc": "Débloque la finition poitrine.", "money": 4000, "openness": 44, "category": "foreplay"},
    {"id": "blowjob", "name": "Oral (fellation)", "desc": "Autorise les prestations orales.", "money": 4000, "openness": 50, "category": "oral"},
    {"id": "facial", "name": "Finition visage", "desc": "Débloque la finition faciale.", "money": 3000, "openness": 50, "category": "oral"},
    {"id": "deepthroat", "name": "Gorge profonde", "desc": "Autorise les prestations orales intenses.", "money": 5000, "openness": 55, "category": "oral"},
    {"id": "facefuck", "name": "Oral rythmé", "desc": "Autorise la variante orale dynamique.", "money": 6000, "openness": 61, "category": "oral"},
    {"id": "swallow", "name": "Finition orale", "desc": "Débloque la finition orale complète.", "money": 4000, "openness": 61, "category": "oral"},
    {"id": "facing_vaginal", "name": "Vaginal (face à face)", "desc": "Autorise les rapports de face.", "money": 5000, "openness": 66, "category": "sex"},
    {"id": "back_vaginal", "name": "Vaginal (de dos)", "desc": "Autorise les rapports de dos.", "money": 6000, "openness": 72, "category": "sex"},
    {"id": "creampie", "name": "Finition interne", "desc": "Débloque la finition interne.", "money": 5000, "openness": 72, "category": "sex"},
    {"id": "anal", "name": "Anal", "desc": "Autorise les prestations anales.", "money": 6000, "openness": 77, "category": "sex"},
    {"id": "threesome", "name": "Trio", "desc": "Autorise les prestations en trio.", "money": 6000, "openness": 83, "category": "group"},
    {"id": "anal_creampie", "name": "Finition anale interne", "desc": "Débloque la finition anale interne.", "money": 6000, "openness": 83, "category": "group"},
    {"id": "foursome", "name": "Quatuor", "desc": "Autorise les séances VIP à quatre.", "money": 7000, "openness": 89, "category": "group"},
    {"id": "threesome_finish", "name": "Finition double", "desc": "Débloque la finition spéciale trio.", "money": 7000, "openness": 89, "category": "group"},
    {"id": "orgy", "name": "Orgie VIP", "desc": "Autorise les événements de groupe.", "money": 8000, "openness": 94, "category": "group"},
    {"id": "group_finish", "name": "Finition groupe", "desc": "Débloque la finition de groupe.", "money": 15000, "openness": 94, "category": "group"},
]
POLICY_BY_ID = {item["id"]: item for item in POLICIES}


def _girl(gid, name, age, portrait, stats, openness, popularity, hire_cost=300):
    return {
        "id": gid,
        "name": name,
        "age": age,
        "portrait": portrait,
        "skills": dict(stats),
        "openness": openness,
        "popularity": popularity,
        "energy": 100,
        "max_energy": 100,
        "working": False,
        "work": "dance",
        "work_xp": 0,
        "hire_cost": hire_cost,
    }


# Adults and starting skills are taken from the repository's Girlpack fiches.
# The starting roster is a prototype choice, not a claim about the Unity save state.
CHARACTER_CATALOG = [
    _girl("coco_lovelock", "Coco Lovelock", 23, "images/girls/coco_lovelock.png",
          {"dancing": 53, "posing": 34, "foreplay": 28, "oral": 28, "sex": 30, "group": 5}, 29, 37, 300),
    _girl("lily_rader", "Lily Rader", 22, "images/girls/lily_rader.png",
          {"dancing": 53, "posing": 28, "foreplay": 30, "oral": 30, "sex": 32, "group": 5}, 30, 36, 300),
    _girl("piper_perri", "Piper Perri", 25, "images/girls/piper_perri.png",
          {"dancing": 58, "posing": 35, "foreplay": 32, "oral": 32, "sex": 34, "group": 6}, 33, 41, 300),
    _girl("elsa_jean", "Elsa Jean", 20, "images/girls/elsa_jean.png",
          {"dancing": 48, "posing": 16, "foreplay": 18, "oral": 18, "sex": 19, "group": 4}, 18, 27, 600),
    _girl("alecia_fox", "Alecia Fox", 23, "images/girls/alecia_fox.png",
          {"dancing": 70, "posing": 62, "foreplay": 54, "oral": 54, "sex": 55, "group": 55}, 56, 60, 5400),
    _girl("alex_tanner", "Alex Tanner", 26, "images/girls/alex_tanner.png",
          {"dancing": 66, "posing": 48, "foreplay": 46, "oral": 46, "sex": 47, "group": 40}, 46, 52, 3000),
    _girl("alice_pink", "Alice Pink", 21, "images/girls/alice_pink.png",
          {"dancing": 60, "posing": 50, "foreplay": 43, "oral": 43, "sex": 45, "group": 35}, 43, 48, 3000),
]


def new_game_state():
    staff = deepcopy(CHARACTER_CATALOG[:3])
    candidates = deepcopy(CHARACTER_CATALOG[3:])
    return {
        "day": 1,
        "money": 1200,
        "reputation": 25,
        "influence": 0,
        "connections": 0,
        "assistant_points": 0,
        "staff": staff,
        "candidates": candidates,
        "upgrades": {item["id"]: 0 for item in UPGRADES},
        "policies": ["dance"],
        "lessons_used": 0,
        "total_clients": 0,
        "last_message": "Le club est prêt. Organisez les équipes avant d'ouvrir les cabines.",
        "last_report": None,
    }


def capacity(state):
    return 2 + int(state["upgrades"].get("new_booths", 0))


def available_work_types(state):
    enabled_categories = {
        POLICY_WORK_CATEGORY[policy_id]
        for policy_id in state["policies"]
        if policy_id in POLICY_WORK_CATEGORY
    }
    return [item for item in WORK_TYPES if item["category"] in enabled_categories]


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


def toggle_work(state, girl_id):
    girl = next((g for g in state["staff"] if g["id"] == girl_id), None)
    if girl is None:
        return False
    if girl["working"]:
        girl["working"] = False
        state["last_message"] = "%s est retirée du planning de travail." % girl["name"]
        return True
    if girl["energy"] < 20:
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
