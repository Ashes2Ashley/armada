#!/usr/bin/env python3
"""Read-only recursive evidence parser.

Never imports, executes, evaluates, or launches input files. Extracts metadata,
hashes, bounded text, JSON structure summaries, and network/security indicators.
"""
from __future__ import annotations
import argparse, base64, csv, hashlib, json, re, sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

MAX_FILE = 50 * 1024 * 1024
TEXT_EXTS = {'.txt','.log','.json','.jsonl','.js','.mjs','.cjs','.env','.ini','.cfg','.conf','.yaml','.yml','.csv','.xml','.html','.htm','.rtf'}
SECRET_KEY = re.compile(r'(?i)(password|passwd|secret|token|api[_-]?key|private[_-]?key|authorization|cookie)')
URL_RE = re.compile(r'https?://[^\s"\'<>]+', re.I)
IP_RE = re.compile(r'(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?::\d{1,5})?(?![\d.])')
DOMAIN_RE = re.compile(r'(?<![@\w])(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}(?![\w])', re.I)
BEACON_RE = re.compile(r'(?i)\b(beacon(?:[-_ ]?interval)?|heartbeat|keepalive|check[-_ ]?in|c2|command[-_ ]and[-_ ]control|callback|implant|sleep|jitter|interval|ingress|egress)\b')
JWT_RE = re.compile(r'\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b')
BEARER_RE = re.compile(r'(?i)\bBearer\s+([A-Za-z0-9._~+/=-]{12,})')
KNOWN_TOKEN_RE = re.compile(r'\b(?:AKIA[0-9A-Z]{16}|ASIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9_]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|sk-[A-Za-z0-9]{20,})\b')
ASSIGNED_TOKEN_RE = re.compile(r'''(?ix)\b(api[_-]?key|access[_-]?token|refresh[_-]?token|session[_-]?id|auth(?:orization)?|cookie|secret)\b\s*[:=]\s*["']?([A-Za-z0-9._~+/=-]{12,})''')
EMAIL_RE = re.compile(r'\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b', re.I)
PHONE_RE = re.compile(r'(?<!\d)(?:\+?\d[\d .()\-]{7,}\d)(?!\d)')


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def redact(text: str) -> str:
    # Preserve keys and shape while preventing accidental secret disclosure.
    text = re.sub(r'(?is)(["\']?(?:password|passwd|secret|token|api[_-]?key|private[_-]?key|authorization|cookie)["\']?\s*:\s*)["\'][^"\']*["\']', r'\1"[REDACTED]"', text)
    return re.sub(r'(?im)^([^=:\n]{0,80}(?:password|passwd|secret|token|api[_-]?key|private[_-]?key|authorization|cookie)[^=:\n]*)(=|:)([^\n]*)$', r'\1\2[REDACTED]', text)


def extract_strings(data: bytes) -> str:
    # Printable strings from any file, including .exe/.dll, without execution.
    return '\n'.join(re.findall(rb'[ -~]{6,}', data[:MAX_FILE]).decode('utf-8','replace') if False else [x.decode('utf-8','replace') for x in re.findall(rb'[ -~]{6,}', data[:MAX_FILE])])


def parse_json(text: str):
    try:
        obj = json.loads(text)
    except Exception:
        return None
    def shape(x, depth=0):
        if depth > 5: return '…'
        if isinstance(x, dict): return {str(k): shape(v, depth+1) for k,v in list(x.items())[:100]}
        if isinstance(x, list): return {'type':'array','length':len(x),'sample':shape(x[0],depth+1) if x else None}
        return type(x).__name__
    return {'root_type': type(obj).__name__, 'shape': shape(obj)}


def _jwt_metadata(value: str) -> dict:
    """Return non-secret JWT metadata only; never return claims or token text."""
    result = {'segments': value.count('.') + 1}
    try:
        header = json.loads(base64.urlsafe_b64decode(value.split('.')[0] + '==='))
        result['header_keys'] = sorted(str(k) for k in header)[:30]
        result['alg'] = header.get('alg') if isinstance(header.get('alg'), str) else None
        result['typ'] = header.get('typ') if isinstance(header.get('typ'), str) else None
    except Exception:
        result['header_parse'] = 'failed'
    try:
        claims = json.loads(base64.urlsafe_b64decode(value.split('.')[1] + '==='))
        result['claim_keys'] = sorted(str(k) for k in claims)[:50]
        for key in ('exp', 'nbf', 'iat'):
            if isinstance(claims.get(key), (int, float)): result[key] = claims[key]
    except Exception:
        result['claims_parse'] = 'failed'
    return result


def _token_record(kind: str, value: str, path: str, line: int, extra=None, include_raw=False) -> dict:
    digest = hashlib.sha256(value.encode('utf-8', 'replace')).hexdigest()
    masked = value[:4] + '…' + value[-4:] if len(value) > 10 else '[REDACTED]'
    row = {'token_type': kind, 'path': path, 'line': line, 'sha256': digest, 'masked': masked}
    if include_raw: row['raw_value'] = value
    if extra: row['metadata'] = extra
    return row


