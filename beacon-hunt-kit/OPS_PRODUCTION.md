# Production operations layer

## Generate 1–50 structured personas

```bash
python3 ops_prompt_generator.py --count 50 --format md --output armada-ops-prompts.md
python3 ops_prompt_generator.py --count 10 --format json --output armada-ops-prompts.json
```

Every prompt includes scope, authorization, evidence, confidence, defensive actions, validation, rollback, and stop-condition language. Personas cover threat modeling, purple teaming, SOC, detection, incident response, malware triage, cloud, identity, application/API, network, supply chain, code review, resilience, audit, and executive communication.

## Create and lock a private environment file

```bash
python3 env_locker.py init
python3 env_locker.py names
age-keygen -o age-identity.txt
# Copy the public recipient printed by age-keygen, then:
python3 env_locker.py lock --recipient age1... --remove-plain
```

Unlock when needed:

```bash
python3 env_locker.py unlock --path .env.age --identity age-identity.txt
```

The locker uses the external `age` tool rather than custom cryptography. It refuses to claim encryption when `age` is unavailable. `.env`, `.env.age`, identities, raw token reports, and generated prompts containing sensitive context must stay out of Git.

## Safe purple-team SET engagements

Use [`PURPLE_SET_PLAYBOOK.md`](PURPLE_SET_PLAYBOOK.md) for authorized phishing-awareness, vishing-tabletop, smishing-simulation, helpdesk-verification, physical-tabletop, vendor-pretext-tabletop, developer-awareness, OSINT-passive, and incident-inject scenarios. Create a case with:

```bash
python3 purple_set_kit.py init --case-id case-001 --scenario phishing-simulation
python3 purple_set_kit.py note --case engagements/case-001 --kind observation --text 'Training link remained inert.'
```

The case maker creates scope, safety gate, timeline, evidence manifest, notes, and after-action files. It does not send messages, scrape people, collect credentials, impersonate real individuals, or perform live actions. Start with [`ENGAGEMENT_NOTES_TEMPLATE.md`](ENGAGEMENT_NOTES_TEMPLATE.md) and use [`RED_OPS_FUNDAMENTALS.txt`](RED_OPS_FUNDAMENTALS.txt) for terminology.

## 100 resilience capabilities

Generate a complete resilience plan with:

```bash
python3 resilience_features.py plan --output armada-resilience-plan.md
```

The registry provides 100 selectable capabilities across governance, identity, endpoint, network, application, cloud, CI/CD, data, recovery, and detection. Use the dashboard's **Resilience planner** action or filter by category with `list --category recovery`.

## Engagement telemetry

Use the dashboard's **Engagement telemetry** action or run `python3 engagement_telemetry.py engagements --out engagement-report` to create local HTML, JSON, and CSV reports. The report tracks delivery, reporting, verification, detection, escalation, containment, stop events, evidence completeness, and control improvements without requiring participant names.

## Domain intelligence findings

The concise sanitized authorized red-operations perspective is recorded in [`RED_OPS_DOMAIN_FINDINGS.md`](RED_OPS_DOMAIN_FINDINGS.md). The complete sanitized evidence dossier is recorded in [`RED_OPS_DOMAIN_DOSSIER.txt`](RED_OPS_DOMAIN_DOSSIER.txt). Both documents exclude raw session values, credentials, private keys, and suspected secret-like values.

Generate the dependency and trust-boundary map offline from a static JavaScript evidence report:

```bash
python3 dependency_lateral_map.py --static-json /path/to/rh420-vulnerability-static.json --out RED_OPS_DEPENDENCY_LATERAL_MAP.txt
```

The mapper makes no network requests and does not execute JavaScript or test access. See [`RED_OPS_DEPENDENCY_LATERAL_MAP.txt`](RED_OPS_DEPENDENCY_LATERAL_MAP.txt) for the generated route map.

The third-party provider, browser data-flow, supply-chain, and external dependency review is recorded in [`THIRD_PARTY_PROVIDER_ANALYSIS.txt`](THIRD_PARTY_PROVIDER_ANALYSIS.txt). It is based on offline static evidence and does not actively test unconfirmed third-party hosts.

Use [`ARMADA_MASTER_ANALYSIS_REPORT.txt`](ARMADA_MASTER_ANALYSIS_REPORT.txt) for the single unified export. It combines the current authorized findings with the attached historical case context and preserves evidence grades, limitations, remediation priorities, and source traceability.

## Passive threat-intelligence enrichment

Use [`threat_intel_enrich.py`](threat_intel_enrich.py) to collect passive RDAP, Google DNS-over-HTTPS, and certificate-transparency metadata from the master report. The sanitized outputs are [`ARMADA_THREAT_INTELLIGENCE_ENRICHMENT.txt`](ARMADA_THREAT_INTELLIGENCE_ENRICHMENT.txt) and [`ARMADA_THREAT_INTELLIGENCE_ENRICHMENT.json`](ARMADA_THREAT_INTELLIGENCE_ENRICHMENT.json). The collector does not authenticate, scan ports, execute payloads, retain TXT values, or actively test unconfirmed third-party services.
