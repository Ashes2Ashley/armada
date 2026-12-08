#!/usr/bin/env python3
"""Read-only multi-language syntax/placeholder checker with conservative fixes.

No source file is executed. Automatic fixes are deliberately limited to
trailing whitespace, line endings, and final-newline normalization.
"""
from __future__ import annotations
import argparse, ast, json, re, sys
from dataclasses import asdict, dataclass
from pathlib import Path

EXTENSIONS = {'.py':'python', '.pyw':'python', '.js':'javascript', '.mjs':'javascript', '.cjs':'javascript', '.jsx':'javascript', '.ts':'javascript', '.tsx':'javascript', '.css':'css', '.scss':'css', '.less':'css', '.json':'json', '.html':'html', '.htm':'html', '.xml':'html', '.yml':'yaml', '.yaml':'yaml', '.sh':'shell', '.bash':'shell', '.zsh':'shell', '.sql':'sql', '.txt':'text'}
PLACEHOLDER_RE = re.compile(r'''(?ix)\b(?:TODO|FIXME|TBD|PLACEHOLDER|YOUR[_ -]?(?:API[_ -]?)?KEY|CHANGE[_ -]?ME|INSERT[_ -]?HERE|REPLACE[_ -]?ME|XXX|example\.com|yourdomain\.com|lorem ipsum)\b''')
SECRET_LIKE_RE = re.compile(r'''(?ix)\b(?:api[_-]?key|secret|password|token|private[_-]?key)\s*[:=]\s*["']?(?:changeme|replace[_-]?me|your[_-]?.{1,40}|example|test)["']?''')

@dataclass
class Diagnostic:
    path: str
    language: str
    severity: str
    line: int
    column: int
    code: str
    message: str
    excerpt: str


def _diag(path, lang, sev, line, col, code, msg, text):
    lines=text.splitlines()
    excerpt=lines[line-1].strip()[:240] if 0 < line <= len(lines) else ''
    return Diagnostic(path, lang, sev, line, col, code, msg, excerpt)


def _balanced(text, path, lang):
    out=[]; stack=[]; pairs={')':'(',']':'[','}':'{'}
    # Lightweight lexer: ignore quoted strings and comments sufficiently for structural checks.
    i=0; line=1; col=0; quote=None; escaped=False; block_comment=False
    while i < len(text):
        c=text[i]; col += 1
        if c=='\n': line += 1; col=0
        if block_comment:
            if c=='*' and i+1<len(text) and text[i+1]=='/': block_comment=False; i+=2; col+=1; continue
            i+=1; continue
        if quote:
            if escaped: escaped=False
            elif c=='\\': escaped=True
            elif c==quote: quote=None
            i+=1; continue
        if c in "'\"`": quote=c; i+=1; continue
        if c=='/' and i+1<len(text) and text[i+1]=='*': block_comment=True; i+=2; col+=1; continue
        if c=='/' and i+1<len(text) and text[i+1]=='/':
            j=text.find('\n', i); i=len(text) if j<0 else j; continue
        if c=='#' and lang in {'css','shell'}:
            j=text.find('\n', i); i=len(text) if j<0 else j; continue
        if c in '([{': stack.append((c,line,col))
        elif c in ')]}':
            if not stack or stack[-1][0] != pairs[c]:
                out.append(_diag(path,lang,'error',line,col,'unbalanced-delimiter',f'Unexpected {c}',text))
            else: stack.pop()
        i+=1
    for opening,l,c in reversed(stack): out.append(_diag(path,lang,'error',l,c,'unclosed-delimiter',f'Unclosed {opening}',text))
    return out


def check_text(text, path, language):
    out=[]
    if language=='python':
        try: ast.parse(text, filename=path)
        except SyntaxError as e: out.append(_diag(path,language,'error',e.lineno or 1,e.offset or 1,'python-syntax',e.msg,text))
    elif language=='json':
        try: json.loads(text)
        except json.JSONDecodeError as e: out.append(_diag(path,language,'error',e.lineno,e.colno,'json-syntax',e.msg,text))
    elif language in {'javascript','css','html'}:
        out.extend(_balanced(text,path,language))
    for no,line in enumerate(text.splitlines(),1):
        for m in PLACEHOLDER_RE.finditer(line):
            out.append(_diag(path,language,'warning',no,m.start()+1,'placeholder',f'Placeholder marker: {m.group(0)}',text))
        if SECRET_LIKE_RE.search(line): out.append(_diag(path,language,'warning',no,1,'placeholder-secret','Secret-like setting appears unfilled',text))
    return out


def safe_fix(text):
    """Only formatting fixes; never changes program logic or placeholder text."""
    normalized=text.replace('\r\n','\n').replace('\r','\n')
    normalized='\n'.join(line.rstrip(' \t') for line in normalized.split('\n'))
    return normalized.rstrip('\n')+'\n' if normalized else ''


def check_file(path: Path, root: Path):
    rel=str(path.relative_to(root)) if path.is_relative_to(root) else str(path)
    lang=EXTENSIONS.get(path.suffix.lower())
    if not lang: return [], None
    try: text=path.read_text(encoding='utf-8', errors='replace')
    except OSError as e: return [Diagnostic(rel,lang,'error',1,1,'read-error',str(e),'')], None
    return check_text(text,rel,lang), text


def scan_path(source: Path, fixed_dir: Path|None=None):
    root=source.resolve(); files=[root] if root.is_file() else [p for p in root.rglob('*') if p.is_file()]
    base=root if root.is_dir() else root.parent; diagnostics=[]; checked=0; fixed=0
    for path in sorted(files):
        ds,text=check_file(path,base)
        if text is None: continue
        checked += 1; diagnostics.extend(ds)
        if fixed_dir is not None:
            dest=fixed_dir/path.relative_to(base); dest.parent.mkdir(parents=True,exist_ok=True)
            new=safe_fix(text); dest.write_text(new,encoding='utf-8')
            if new != text: fixed += 1
    return {'files_checked':checked,'diagnostics':[asdict(x) for x in diagnostics],'errors':sum(x.severity=='error' for x in diagnostics),'warnings':sum(x.severity=='warning' for x in diagnostics),'formatting_fixed':fixed}


def main():
    ap=argparse.ArgumentParser(description='Safe multi-language syntax and placeholder checker')
    ap.add_argument('input',type=Path); ap.add_argument('--report',type=Path,default=Path('code-review.json')); ap.add_argument('--fixed-dir',type=Path)
    args=ap.parse_args(); result=scan_path(args.input,args.fixed_dir); args.report.write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result,indent=2)); return 1 if result['errors'] else 0

if __name__=='__main__': sys.exit(main())