def extract_sensitive_tokens(raw_text: str, path: str, include_raw=True) -> list[dict]:
    """Inventory candidate secrets/PII without emitting their raw values."""
    found = []
    for line_no, line in enumerate(raw_text.splitlines(), 1):
        for match in JWT_RE.finditer(line):
            found.append(_token_record('jwt', match.group(0), path, line_no, _jwt_metadata(match.group(0)), include_raw))
        for match in BEARER_RE.finditer(line):
            found.append(_token_record('bearer_token', match.group(1), path, line_no, include_raw=include_raw))
        for match in KNOWN_TOKEN_RE.finditer(line):
            found.append(_token_record('known_provider_token', match.group(0), path, line_no, include_raw=include_raw))
        for match in ASSIGNED_TOKEN_RE.finditer(line):
            found.append(_token_record(match.group(1).lower(), match.group(2), path, line_no, include_raw=include_raw))
        for match in EMAIL_RE.finditer(line):
            found.append(_token_record('pii_email', match.group(0), path, line_no, include_raw=include_raw))
        for match in PHONE_RE.finditer(line):
            found.append(_token_record('pii_phone', match.group(0), path, line_no, include_raw=include_raw))
    unique = {(x['token_type'], x['sha256'], x['path'], x['line']): x for x in found}
    return list(unique.values())


def parse_file(path: Path, root: Path, include_raw=True) -> dict:
    rel = str(path.relative_to(root)) if path.is_relative_to(root) else str(path)
    base = {'path': rel, 'name': path.name, 'extension': path.suffix.lower(), 'size': path.stat().st_size,
            'sha256': sha256(path), 'modified_utc': datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(),
            'read_status': 'ok'}
    try: data = path.read_bytes()[:MAX_FILE]
    except Exception as e:
        base.update(read_status='error', error=str(e)); return base
    raw_text = data.decode('utf-8','replace') if path.suffix.lower() in TEXT_EXTS else extract_strings(data)
    json_summary = parse_json(raw_text) if path.suffix.lower() == '.json' else None
    token_findings = extract_sensitive_tokens(raw_text, rel, include_raw=include_raw)
    text = redact(raw_text)
    base['text_bytes_sampled'] = len(data)
    base['urls'] = sorted(set(URL_RE.findall(text)))[:500]
    base['ipv4'] = sorted(set(IP_RE.findall(text)))[:500]
    base['domains'] = sorted(set(DOMAIN_RE.findall(text)))[:500]
    base['beacon_terms'] = sorted(set(x.group(0).lower() for x in BEACON_RE.finditer(text)))
    base['token_count'] = len(token_findings)
    base['token_types'] = sorted(set(x['token_type'] for x in token_findings))
    base['_token_findings'] = token_findings
    if json_summary: base['json'] = json_summary
    if path.suffix.lower() == '.env':
        base['env_keys'] = sorted(set(re.findall(r'(?m)^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=', text)))
        base['possible_secret_keys'] = [k for k in base['env_keys'] if SECRET_KEY.search(k)]
    # Keep only a bounded redacted excerpt for analyst context.
    base['excerpt'] = text[:1000]
    return base


def main():
    ap = argparse.ArgumentParser(description='Read-only recursive mixed-file evidence parser')
    ap.add_argument('input', type=Path)
    ap.add_argument('--out', type=Path, default=Path('parsed-output'))
    ap.add_argument('--all', action='store_true', help='include all regular files; default uses known extensions')
    ap.add_argument('--max-file-mb', type=int, default=50)
    args = ap.parse_args(); global MAX_FILE; MAX_FILE = args.max_file_mb * 1024 * 1024
    root = args.input.resolve(); out = args.out.resolve(); out.mkdir(parents=True, exist_ok=True)
    files = [root] if root.is_file() else [p for p in root.rglob('*') if p.is_file()]
    if not args.all: files = [p for p in files if p.suffix.lower() in TEXT_EXTS or p.suffix.lower() in {'.exe','.dll','.bin','.dat','.pdf'}]
    rows = []
    token_rows = []
    for p in sorted(files):
        try:
            row = parse_file(p, root if root.is_dir() else p.parent, include_raw=True)
            token_rows.extend(row.pop('_token_findings', []))
            rows.append(row)
        except (OSError, ValueError) as e: rows.append({'path':str(p), 'read_status':'error', 'error':str(e)})
    jsonl = out/'files.jsonl'
    with jsonl.open('w', encoding='utf-8') as f:
        for row in rows: f.write(json.dumps(row, ensure_ascii=False) + '\n')
    fields = ['path','name','extension','size','sha256','modified_utc','read_status','urls','ipv4','domains','beacon_terms','token_count','token_types','possible_secret_keys']
    with (out/'files.csv').open('w', newline='', encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for row in rows: w.writerow({k: json.dumps(row.get(k,[]), ensure_ascii=False) if isinstance(row.get(k),list) else row.get(k,'') for k in fields})
    token_jsonl = out/'tokens.jsonl'
    with token_jsonl.open('w', encoding='utf-8') as f:
        for row in token_rows: f.write(json.dumps(row, ensure_ascii=False) + '\n')
    token_fields = ['token_type','path','line','sha256','masked','raw_value','metadata']
    with (out/'tokens.csv').open('w', newline='', encoding='utf-8') as f:
        w=csv.DictWriter(f, fieldnames=token_fields); w.writeheader()
        for row in token_rows: w.writerow({k: json.dumps(row.get(k,{}), ensure_ascii=False) if isinstance(row.get(k),dict) else row.get(k,'') for k in token_fields})
    counts=Counter(r.get('extension','[none]') for r in rows)
    token_counts=Counter(r['token_type'] for r in token_rows)
    suspicious=[r for r in rows if r.get('beacon_terms') or r.get('urls') or r.get('ipv4')]
    summary={'generated_utc':datetime.now(timezone.utc).isoformat(),'input':str(root),'files_seen':len(rows),'extensions':counts,'indicator_bearing_files':len(suspicious),'token_findings':len(token_rows),'token_types':token_counts,'raw_values_included':True,'outputs':['files.jsonl','files.csv','tokens.jsonl','tokens.csv']}
    (out/'summary.json').write_text(json.dumps(summary, indent=2, default=dict)+'\n')
    print(json.dumps(summary, indent=2, default=dict))

if __name__ == '__main__': main()
