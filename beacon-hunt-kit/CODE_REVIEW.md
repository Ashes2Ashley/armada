# Syntax and placeholder review

Use the GUI button **Syntax / placeholders** or run the module directly:

```bash
python3 code_review.py /path/to/scripts --report code-review.json --fixed-dir fixed-source
```

Supported language modes include Python 3, JavaScript/TypeScript, CSS/SCSS/LESS, JSON, HTML/XML, YAML, shell, SQL, and text placeholder scanning.

Checks include:

- Python syntax through `ast.parse` without executing code.
- JSON syntax through `json.loads` without importing data.
- Lightweight delimiter/string/comment checks for JavaScript, CSS, and HTML.
- Placeholder markers such as `TODO`, `FIXME`, `TBD`, `CHANGE_ME`, `YOUR_API_KEY`, `INSERT_HERE`, `XXX`, `example.com`, and `lorem ipsum`.
- Unfilled secret-like settings such as `API_KEY=YOUR_KEY` or `password: changeme`.
- Line and column locations with short source excerpts.

The optional fixer is intentionally conservative. It only normalizes line endings, removes trailing spaces/tabs, and ensures a final newline. It does not invent code, change business logic, rewrite placeholders, or attempt risky automatic syntax repair. Fixed files are written to a separate directory and originals are untouched.
