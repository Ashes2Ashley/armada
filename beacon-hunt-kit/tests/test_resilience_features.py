import tempfile, unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parents[1]))
import resilience_features

class ResilienceTests(unittest.TestCase):
    def test_exactly_one_hundred_features(self):
        self.assertEqual(len(resilience_features.FEATURES), 100)
        self.assertEqual(len({f['id'] for f in resilience_features.FEATURES}), 100)
        for feature in resilience_features.FEATURES:
            self.assertTrue(feature['purpose'])
            self.assertTrue(feature['evidence'])
            self.assertTrue(feature['rollback'])
    def test_plan_and_category(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/'plan.md'
            selected=[f for f in resilience_features.FEATURES if f['category']=='recovery']
            out.write_text(resilience_features.plan(selected))
            self.assertEqual(len(selected), 10)
            self.assertIn('Incident-command drill', out.read_text())

if __name__ == '__main__': unittest.main()
