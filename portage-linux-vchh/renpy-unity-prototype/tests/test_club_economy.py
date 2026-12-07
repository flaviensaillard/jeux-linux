import random
import unittest

from club_economy import (
    available_work_types,
    buy_policy,
    buy_upgrade,
    booth_specialty_label,
    capacity,
    COSTUMES,
    costume_next_cost,
    buy_or_upgrade_costume,
    equip_costume,
    can_toggle_standby,
    toggle_standby,
    _unity_self_train,
    cycle_booth_specialty,
    new_game_state,
    next_upgrade_cost,
    recruit,
    run_service,
    rest_all,
    toggle_work,
    train,
    assign_night_girl,
    end_night,
    help_night_client,
    start_night,
    tick_night,
    UNITY_NIGHT_SECONDS,
    UNITY_CLIENT_FIRST_SECONDS,
    UNITY_CLIENT_INTERVAL_SECONDS,
    UNITY_CLIENT_INTERVAL_JITTER,
    UNITY_BOOTH_SECONDS,
    UNITY_NEW_BOOTH_BONUS_SECONDS,
    UNITY_MIN_OPENNESS_BY_WORK,
    UNITY_CLIENT_HAPPINESS_MIN,
    UNITY_CLIENT_HAPPINESS_MAX,
    UNITY_POLICY_PREDECESSORS,
    POLICIES,
    _accepts_performance,
    _can_do_performance,
    _unity_client_type,
    _unity_client_happiness_max,
    _unity_earnings_tick,
    _unity_energy_loss,
    _unity_openness_gain,
    _unity_session_duration,
    _unity_favorite_sex_act,
    _unity_good_finisher_money_gain,
    _unity_finisher_popularity_gain,
    _unity_help_happiness_amount,
    _unity_openness_gain,
    _unity_happiness_gain,
    _unity_reputation_gain,
    _unity_investment_total_value,
    UNITY_POLICY_EARNINGS_BONUSES,
    UNITY_EARNINGS_INVESTMENT_TYPE,
    _unity_skill_gain,
    WORK_TYPES,
    work_all,
    available_night_help,
)


