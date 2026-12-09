# armada

## Beacon Hunt and Code Review Toolkit

The [`beacon-hunt-kit/`](beacon-hunt-kit/) directory contains a local Windows/WSL GUI and command-line toolkit for recursively parsing evidence, organizing token/PII findings, hunting outbound beaconing, and reviewing Python, JavaScript/TypeScript, CSS, JSON, HTML/XML, YAML, shell, SQL, and text files for syntax errors and placeholders.

The primary one-click entry point is `armada_dashboard.py`, which provides pinned tasks, recent paths, adaptive quick actions, and a local activity log.

The **Resilience planner** exposes 100 controlled validation and recovery capabilities. See [`RESILIENCE_OPERATIONS.md`](beacon-hunt-kit/RESILIENCE_OPERATIONS.md).

Launchers:

- Windows: double-click [`beacon-hunt-kit/run_windows.bat`](beacon-hunt-kit/run_windows.bat)
- WSL: run [`beacon-hunt-kit/run_wsl.sh`](beacon-hunt-kit/run_wsl.sh)

## Turnkey installation

- WSL2: run `cd beacon-hunt-kit && ./install_wsl2.sh --yes`
- Windows: double-click [`beacon-hunt-kit/install_windows.bat`](beacon-hunt-kit/install_windows.bat)
- Full beginner-friendly instructions: [`beacon-hunt-kit/INSTALL.md`](beacon-hunt-kit/INSTALL.md)

## Operations layer

- Generate up to 50 structured authorized red/purple/blue-team personas with [`ops_prompt_generator.py`](beacon-hunt-kit/ops_prompt_generator.py).
- Create and `age`-lock local environment files with [`env_locker.py`](beacon-hunt-kit/env_locker.py).
- Use [`armada_aliases.txt`](beacon-hunt-kit/armada_aliases.txt) for Bash/Zsh and PowerShell shortcuts.
- Read [`RED_OPS_FUNDAMENTALS.txt`](beacon-hunt-kit/RED_OPS_FUNDAMENTALS.txt) for plain-language APT/red-ops concepts and guardrails.
- See [`OPS_PRODUCTION.md`](beacon-hunt-kit/OPS_PRODUCTION.md) for production workflow examples.
- Use [`PURPLE_SET_PLAYBOOK.md`](beacon-hunt-kit/PURPLE_SET_PLAYBOOK.md) and [`purple_set_kit.py`](beacon-hunt-kit/purple_set_kit.py) for safe authorized social-engineering/tabletop engagements and structured notes.

The tools do not execute input files or make network connections. Token reports include raw values for the authorized personal-file recovery workflow; keep generated output folders private.
