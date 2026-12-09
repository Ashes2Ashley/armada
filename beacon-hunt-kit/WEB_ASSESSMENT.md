# Authorized web assessment planner

`web_assessment_features.py` provides a 100-capability planning registry for authorized web security reviews. It is designed for owned applications, staging environments, synthetic identities, inert canaries, and written red-team or purple-team engagements.

The planner covers governance, discovery, transport security, identity, authorization, input and output handling, browser and API controls, business logic, secrets and data, detection and response, and resilience and supply chain. Each capability includes a purpose, evidence target, request-budget field, stop condition, and rollback guidance.

## Generate a plan

```bash
python3 web_assessment_features.py plan --output armada-web-assessment-plan.md
python3 web_assessment_features.py plan --category authorization --output authorization-plan.md
python3 web_assessment_features.py list --category detection_and_response
python3 web_assessment_features.py export --output armada-web-assessment-features.json
```

The GUI exposes the same planner through **Web assessment planner**. The generated plan is a checklist and evidence structure. It does not make network requests or execute attack payloads.

## Operating limits

Use written authorization, approved scope, synthetic accounts, inert markers, request budgets, stop conditions, and a named owner. Do not use the planner to deliver exploit payloads, brute-force credentials, bypass authentication, establish persistence, modify production data, or exfiltrate content. Any active validation should be bounded, reversible, observable, and approved for the selected environment.
