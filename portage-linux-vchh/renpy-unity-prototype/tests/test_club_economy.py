import random
import unittest

from club_economy import (
    available_work_types,
    buy_policy,
    buy_upgrade,
    capacity,
    new_game_state,
    recruit,
    run_service,
    rest_all,
    toggle_work,
    train,
)


class ClubEconomyTests(unittest.TestCase):
    def setUp(self):
        self.state = new_game_state()

    def test_catalog_only_contains_adult_characters(self):
        self.assertTrue(all(girl["age"] >= 18 for girl in self.state["staff"] + self.state["candidates"]))

    def test_capacity_limits_work_assignments(self):
        self.assertEqual(capacity(self.state), 2)
        for girl in self.state["staff"]:
            toggle_work(self.state, girl["id"])
        self.assertEqual(sum(g["working"] for g in self.state["staff"]), 2)
        self.assertIn("cabines", self.state["last_message"])

    def test_upgrade_uses_unity_catalog_price(self):
        self.assertTrue(buy_upgrade(self.state, "new_booths"))
        self.assertEqual(self.state["money"], 700)
        self.assertEqual(capacity(self.state), 3)

    def test_policy_uses_openness_threshold_and_unlocks_work_category(self):
        self.state["money"] = 10000
        self.assertTrue(buy_policy(self.state, "pose_naked"))
        self.assertIn("pose_naked", self.state["policies"])
        self.assertIn("pose", [x["id"] for x in available_work_types(self.state)])
        self.assertFalse(buy_policy(self.state, "threesome"))
        self.assertIn("ouverture", self.state["last_message"])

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
        toggle_work(self.state, self.state["staff"][1]["id"])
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
        self.assertEqual(rest_all(self.state), 2)
        self.assertFalse(any(g["working"] for g in self.state["staff"]))
        self.assertEqual(self.state["day"], 1)

    def test_service_requires_assigned_staff(self):
        self.assertIsNone(run_service(self.state, random.Random(3)))
        self.assertEqual(self.state["day"], 1)


if __name__ == "__main__":
    unittest.main()
