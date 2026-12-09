# Resilience operations

Armada now includes 100 selectable capabilities for authorized red-team, purple-team, blue-team, and recovery work. Each capability has a purpose, operating mode, evidence target, owner field, success measure, stop condition, and rollback field.

The registry covers governance, identity, endpoint, network, application, cloud, CI/CD, data, recovery, and detection. People-focused social-engineering exercises remain in the purple-team SET kit.

## Create a complete plan

```bash
python3 resilience_features.py plan --output armada-resilience-plan.md
```

## Filter by area

```bash
python3 resilience_features.py list --category recovery
python3 resilience_features.py plan --category cloud --output cloud-plan.md
```

## Export the registry

```bash
python3 resilience_features.py export --output armada-resilience-features.json
```

The dashboard includes a **Resilience planner** action for the same workflow.

## Operating model

Start with scope, authorization, asset owner, time window, data limits, and stop conditions. Use read-only review, tabletop exercises, disposable environments, synthetic identities, inert markers, and reversible changes before considering a controlled live validation. Record timestamps, evidence, expected telemetry, observed results, decision owner, and rollback status.

A resilience test is complete when the control works, the evidence is retained, the owner accepts the result, the recovery path is measured, and a retest date exists. A failed test is a work item, not a reason to increase impact.
