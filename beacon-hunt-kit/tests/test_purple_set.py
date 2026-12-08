import tempfile, unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parents[1]))
import purple_set_kit

class PurpleSetTests(unittest.TestCase):
    def test_case_and_note(self):
        with tempfile.TemporaryDirectory() as d:
            purple_set_kit.init_case(d,'case-001','phishing-simulation')
            case=Path(d)/'case-001'
            self.assertTrue((case/'engagement.md').exists())
            purple_set_kit.add_note(case,'Training link was inert.','observation')
            self.assertIn('Training link was inert.',(case/'notes.md').read_text())
            self.assertFalse(json_marker(case/'scenario.json'))

def json_marker(path):
    return 'live_action_enabled": true' in path.read_text()

if __name__ == '__main__': unittest.main()
