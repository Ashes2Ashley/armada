#!/usr/bin/env python3
"""Aggregate local purple-team case telemetry into JSON, CSV, and HTML reports.

Reads only engagement folders created by purple_set_kit.py. It never sends
messages, contacts targets, or collects unnecessary personal data.
"""
from __future__ import annotations
import argparse, csv, html, json, re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

METRIC_KEYS=['participants','delivered','opened','reported','verified','escalated','detected','contained','stop_events','false_positives','evidence_items','findings','controls_improved']
EVENT_PATTERNS={'detected':re.compile(r'\b(detect|alert|triage)\b',re.I),'escalated':re.compile(r'\bescalat',re.I),'contained':re.compile(r'\bcontain',re.I),'stop_events':re.compile(r'\bstop|halt|abort',re.I)}

def parse_time(value):
    if not value: return None
    try: return datetime.fromisoformat(value.replace('Z','+00:00'))
    except Exception: return None

def load_case(case: Path) -> dict:
    result={'case_id':case.name,'path':str(case),'scenario':'unknown','status':'unknown','metrics':{k:0 for k in METRIC_KEYS},'timeline_events':0,'first_event_utc':'','last_event_utc':'','detection_seconds':None,'escalation_seconds':None,'containment_seconds':None,'evidence_complete':False}
    try:
        spec=json.loads((case/'scenario.json').read_text())
        result['case_id']=spec.get('case_id',case.name); result['scenario']=spec.get('scenario','unknown'); result['status']='planned'
    except Exception: pass
    events=[]
    timeline=case/'timeline.csv'
    if timeline.exists():
        try:
            with timeline.open(newline='',encoding='utf-8') as f: events=list(csv.DictReader(f))
        except Exception: events=[]
    times=[parse_time(e.get('timestamp_utc','')) for e in events]
    times=[t for t in times if t]
    if times:
        result['first_event_utc']=min(times).isoformat(); result['last_event_utc']=max(times).isoformat()
    result['timeline_events']=len(events)
    if events:
        first=min((parse_time(e.get('timestamp_utc','')) for e in events if parse_time(e.get('timestamp_utc',''))),default=None)
        for key,rx in EVENT_PATTERNS.items():
            hit=next((parse_time(e.get('timestamp_utc','')) for e in events if rx.search(e.get('event','')) and parse_time(e.get('timestamp_utc',''))),None)
            if hit and first:
                result[f'{key[:-6] if key.endswith("_events") else key}_seconds']=max(0,int((hit-first).total_seconds()))
            if key=='stop_events': result['metrics'][key]=sum(1 for e in events if rx.search(e.get('event','')))
    try:
        supplied=json.loads((case/'metrics.json').read_text())
        if isinstance(supplied,dict):
            for k in METRIC_KEYS:
                if isinstance(supplied.get(k),(int,float)): result['metrics'][k]=supplied[k]
            result['status']=supplied.get('status',result['status'])
    except Exception: pass
    if (case/'evidence_manifest.csv').exists():
        try:
            with (case/'evidence_manifest.csv').open(newline='',encoding='utf-8') as f: result['metrics']['evidence_items']=max(0,sum(1 for _ in csv.DictReader(f)))
        except Exception: pass
    result['evidence_complete']=all((case/x).exists() for x in ['engagement.md','scenario.json','timeline.csv','evidence_manifest.csv','notes.md','after_action.md'])
    return result

def discover(root: Path):
    return [load_case(p.parent) for p in sorted(root.rglob('scenario.json')) if p.parent.is_dir()]

def aggregate(cases):
    totals={k:sum(c['metrics'].get(k,0) for c in cases) for k in METRIC_KEYS}
    scenario=Counter(c['scenario'] for c in cases); status=Counter(c['status'] for c in cases)
    timed=[c['detection_seconds'] for c in cases if isinstance(c['detection_seconds'],int)]
    return {'generated_utc':datetime.now(timezone.utc).isoformat(),'cases':len(cases),'scenario_counts':dict(scenario),'status_counts':dict(status),'totals':totals,'avg_detection_seconds':round(sum(timed)/len(timed),1) if timed else None,'complete_case_files':sum(c['evidence_complete'] for c in cases)}

