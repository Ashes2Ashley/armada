import json, tempfile, unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parents[1]))
import ops_prompt_generator
import env_locker

class OpsToolTests(unittest.TestCase):
    def test_exactly_fifty_structured_personas(self):
        self.assertEqual(len(ops_prompt_generator.PERSONAS), 50)
        record=ops_prompt_generator.prompt_for(1,*ops_prompt_generator.PERSONAS[0])
        self.assertIn('Scope', record['prompt'])
        self.assertIn('stop conditions', record['prompt'])
    def test_env_init_creates_template_without_printing_values(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'.env'; env_locker.init(p)
            self.assertTrue(p.exists()); self.assertTrue((Path(d)/'.env.example').exists())
            self.assertEqual(p.stat().st_mode & 0o777, 0o600)
            self.assertIn('OPENAI_API_KEY=', p.read_text())

if __name__ == '__main__': unittest.main()
