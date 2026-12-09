import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parents[1]))
import web_assessment_features


class WebAssessmentFeatureTests(unittest.TestCase):
    def test_exactly_one_hundred_features(self):
        self.assertEqual(len(web_assessment_features.FEATURES), 100)
        self.assertEqual(len({feature['id'] for feature in web_assessment_features.FEATURES}), 100)
        self.assertEqual(len(web_assessment_features.GROUPS), 10)
        for feature in web_assessment_features.FEATURES:
            self.assertTrue(feature['purpose'])
            self.assertTrue(feature['evidence'])
            self.assertTrue(feature['rollback'])

    def test_plan_contains_safety_boundaries_and_category_filter(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'plan.md'
            selected = [feature for feature in web_assessment_features.FEATURES if feature['category'] == 'identity']
            output.write_text(web_assessment_features.plan(selected), encoding='utf-8')
            text = output.read_text(encoding='utf-8')
            self.assertEqual(len(selected), 10)
            self.assertIn('Session-expiry validation', text)
            self.assertIn('Do not use this plan to deliver exploit payloads', text)
            self.assertIn('Request budget:', text)


if __name__ == '__main__':
    unittest.main()
