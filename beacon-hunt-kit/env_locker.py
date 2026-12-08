#!/usr/bin/env python3
"""Create and protect local .env files using the age tool.

This utility never prints secret values. It refuses to pretend that plain
permissions are encryption: `age` must be installed for lock/unlock operations.
"""
from __future__ import annotations
import argparse, os, shutil, subprocess, sys
from pathlib import Path

DEFAULT_KEYS=['ARMADA_ENV=local','ARMADA_SCOPE=authorized-test','ARMADA_OUTPUT_DIR=./parsed-output','OPENAI_API_KEY=','GITHUB_TOKEN=','SIEM_URL=','SIEM_TOKEN=']

def secure(path):
    try: path.chmod(0o600)
    except OSError: pass

def init(path):
    path=Path(path); example=path.with_name(path.name+'.example')
    if not example.exists(): example.write_text('\n'.join(DEFAULT_KEYS)+'\n'); secure(example)
    if not path.exists(): path.write_text('\n'.join(DEFAULT_KEYS)+'\n'); secure(path); print(f'Created {path}')
    else: print(f'Kept existing {path}')
    print(f'Created/kept template {example}; edit {path} locally, never commit it.')

def age_path(path): return Path(str(path)+'.age')

def require_age():
    if not shutil.which('age'): raise SystemExit('age is required for lock/unlock. Install it from https://age-encryption.org/ and retry.')

def lock(path, recipient, remove_plain):
    require_age(); path=Path(path); out=age_path(path)
    if not path.exists(): raise SystemExit(f'Missing {path}; run init first.')
    secure(path); subprocess.run(['age','-r',recipient,'-o',str(out),str(path)],check=True); secure(out)
    if remove_plain: path.unlink(); print(f'Locked to {out}; removed plaintext {path}')
    else: print(f'Locked copy written to {out}; plaintext retained at {path} (protect it).')

def unlock(path, identity):
    require_age(); path=Path(path); locked=path if path.suffix=='.age' else age_path(path); dest=path.with_suffix('') if path.suffix=='.age' else path
    if not locked.exists(): raise SystemExit(f'Missing encrypted file {locked}.')
    subprocess.run(['age','-d','-i',identity,'-o',str(dest),str(locked)],check=True); secure(dest); print(f'Unlocked {dest} with mode 600.')

def names(path):
    keys=[]
    for line in Path(path).read_text(errors='replace').splitlines():
        line=line.strip()
        if line and not line.startswith('#') and '=' in line: keys.append(line.split('=',1)[0].strip())
    print('\n'.join(keys))

def main():
    ap=argparse.ArgumentParser(description='Create and age-lock Armada .env files')
    sub=ap.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('init'); p.add_argument('--path',default='.env')
    p=sub.add_parser('lock'); p.add_argument('--path',default='.env'); p.add_argument('--recipient',required=True); p.add_argument('--remove-plain',action='store_true')
    p=sub.add_parser('unlock'); p.add_argument('--path',default='.env.age'); p.add_argument('--identity',required=True)
    p=sub.add_parser('names'); p.add_argument('--path',default='.env')
    a=ap.parse_args()
    if a.cmd=='init': init(a.path)
    elif a.cmd=='lock': lock(a.path,a.recipient,a.remove_plain)
    elif a.cmd=='unlock': unlock(a.path,a.identity)
    else: names(a.path)

if __name__=='__main__': main()
