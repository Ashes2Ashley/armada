#!/usr/bin/env python3
"""Armada resilience feature registry and planning tool.

The registry describes bounded, authorized validation capabilities. It generates
plans and checklists; it does not run destructive tests or contact targets.
"""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path

GROUPS = {
'governance': [
('Scope and asset register','Maintain owner-approved assets, environments, exclusions, and contacts.'),
('Rules-of-engagement builder','Capture authorization, time windows, allowed actions, and stop conditions.'),
('Change-window planner','Tie validation work to approved maintenance and notification windows.'),
('Risk-acceptance tracker','Record residual risk, owner, expiry, and compensating controls.'),
('Evidence-retention planner','Set evidence classes, retention periods, access, and deletion dates.'),
('Control-owner mapper','Map every test and finding to a named control owner.'),
('Dependency register','Map critical services, vendors, data flows, and recovery dependencies.'),
('Exception review queue','Track exceptions with review dates and escalation rules.'),
('Exercise calendar','Schedule tabletop, detection, restore, and failover exercises.'),
('Executive decision log','Record decisions, assumptions, approvals, and business impact.'),
],
'identity': [
('MFA recovery drill','Validate recovery and escalation with synthetic accounts only.'),
('Session revocation test','Verify logout, token revocation, expiry, and replay controls.'),
('Privileged access review','Compare privileged assignments with approved role records.'),
('Break-glass access drill','Test emergency access approval, logging, and post-use rotation.'),
('Service-account inventory','Find owners, scope, age, rotation, and unused service accounts.'),
('Joiner-mover-leaver test','Validate timely access changes through synthetic lifecycle events.'),
('Device trust review','Check enrollment, posture, and conditional-access decisions.'),
('Authentication telemetry check','Confirm login, MFA, denial, and reset events are searchable.'),
('Recovery-channel review','Assess callback, helpdesk, recovery email, and identity proofing.'),
('Token exposure review','Locate and rotate authorized test tokens without collecting live secrets.'),
],
'endpoint': [
('Endpoint baseline comparison','Compare authorized hosts with hardened configuration baselines.'),
('Process-tree detection test','Validate alerts for unusual parent-child process relationships.'),
('Script-interpreter monitoring','Check Python, PowerShell, shell, and Node telemetry coverage.'),
('Unsigned-artifact review','Find unapproved or unsigned binaries and release artifacts.'),
('Persistence inventory','Review services, jobs, startup items, and container entrypoints.'),
('File-integrity baseline','Compare protected paths with approved hashes and owners.'),
('EDR isolation drill','Exercise host isolation approval, evidence capture, and rollback.'),
('Removable-media control check','Validate policy, logging, alerting, and exception handling.'),
('Endpoint recovery drill','Rebuild a disposable test host and verify monitoring returns.'),
('Local-admin reduction review','Measure local admin assignments and exception expiry.'),
],
'network': [
('Approved-egress inventory','Maintain destinations, ports, owners, and change references.'),
('Periodic-egress hunt','Find regular outbound connections with interval and variance analysis.'),
('Rare-destination hunt','Identify new or low-prevalence destinations from server workloads.'),
('DNS change review','Detect unexpected records, resolvers, and certificate changes.'),
('TLS metadata review','Review SNI, certificate age, issuer, and rare client patterns.'),
('Network segmentation test','Validate allowed flows between defined trust zones.'),
('Firewall rule review','Find stale, broad, shadowed, or ownerless rules.'),
('WAF detection exercise','Replay harmless synthetic requests to validate logging and alerts.'),
('Rate-limit validation','Confirm safe thresholds, alerts, and customer-friendly recovery.'),
('Network telemetry quality','Check timestamps, host identity, direction, bytes, and retention.'),
],
'application': [
('Server-side authorization review','Test object and function ownership with synthetic accounts.'),
('Input-validation review','Check schema, type, length, encoding, and rejection behavior.'),
('Safe error review','Confirm errors omit secrets and internal implementation details.'),
('CSRF and origin review','Validate state-changing requests require the intended context.'),
('Cache-boundary review','Check personalized responses cannot cross user or tenant boundaries.'),
('API inventory comparison','Compare deployed routes with approved API documentation.'),
('Schema-drift detection','Alert on undocumented fields, methods, and response changes.'),
('Idempotency review','Test duplicate-safe behavior with synthetic transactions.'),
('Race-condition tabletop','Model concurrent updates and verify transaction controls.'),
('WebSocket authorization review','Check connection, channel, message, and logout controls.'),
],
'cloud': [
('Cloud asset inventory','Reconcile accounts, regions, services, and owners.'),
('IAM policy review','Find broad, unused, inherited, and cross-account permissions.'),
('Cloud audit coverage','Verify control-plane events, data events, and retention.'),
('Public-resource review','Check buckets, snapshots, registries, endpoints, and shares.'),
('Key-rotation exercise','Test approved key replacement and dependent-service recovery.'),
('Cloud egress review','Compare workload destinations with approved integrations.'),
('Security-group review','Find broad ingress, unused rules, and ownerless exposure.'),
('Backup-integrity check','Verify encryption, immutability, ownership, and restore evidence.'),
('Region-failover tabletop','Exercise dependency mapping and regional decision gates.'),
('Cloud change detection','Alert on role, DNS, origin, policy, and logging changes.'),
],
'ci_cd': [
('Release-manifest verification','Compare deployed artifacts with signed approved manifests.'),
('Build-provenance review','Record source, builder, dependencies, and artifact lineage.'),
('Runner-isolation review','Check permissions, persistence, network, and cleanup.'),
('Approval-gate exercise','Validate separation of duties and emergency change logging.'),
('Dependency-lock review','Check lockfiles, update policy, provenance, and exceptions.'),
('Secret-scanning workflow','Test detection with synthetic canary values.'),
('Branch-protection review','Check review, status, signed commit, and bypass controls.'),
('Rollback rehearsal','Deploy a disposable release and restore the prior version.'),
('Artifact-retention review','Confirm retention, immutability, access, and deletion rules.'),
('Deployment-drift detection','Compare runtime configuration with declared source.'),
],
'data': [
('Data-classification review','Map sensitive data classes to owners and controls.'),
('Minimization check','Remove unnecessary fields from logs, exports, and test fixtures.'),
('DLP alert exercise','Use synthetic markers to validate detection and escalation.'),
('Database-access review','Compare roles, queries, owners, and access review dates.'),
('Ledger-reconciliation drill','Compare source events, balances, and settlement records.'),
('Backup-restore validation','Restore a disposable copy and verify integrity and completeness.'),
('Retention-policy test','Confirm expiry jobs, legal holds, and audit evidence.'),
('Export-control review','Check bulk export approvals, rate limits, and monitoring.'),
('Tenant-isolation review','Validate data boundaries with synthetic tenant records.'),
('Privacy-incident tabletop','Exercise triage, minimization, counsel, and communications.'),
],
'recovery': [
('Incident-command drill','Exercise roles, handoffs, severity, and decision logging.'),
('Containment decision tree','Predefine reversible isolation and account actions.'),
('Evidence-preservation drill','Capture hashes, timelines, logs, and chain-of-custody fields.'),
('Clean-room rebuild','Rebuild a disposable workload from verified sources.'),
('Restore-time measurement','Measure recovery time against the service objective.'),
('Recovery-point measurement','Measure data loss against the recovery objective.'),
('Failover communications','Test internal, customer, vendor, and executive updates.'),
('Post-incident action tracker','Assign fixes, evidence, due dates, and retests.'),
('Lessons-learned review','Convert exercise results into control and training changes.'),
('Recurrence-monitoring plan','Define heightened monitoring and exit criteria.'),
],
'detection': [
('Detection coverage matrix','Map behaviors to sources, rules, owners, and response actions.'),
('Alert-quality review','Measure fidelity, severity, suppression, and analyst workload.'),
('Beaconing analytic','Detect interval-based outbound behavior with allowlists.'),
('Identity-anomaly analytic','Correlate device, geography, MFA, and sensitive actions.'),
('Authorization-anomaly analytic','Detect cross-account object references and denials.'),
('Cloud-change analytic','Detect unapproved IAM, DNS, logging, and origin changes.'),
('Ransomware-impact rehearsal','Use inert file markers to validate alert and response flow.'),
('Log-integrity review','Check source availability, tamper evidence, and clock quality.'),
('Threat-intelligence lifecycle','Track indicator confidence, provenance, expiry, and owners.'),
('Detection tabletop','Walk an alert from signal through closure and lessons learned.'),
],
'people_and_resilience': [
('Security-awareness measurement','Measure reporting and verification without shaming participants.'),
('Helpdesk verification tabletop','Test identity proofing and callback with synthetic records.'),
('Vendor-fraud tabletop','Exercise payment-change and callback verification controls.'),
('Executive crisis tabletop','Practice decisions, communications, and risk acceptance.'),
('Physical-security walkthrough','Use an escorted, non-bypass review of visitor controls.'),
('Third-party continuity review','Check vendor contacts, dependencies, and fallback paths.'),
('Staffing resilience plan','Define on-call depth, handoffs, and critical-role backups.'),
('Training-content refresh','Turn findings into targeted exercises and job aids.'),
('Exercise accessibility review','Ensure scenarios and debriefs support participant needs.'),
('Independent assurance review','Have a separate owner review evidence and closure quality.'),
],
}

