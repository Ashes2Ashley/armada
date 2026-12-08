import json, tempfile, unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parents[1]))
import parse_evidence

class ParserTests(unittest.TestCase):
    def test_json_and_secret_redaction(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); (root/'a.json').write_text(json.dumps({'token':'do-not-print','items':[1,2]}))
            row=parse_evidence.parse_file(root/'a.json', root)
            self.assertEqual(row['json']['root_type'], 'dict')
            self.assertNotIn('do-not-print', row['excerpt'])
    def test_binary_strings_are_not_executed(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); p=root/'x.exe'; p.write_bytes(b'MZ\x00https://example.invalid beacon_interval=300\x00')
            row=parse_evidence.parse_file(p, root)
            self.assertIn('https://example.invalid', row['urls'])
            self.assertIn('beacon_interval', row['beacon_terms'])

    def test_tokens_are_separated_and_masked(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            jwt='eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjMiLCJleHAiOjIwMDAwMDAwMDB9.signaturevalue123456'
            p=root/'tokens.txt'; p.write_text(f'Authorization: Bearer {jwt}\nAPI_KEY=abcdefghijklmnop\n')
            tokens=parse_evidence.extract_sensitive_tokens(p.read_text(), 'tokens.txt')
            kinds={x['token_type'] for x in tokens}
            self.assertIn('jwt', kinds)
            self.assertIn('bearer_token', kinds)
            self.assertIn('api_key', kinds)
            self.assertTrue(any(x.get('raw_value') == jwt for x in tokens))
            self.assertTrue(any(x.get('raw_value') == 'abcdefghijklmnop' for x in tokens))

if __name__ == '__main__': unittest.main()
