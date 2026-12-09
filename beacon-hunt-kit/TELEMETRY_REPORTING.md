# Engagement telemetry and reporting

The dashboard's **Engagement telemetry** action builds local reports from an engagements folder. The CLI is:

```bash
python3 engagement_telemetry.py engagements --out engagement-report
```

Outputs:

- `dashboard.html` — local visual report with funnel bars and case table.
- `summary.json` — totals, scenarios, status counts, average detection time, and complete-case count.
- `cases.json` — structured per-case metrics.
- `cases.csv` — spreadsheet-friendly case summary.

Each new case includes `metrics.json`. Edit only aggregate counts. Keep participant names and unnecessary personal data out of telemetry. The metrics cover delivery, opening, reporting, verification, escalation, detection, containment, stop events, false positives, evidence items, findings, and improved controls.

## One-file deployment

From the repository's `beacon-hunt-kit` directory:

```bash
python3 armada_one_click.py
```

On Windows:

```powershell
py -3 armada_one_click.py
```

The script copies the complete framework into a user-owned install directory and opens the dashboard. Use `--no-launch` to install without opening it or `--install-dir PATH` to choose a location. The dashboard wires parsing, code review, telemetry, prompt generation, resilience planning, SET case creation, and environment setup into one window.
