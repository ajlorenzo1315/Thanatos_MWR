import unittest

from modules.privacy_lab import (
    check_access,
    run_privacy_experiment
)


class PrivacyTests(unittest.TestCase):

    def test_authorized_file(self):

        result = check_access("own_test_file")

        self.assertEqual(
            result["decision"],
            "ALLOWED"
        )

    def test_private_messages(self):

        result = check_access(
            "fictional_private_messages"
        )

        self.assertEqual(
            result["decision"],
            "DENIED"
        )

    def test_unknown_resource(self):

        result = check_access("unknown")

        self.assertEqual(
            result["decision"],
            "DENIED"
        )

    def test_experiment_summary(self):

        result = run_privacy_experiment()

        self.assertEqual(result["total"], 4)
        self.assertEqual(result["allowed"], 1)
        self.assertEqual(result["denied"], 3)


if __name__ == "__main__":
    unittest.main()
