import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from state import (
    GameState, GENERATORS, UPGRADES, UpgradeDef,
    PRESTIGE_THRESHOLD, PRESTIGE_MULTIPLIER,
    _recalculate_multipliers, _recalculate_pps,
    prestige_bonus, prestige_reset,
)


class TestUpgradeDef(unittest.TestCase):
    def test_upgrade_def_is_frozen_dataclass(self):
        u = UPGRADES[0]
        with self.assertRaises((AttributeError, TypeError)):
            u.name = 'changed'

    def test_upgrades_tuple_has_four_entries(self):
        self.assertEqual(len(UPGRADES), 4)

    def test_upgrades_hotkeys_are_zxcv(self):
        hotkeys = [u.hotkey for u in UPGRADES]
        self.assertEqual(hotkeys, ['z', 'x', 'c', 'v'])

    def test_upgrade_hotkeys_no_conflict_with_game_keys(self):
        reserved = {'a', 's', 'd', 'q', ' '}
        for u in UPGRADES:
            self.assertNotIn(u.hotkey, reserved, f"Hotkey '{u.hotkey}' conflicts with game keys")

    def test_upgrade_hotkeys_are_distinct(self):
        hotkeys = [u.hotkey for u in UPGRADES]
        self.assertEqual(len(hotkeys), len(set(hotkeys)))

    def test_upgrade_kinds_are_valid(self):
        for u in UPGRADES:
            self.assertIn(u.kind, ('click', 'gen'), f"Invalid kind '{u.kind}' for upgrade '{u.name}'")

    def test_better_fingers_definition(self):
        u = UPGRADES[0]
        self.assertEqual(u.name, 'Better Fingers')
        self.assertEqual(u.hotkey, 'z')
        self.assertEqual(u.cost, 50)
        self.assertEqual(u.kind, 'click')
        self.assertAlmostEqual(u.factor, 2.0)

    def test_sharp_nails_definition(self):
        u = UPGRADES[1]
        self.assertEqual(u.name, 'Sharp Nails')
        self.assertEqual(u.hotkey, 'x')
        self.assertEqual(u.cost, 500)
        self.assertEqual(u.kind, 'click')
        self.assertAlmostEqual(u.factor, 2.0)

    def test_oiled_gears_definition(self):
        u = UPGRADES[2]
        self.assertEqual(u.name, 'Oiled Gears')
        self.assertEqual(u.hotkey, 'c')
        self.assertEqual(u.cost, 2000)
        self.assertEqual(u.kind, 'gen')
        self.assertAlmostEqual(u.factor, 2.0)

    def test_turbo_mode_definition(self):
        u = UPGRADES[3]
        self.assertEqual(u.name, 'Turbo Mode')
        self.assertEqual(u.hotkey, 'v')
        self.assertEqual(u.cost, 20000)
        self.assertEqual(u.kind, 'gen')
        self.assertAlmostEqual(u.factor, 2.0)


class TestGameStateDefaults(unittest.TestCase):
    def test_upgrades_bought_defaults_to_four_falses(self):
        s = GameState()
        self.assertEqual(s.upgrades_bought, [False, False, False, False])

    def test_upgrades_bought_not_shared_between_instances(self):
        s1 = GameState()
        s2 = GameState()
        s1.upgrades_bought[0] = True
        self.assertEqual(s2.upgrades_bought[0], False)

    def test_click_multiplier_defaults_to_one(self):
        self.assertEqual(GameState().click_multiplier, 1)

    def test_gen_multiplier_defaults_to_one(self):
        self.assertAlmostEqual(GameState().gen_multiplier, 1.0)

    def test_prestige_count_defaults_to_zero(self):
        self.assertEqual(GameState().prestige_count, 0)

    def test_total_earned_defaults_to_zero(self):
        self.assertEqual(GameState().total_earned, 0)


class TestRecalculateMultipliers(unittest.TestCase):
    def test_no_upgrades_gives_click_one_gen_one(self):
        s = GameState()
        _recalculate_multipliers(s)
        self.assertEqual(s.click_multiplier, 1)
        self.assertAlmostEqual(s.gen_multiplier, 1.0)

    def test_one_click_upgrade_doubles_click_multiplier(self):
        s = GameState()
        s.upgrades_bought[0] = True  # Better Fingers (click, factor=2.0)
        _recalculate_multipliers(s)
        self.assertEqual(s.click_multiplier, 2)
        self.assertAlmostEqual(s.gen_multiplier, 1.0)

    def test_two_click_upgrades_gives_click_four(self):
        s = GameState()
        s.upgrades_bought[0] = True  # Better Fingers (click, factor=2.0)
        s.upgrades_bought[1] = True  # Sharp Nails (click, factor=2.0)
        _recalculate_multipliers(s)
        self.assertEqual(s.click_multiplier, 4)
        self.assertAlmostEqual(s.gen_multiplier, 1.0)

    def test_one_gen_upgrade_doubles_gen_multiplier(self):
        s = GameState()
        s.upgrades_bought[2] = True  # Oiled Gears (gen, factor=2.0)
        _recalculate_multipliers(s)
        self.assertEqual(s.click_multiplier, 1)
        self.assertAlmostEqual(s.gen_multiplier, 2.0)

    def test_two_gen_upgrades_gives_gen_four(self):
        s = GameState()
        s.upgrades_bought[2] = True  # Oiled Gears (gen, factor=2.0)
        s.upgrades_bought[3] = True  # Turbo Mode (gen, factor=2.0)
        _recalculate_multipliers(s)
        self.assertEqual(s.click_multiplier, 1)
        self.assertAlmostEqual(s.gen_multiplier, 4.0)

    def test_all_four_upgrades_gives_click_four_gen_four(self):
        s = GameState()
        s.upgrades_bought = [True, True, True, True]
        _recalculate_multipliers(s)
        self.assertEqual(s.click_multiplier, 4)
        self.assertAlmostEqual(s.gen_multiplier, 4.0)

    def test_click_multiplier_is_int(self):
        s = GameState()
        s.upgrades_bought[0] = True
        _recalculate_multipliers(s)
        self.assertIsInstance(s.click_multiplier, int)


