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
- One-file installer: run `python3 beacon-hunt-kit/armada_one_click.py` on WSL/Linux, or `py -3 beacon-hunt-kit/armada_one_click.py` on Windows.
- Full beginner-friendly instructions: [`beacon-hunt-kit/INSTALL.md`](beacon-hunt-kit/INSTALL.md)

The one-file installer copies the full framework into a user-owned directory and creates a launcher for the local GUI. Use `--no-launch` for installation without opening the dashboard.

## Operations layer

- Generate up to 50 structured authorized red/purple/blue-team personas with [`ops_prompt_generator.py`](beacon-hunt-kit/ops_prompt_generator.py).
- Create and `age`-lock local environment files with [`env_locker.py`](beacon-hunt-kit/env_locker.py).
- Use [`armada_aliases.txt`](beacon-hunt-kit/armada_aliases.txt) for Bash/Zsh and PowerShell shortcuts.
- Read [`RED_OPS_FUNDAMENTALS.txt`](beacon-hunt-kit/RED_OPS_FUNDAMENTALS.txt) for plain-language APT/red-ops concepts and guardrails.
- See [`OPS_PRODUCTION.md`](beacon-hunt-kit/OPS_PRODUCTION.md) for production workflow examples.
- Use [`PURPLE_SET_PLAYBOOK.md`](beacon-hunt-kit/PURPLE_SET_PLAYBOOK.md) and [`purple_set_kit.py`](beacon-hunt-kit/purple_set_kit.py) for safe authorized social-engineering/tabletop engagements and structured notes.
- Use [`engagement_telemetry.py`](beacon-hunt-kit/engagement_telemetry.py) or the GUI's **Engagement telemetry** action to create local HTML, JSON, and CSV reports from case folders. See [`TELEMETRY_REPORTING.md`](beacon-hunt-kit/TELEMETRY_REPORTING.md).
- Use [`web_assessment_features.py`](beacon-hunt-kit/web_assessment_features.py) or the GUI's **Web assessment planner** action to plan 100 bounded, authorized web security assessment capabilities. See [`WEB_ASSESSMENT.md`](beacon-hunt-kit/WEB_ASSESSMENT.md).
- Review the sanitized authorized domain intelligence and red-operations perspective in [`RED_OPS_DOMAIN_FINDINGS.md`](beacon-hunt-kit/RED_OPS_DOMAIN_FINDINGS.md).
- Read the complete sanitized evidence dossier in [`RED_OPS_DOMAIN_DOSSIER.txt`](beacon-hunt-kit/RED_OPS_DOMAIN_DOSSIER.txt).
- Generate the offline dependency and trust-boundary map with [`dependency_lateral_map.py`](beacon-hunt-kit/dependency_lateral_map.py); see [`RED_OPS_DEPENDENCY_LATERAL_MAP.txt`](beacon-hunt-kit/RED_OPS_DEPENDENCY_LATERAL_MAP.txt).
- Review the third-party provider and supply-chain analysis in [`THIRD_PARTY_PROVIDER_ANALYSIS.txt`](beacon-hunt-kit/THIRD_PARTY_PROVIDER_ANALYSIS.txt).
- Use [`ARMADA_MASTER_ANALYSIS_REPORT.txt`](beacon-hunt-kit/ARMADA_MASTER_ANALYSIS_REPORT.txt) as the single unified export of current findings and evidence-graded historical context.
- Review the passive public-source threat-intelligence enrichment in [`ARMADA_THREAT_INTELLIGENCE_ENRICHMENT.txt`](beacon-hunt-kit/ARMADA_THREAT_INTELLIGENCE_ENRICHMENT.txt), with the sanitized machine-readable snapshot in [`ARMADA_THREAT_INTELLIGENCE_ENRICHMENT.json`](beacon-hunt-kit/ARMADA_THREAT_INTELLIGENCE_ENRICHMENT.json) and the reproducible collector in [`threat_intel_enrich.py`](beacon-hunt-kit/threat_intel_enrich.py).

The tools do not execute input files or make network connections. Token reports include raw values for the authorized personal-file recovery workflow; keep generated output folders private.
