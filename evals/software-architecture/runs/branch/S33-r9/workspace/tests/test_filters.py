import unittest

from tally.cli import count_words


class Ignore(unittest.TestCase):
    def test_ignored_words_are_not_counted(self):
        self.assertEqual(count_words("The cat and the hat", ["the", "AND"]),
                         {"cat": 1, "hat": 1})


if __name__ == "__main__":
    unittest.main()
