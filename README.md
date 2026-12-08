# armada

## Beacon Hunt and Code Review Toolkit

The [`beacon-hunt-kit/`](beacon-hunt-kit/) directory contains a local Windows/WSL GUI and command-line toolkit for recursively parsing evidence, organizing token/PII findings, hunting outbound beaconing, and reviewing Python, JavaScript/TypeScript, CSS, JSON, HTML/XML, YAML, shell, SQL, and text files for syntax errors and placeholders.

Launchers:

- Windows: double-click [`beacon-hunt-kit/run_windows.bat`](beacon-hunt-kit/run_windows.bat)
- WSL: run [`beacon-hunt-kit/run_wsl.sh`](beacon-hunt-kit/run_wsl.sh)

## Turnkey installation

- WSL2: run `cd beacon-hunt-kit && ./install_wsl2.sh --yes`
- Windows: double-click [`beacon-hunt-kit/install_windows.bat`](beacon-hunt-kit/install_windows.bat)
- Full beginner-friendly instructions: [`beacon-hunt-kit/INSTALL.md`](beacon-hunt-kit/INSTALL.md)

The tools do not execute input files or make network connections. Token reports include raw values for the authorized personal-file recovery workflow; keep generated output folders private.
