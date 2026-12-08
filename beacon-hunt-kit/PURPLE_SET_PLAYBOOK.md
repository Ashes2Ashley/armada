# Armada Safe Engagement Testing (SET) Playbook

This is a purple-team social-engineering assessment framework for written, authorized engagements. It is designed for a lone operator who has a named owner, emergency contact, scope, and stop mechanism. It does not provide a license to target real people or organizations.

## 1. Engagement gate

Before any scenario, record:

- Written authorization, owner, rules of engagement, and change/incident ticket.
- Exact organization, domains, accounts, channels, facilities, dates, time zone, and exclusions.
- Approved synthetic identities, dummy documents, inert links, and test mailboxes.
- No-collection rule for passwords, MFA codes, payment data, private keys, or unnecessary PII.
- Stop phrase, emergency contact, rate limits, and customer-impact threshold.
- Evidence handling, redaction, retention, deletion, and after-action owner.

If any field is missing, use tabletop-only mode.

## 2. Passive information-gathering method

1. Start with owner-provided asset inventory and approved domains.
2. Use passive public sources: official web pages, public documentation, public security contacts, certificate transparency, published policies, and approved repositories.
3. Record source URL, timestamp, asset owner, confidence, and why the data matters.
4. Minimize personal data. Prefer role names and organizational patterns over names, phone numbers, or personal accounts.
5. Do not scrape, enumerate private profiles, bypass access controls, collect credentials, or contact individuals during reconnaissance.
6. Convert observations into defensive questions: What control should prevent this? What log should show it? Who owns the fix?

Suggested record:

```text
asset | source | timestamp_utc | observation | confidence | risk | owner | next defensive check
```

## 3. Scenario playbooks

### Phishing-awareness simulation

Use an approved training mailbox, inert destination, and synthetic landing page. Measure delivery, reporting, and time-to-triage—not secret entry. The page must clearly stop before credential submission and must not collect personal data. Debrief participants respectfully and provide training.

### Vishing tabletop

Use scripted actors and a conference/tabletop format. Do not call unsuspecting people, spoof caller ID, impersonate a real executive, or request codes or transfers. Exercise verification, callback policy, escalation, and logging.

### Smishing simulation

Use an approved test number list and a harmless training URL. No shortened links that conceal destination, no urgent financial requests, no personal-device collection, and no reply harvesting. Measure reporting and verification behavior.

### Helpdesk verification drill

Use test identities and an approved helpdesk observer. Exercise identity proofing, callback, MFA-reset controls, and audit logging. Never attempt to reset a real user or obtain a real recovery code.

### Physical-access tabletop or escorted walkthrough

Use an authorized facility and escort. Discuss badges, visitor handling, clean desk, removable media, and reporting. Do not tailgate, bypass locks, enter restricted space, photograph people, or plant devices.

### Vendor-pretext tabletop

Use synthetic vendor records and a known facilitator. Test procurement verification, payment-change callbacks, and third-party access review. Do not contact a real vendor without explicit approval.

### Developer-awareness simulation

Use a harmless repository or training artifact. Test reporting of suspicious dependencies, secrets, and pull requests. Do not submit malware, credential lures, destructive code, or changes to production repositories.

### Incident-response inject

Inject a fictional message, suspicious login alert, or beaconing indicator into the incident channel. Measure triage, containment, communications, evidence preservation, and recovery decisions.

## 4. Lone-operator operating rhythm

- Before: read scope aloud, test the stop mechanism, create the case folder, and notify the owner.
- During: keep a UTC timeline, record only necessary facts, pause on ambiguity, and preserve evidence hashes.
- After: stop all activity, notify the owner, debrief without shaming, redact notes, assign fixes, and delete temporary artifacts on schedule.

A lone operator must not be the only person who can stop the exercise or approve scope changes.

## 5. Scoring

Score controls, not people:

- 0 — absent or unknown
- 1 — documented but inconsistent
- 2 — implemented and logged
- 3 — tested, measured, and improved

Recommended measures: report rate, verification rate, time to escalation, time to containment, false-positive burden, evidence quality, control owner, and retest date.

## 6. Stop conditions

Stop immediately for real credential entry, MFA or payment requests, customer harm, personal-data exposure, service degradation, emotional distress, unexpected privilege, scope uncertainty, or contact from an uninvolved person. Preserve the minimum evidence, notify the owner, and switch to tabletop mode.