# Keep the registry at exactly 100 capabilities. Human-focused social
# engineering exercises remain in purple_set_kit.py and its playbooks.
GROUPS.pop('people_and_resilience')

FEATURES=[]
for category, items in GROUPS.items():
    for name, purpose in items:
        FEATURES.append({'id':f'ARMADA-RX-{len(FEATURES)+1:03d}','category':category,'name':name,'purpose':purpose,'mode':'authorized simulation or read-only review','evidence':'timestamped notes, source records, test result, owner, and hash where applicable','rollback':'stop the exercise, preserve evidence, restore the approved baseline, and notify the owner'})
assert len(FEATURES)==100, len(FEATURES)

def plan(features):
    lines=['# Armada resilience test plan','', 'Generated feature count: '+str(len(features)),'', 'Use only with written authorization and synthetic data where possible.']
    for f in features:
        lines += [f"\n## {f['id']} — {f['name']}", f"Category: {f['category']}", f"Purpose: {f['purpose']}", f"Mode: {f['mode']}", 'Owner:', 'Scope:', 'Success measure:', 'Evidence:', f"Evidence target: {f['evidence']}", 'Stop condition:', f"Rollback: {f['rollback']}", 'Status: planned']
    return '\n'.join(lines)+'\n'

def main():
    ap=argparse.ArgumentParser(description='List and plan Armada resilience capabilities')
    sub=ap.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('list'); p.add_argument('--category'); p.add_argument('--json',action='store_true')
    p=sub.add_parser('plan'); p.add_argument('--category'); p.add_argument('--output',type=Path,default=Path('armada-resilience-plan.md'))
    p=sub.add_parser('export'); p.add_argument('--output',type=Path,default=Path('armada-resilience-features.json'))
    a=ap.parse_args(); selected=[f for f in FEATURES if not getattr(a,'category',None) or f['category']==a.category]
    if a.cmd=='list': print(json.dumps(selected,indent=2) if a.json else '\n'.join(f"{f['id']} [{f['category']}] {f['name']} — {f['purpose']}" for f in selected))
    elif a.cmd=='plan': a.output.write_text(plan(selected)); print(f'Wrote {len(selected)} features to {a.output}')
    else: a.output.write_text(json.dumps(FEATURES,indent=2)+'\n'); print(f'Exported {len(FEATURES)} features to {a.output}')

if __name__=='__main__': sys.exit(main())