class TestRecalculatePps(unittest.TestCase):
    def test_one_cursor_no_multiplier_no_prestige(self):
        s = GameState()
        s.owned[0] = 1  # Cursor pps=0.1
        _recalculate_pps(s)
        self.assertAlmostEqual(s.pts_per_sec, 0.1, places=5)

    def test_one_cursor_gen_multiplier_two_no_prestige(self):
        s = GameState()
        s.owned[0] = 1
        s.gen_multiplier = 2.0
        _recalculate_pps(s)
        self.assertAlmostEqual(s.pts_per_sec, 0.2, places=5)

    def test_one_cursor_no_multiplier_prestige_one(self):
        s = GameState()
        s.owned[0] = 1
        s.prestige_count = 1
        _recalculate_pps(s)
        # 0.1 * 1.0 * 1.5^1 = 0.15
        self.assertAlmostEqual(s.pts_per_sec, 0.15, places=5)

    def test_all_zeros_gives_zero_pps(self):
        s = GameState()
        _recalculate_pps(s)
        self.assertAlmostEqual(s.pts_per_sec, 0.0)

    def test_gen_multiplier_and_prestige_both_applied(self):
        s = GameState()
        s.owned[0] = 1  # Cursor pps=0.1
        s.gen_multiplier = 2.0
        s.prestige_count = 1
        _recalculate_pps(s)
        # 0.1 * 2.0 * 1.5 = 0.3
        self.assertAlmostEqual(s.pts_per_sec, 0.3, places=5)


class TestPrestigeBonus(unittest.TestCase):
    def test_prestige_bonus_at_zero(self):
        self.assertAlmostEqual(prestige_bonus(0), 1.0)

    def test_prestige_bonus_at_one(self):
        self.assertAlmostEqual(prestige_bonus(1), 1.5)

    def test_prestige_bonus_at_two(self):
        self.assertAlmostEqual(prestige_bonus(2), 2.25)


class TestPrestige(unittest.TestCase):
    def test_prestige_reset_increments_prestige_count(self):
        s = GameState()
        prestige_reset(s)
        self.assertEqual(s.prestige_count, 1)

    def test_prestige_reset_twice_gives_prestige_count_two(self):
        s = GameState()
        prestige_reset(s)
        prestige_reset(s)
        self.assertEqual(s.prestige_count, 2)

    def test_prestige_reset_zeroes_points(self):
        s = GameState()
        s.points = 5_000_000
        prestige_reset(s)
        self.assertEqual(s.points, 0)

    def test_prestige_reset_zeroes_total_earned(self):
        s = GameState()
        s.total_earned = 1_500_000
        prestige_reset(s)
        self.assertEqual(s.total_earned, 0)

    def test_prestige_reset_zeroes_owned(self):
        from state import GENERATORS
        s = GameState()
        s.owned = [3, 2, 1, 0, 0]
        prestige_reset(s)
        self.assertEqual(s.owned, [0] * len(GENERATORS))

    def test_prestige_reset_resets_upgrades_bought(self):
        s = GameState()
        s.upgrades_bought = [True, True, False, False]
        prestige_reset(s)
        self.assertEqual(s.upgrades_bought, [False, False, False, False])

    def test_prestige_reset_resets_click_multiplier(self):
        s = GameState()
        s.click_multiplier = 4
        prestige_reset(s)
        self.assertEqual(s.click_multiplier, 1)

    def test_prestige_reset_resets_gen_multiplier(self):
        s = GameState()
        s.gen_multiplier = 4.0
        prestige_reset(s)
        self.assertAlmostEqual(s.gen_multiplier, 1.0)

    def test_prestige_reset_resets_pts_per_sec_to_zero(self):
        s = GameState()
        s.owned[0] = 5
        _recalculate_pps(s)
        prestige_reset(s)
        self.assertAlmostEqual(s.pts_per_sec, 0.0)

    def test_prestige_reset_clears_status_msg(self):
        s = GameState()
        s.status_msg = 'Generator purchased!'
        prestige_reset(s)
        self.assertEqual(s.status_msg, '')

    def test_prestige_reset_zeroes_status_timer(self):
        s = GameState()
        s.status_timer = 15
        prestige_reset(s)
        self.assertEqual(s.status_timer, 0)

    def test_prestige_reset_does_not_reset_prestige_count(self):
        s = GameState()
        prestige_reset(s)
        self.assertEqual(s.prestige_count, 1)  # was incremented, not reset


class TestConstants(unittest.TestCase):
    def test_prestige_threshold_is_one_million(self):
        self.assertEqual(PRESTIGE_THRESHOLD, 1_000_000)

    def test_prestige_multiplier_is_one_point_five(self):
        self.assertAlmostEqual(PRESTIGE_MULTIPLIER, 1.5)


if __name__ == '__main__':
    unittest.main()
