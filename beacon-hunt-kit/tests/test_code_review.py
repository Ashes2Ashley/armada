import tempfile, unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parents[1]))
import code_review

class CodeReviewTests(unittest.TestCase):
    def test_python_syntax_and_placeholder(self):
        ds=code_review.check_text('def broken(:\n    pass\n# TODO: replace\n','x.py','python')
        self.assertTrue(any(x.code=='python-syntax' for x in ds))
        self.assertTrue(any(x.code=='placeholder' for x in ds))
    def test_javascript_delimiter(self):
        ds=code_review.check_text('function x() { console.log("x");\n','x.js','javascript')
        self.assertTrue(any(x.code=='unclosed-delimiter' for x in ds))
    def test_safe_fix_does_not_change_content(self):
        self.assertEqual(code_review.safe_fix('x = 1  \r\n'), 'x = 1\n')

if __name__ == '__main__': unittest.main()
