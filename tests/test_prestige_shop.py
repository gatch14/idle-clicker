import unittest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dataclasses import FrozenInstanceError
from state import (
    PrestigeUpgradeDef, PRESTIGE_SHOP,
    GENERATORS, GameState, PRESTIGE_THRESHOLD,
    UPGRADES,
    _recalculate_multipliers,
    prestige_reset,
    effective_prestige_threshold,
)


class TestPrestigeUpgradeDef(unittest.TestCase):
    def test_prestige_shop_has_three_entries(self):
        self.assertEqual(len(PRESTIGE_SHOP), 3)

    def test_prestige_shop_hotkeys_are_123(self):
        hotkeys = [p.hotkey for p in PRESTIGE_SHOP]
        self.assertEqual(hotkeys, ['1', '2', '3'])

    def test_prestige_shop_hotkeys_are_distinct(self):
        hotkeys = [p.hotkey for p in PRESTIGE_SHOP]
        self.assertEqual(len(set(hotkeys)), len(hotkeys))

    def test_iron_will_is_click_kind(self):
        p = PRESTIGE_SHOP[0]
        self.assertEqual(p.kind, 'click')
        self.assertEqual(p.cost, 1)
        self.assertAlmostEqual(p.factor, 2.0)

    def test_streamlined_is_gen_kind(self):
        p = PRESTIGE_SHOP[1]
        self.assertEqual(p.kind, 'gen')
        self.assertEqual(p.cost, 2)
        self.assertAlmostEqual(p.factor, 1.5)

    def test_experienced_is_threshold_kind(self):
        p = PRESTIGE_SHOP[2]
        self.assertEqual(p.kind, 'threshold')
        self.assertEqual(p.cost, 3)
        self.assertAlmostEqual(p.factor, 0.75)

    def test_prestige_upgrade_def_is_frozen(self):
        p = PRESTIGE_SHOP[0]
        with self.assertRaises((FrozenInstanceError, AttributeError, TypeError)):
            p.name = 'changed'


class TestGameStatePhase6Fields(unittest.TestCase):
    def test_pp_balance_defaults_to_zero(self):
        self.assertEqual(GameState().pp_balance, 0)

    def test_prestige_shop_bought_defaults_false_list(self):
        self.assertEqual(GameState().prestige_shop_bought, [False, False, False])

    def test_prestige_shop_bought_length_matches_shop(self):
        self.assertEqual(len(GameState().prestige_shop_bought), len(PRESTIGE_SHOP))

    def test_owned_defaults_to_five_zeros(self):
        self.assertEqual(GameState().owned, [0, 0, 0, 0, 0])

    def test_owned_length_matches_generators(self):
        self.assertEqual(len(GameState().owned), len(GENERATORS))

    def test_pp_balance_not_shared_between_instances(self):
        s1 = GameState()
        s2 = GameState()
        s1.pp_balance = 5
        self.assertEqual(s2.pp_balance, 0)


class TestPrestigeReset(unittest.TestCase):
    def test_prestige_reset_awards_one_pp(self):
        s = GameState()
        self.assertEqual(s.pp_balance, 0)
        prestige_reset(s)
        self.assertEqual(s.pp_balance, 1)

    def test_prestige_reset_does_not_zero_pp_balance(self):
        s = GameState()
        prestige_reset(s)
        prestige_reset(s)
        prestige_reset(s)
        self.assertEqual(s.pp_balance, 3)

    def test_prestige_reset_does_not_zero_prestige_shop_bought(self):
        s = GameState()
        s.prestige_shop_bought[0] = True
        prestige_reset(s)
        self.assertTrue(s.prestige_shop_bought[0])

    def test_prestige_reset_zeros_points(self):
        s = GameState()
        s.points = 5_000_000
        prestige_reset(s)
        self.assertEqual(s.points, 0)

    def test_prestige_reset_zeros_owned(self):
        s = GameState()
        s.owned = [3, 2, 1, 1, 1]
        prestige_reset(s)
        self.assertEqual(s.owned, [0] * len(GENERATORS))


class TestRecalculateMultipliers(unittest.TestCase):
    def test_shop_click_upgrade_doubles_click_multiplier(self):
        s = GameState()
        s.prestige_shop_bought[0] = True   # Iron Will (click, factor=2.0)
        _recalculate_multipliers(s)
        self.assertEqual(s.click_multiplier, 2)

    def test_shop_gen_upgrade_applies_gen_multiplier(self):
        s = GameState()
        s.prestige_shop_bought[1] = True   # Streamlined (gen, factor=1.5)
        _recalculate_multipliers(s)
        self.assertAlmostEqual(s.gen_multiplier, 1.5)

    def test_shop_and_upgrade_click_stack(self):
        # Better Fingers (click, x2) + Iron Will (click, x2) = x4
        s = GameState()
        s.upgrades_bought[0] = True         # Better Fingers (click, factor=2.0)
        s.prestige_shop_bought[0] = True    # Iron Will (click, factor=2.0)
        _recalculate_multipliers(s)
        self.assertEqual(s.click_multiplier, 4)

    def test_unowned_shop_item_not_applied(self):
        s = GameState()
        _recalculate_multipliers(s)
        self.assertEqual(s.click_multiplier, 1)


class TestEffectivePrestigeThreshold(unittest.TestCase):
    def test_without_experienced_returns_threshold(self):
        s = GameState()
        self.assertEqual(effective_prestige_threshold(s), 1_000_000)

    def test_with_experienced_reduces_threshold(self):
        s = GameState()
        s.prestige_shop_bought[2] = True   # Experienced (threshold, factor=0.75)
        self.assertEqual(effective_prestige_threshold(s), 750_000)

    def test_result_is_always_int(self):
        s = GameState()
        self.assertIsInstance(effective_prestige_threshold(s), int)


class TestNewGenerators(unittest.TestCase):
    def test_generators_has_five_entries(self):
        self.assertEqual(len(GENERATORS), 5)

    def test_mine_generator_exists(self):
        mine = GENERATORS[3]
        self.assertEqual(mine.name, 'Mine')
        self.assertEqual(mine.hotkey, 'e')
        self.assertEqual(mine.base_cost, 12000)
        self.assertAlmostEqual(mine.pps, 47.0)

    def test_laboratory_generator_exists(self):
        lab = GENERATORS[4]
        self.assertEqual(lab.name, 'Laboratory')
        self.assertEqual(lab.hotkey, 'f')
        self.assertEqual(lab.base_cost, 130000)
        self.assertAlmostEqual(lab.pps, 260.0)


if __name__ == '__main__':
    unittest.main()
