import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from state import GameState, ACHIEVEMENTS, AchievementDef


class TestAchievementDef(unittest.TestCase):
    def test_achievement_def_is_frozen(self):
        """AchievementDef must be a frozen dataclass — mutation raises AttributeError."""
        ach = ACHIEVEMENTS[0]
        with self.assertRaises((AttributeError, TypeError)):
            ach.name = 'changed'

    def test_achievements_tuple_has_seven_entries(self):
        """ACHIEVEMENTS must contain exactly 7 entries."""
        self.assertEqual(len(ACHIEVEMENTS), 7)

    def test_all_achievements_are_achievement_def_instances(self):
        """Every entry in ACHIEVEMENTS must be an AchievementDef instance."""
        for ach in ACHIEVEMENTS:
            self.assertIsInstance(ach, AchievementDef)

    def test_achievement_ids_are_unique(self):
        """Each achievement must have a unique id slug."""
        ids = [ach.id for ach in ACHIEVEMENTS]
        self.assertEqual(len(ids), len(set(ids)))


class TestGameStateAchievementDefaults(unittest.TestCase):
    def test_achievements_unlocked_defaults_to_all_false(self):
        """New GameState must have achievements_unlocked == [False] * 7."""
        s = GameState()
        self.assertEqual(s.achievements_unlocked, [False] * len(ACHIEVEMENTS))

    def test_achievements_unlocked_length_matches_achievements(self):
        """achievements_unlocked list length must equal len(ACHIEVEMENTS)."""
        s = GameState()
        self.assertEqual(len(s.achievements_unlocked), len(ACHIEVEMENTS))

    def test_achievements_unlocked_not_shared_between_instances(self):
        """Two GameState instances must not share the same achievements_unlocked list."""
        s1 = GameState()
        s2 = GameState()
        s1.achievements_unlocked[0] = True
        self.assertFalse(s2.achievements_unlocked[0])


class TestFirstClickPredicate(unittest.TestCase):
    def test_first_click_false_at_zero_total_earned(self):
        s = GameState()
        ach = next(a for a in ACHIEVEMENTS if a.id == 'first_click')
        self.assertFalse(ach.condition(s))

    def test_first_click_true_at_one_total_earned(self):
        s = GameState()
        s.total_earned = 1
        ach = next(a for a in ACHIEVEMENTS if a.id == 'first_click')
        self.assertTrue(ach.condition(s))


class TestFirstGeneratorPredicate(unittest.TestCase):
    def test_first_generator_false_when_no_generators_owned(self):
        s = GameState()
        ach = next(a for a in ACHIEVEMENTS if a.id == 'first_generator')
        self.assertFalse(ach.condition(s))

    def test_first_generator_true_when_one_owned(self):
        s = GameState()
        s.owned[0] = 1
        ach = next(a for a in ACHIEVEMENTS if a.id == 'first_generator')
        self.assertTrue(ach.condition(s))


class TestTenGeneratorsPredicate(unittest.TestCase):
    def test_ten_generators_false_when_sum_is_nine(self):
        s = GameState()
        s.owned = [3, 3, 3]  # sum = 9
        ach = next(a for a in ACHIEVEMENTS if a.id == 'ten_generators')
        self.assertFalse(ach.condition(s))

    def test_ten_generators_true_when_sum_is_ten(self):
        s = GameState()
        s.owned = [4, 3, 3]  # sum = 10
        ach = next(a for a in ACHIEVEMENTS if a.id == 'ten_generators')
        self.assertTrue(ach.condition(s))


class TestFirstUpgradePredicate(unittest.TestCase):
    def test_first_upgrade_false_when_no_upgrades_bought(self):
        s = GameState()
        ach = next(a for a in ACHIEVEMENTS if a.id == 'first_upgrade')
        self.assertFalse(ach.condition(s))

    def test_first_upgrade_true_when_one_upgrade_bought(self):
        s = GameState()
        s.upgrades_bought[0] = True
        ach = next(a for a in ACHIEVEMENTS if a.id == 'first_upgrade')
        self.assertTrue(ach.condition(s))


class TestFirstPrestigePredicate(unittest.TestCase):
    def test_first_prestige_false_at_zero_prestige_count(self):
        s = GameState()
        ach = next(a for a in ACHIEVEMENTS if a.id == 'first_prestige')
        self.assertFalse(ach.condition(s))

    def test_first_prestige_true_at_prestige_count_one(self):
        s = GameState()
        s.prestige_count = 1
        ach = next(a for a in ACHIEVEMENTS if a.id == 'first_prestige')
        self.assertTrue(ach.condition(s))


class TestEarn1kPredicate(unittest.TestCase):
    def test_earn_1k_false_at_999_total_earned(self):
        s = GameState()
        s.total_earned = 999
        ach = next(a for a in ACHIEVEMENTS if a.id == 'earn_1k')
        self.assertFalse(ach.condition(s))

    def test_earn_1k_true_at_1000_total_earned(self):
        s = GameState()
        s.total_earned = 1_000
        ach = next(a for a in ACHIEVEMENTS if a.id == 'earn_1k')
        self.assertTrue(ach.condition(s))


class TestEarn1mPredicate(unittest.TestCase):
    def test_earn_1m_false_at_999999_total_earned(self):
        s = GameState()
        s.total_earned = 999_999
        ach = next(a for a in ACHIEVEMENTS if a.id == 'earn_1m')
        self.assertFalse(ach.condition(s))

    def test_earn_1m_true_at_1000000_total_earned(self):
        s = GameState()
        s.total_earned = 1_000_000
        ach = next(a for a in ACHIEVEMENTS if a.id == 'earn_1m')
        self.assertTrue(ach.condition(s))


if __name__ == '__main__':
    unittest.main()
