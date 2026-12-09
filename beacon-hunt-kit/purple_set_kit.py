#!/usr/bin/env python3
"""Safe authorized purple-team engagement case and note maker.

Creates documentation and evidence templates only. It does not send messages,
collect credentials, impersonate people, scrape targets, or perform live tests.
"""
from __future__ import annotations
import argparse, csv, json, re
from datetime import datetime, timezone
from pathlib import Path

SCENARIOS={
 'phishing-simulation':'Approved awareness email using dummy links/accounts; no credential collection.',
 'vishing-tabletop':'Helpdesk/social-engineering tabletop using scripted actors and no live calls.',
 'smishing-simulation':'Approved mobile-awareness message with an inert training destination.',
 'helpdesk-verification':'Authorized support-desk verification drill using test identities and stop rules.',
 'physical-tabletop':'Facility-access tabletop or escorted walkthrough; no tailgating or bypass attempts.',
 'osint-passive':'Passive public-footprint review limited to approved organizational assets and minimal data.',
 'vendor-pretext-tabletop':'Third-party verification tabletop using synthetic vendor identities and records.',
 'incident-response-inject':'Social-engineering incident inject for detection, escalation, and recovery practice.',
 'executive-tabletop':'Leadership decision exercise focused on approvals, communications, and business impact.',
 'developer-awareness':'Safe code/repository lure simulation using non-sensitive training artifacts only.'
}

BASE='''# ARMADA PURPLE-TEAM ENGAGEMENT CASE\n\nCase ID: {case_id}\nScenario: {scenario}\nOwner: \nAuthorization reference: \nScope: \nStart UTC: {now}\nStatus: planned\n\n## Safety gate\n- Written authorization verified: [ ]\n- Asset, people, channel, and time scope recorded: [ ]\n- Emergency contact and stop phrase recorded: [ ]\n- No real credentials, secrets, malware, coercion, or irreversible action: [ ]\n- Data minimization and retention plan approved: [ ]\n\n## Objective\n\n## Success criteria\n\n## Exclusions\n\n## Method\n\n## Findings\n\n## Defensive improvements\n\n## Debrief and consent-aware closeout\n'''

def safe_id(value): return re.sub(r'[^A-Za-z0-9_.-]+','-',value).strip('-') or 'engagement'

def init_case(root, case_id, scenario):
    if scenario not in SCENARIOS: raise SystemExit(f'Unknown scenario. Choose: {", ".join(SCENARIOS)}')
    case=Path(root)/safe_id(case_id); case.mkdir(parents=True,exist_ok=False)
    now=datetime.now(timezone.utc).isoformat()
    (case/'engagement.md').write_text(BASE.format(case_id=case_id,scenario=scenario,now=now))
    (case/'scenario.json').write_text(json.dumps({'case_id':case_id,'scenario':scenario,'description':SCENARIOS[scenario],'created_utc':now,'live_action_enabled':False},indent=2)+'\n')
    with (case/'timeline.csv').open('w',newline='') as f: csv.writer(f).writerow(['timestamp_utc','event','actor','evidence_id','impact','action'])
    with (case/'evidence_manifest.csv').open('w',newline='') as f: csv.writer(f).writerow(['evidence_id','description','source','hash','collected_utc','redaction','storage','owner'])
    (case/'notes.md').write_text('# Notes\n\nUse one entry per observation. Separate observation, hypothesis, and confirmed finding. Do not record unnecessary personal data.\n\n')
    (case/'after_action.md').write_text('# After-action review\n\nDetection time:\nContainment time:\nDecision quality:\nUser impact:\nTelemetry gaps:\nControl improvements:\nOwner and due date:\nLessons learned:\n')
    (case/'metrics.json').write_text(json.dumps({'status':'planned','participants':0,'delivered':0,'opened':0,'reported':0,'verified':0,'escalated':0,'detected':0,'contained':0,'stop_events':0,'false_positives':0,'evidence_items':0,'findings':0,'controls_improved':0},indent=2)+'\n')
    print(f'Created case: {case}')

def add_note(case, text, kind):
    case=Path(case); case.mkdir(parents=True,exist_ok=True)
    now=datetime.now(timezone.utc).isoformat()
    with (case/'notes.md').open('a') as f: f.write(f'\n## {now} — {kind}\n{text}\n')
    print(f'Added {kind} note to {case}/notes.md')

def main():
    ap=argparse.ArgumentParser(description='Authorized purple-team engagement case and note maker')
    sub=ap.add_subparsers(dest='cmd',required=True)
    p=sub.add_parser('init'); p.add_argument('--root',default='engagements'); p.add_argument('--case-id',required=True); p.add_argument('--scenario',choices=sorted(SCENARIOS),required=True)
    p=sub.add_parser('note'); p.add_argument('--case',required=True); p.add_argument('--kind',choices=['observation','hypothesis','finding','decision','debrief'],default='observation'); p.add_argument('--text',required=True)
    p=sub.add_parser('scenarios');
    a=ap.parse_args()
    if a.cmd=='init': init_case(a.root,a.case_id,a.scenario)
    elif a.cmd=='note': add_note(a.case,a.text,a.kind)
    else:
        for name,desc in SCENARIOS.items(): print(f'{name}: {desc}')

if __name__=='__main__': main()
