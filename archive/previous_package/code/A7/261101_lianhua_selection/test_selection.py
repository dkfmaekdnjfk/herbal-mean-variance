"""Tests for train/test separation and the meaning of selection outcomes."""
import unittest
import numpy as np
from selection import partitions, assess_split, train_select


class TestSelection(unittest.TestCase):
    def test_complementary_partitions_are_balanced_and_unique(self):
        splits = partitions(40, 1000, 20261101)
        self.assertEqual(len({a for a, b in splits}), 1000)
        counts = np.zeros((2, 40), int)
        for a, b in splits:
            self.assertEqual(set(a) & set(b), set())
            self.assertEqual(set(a) | set(b), set(range(40)))
            for train, test in [(a, b), (b, a)]:
                counts[0, list(train)] += 1
                counts[1, list(test)] += 1
        np.testing.assert_array_equal(counts, np.full((2, 40), 1000))

    def test_held_out_response_cannot_change_selection_or_coefficients(self):
        rng = np.random.default_rng(4)
        x = rng.normal(size=(40, 7))
        y = x[:, 0] + x[:, 1] + rng.normal(size=40)
        first = assess_split(x[:20], y[:20], x[20:], y[20:], 1, [2, 5])
        second = assess_split(x[:20], y[:20], x[20:], 100*y[20:] + 7, 1, [2, 5])
        self.assertEqual(first[0]['selected_pair_index'], second[0]['selected_pair_index'])
        self.assertEqual(first[0]['selected_test_term'], second[0]['selected_test_term'])
        np.testing.assert_array_equal(first[1]['beta'], second[1]['beta'])
        self.assertNotEqual(first[0]['test_SSE'], second[0]['test_SSE'])

    def test_constant_response_does_not_force_a_negative_candidate(self):
        x = np.random.default_rng(5).normal(size=(20, 7))
        _, _, terms, selected = train_select(x, np.zeros(20), 1)
        self.assertIsNone(selected)
        np.testing.assert_array_equal(terms, np.zeros(21))


if __name__ == '__main__':
    unittest.main()
