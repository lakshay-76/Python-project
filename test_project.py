import unittest
from main import calculate_match_score

class MatchingTests(unittest.TestCase):
    def setUp(self):
        self.lost = {
            "category": "Electronics",
            "location": "Library",
            "description": "black wireless headphones"
        }

    def test_all_rules_match(self):
        found = {
            "category": "electronics",
            "location": "library",
            "description": "black headphones found"
        }
        self.assertEqual(calculate_match_score(self.lost, found),
                         (7, "Possible match found"))

    def test_category_and_location_only(self):
        found = {
            "category": "Electronics",
            "location": "Library",
            "description": "silver device"
        }
        self.assertEqual(calculate_match_score(self.lost, found),
                         (4, "No strong match"))

    def test_description_match_reaches_threshold(self):
        found = {
            "category": "Books",
            "location": "Cafeteria",
            "description": "black headphones"
        }
        self.assertEqual(calculate_match_score(self.lost, found),
                         (3, "No strong match"))

    def test_no_match(self):
        found = {
            "category": "Books",
            "location": "Auditorium",
            "description": "blue notebook"
        }
        self.assertEqual(calculate_match_score(self.lost, found),
                         (0, "No strong match"))

if __name__ == "__main__":
    unittest.main(verbosity=2)
