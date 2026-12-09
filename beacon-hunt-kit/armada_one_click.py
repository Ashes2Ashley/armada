#!/usr/bin/env python3
"""One-file Armada installer and dashboard launcher for Windows and WSL2.

Run this file from the repository checkout. It copies the complete local
framework into a user-owned install directory and launches the dashboard.
It never contacts a network and never executes imported source files.
"""
from __future__ import annotations
import argparse, os, shutil, subprocess, sys
from pathlib import Path

FILES = {'.py','.md','.txt','.yml','.yaml','.bat','.ps1','.sh'}
SKIP_DIRS={'__pycache__','.git','build','dist','engagements','parsed-output','fixed-source','private-output','raw-output','tests'}

def default_install():
    if os.name=='nt': return Path(os.environ.get('LOCALAPPDATA',Path.home()))/'Armada'/'BeaconHunt'
    return Path.home()/'.local'/'share'/'armada-beacon-hunt'

def copy_tree(source: Path, destination: Path):
    destination.mkdir(parents=True,exist_ok=True)
    for p in source.rglob('*'):
        rel=p.relative_to(source)
        if any(part in SKIP_DIRS for part in rel.parts): continue
        target=destination/rel
        if p.is_dir(): target.mkdir(parents=True,exist_ok=True)
        elif p.is_file() and (p.suffix.lower() in FILES or p.name=='.gitignore'):
            target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(p,target)
    for p in destination.rglob('__pycache__'):
        shutil.rmtree(p,ignore_errors=True)

def write_launchers(destination: Path):
    if os.name=='nt':
        launcher=destination/'Armada.bat'
        launcher.write_text(f'@echo off\ncd /d "{destination}"\npy -3 armada_dashboard.py\n',encoding='ascii')
    else:
        launcher=destination/'armada-beacon-hunt'
        launcher.write_text(f'#!/usr/bin/env bash\ncd "{destination}"\nexec python3 armada_dashboard.py "$@"\n')
        launcher.chmod(0o755)
    return launcher

def main():
    ap=argparse.ArgumentParser(description='Install and launch the complete Armada framework')
    ap.add_argument('--install-dir',type=Path,default=default_install())
    ap.add_argument('--no-launch',action='store_true')
    args=ap.parse_args(); source=Path(__file__).resolve().parent; destination=args.install_dir.expanduser().resolve()
    if destination==source: raise SystemExit('Choose an install directory different from the source directory.')
    copy_tree(source,destination); launcher=write_launchers(destination)
    print(f'Installed Armada to {destination}')
    print(f'Launcher: {launcher}')
    if not args.no_launch:
        subprocess.run([sys.executable,str(destination/'armada_dashboard.py')],cwd=destination,check=False)

if __name__=='__main__': main()
