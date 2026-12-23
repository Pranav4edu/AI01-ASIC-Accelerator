import random
import unittest
from golden import dot16


class GoldenTests(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(dot16([3, -2, 4, 1] + [0] * 12,
                               [2, 5, -1, 3] + [0] * 12), -5)
        self.assertEqual(dot16([0] * 16, [-128] * 16), 0)

    def test_extrema(self):
        self.assertEqual(dot16([-128] * 16, [-128] * 16), 262144)
        self.assertEqual(dot16([-128] * 16, [127] * 16), -260096)
        self.assertEqual(dot16([127] * 16, [127] * 16), 258064)

    def test_all_operand_pairs(self):
        # Exhaustive check of every signed 8-bit multiplier input pair.
        for a in range(-128, 128):
            for b in range(-128, 128):
                self.assertEqual(dot16([a] + [0] * 15, [b] + [0] * 15), a * b)

    def test_random_vectors(self):
        rng = random.Random(42)
        for _ in range(1000):
            q = [rng.randrange(-128, 128) for _ in range(16)]
            k = [rng.randrange(-128, 128) for _ in range(16)]
            self.assertEqual(dot16(q, k), dot16(k, q))
            self.assertTrue(-260096 <= dot16(q, k) <= 262144)

    def test_invalid_inputs(self):
        for q in ([0] * 15, [128] * 16, [-129] * 16, [1.0] * 16):
            with self.assertRaises(ValueError):
                dot16(q, [0] * 16)


if __name__ == "__main__":
    unittest.main()
