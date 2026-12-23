import unittest

from variants import (
    variant_a,
    variant_b,
    variant_c,
    variant_d
)


class TestVariants(unittest.TestCase):

    def test_equivalence(self):

        variants = [
            variant_a,
            variant_b,
            variant_c,
            variant_d
        ]

        for x in range(-1000, 1001):

            expected = 2 * x

            for function in variants:

                self.assertEqual(
                    function(x),
                    expected
                )


if __name__ == "__main__":
    unittest.main()