class ClubEconomyTests(unittest.TestCase):
    def setUp(self):
        self.state = new_game_state()

    def test_catalog_only_contains_adult_characters(self):
        self.assertTrue(all(girl["age"] >= 18 for girl in self.state["staff"] + self.state["candidates"]))

    def test_costume_catalog_matches_unity_prices_and_nine_entries(self):
        self.assertEqual(len(COSTUMES), 9)
        self.assertEqual(costume_next_cost(self.state, "All increase"), {
            "money": 10000, "influence": 10, "connections": 0})
        self.assertEqual(costume_next_cost(self.state, "Energy lost decrease"), {
            "money": 4000, "influence": 0, "connections": 0})
        self.assertEqual(costume_next_cost(self.state, "Helps increase"), {
            "money": 4000, "influence": 0, "connections": 0})
        self.assertEqual(costume_next_cost(self.state, "Earnings increase"), {
            "money": 4000, "influence": 0, "connections": 0})

    def test_costume_purchase_upgrade_and_equipping_follow_unity_state(self):
        self.assertFalse(equip_costume(self.state, "All increase"))
        self.assertFalse(buy_or_upgrade_costume(self.state, "All increase"))
        self.state.update(money=100000, influence=100, connections=20)
        self.assertTrue(buy_or_upgrade_costume(self.state, "All increase"))
        self.assertEqual(self.state["costumes_owned"]["All increase"], 1)
        self.assertTrue(equip_costume(self.state, "All increase"))
        self.assertEqual(self.state["currently_used_costume"], "All increase")
        self.assertEqual(self.state["currently_used_costume_level"], 0)
        self.assertTrue(buy_or_upgrade_costume(self.state, "All increase"))
        self.assertEqual(self.state["costumes_owned"]["All increase"], 2)
        self.assertEqual(self.state["currently_used_costume_level"], 1)
        self.assertEqual(costume_next_cost(self.state, "All increase"), {
            "money": 30000, "influence": 50, "connections": 5})
        self.assertTrue(buy_or_upgrade_costume(self.state, "All increase"))
        self.assertIsNone(costume_next_cost(self.state, "All increase"))
        self.assertFalse(buy_or_upgrade_costume(self.state, "All increase"))
        self.assertFalse(equip_costume(self.state, "Reputation increase"))

    def test_equipping_an_owned_costume_replaces_current_costume(self):
        self.state.update(money=50000, influence=20, connections=10)
        self.assertTrue(buy_or_upgrade_costume(self.state, "Reputation increase"))
        self.assertTrue(equip_costume(self.state, "Reputation increase"))
        self.assertTrue(buy_or_upgrade_costume(self.state, "Earnings increase"))
        self.assertTrue(equip_costume(self.state, "Earnings increase"))
        self.assertEqual(self.state["currently_used_costume"], "Earnings increase")
        self.assertEqual(self.state["currently_used_costume_level"], 0)

    def test_on_standby_self_training_uses_special_training_level_and_costume_il(self):
        girl = self.state["staff"][0]

        class FixedSelfTrainRoll:
            @staticmethod
            def uniform(low, high):
                return 4.0

            @staticmethod
            def randrange(low, high):
                self.assertEqual((low, high), (1, 7))
                return 2

        self.assertIsNone(_unity_self_train(self.state, girl, FixedSelfTrainRoll()))
        self.assertTrue(toggle_standby(self.state, girl["id"]))
        self.assertEqual(girl["morning_occupation"], 1)
        self.assertEqual(self.state["upgrades"]["special_training"], 0)
        self.state["currently_used_costume"] = "Event chance increase"
        self.state["currently_used_costume_level"] = 0
        # Special training level zero is below every valid SelfTrain skill index.
        self.assertIsNone(_unity_self_train(self.state, girl, FixedSelfTrainRoll()))
        self.state["upgrades"]["special_training"] = 2
        posing_before = girl["skills"]["posing"]
        self.assertEqual(_unity_self_train(self.state, girl, FixedSelfTrainRoll()), "posing")
        self.assertEqual(girl["skills"]["posing"], posing_before + 2)
        # Unity's All increase path multiplies this nonnegative value by 3/6/9,
        # leaving the sentinel 7; EVENT_LEVEL tops out at 6, so it grants no SelfTrain stat.
        self.state["currently_used_costume"] = "All increase"
        self.state["currently_used_costume_level"] = 0
        self.state["upgrades"]["special_training"] = 6
        self.assertIsNone(_unity_self_train(self.state, girl, FixedSelfTrainRoll()))
        self.assertTrue(toggle_standby(self.state, girl["id"]))
        self.assertEqual(girl["morning_occupation"], 0)
        self.assertIsNone(_unity_self_train(self.state, girl, FixedSelfTrainRoll()))

    def test_standby_occupation_enforces_unity_eight_employee_limit(self):
        original = self.state["staff"][0]
        for index in range(8):
            self.state["staff"].append({**original, "id": "standby_%d" % index,
                                         "morning_occupation": 1})
        self.assertFalse(can_toggle_standby(self.state, original["id"]))
        self.assertFalse(toggle_standby(self.state, original["id"]))
        self.assertIn("huit", self.state["last_message"])
        self.state["staff"][1]["morning_occupation"] = 0
        self.assertTrue(can_toggle_standby(self.state, original["id"]))
        self.assertTrue(toggle_standby(self.state, original["id"]))

    def test_end_night_applies_standby_training_and_reports_it(self):
        girl = self.state["staff"][0]
        girl["working"] = True
        girl["morning_occupation"] = 1
        girl["skills"]["posing"] = 50
        self.state["upgrades"]["special_training"] = 2
        self.state["currently_used_costume"] = "Event chance increase"
        self.state["currently_used_costume_level"] = 0
        self.assertTrue(start_night(self.state, random.Random(4)))

        class FixedSelfTrainRoll:
            @staticmethod
            def uniform(low, high):
                return 4.0

            @staticmethod
            def randrange(low, high):
                return 2

        report = end_night(self.state, rng=FixedSelfTrainRoll())
        self.assertEqual(girl["skills"]["posing"], 52)
        self.assertEqual(report["morning_training"], [{
            "girl_id": girl["id"], "name": girl["name"], "skill": "posing", "amount": 2}])

    def test_equipped_costumes_modify_verified_earnings_and_help_amounts(self):
        girl = self.state["staff"][0]
        work = next(item for item in WORK_TYPES if item["id"] == "dance")
        client = {"client_type": 4, "client_group": 0, "happiness": 80.0}
        rng = random.Random(19)
        baseline_pay = _unity_earnings_tick(self.state, girl, client.copy(), work, rng)
        self.state["currently_used_costume"] = "Earnings increase"
        self.state["currently_used_costume_level"] = 0
        enhanced_pay = _unity_earnings_tick(self.state, girl, client.copy(), work, random.Random(19))
        self.assertEqual(enhanced_pay, round(baseline_pay * 1.15))
        self.state["currently_used_costume"] = "Helps increase"
        self.assertEqual(_unity_help_happiness_amount(self.state, "boissons"), 30.0)
        self.state["currently_used_costume"] = "All increase"
        self.state["currently_used_costume_level"] = 2
        self.assertEqual(_unity_help_happiness_amount(self.state, "boissons"), 50.0)

    def test_equipped_costumes_modify_energy_skill_openness_and_booth_timer(self):
        girl = self.state["staff"][0]
        girl["power"] = 0
        work = next(item for item in WORK_TYPES if item["id"] == "dance")
        self.assertAlmostEqual(_unity_energy_loss(self.state, girl), 1.0)
        self.assertAlmostEqual(_unity_session_duration(self.state), UNITY_BOOTH_SECONDS)

        class FixedRoll:
            @staticmethod
            def randrange(start, stop):
                return 85

        self.assertFalse(_unity_skill_gain(girl, work, FixedRoll(), state=self.state))
        base_openness = _unity_openness_gain(self.state, girl, work)
        self.state["currently_used_costume"] = "Energy lost decrease"
        self.state["currently_used_costume_level"] = 0
        self.assertAlmostEqual(_unity_energy_loss(self.state, girl), 0.8)
        self.state["currently_used_costume"] = "Skill gain increase"
        self.state["currently_used_costume_level"] = 0
        self.assertTrue(_unity_skill_gain(girl, work, FixedRoll(), state=self.state))
        self.assertAlmostEqual(_unity_openness_gain(self.state, girl, work) - base_openness, 0.02)
        self.state["currently_used_costume"] = "Interaction duration decrease"
        self.state["currently_used_costume_level"] = 1
        self.assertAlmostEqual(_unity_session_duration(self.state), UNITY_BOOTH_SECONDS * 0.66)
        self.state["currently_used_costume"] = "All increase"
        self.state["currently_used_costume_level"] = 0
        self.assertAlmostEqual(_unity_session_duration(self.state), UNITY_BOOTH_SECONDS * 1.125)

    def test_capacity_limits_work_assignments(self):
        self.assertEqual(capacity(self.state), 2)
        self.assertEqual(len(self.state["staff"]), 1)
        self.assertTrue(recruit(self.state, "lily_rader"))
        self.assertTrue(recruit(self.state, "piper_perri"))
        for girl in self.state["staff"]:
            toggle_work(self.state, girl["id"])
        self.assertEqual(sum(g["working"] for g in self.state["staff"]), 2)
        self.assertIn("cabines", self.state["last_message"])

    def test_all_work_fills_only_open_cabines(self):
        self.assertTrue(recruit(self.state, "lily_rader"))
        self.assertTrue(recruit(self.state, "piper_perri"))
        self.assertEqual(work_all(self.state), 2)
        self.assertEqual(sum(g["working"] for g in self.state["staff"]), 2)

    def test_upgrade_uses_unity_catalog_price(self):
        self.assertTrue(buy_upgrade(self.state, "new_booths"))
        self.assertEqual(self.state["money"], 700)
        self.assertEqual(capacity(self.state), 3)

    def test_unity_upgrade_catalog_uses_currency_costs_and_true_max_levels(self):
        self.state["upgrades"]["new_booths"] = 3
        self.assertEqual(next_upgrade_cost(self.state, "new_booths"), {
            "money": 10000, "influence": 10, "connections": 10})
        self.state["upgrades"]["condom_dispenser"] = 4
        self.assertEqual(next_upgrade_cost(self.state, "condom_dispenser"), {
            "money": 15000, "influence": 5, "connections": 10})
        self.assertEqual(next_upgrade_cost(self.state, "broker"), {
            "money": 0, "influence": 0, "connections": 3})
        self.assertEqual(next_upgrade_cost(self.state, "personal_study"), {
            "money": 5000, "influence": 0, "connections": 0})
        self.assertEqual(next_upgrade_cost(self.state, "performance_rooms"), {
            "money": 0, "influence": 0, "connections": 0})
        self.assertEqual(next_upgrade_cost(self.state, "investors"), {
            "money": 0, "influence": 0, "connections": 2})
        self.assertEqual(next_upgrade_cost(self.state, "modular_booths"), {
            "money": 4000, "influence": 0, "connections": 0})

    def test_modular_booth_specialty_cycles_and_overrides_random_act_selection(self):
        class MaxRange:
            def randrange(self, start, stop):
                return stop - 1

        self.assertFalse(cycle_booth_specialty(self.state, 0))
        self.state["upgrades"]["modular_booths"] = 1
        self.assertTrue(cycle_booth_specialty(self.state, 0))
        self.assertEqual(booth_specialty_label(self.state, 0), "Danse")
        self.assertEqual(_unity_favorite_sex_act(self.state, MaxRange(), 0)["id"], "dance")
        self.assertTrue(cycle_booth_specialty(self.state, 0))
        self.assertEqual(booth_specialty_label(self.state, 0), "Pose")
        self.assertEqual(_unity_favorite_sex_act(self.state, MaxRange(), 0)["id"], "pose")
        self.assertFalse(cycle_booth_specialty(self.state, 1))
        for _ in range(5):
            self.assertTrue(cycle_booth_specialty(self.state, 0))
        self.assertEqual(booth_specialty_label(self.state, 0), "Automatique")

    def test_level_up_upgrade_matches_unity_costs_and_club_level_effect(self):
        self.assertEqual(next_upgrade_cost(self.state, "level_up"), {
            "money": 0, "influence": 0, "connections": 0})
        self.assertTrue(buy_upgrade(self.state, "level_up"))
        self.assertEqual(self.state["club_level"], 1)
        self.assertEqual(next_upgrade_cost(self.state, "level_up"), {
            "money": 3000, "influence": 0, "connections": 0})
        self.state.update({"money": 100000, "influence": 100, "connections": 10})
        expected_steps = (
            ({"money": 3000, "influence": 0, "connections": 0}, 3),
            ({"money": 10000, "influence": 10, "connections": 0}, 6),
            ({"money": 15000, "influence": 40, "connections": 0}, 7),
            ({"money": 20000, "influence": 40, "connections": 10}, 7),
        )
        for cost, expected_level in expected_steps:
            self.assertEqual(next_upgrade_cost(self.state, "level_up"), cost)
            self.assertTrue(buy_upgrade(self.state, "level_up"))
            self.assertEqual(self.state["club_level"], expected_level)
        self.assertIsNone(next_upgrade_cost(self.state, "level_up"))

    def test_policy_uses_openness_threshold_predecessors_and_unlocks_work(self):
        self.state["money"] = 10000
        self.assertFalse(buy_policy(self.state, "pose_naked"))
        self.assertIn("préalables", self.state["last_message"])
        self.assertTrue(buy_policy(self.state, "dance_closer"))
        self.assertTrue(buy_policy(self.state, "pose_naked"))
        self.assertIn("pose_naked", self.state["policies"])
        self.assertIn("pose", [x["id"] for x in available_work_types(self.state)])
        self.assertFalse(buy_policy(self.state, "threesome"))
        self.assertIn("ouverture", self.state["last_message"])

    def test_unity_policy_catalog_has_a_predecessor_entry_for_every_policy(self):
        self.assertEqual(set(UNITY_POLICY_PREDECESSORS), {policy["id"] for policy in POLICIES})

    def test_recruitment_deducts_cost_and_adds_staff(self):
        self.assertTrue(recruit(self.state, "elsa_jean"))
        self.assertEqual(self.state["money"], 600)
        self.assertIn("elsa_jean", [g["id"] for g in self.state["staff"]])

    def test_lounge_training_consumes_money_energy_and_lesson(self):
        self.state["money"] = 2000
        self.assertTrue(buy_upgrade(self.state, "lounge"))
        girl = self.state["staff"][0]
        old_skill = girl["skills"]["dancing"]
        old_energy = girl["energy"]
        self.assertTrue(train(self.state, girl["id"], "dancing"))
        self.assertEqual(girl["skills"]["dancing"], old_skill + 2)
        self.assertEqual(girl["energy"], old_energy - 10)
        self.assertFalse(train(self.state, girl["id"], "dancing"))

    def test_service_advances_day_and_records_finances(self):
        toggle_work(self.state, self.state["staff"][0]["id"])
        start_money = self.state["money"]
        report = run_service(self.state, random.Random(7))
        self.assertIsNotNone(report)
        self.assertEqual(self.state["day"], 2)
        self.assertEqual(self.state["money"], start_money + report["net"])
        self.assertGreaterEqual(report["served"], 2)
        self.assertTrue(all(not g["working"] for g in self.state["staff"]))
        self.assertEqual(self.state["lessons_used"], 0)

    def test_rest_all_clears_every_assignment_without_advancing_day(self):
        for girl in self.state["staff"][:2]:
            toggle_work(self.state, girl["id"])
        self.assertEqual(rest_all(self.state), 1)
        self.assertFalse(any(g["working"] for g in self.state["staff"]))
        self.assertEqual(self.state["day"], 1)

    def test_service_requires_assigned_staff(self):
        self.assertIsNone(run_service(self.state, random.Random(3)))
        self.assertEqual(self.state["day"], 1)

    def test_new_booths_extend_night_and_low_energy_staff_can_still_work(self):
        girl = self.state["staff"][0]
        girl["energy"] = 1
        self.assertTrue(toggle_work(self.state, girl["id"]))
        self.assertTrue(buy_upgrade(self.state, "new_booths"))
        self.assertTrue(start_night(self.state, random.Random(2)))
        self.assertEqual(self.state["night"]["duration"], 60.0 + UNITY_NEW_BOOTH_BONUS_SECONDS)
        self.assertEqual(self.state["night"]["remaining"], 90.0)
        tick_night(self.state, UNITY_CLIENT_FIRST_SECONDS, random.Random(2))
        self.assertEqual(self.state["night"]["arrivals"], 1)
        self.assertTrue(assign_night_girl(self.state, girl["id"], 0))

    def test_unassigned_client_leaves_after_the_unity_booth_timer(self):
        toggle_work(self.state, self.state["staff"][0]["id"])
        self.assertTrue(start_night(self.state, random.Random(4)))
        rng = random.Random(4)
        tick_night(self.state, UNITY_CLIENT_FIRST_SECONDS, rng)
        self.assertIsNotNone(self.state["night"]["booths"][0]["client"])
        tick_night(self.state, UNITY_BOOTH_SECONDS, rng)
        self.assertIsNone(self.state["night"]["booths"][0]["client"])
        self.assertGreaterEqual(self.state["night"]["missed"], 1)

    def test_unity_investment_total_value_aliases_and_nonlinear_levels(self):
        self.state["investment_levels"].update({
            "1": 2, "3": 1, "8": 2, "13": 1, "15": 3, "16": 2,
        })
        self.assertAlmostEqual(_unity_investment_total_value(self.state, 0), 0.05)
        self.assertAlmostEqual(_unity_investment_total_value(self.state, 2), 0.025)
        self.assertAlmostEqual(_unity_investment_total_value(self.state, 8), 0.1)
        self.assertAlmostEqual(_unity_investment_total_value(self.state, 13), 20.0)
        self.assertEqual(_unity_investment_total_value(self.state, 15), -3.0)
        self.assertAlmostEqual(_unity_investment_total_value(self.state, 16), 0.81)

    def test_unity_base_money_amount_selects_act_specific_investments(self):
        self.assertEqual(UNITY_EARNINGS_INVESTMENT_TYPE, {
            "dance": 0, "pose": 1, "foreplay": 2,
            "oral": 3, "sex": 4, "group": 5,
        })

    def test_unity_policy_bonus_crosswalk_matches_policy_modifier_builder(self):
        self.assertEqual(UNITY_POLICY_EARNINGS_BONUSES, {
            "dance": ("dance_closer", "dance_topless"),
            "pose": ("solo_fingering", "toys_masturbation"),
            "foreplay": ("footjob", "titsjob"),
            "oral": ("deepthroat", "facefuck"),
            "sex": ("anal", "back_vaginal"),
            "group": ("foursome", "orgy"),
        })

    def test_favorite_sex_act_respects_room_policy_and_work_enum_ranges(self):
        class MaxRange:
            def randrange(self, start, stop):
                return stop - 1

        self.assertEqual(_unity_favorite_sex_act(self.state, MaxRange())["id"], "dance")
        self.state["upgrades"]["performance_rooms"] = 4
        self.state["policies"].extend(("pose_naked", "handjob", "blowjob"))
        self.assertEqual(_unity_favorite_sex_act(self.state, MaxRange())["id"], "oral")
        self.state["upgrades"]["performance_rooms"] = 6
        self.state["policies"].append("threesome")
        self.assertEqual(_unity_favorite_sex_act(self.state, MaxRange())["id"], "group")

    def test_unity_client_type_defaults_to_uniform_value_binned_by_thirty(self):
        class FixedRange:
            def __init__(self, value):
                self.value = value

            def uniform(self, low, high):
                self.asserted_range = (low, high)
                return self.value

        low_roll = FixedRange(0.0)
        self.assertEqual(_unity_client_type(self.state, low_roll), 0)
        self.assertEqual(low_roll.asserted_range, (0.0, 60.0))
        self.assertEqual(_unity_client_type(self.state, FixedRange(59.9)), 1)

    def test_unity_good_finisher_uses_happiness_overflow_for_payment_and_caps_happiness(self):
        girl = self.state["staff"][0]
        girl["popularity"] = 40
        work = next(item for item in WORK_TYPES if item["id"] == "dance")
        client = {"happiness": 150.0}
        # Target is 250; happiness clamps at 200, leaving overflow 50. The
        # payout uses pre-finisher popularity, post-finisher happiness and the
        # act base amount: round((12 + 4 + 20) * 50).
        self.assertEqual(_unity_good_finisher_money_gain(self.state, girl, client, work), 1800)
        self.assertEqual(client["happiness"], 200.0)

    def test_unity_good_finisher_power_25_doubles_payout_before_club_level_bonus(self):
        girl = self.state["staff"][0]
        girl["popularity"] = 40
        girl["power"] = 25
        self.state["club_level"] = 2
        work = next(item for item in WORK_TYPES if item["id"] == "dance")
        client = {"happiness": 150.0}
        self.assertEqual(_unity_good_finisher_money_gain(self.state, girl, client, work), 3700)

    def test_unity_finisher_grants_base_popularity_and_fractional_investment_bonus(self):
        class FixedRange:
            def __init__(self, value):
                self.value = value

            def uniform(self, low, high):
                self.asserted_range = (low, high)
                return self.value

        girl = self.state["staff"][0]
        girl["popularity"] = 40
        self.assertEqual(_unity_finisher_popularity_gain(self.state, girl, random.Random(1)), 2)
        self.state["investment_levels"]["12"] = 1
        self.assertEqual(_unity_finisher_popularity_gain(self.state, girl, FixedRange(0.1)), 3)
        girl["power"] = 12
        self.assertEqual(_unity_finisher_popularity_gain(self.state, girl, FixedRange(0.3)), 5)

    def test_unity_reputation_transfer_uses_happiness_investments_and_power(self):
        girl = self.state["staff"][0]
        work = next(item for item in WORK_TYPES if item["id"] == "dance")
        client = {"happiness": 100.0}
        self.assertAlmostEqual(_unity_reputation_gain(self.state, girl, client, work), 0.6)
        self.state["investment_levels"].update({"1": 2, "9": 1})
        expected = 100.0 * 0.006 * (1.0 + 0.05) * (1.0 + 0.025)
        self.assertAlmostEqual(_unity_reputation_gain(self.state, girl, client, work), expected)
        girl["power"] = 12
        self.assertAlmostEqual(_unity_reputation_gain(self.state, girl, client, work), expected * 1.5)
        girl["power"] = 25
        self.assertAlmostEqual(_unity_reputation_gain(self.state, girl, client, work), expected * 2.0)

    def test_unity_reputation_uses_exact_selected_costume_multiplier_arrays(self):
        girl = self.state["staff"][0]
        work = next(item for item in WORK_TYPES if item["id"] == "dance")
        client = {"happiness": 100.0}
        baseline = _unity_reputation_gain(self.state, girl, client, work)
        self.state["currently_used_costume"] = {
            "name": "Reputation increase", "currentLevel": 0}
        self.assertAlmostEqual(_unity_reputation_gain(self.state, girl, client, work), baseline * 1.5)
        self.state["currently_used_costume"]["currentLevel"] = 2
        self.assertAlmostEqual(_unity_reputation_gain(self.state, girl, client, work), baseline * 2.5)
        self.state["currently_used_costume"] = {
            "name": "All increase", "currentLevel": 2}
        # IL float array is 1.1/1.2/1.3, while the TextAsset description claims
        # 1.2/1.4/1.6; use the runtime array until that contradiction is resolved.
        self.assertAlmostEqual(_unity_reputation_gain(self.state, girl, client, work), baseline * 1.3)

    def test_unity_reputation_reads_equipped_costume_name_and_zero_based_level(self):
        girl = self.state["staff"][0]
        work = next(item for item in WORK_TYPES if item["id"] == "dance")
        client = {"happiness": 100.0}
        baseline = _unity_reputation_gain(self.state, girl, client, work)
        self.state["currently_used_costume"] = "Reputation increase"
        self.state["currently_used_costume_level"] = 0
        self.assertAlmostEqual(_unity_reputation_gain(self.state, girl, client, work), baseline * 1.5)

    def test_unity_reputation_foreplay_uses_il_selector_zero_not_money_selector_two(self):
        girl = self.state["staff"][0]
        work = next(item for item in WORK_TYPES if item["id"] == "foreplay")
        client = {"happiness": 100.0}
        self.state["investment_levels"].update({"1": 4, "3": 2})
        # EarnReputation uses TotalValue(0) for favoriteSexAct 3, while
        # BaseMoneyAmount uses TotalValue(2); TotalValue(0) aliases category 1.
        expected = 100.0 * 0.006 * (1.0 + 4 * 0.025)
        self.assertAlmostEqual(_unity_reputation_gain(self.state, girl, client, work), expected)

    def test_unity_earnings_tick_uses_client_type_and_girl_stats(self):
        girl = self.state["staff"][0]
        work = next(item for item in WORK_TYPES if item["id"] == "dance")
        client = {"client_type": 0, "client_group": 0, "happiness": 30.0}
        self.assertEqual(_unity_earnings_tick(self.state, girl, client, work, random.Random(1)), 8)
        self.state["policies"].extend(("dance_closer", "dance_topless"))
        self.assertEqual(_unity_earnings_tick(self.state, girl, client, work, random.Random(1)), 9)
        girl["power"] = 25
        self.assertEqual(_unity_earnings_tick(self.state, girl, client, work, random.Random(1)), 18)
        self.state["investment_levels"]["1"] = 4
        self.assertAlmostEqual(_unity_investment_total_value(self.state, 0), 0.1)
        self.state["investment_levels"]["13"] = 2
        self.assertEqual(_unity_investment_total_value(self.state, 13), 40.0)

    def test_unity_happiness_gain_uses_skill_popularity_and_policy_multiplier(self):
        girl = self.state["staff"][0]
        client = {"client_group": 0, "happiness": 40.0}
        work = next(item for item in WORK_TYPES if item["id"] == "dance")
        gain = _unity_happiness_gain(self.state, girl, client, work)
        self.assertAlmostEqual(gain, 1.28)
        self.assertAlmostEqual(client["happiness"], 41.28)
        self.assertEqual(UNITY_POLICY_EARNINGS_BONUSES["dance"],
                         ("dance_closer", "dance_topless"))
        self.state["policies"].append("dance_closer")
        policy_gain = _unity_happiness_gain(self.state, girl, client, work)
        self.assertGreater(policy_gain, gain)

    def test_unity_happiness_cap_includes_investment_and_max_level_upgrade_bonus(self):
        girl = self.state["staff"][0]
        work = next(item for item in WORK_TYPES if item["id"] == "dance")
        client = {"client_group": 0, "happiness": 219.0}
        self.state["investment_levels"]["13"] = 1
        _unity_happiness_gain(self.state, girl, client, work)
        self.assertEqual(client["happiness"], 220.0)
        self.state["upgrades"]["bar"] = 5
        self.assertEqual(_unity_client_happiness_max(self.state), 270.0)
        client["happiness"] = 269.9
        _unity_happiness_gain(self.state, girl, client, work)
        self.assertEqual(client["happiness"], 270.0)

    def test_unity_openness_gain_uses_il_amount_investment_and_act_cap(self):
        girl = self.state["staff"][0]
        dance = next(item for item in WORK_TYPES if item["id"] == "dance")
        girl["openness"] = 20.0
        self.assertAlmostEqual(_unity_openness_gain(self.state, girl, dance), 0.07)
        self.state["investment_levels"]["11"] = 2
        self.assertAlmostEqual(_unity_openness_gain(self.state, girl, dance), 0.08)
        girl["power"] = 18
        self.assertAlmostEqual(_unity_openness_gain(self.state, girl, dance), 0.16)
        girl["openness"] = UNITY_MIN_OPENNESS_BY_WORK["foreplay"]
        self.assertEqual(_unity_openness_gain(self.state, girl, dance), 0.0)
        sex = next(item for item in WORK_TYPES if item["id"] == "sex")
        girl["openness"] = 99.9
        self.assertAlmostEqual(_unity_openness_gain(self.state, girl, sex), 0.16)

    def test_unity_help_improvements_change_happiness_amount_at_exact_levels(self):
        self.assertEqual(_unity_help_happiness_amount(self.state, "boissons"), 20.0)
        self.state["upgrades"]["bar"] = 1
        self.assertEqual(_unity_help_happiness_amount(self.state, "boissons"), 20.0)
        self.state["upgrades"]["bar"] = 4
        self.assertEqual(_unity_help_happiness_amount(self.state, "boissons"), 50.0)
        self.state["upgrades"]["bar"] = 5
        self.assertEqual(_unity_help_happiness_amount(self.state, "boissons"), 50.0)

    def test_unity_happiness_increases_only_when_stat_roll_succeeds(self):
        class HighRoll:
            @staticmethod
            def randrange(start, stop):
                return 99

        girl = self.state["staff"][0]
        client = {"client_group": 0, "happiness": 40.0}
        work = next(item for item in WORK_TYPES if item["id"] == "dance")
        girl["power"] = 0
        self.assertTrue(_unity_skill_gain(girl, work, HighRoll()))
        girl["power"] = 1
        self.assertFalse(_unity_skill_gain(girl, work, HighRoll()))
        before = client["happiness"]
        _unity_happiness_gain(self.state, girl, client, work)
        self.assertGreater(client["happiness"], before)

    def test_maid_upgrade_reduces_energy_loss_per_unity_earning_tick(self):
        girl = self.state["staff"][0]
        girl["working"] = True
        self.state["upgrades"]["maid"] = 1
        rng = random.Random(12)
        self.assertTrue(start_night(self.state, rng))
        tick_night(self.state, UNITY_CLIENT_FIRST_SECONDS, rng)
        self.assertTrue(assign_night_girl(self.state, girl["id"], 0, rng))
        before = girl["energy"]
        tick_night(self.state, 1.0, rng)
        self.assertAlmostEqual(girl["energy"], before - 0.95)

    def test_night_report_applies_fractional_unity_reputation_transfer_with_cap(self):
        girl = self.state["staff"][0]
        girl["working"] = True
        self.state["reputation"] = 99.8
        self.assertTrue(start_night(self.state, random.Random(20)))
        self.state["night"]["reputation_gain"] = 0.5
        report = end_night(self.state, early=True)
        self.assertAlmostEqual(report["reputation_gain"], 0.5)
        self.assertEqual(self.state["reputation"], 100.0)

    def test_power_nine_halves_booth_energy_loss(self):
        girl = self.state["staff"][0]
        girl["power"] = 9
        girl["working"] = True
        rng = random.Random(52)
        self.assertTrue(start_night(self.state, rng))
        tick_night(self.state, UNITY_CLIENT_FIRST_SECONDS, rng)
        self.assertTrue(assign_night_girl(self.state, girl["id"], 0, rng))
        before = girl["energy"]
        tick_night(self.state, 1.0, rng)
        self.assertAlmostEqual(girl["energy"], before - 0.5)

    def test_night_assignment_respects_unity_policy_category_gate(self):
        girl = self.state["staff"][0]
        girl["working"] = True
        self.assertTrue(start_night(self.state, random.Random(8)))
        rng = random.Random(8)
        tick_night(self.state, UNITY_CLIENT_FIRST_SECONDS, rng)
        self.state["night"]["booths"][0]["client"]["wants"] = "pose"
        self.assertFalse(assign_night_girl(self.state, girl["id"], 0, rng))
        self.assertIn("règles du club", self.state["night"]["message"])
        self.state["money"] = 10000
        self.assertTrue(buy_policy(self.state, "dance_closer"))
        self.assertTrue(buy_policy(self.state, "pose_naked"))
        self.assertTrue(assign_night_girl(self.state, girl["id"], 0, rng))

    def test_unity_act_flags_are_checked_against_the_matching_policy(self):
        alecia = next(girl for girl in self.state["candidates"] if girl["id"] == "alecia_fox")
        self.state["policies"] = ["titsjob"]
        self.assertFalse(_can_do_performance(self.state, alecia, "foreplay"))
        self.state["policies"].append("footjob")
        self.assertTrue(_can_do_performance(self.state, alecia, "foreplay"))

    def test_unity_acceptance_thresholds_power_exception_and_investment_modifier(self):
        girl = self.state["staff"][0]
        self.assertEqual(UNITY_MIN_OPENNESS_BY_WORK["pose"], 16.600000381469727)
        self.assertEqual(UNITY_MIN_OPENNESS_BY_WORK["foreplay"], 33.20000076293945)
        self.assertEqual(UNITY_MIN_OPENNESS_BY_WORK["oral"], 49.79999923706055)
        self.assertEqual(UNITY_MIN_OPENNESS_BY_WORK["sex"], 66.4000015258789)
        self.assertEqual(UNITY_MIN_OPENNESS_BY_WORK["group"], 83.0)
        self.state["policies"].append("handjob")
        girl["power"] = 10
        girl["openness"] = 16.5
        self.assertFalse(_accepts_performance(self.state, girl, "foreplay"))
        girl["openness"] = 16.6
        self.assertFalse(_accepts_performance(self.state, girl, "foreplay"))
        girl["openness"] = 16.600001
        self.assertTrue(_accepts_performance(self.state, girl, "foreplay"))
        self.state["investment_levels"]["15"] = 1
        girl["openness"] = 15.600001
        self.assertTrue(_accepts_performance(self.state, girl, "foreplay"))
        girl["power"] = 4
        girl["openness"] = 0
        self.assertTrue(_accepts_performance(self.state, girl, "foreplay"))

    def test_side_service_is_requested_during_work_and_requires_unlocked_equipment(self):
        girl = self.state["staff"][0]
        toggle_work(self.state, girl["id"])
        self.state["upgrades"]["bar"] = 1
        rng = random.Random(11)
        self.assertTrue(start_night(self.state, rng))
        tick_night(self.state, UNITY_CLIENT_FIRST_SECONDS, rng)
        self.assertTrue(assign_night_girl(self.state, girl["id"], 0, rng))
        client = self.state["night"]["booths"][0]["client"]
        self.assertIn("boissons", available_night_help(self.state))
        self.assertNotIn("cigarettes", available_night_help(self.state))
        client["help_type"] = "boissons"
        before = client["happiness"]
        client["help_request_in"] = 0.0
        tick_night(self.state, 0.05, rng)
        self.assertTrue(client["attention"])
        self.assertTrue(help_night_client(self.state, 0, "boissons", rng))
        self.assertEqual(client["happiness"], before + 20.0)
        self.assertFalse(client["attention"])
        self.state["upgrades"]["cigarette_dispenser"] = 1
        client["help_type"] = "cigarettes"
        client["attention"] = True
        before = client["happiness"]
        self.assertTrue(help_night_client(self.state, 0, "boissons", rng))
        self.assertEqual(client["happiness"], before - 20.0)

    def test_live_night_uses_unity_duration_and_client_arrival_window(self):
        self.assertEqual(UNITY_NIGHT_SECONDS, 60.0)
        self.assertEqual(UNITY_CLIENT_FIRST_SECONDS, 2.0)
        self.assertEqual(UNITY_CLIENT_INTERVAL_SECONDS, 5.0)
        self.assertEqual(UNITY_CLIENT_INTERVAL_JITTER, 2.0)
        self.assertEqual(UNITY_NEW_BOOTH_BONUS_SECONDS, 30.0)
        toggle_work(self.state, self.state["staff"][0]["id"])
        self.assertTrue(start_night(self.state, random.Random(7)))
        self.assertEqual(self.state["night"]["remaining"], 60.0)
        self.assertEqual(sum(b["active"] for b in self.state["night"]["booths"]), 2)
        tick_night(self.state, 1.99, random.Random(7))
        self.assertEqual(self.state["night"]["arrivals"], 0)
        tick_night(self.state, 0.01, random.Random(7))
        self.assertEqual(self.state["night"]["arrivals"], 1)
        client = self.state["night"]["booths"][0]["client"]
        self.assertGreaterEqual(client["happiness"], UNITY_CLIENT_HAPPINESS_MIN)
        self.assertLessEqual(client["happiness"], UNITY_CLIENT_HAPPINESS_MAX)
        girl = self.state["staff"][0]
        energy_before = girl["energy"]
        openness_before = girl["openness"]
        self.assertTrue(assign_night_girl(self.state, girl["id"], 0))
        self.assertEqual(self.state["night"]["booths"][0]["client"]["session_left"], 20.0)
        tick_night(self.state, 1.0, random.Random(7))
        self.assertEqual(girl["energy"], energy_before - 1.0)
        self.assertAlmostEqual(girl["openness"], openness_before + 0.07)
        tick_night(self.state, 19.0, random.Random(7))
        self.assertEqual(self.state["night"]["served"], 1)
        self.assertEqual(self.state["night"]["booths"][0]["client"], None)
        self.state["night"]["paused"] = True
        before_pause = self.state["night"]["remaining"]
        tick_night(self.state, 2.0, random.Random(7))
        self.assertEqual(self.state["night"]["remaining"], before_pause)
        self.state["night"]["paused"] = False
        tick_night(self.state, before_pause, random.Random(7))
        self.assertFalse(self.state["night"]["running"])
        report = end_night(self.state)
        self.assertEqual(report["night_seconds"], UNITY_NIGHT_SECONDS)
        self.assertEqual(self.state["day"], 2)


if __name__ == "__main__":
    unittest.main()
