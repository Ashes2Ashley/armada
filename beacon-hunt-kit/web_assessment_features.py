#!/usr/bin/env python3
"""Armada authorized web security assessment feature registry.

This module creates plans and reports for owned assets, staging systems, and
written engagements. It does not deliver exploit payloads, brute-force
credentials, bypass authentication, persist, modify production data, or
exfiltrate content.
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

GROUPS = {
    'governance': [
        ('Web asset scope register', 'Record approved hosts, applications, APIs, owners, environments, and exclusions.'),
        ('Rules-of-engagement worksheet', 'Capture authorization, time window, allowed methods, contacts, and stop conditions.'),
        ('Test-account inventory', 'List synthetic accounts, roles, tenants, expiry dates, and owners for validation.'),
        ('Production safety gate', 'Require a written decision before any active check touches a production asset.'),
        ('Change-window planner', 'Tie active validation to approved maintenance windows and rollback contacts.'),
        ('Rate-budget planner', 'Set request budgets, concurrency limits, backoff, and circuit-breaker thresholds.'),
        ('Evidence-retention plan', 'Define evidence classes, access controls, retention, and deletion dates.'),
        ('Finding-owner mapper', 'Map each observation to an accountable service or control owner.'),
        ('Exception and waiver queue', 'Track scope exceptions, compensating controls, expiry, and review status.'),
        ('Engagement closeout checklist', 'Verify evidence transfer, cleanup, retest requests, and authorization closure.'),
    ],
    'discovery': [
        ('Approved hostname inventory', 'Compare documented web hosts with an owner-supplied inventory.'),
        ('Route and endpoint inventory', 'Reconcile approved routes from source, gateway, and API documentation.'),
        ('HTTP method inventory', 'Record methods by route and flag undocumented method exposure for review.'),
        ('Content-type inventory', 'Compare request and response content types with application contracts.'),
        ('Technology fingerprint review', 'Record exposed framework and server metadata without intrusive probing.'),
        ('TLS certificate inventory', 'Check certificate subject, issuer, expiry, chain, and ownership records.'),
        ('Redirect-chain review', 'Document redirects and verify approved destinations and scheme changes.'),
        ('Robots and sitemap review', 'Review public indexing hints for unintended sensitive paths.'),
        ('Error-page inventory', 'Collect harmless error responses and check consistency and information exposure.'),
        ('Third-party dependency map', 'Map browser and server dependencies to owners, versions, and risk reviews.'),
    ],
    'transport': [
        ('TLS protocol baseline', 'Compare supported protocol versions with the approved cryptographic baseline.'),
        ('Cipher-suite baseline', 'Review negotiated and advertised ciphers against the organization standard.'),
        ('Certificate-chain validation', 'Verify chain completeness, trust, hostname coverage, and renewal ownership.'),
        ('HSTS policy review', 'Check policy presence, scope, preload intent, and safe rollout status.'),
        ('Secure-cookie review', 'Verify Secure, HttpOnly, SameSite, path, domain, and expiry attributes.'),
        ('Mixed-content review', 'Find insecure subresources and document browser enforcement behavior.'),
        ('HTTP/2 and HTTP/3 posture', 'Record protocol enablement, downgrade behavior, and logging coverage.'),
        ('Proxy-header trust review', 'Check approved handling of forwarded host, scheme, and client metadata.'),
        ('Compression side-channel review', 'Review compression use around sensitive responses with synthetic data.'),
        ('Transport telemetry check', 'Verify TLS errors, certificate changes, and protocol events are observable.'),
    ],
    'identity': [
        ('Login-flow control review', 'Validate documented login states, failure handling, and audit events with test accounts.'),
        ('MFA enforcement review', 'Confirm required factors by role, tenant, device, and recovery state.'),
        ('Session-expiry validation', 'Check idle and absolute expiry using synthetic accounts and approved timing.'),
        ('Session-revocation validation', 'Verify logout, password change, factor reset, and administrator revocation.'),
        ('Password-reset workflow review', 'Review token expiry, single use, notification, and recovery controls.'),
        ('Account-enumeration review', 'Compare response, timing, and telemetry for synthetic known and unknown users.'),
        ('Remembered-device review', 'Validate device binding, revocation, expiry, and user visibility.'),
        ('SSO assertion review', 'Check audience, issuer, timestamps, mapping, and signature validation with test tenants.'),
        ('OAuth consent review', 'Review redirect allowlists, scopes, consent records, and token lifecycle.'),
        ('Identity telemetry coverage', 'Confirm successful, failed, reset, MFA, and recovery events are searchable.'),
    ],
    'authorization': [
        ('Object-ownership matrix', 'Compare synthetic users and tenants against approved object access expectations.'),
        ('Function-authorization matrix', 'Check role access to documented functions with non-destructive requests.'),
        ('Tenant-boundary validation', 'Use synthetic tenant records to confirm isolation across read and update paths.'),
        ('Administrative-route review', 'Verify privileged routes require the intended role and step-up controls.'),
        ('Method-level authorization review', 'Compare authorization behavior across safe read and mutation simulations.'),
        ('Field-level authorization review', 'Check sensitive response fields and writable fields against role contracts.'),
        ('Indirect-reference review', 'Validate opaque identifiers still enforce ownership and tenant boundaries.'),
        ('Service-to-service authorization review', 'Check service identity, audience, scope, and owner records.'),
        ('Delegation and impersonation review', 'Validate approved support workflows, banners, consent, and audit trails.'),
        ('Authorization-denial telemetry', 'Confirm denied access produces useful, privacy-preserving security events.'),
    ],
    'input_and_output': [
        ('Schema-validation review', 'Compare accepted fields, types, lengths, and enums with published schemas.'),
        ('Canonicalization review', 'Check consistent normalization before validation, authorization, and logging.'),
        ('Encoding-boundary review', 'Review HTML, URL, JSON, CSV, and header output encoding with inert markers.'),
        ('Template-boundary review', 'Verify user-controlled values remain data in server and client templates.'),
        ('Safe-error review', 'Confirm errors omit secrets, stack traces, internal paths, and unnecessary identifiers.'),
        ('File-upload policy review', 'Check type, size, storage, naming, scanning, and serving controls using harmless files.'),
        ('Archive-handling review', 'Review extraction limits, path normalization, recursion, and quarantine behavior.'),
        ('Parser differential review', 'Compare gateway and application parsing for safe malformed-but-inert inputs.'),
        ('Unicode and locale review', 'Check normalization, confusables, casing, and locale-sensitive validation.'),
        ('Input telemetry review', 'Verify rejected input categories are logged without storing sensitive payloads.'),
    ],
    'browser_and_api': [
        ('Security-header baseline', 'Review CSP, frame, MIME, referrer, permissions, and cache-related headers.'),
        ('CSP report-only rollout', 'Use report-only policy analysis to measure violations before enforcement.'),
        ('CORS policy review', 'Compare origins, credentials, methods, and headers with documented clients.'),
        ('CSRF control review', 'Validate origin, token, and same-site protections on state-changing paths.'),
        ('Cache-boundary review', 'Check personalized responses cannot be served across users or tenants.'),
        ('API version-drift review', 'Compare deployed versions, deprecation dates, and control parity.'),
        ('OpenAPI contract review', 'Compare implementation behavior with approved request and response contracts.'),
        ('GraphQL policy review', 'Review schema exposure, depth, cost, introspection, and authorization controls.'),
        ('WebSocket policy review', 'Check handshake, origin, channel, message, and logout authorization.'),
        ('Webhook verification review', 'Validate signatures, replay windows, source records, retries, and failure handling.'),
    ],
    'business_logic': [
        ('Idempotency control review', 'Verify duplicate-safe behavior for synthetic transactions and retries.'),
        ('Workflow-state review', 'Check documented transitions reject skipped, repeated, or unauthorized states.'),
        ('Concurrency tabletop', 'Model conflicting updates and verify locking, ordering, and user feedback.'),
        ('Rate-limit policy review', 'Check per-user, tenant, route, and source limits with approved budgets.'),
        ('Quota-enforcement review', 'Validate quota accounting, reset behavior, and administrative overrides.'),
        ('Payment-flow tabletop', 'Exercise synthetic payment states without real funds or external settlement.'),
        ('Approval-separation review', 'Verify maker-checker controls for sensitive business actions.'),
        ('Export-control review', 'Check approvals, filters, row limits, asynchronous job controls, and audit events.'),
        ('Notification-integrity review', 'Validate recipients, templates, links, and suppression controls with test data.'),
        ('Abuse-case catalog', 'Document business-abuse scenarios, preventive controls, signals, and response owners.'),
    ],
    'secrets_and_data': [
        ('Secret-in-response review', 'Check approved test responses for accidental keys, tokens, or credentials.'),
        ('Secret-in-source review', 'Scan authorized repositories and builds using synthetic canaries and safe handling.'),
        ('Log-minimization review', 'Check logs omit passwords, tokens, sensitive fields, and unnecessary personal data.'),
        ('PII exposure review', 'Compare responses and exports with data minimization and purpose requirements.'),
        ('Data-retention review', 'Verify expiry and deletion behavior for synthetic account and event data.'),
        ('Backup-exposure review', 'Check backup, debug, and snapshot endpoints are documented and access-controlled.'),
        ('Debug-mode review', 'Confirm diagnostics are disabled or protected in each environment.'),
        ('Source-map review', 'Review published maps for approved content and sensitive path disclosure.'),
        ('Metadata-leak review', 'Check headers, documents, images, and downloads for unnecessary metadata.'),
        ('DLP-canary exercise', 'Use inert markers to validate detection, quarantine, and response workflows.'),
    ],
    'detection_and_response': [
        ('Web access-log coverage', 'Verify method, path, status, latency, actor, request ID, and tenant fields.'),
        ('WAF-rule validation', 'Replay harmless synthetic markers to confirm logging and alert routing.'),
        ('API anomaly analytic', 'Define detections for unusual method, route, volume, and denial patterns.'),
        ('Identity-anomaly analytic', 'Correlate login, MFA, device, geography, and sensitive-action signals.'),
        ('Authorization-anomaly analytic', 'Detect repeated cross-tenant denials and unusual object-access patterns.'),
        ('Error-spike analytic', 'Alert on route, status, dependency, and latency changes with owner routing.'),
        ('Credential-stuffing tabletop', 'Exercise detection and response with synthetic accounts and no password spraying.'),
        ('Session-abuse tabletop', 'Walk through suspected session misuse using fabricated identifiers and logs.'),
        ('Incident-evidence drill', 'Capture timelines, request IDs, hashes, approvals, and chain-of-custody fields.'),
        ('Detection-to-remediation loop', 'Track alert quality, owner action, retest evidence, and closure dates.'),
    ],
}

FEATURES=[]
for category, items in GROUPS.items():
    for name, purpose in items:
        FEATURES.append({
            'id': f'ARMADA-WA-{len(FEATURES)+1:03d}',
            'category': category,
            'name': name,
            'purpose': purpose,
            'mode': 'authorized read-only review, tabletop, or bounded synthetic validation',
            'evidence': 'scope approval, timestamps, request budget, test account or canary ID, result, owner, and hash where applicable',
            'rollback': 'stop the check, preserve evidence, restore approved configuration, revoke test artifacts, and notify the owner',
        })
assert len(FEATURES) == 100, len(FEATURES)


def plan(features):
    lines = [
        '# Armada authorized web assessment plan',
        '',
        f'Generated feature count: {len(features)}',
        '',
        'Use only on assets covered by written authorization. Prefer staging, synthetic identities, inert canaries, and read-only checks.',
        'Do not use this plan to deliver exploit payloads, brute-force credentials, bypass access controls, persist, alter production data, or exfiltrate content.',
    ]
    for feature in features:
        lines += [
            f"\n## {feature['id']} — {feature['name']}",
            f"Category: {feature['category']}",
            f"Purpose: {feature['purpose']}",
            f"Mode: {feature['mode']}",
            'Owner:',
            'Approved scope:',
            'Environment:',
            'Request budget:',
            'Success measure:',
            'Evidence:',
            f"Evidence target: {feature['evidence']}",
            'Stop condition:',
            f"Rollback: {feature['rollback']}",
            'Status: planned',
        ]
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser(description='List and plan Armada authorized web assessment capabilities')
    sub = parser.add_subparsers(dest='command', required=True)
    listing = sub.add_parser('list')
    listing.add_argument('--category')
    listing.add_argument('--json', action='store_true')
    planner = sub.add_parser('plan')
    planner.add_argument('--category')
    planner.add_argument('--output', type=Path, default=Path('armada-web-assessment-plan.md'))
    exporter = sub.add_parser('export')
    exporter.add_argument('--output', type=Path, default=Path('armada-web-assessment-features.json'))
    args = parser.parse_args()
    selected = [feature for feature in FEATURES if not getattr(args, 'category', None) or feature['category'] == args.category]
    if args.command == 'list':
        if args.json:
            print(json.dumps(selected, indent=2))
        else:
            print('\n'.join(f"{f['id']} [{f['category']}] {f['name']} — {f['purpose']}" for f in selected))
    elif args.command == 'plan':
        args.output.write_text(plan(selected), encoding='utf-8')
        print(f'Wrote {len(selected)} features to {args.output}')
    else:
        args.output.write_text(json.dumps(FEATURES, indent=2) + '\n', encoding='utf-8')
        print(f'Exported {len(FEATURES)} features to {args.output}')


if __name__ == '__main__':
    sys.exit(main())