def dashboard(summary,cases):
    def bar(value,maxv): return f'<div class="bar"><span style="width:{0 if not maxv else min(100,100*value/maxv):.1f}%"></span></div>'
    totals=summary['totals']; maxv=max([totals.get(k,0) for k in ['delivered','reported','verified','detected','contained']] or [1])
    cards=''.join(f'<div class="card"><b>{html.escape(k.replace("_"," ").title())}</b><strong>{v}</strong></div>' for k,v in [('Cases',summary['cases']),('Complete case files',summary['complete_case_files']),('Reports',totals['reported']),('Detected',totals['detected']),('Escalated',totals['escalated']),('Contained',totals['contained'])])
    rows=[]
    for c in cases:
        m=c['metrics']; rows.append('<tr>'+''.join(f'<td>{html.escape(str(x))}</td>' for x in [c['case_id'],c['scenario'],c['status'],m['reported'],m['detected'],m['escalated'],m['contained'],c['detection_seconds'] if c['detection_seconds'] is not None else '—','yes' if c['evidence_complete'] else 'no'])+'</tr>')
    metrics=''.join(f'<div class="metric"><span>{html.escape(k.replace("_"," ").title())}: {v}</span>{bar(v,maxv)}</div>' for k,v in [('Delivered',totals['delivered']),('Reported',totals['reported']),('Verified',totals['verified']),('Detected',totals['detected']),('Escalated',totals['escalated']),('Contained',totals['contained'])])
    return f'''<!doctype html><html><head><meta charset="utf-8"><title>Armada engagement telemetry</title><style>body{{font:15px system-ui;margin:32px;background:#f4f6f8;color:#17202a}}h1{{margin-bottom:4px}}.muted{{color:#607080}}.cards{{display:flex;gap:12px;flex-wrap:wrap;margin:22px 0}}.card{{background:white;border-radius:8px;padding:15px 20px;min-width:120px;box-shadow:0 1px 4px #ccd}}.card strong{{display:block;font-size:28px;margin-top:8px}}.metric{{max-width:640px;margin:10px 0}}.bar{{height:10px;background:#dfe5ea;border-radius:5px;margin-top:4px}}.bar span{{display:block;height:100%;background:#2b6cb0;border-radius:5px}}table{{border-collapse:collapse;background:white;width:100%;margin-top:12px}}th,td{{padding:9px;border-bottom:1px solid #e5e7eb;text-align:left}}th{{background:#e9eef3}}section{{background:white;padding:18px;border-radius:8px;margin:18px 0}}</style></head><body><h1>Engagement telemetry</h1><div class="muted">Generated {html.escape(summary['generated_utc'])}. Local report. Metrics are aggregated from case folders.</div><div class="cards">{cards}</div><section><h2>Engagement funnel</h2>{metrics}</section><section><h2>Case performance</h2><table><tr><th>Case</th><th>Scenario</th><th>Status</th><th>Reported</th><th>Detected</th><th>Escalated</th><th>Contained</th><th>Detection seconds</th><th>Files complete</th></tr>{''.join(rows) or '<tr><td colspan="9">No cases found</td></tr>'}</table></section><section><h2>Interpretation</h2><p>Use these numbers to improve controls and response time. They are not scores of individual people. Keep names and unnecessary personal data out of case telemetry.</p></section></body></html>'''

def main():
    ap=argparse.ArgumentParser(description='Build local engagement telemetry reports')
    ap.add_argument('root',type=Path); ap.add_argument('--out',type=Path,default=Path('engagement-report')); args=ap.parse_args()
    cases=discover(args.root); summary=aggregate(cases); args.out.mkdir(parents=True,exist_ok=True)
    (args.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (args.out/'cases.json').write_text(json.dumps(cases,indent=2)+'\n')
    with (args.out/'cases.csv').open('w',newline='',encoding='utf-8') as f:
        fields=['case_id','scenario','status','timeline_events','detection_seconds','escalation_seconds','containment_seconds','evidence_complete']
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows({k:c.get(k) for k in fields} for c in cases)
    (args.out/'dashboard.html').write_text(dashboard(summary,cases),encoding='utf-8')
    print(f"Reported {len(cases)} cases to {args.out / 'dashboard.html'}")

if __name__=='__main__': main()
