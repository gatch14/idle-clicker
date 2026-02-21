import unittest
from state import GameState, GENERATORS, generator_cost, _recalculate_pps, GeneratorDef

class TestGeneratorCost(unittest.TestCase):
    def setUp(self):
        self.cursor  = GENERATORS[0]  # base_cost=10, pps=0.1
        self.granny  = GENERATORS[1]  # base_cost=100, pps=0.5
        self.factory = GENERATORS[2]  # base_cost=1100, pps=4.0

    def test_cost_at_zero_owned_returns_base_cost(self):
        self.assertEqual(generator_cost(self.cursor, 0), 10)
        self.assertEqual(generator_cost(self.granny, 0), 100)
        self.assertEqual(generator_cost(self.factory, 0), 1100)

    def test_cost_at_one_owned(self):
        # int(10 * 1.15^1) = int(11.5) = 11
        self.assertEqual(generator_cost(self.cursor, 1), 11)

    def test_cost_at_five_owned(self):
        # int(10 * 1.15^5) = int(20.11) = 20
        self.assertEqual(generator_cost(self.cursor, 5), 20)

    def test_cost_at_ten_owned(self):
        # int(10 * 1.15^10) = int(40.45) = 40
        self.assertEqual(generator_cost(self.cursor, 10), 40)

    def test_cost_is_always_int(self):
        self.assertIsInstance(generator_cost(self.cursor, 3), int)

    def test_generators_tuple_has_three_entries(self):
        self.assertEqual(len(GENERATORS), 5)

    def test_generators_hotkeys_are_distinct(self):
        hotkeys = [g.hotkey for g in GENERATORS]
        self.assertEqual(len(hotkeys), len(set(hotkeys)))

    def test_generators_hotkeys_are_asd(self):
        hotkeys = [g.hotkey for g in GENERATORS]
        self.assertEqual(hotkeys, ['a', 's', 'd', 'e', 'f'])

class TestGameStateDefaults(unittest.TestCase):
    def test_owned_defaults_to_three_zeros(self):
        s = GameState()
        self.assertEqual(s.owned, [0, 0, 0, 0, 0])

    def test_owned_not_shared_between_instances(self):
        s1 = GameState()
        s2 = GameState()
        s1.owned[0] = 5
        self.assertEqual(s2.owned[0], 0)

    def test_status_msg_defaults_to_empty(self):
        self.assertEqual(GameState().status_msg, '')

    def test_status_timer_defaults_to_zero(self):
        self.assertEqual(GameState().status_timer, 0)

class TestRecalculatePps(unittest.TestCase):
    def test_all_zeros_gives_zero_pps(self):
        s = GameState()
        _recalculate_pps(s)
        self.assertAlmostEqual(s.pts_per_sec, 0.0)

    def test_one_cursor_gives_point_one_pps(self):
        s = GameState()
        s.owned[0] = 1
        _recalculate_pps(s)
        self.assertAlmostEqual(s.pts_per_sec, 0.1)

    def test_mixed_owned_sums_correctly(self):
        s = GameState()
        s.owned = [2, 3, 1]
        _recalculate_pps(s)
        # 2*0.1 + 3*0.5 + 1*4.0 = 0.2 + 1.5 + 4.0 = 5.7
        self.assertAlmostEqual(s.pts_per_sec, 5.7, places=5)

if __name__ == '__main__':
    unittest.main()
