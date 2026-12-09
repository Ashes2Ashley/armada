#!/usr/bin/env python3
"""Armada one-click dashboard for the local defensive toolkit.

Uses Tkinter and the standard library only. It does not execute user scripts;
it launches Armada's own bounded modules as subprocesses.
"""
from __future__ import annotations
import json, os, subprocess, sys, threading
from datetime import datetime, timezone
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

APP='Armada'
STATE_DIR=Path(os.environ.get('LOCALAPPDATA', Path.home()/'.config'))/'Armada'
STATE_FILE=STATE_DIR/'dashboard.json'

class Dashboard(tk.Tk):
    def __init__(self):
        super().__init__(); self.title('Armada — Security Operations Dashboard'); self.geometry('980x680'); self.minsize(820,560)
        self.root=Path(__file__).resolve().parent; self.state=self.load_state(); self.build(); self.refresh()

    def load_state(self):
        try:
            x=json.loads(STATE_FILE.read_text()); return x if isinstance(x,dict) else {}
        except Exception: return {'tasks':[], 'recent_path':''}

    def save_state(self):
        try: STATE_DIR.mkdir(parents=True,exist_ok=True); STATE_FILE.write_text(json.dumps(self.state,indent=2)+'\n')
        except Exception as e: self.status.set(f'Could not save dashboard state: {e}')

    def build(self):
        head=ttk.Frame(self); head.pack(fill='x',padx=12,pady=10)
        ttk.Label(head,text='ARMADA',font=('TkDefaultFont',18,'bold')).pack(side='left')
        ttk.Label(head,text='  Local defensive operations dashboard',font=('TkDefaultFont',11)).pack(side='left')
        ttk.Button(head,text='Safety / help',command=self.help).pack(side='right')
        self.status=tk.StringVar(value='Ready'); ttk.Label(self,textvariable=self.status).pack(fill='x',padx=12)
        main=ttk.Panedwindow(self,orient='horizontal'); main.pack(fill='both',expand=True,padx=12,pady=8)
        left=ttk.Frame(main); right=ttk.Frame(main); main.add(left,weight=1); main.add(right,weight=2)
        ttk.Label(left,text='Pinned and recent tasks',font=('TkDefaultFont',11,'bold')).pack(anchor='w')
        self.tasks=ttk.Treeview(left,columns=('pin','type','path'),show='headings',height=18); self.tasks.heading('pin',text='Pin'); self.tasks.heading('type',text='Task'); self.tasks.heading('path',text='Path'); self.tasks.column('pin',width=45); self.tasks.column('type',width=125); self.tasks.column('path',width=260); self.tasks.pack(fill='both',expand=True,pady=6)
        buttons=ttk.Frame(left); buttons.pack(fill='x'); ttk.Button(buttons,text='Use selected',command=self.use_selected).pack(side='left'); ttk.Button(buttons,text='Pin / unpin',command=self.toggle_pin).pack(side='left',padx=5); ttk.Button(buttons,text='Forget',command=self.forget).pack(side='left')
        ttk.Label(right,text='Quick actions',font=('TkDefaultFont',11,'bold')).pack(anchor='w')
        cards=[('Parse evidence','Recursively parse files and separate token/PII reports.',self.parse),('Syntax / placeholders','Review Python, JS/TS, CSS, JSON, HTML, YAML, shell, SQL.',self.review),('Engagement telemetry','Build local HTML/JSON/CSV reports from case folders.',self.telemetry),('Web assessment planner','Plan 100 authorized, bounded web security assessment capabilities.',self.web_assessment),('Generate 50 ops personas','Create structured authorized red/purple/blue prompts.',self.prompts),('Resilience planner','Plan 100 controlled resilience and recovery capabilities.',self.resilience),('New purple-team case','Create scope, timeline, evidence, notes, and after-action files.',self.case),('Environment locker','Create or inspect a private .env template.',self.env_init)]
        for title,desc,cmd in cards:
            f=ttk.LabelFrame(right,text=title); f.pack(fill='x',pady=5); ttk.Label(f,text=desc,wraplength=500).pack(side='left',padx=8,pady=8); ttk.Button(f,text='Open',command=cmd).pack(side='right',padx=8)
        ttk.Label(right,text='Current task path').pack(anchor='w',pady=(15,2)); row=ttk.Frame(right); row.pack(fill='x'); self.path=tk.StringVar(value=self.state.get('recent_path','')); ttk.Entry(row,textvariable=self.path).pack(side='left',fill='x',expand=True); ttk.Button(row,text='Browse…',command=self.browse).pack(side='left',padx=5); ttk.Button(row,text='Save task',command=self.save_task).pack(side='left')
        ttk.Label(right,text='Activity').pack(anchor='w',pady=(15,2)); self.log=tk.Text(right,height=8,wrap='word',state='disabled'); self.log.pack(fill='both',expand=True)

    def log_line(self,text): self.log.configure(state='normal'); self.log.insert('end',text+'\n'); self.log.see('end'); self.log.configure(state='disabled')
    def browse(self):
        p=filedialog.askdirectory(title='Choose task/evidence folder') or filedialog.askopenfilename(title='Choose task file')
        if p: self.path.set(p); self.state['recent_path']=p; self.save_state()
    def save_task(self):
        p=self.path.get().strip()
        if not p: messagebox.showinfo('Task path','Choose a file or folder first.'); return
        task={'type':'custom','path':p,'pinned':False,'updated':datetime.now(timezone.utc).isoformat()}; self.state.setdefault('tasks',[]); self.state['tasks']=[x for x in self.state['tasks'] if not (x.get('type')=='custom' and x.get('path')==p)]; self.state['tasks'].insert(0,task); self.state['tasks']=self.state['tasks'][:50]; self.save_state(); self.refresh(); self.status.set('Task saved')
    def refresh(self):
        for x in self.tasks.get_children(): self.tasks.delete(x)
        for i,t in enumerate(self.state.get('tasks',[])):
            self.tasks.insert('', 'end', iid=str(i), values=('★' if t.get('pinned') else '',t.get('type','task'),t.get('path','')))
    def selected_index(self):
        s=self.tasks.selection(); return int(s[0]) if s else None
    def use_selected(self):
        i=self.selected_index()
        if i is not None: self.path.set(self.state['tasks'][i].get('path','')); self.status.set('Selected task loaded')
    def toggle_pin(self):
        i=self.selected_index()
        if i is not None: self.state['tasks'][i]['pinned']=not self.state['tasks'][i].get('pinned',False); self.save_state(); self.refresh()
    def forget(self):
        i=self.selected_index()
        if i is not None: self.state['tasks'].pop(i); self.save_state(); self.refresh()
    def remember(self,kind,path):
        self.state['recent_path']=path; self.state.setdefault('tasks',[]); self.state['tasks']=[x for x in self.state['tasks'] if not (x.get('type')==kind and x.get('path')==path)]; self.state['tasks'].insert(0,{'type':kind,'path':path,'pinned':False,'updated':datetime.now(timezone.utc).isoformat()}); self.state['tasks']=self.state['tasks'][:50]; self.save_state(); self.refresh()
    def chosen_or_browse(self):
        p=self.path.get().strip()
        if p and Path(p).exists(): return p
        return filedialog.askdirectory(title='Choose input folder')
    def parse(self):
        p=self.chosen_or_browse()
        if p: self.remember('parse',p); self.launch('parse_evidence.py',p)
    def review(self):
        p=self.chosen_or_browse()
        if p: self.remember('review',p); self.launch('code_review.py',p)
    def telemetry(self):
        root=filedialog.askdirectory(title='Choose engagements root')
        if not root: return
        out=filedialog.askdirectory(title='Choose report output folder')
        if out: self.remember('telemetry',root); self.launch('engagement_telemetry.py',root,'--out',out)
    def web_assessment(self):
        out=filedialog.asksaveasfilename(title='Save 100-feature web assessment plan',initialfile='armada-web-assessment-plan.md',defaultextension='.md')
        if out: self.launch('web_assessment_features.py','plan','--output',out)
    def prompts(self):
        out=filedialog.asksaveasfilename(title='Save 50 prompts',initialfile='armada-ops-prompts.md',defaultextension='.md')
        if out: self.launch('ops_prompt_generator.py','--count','50','--format','md','--output',out)
    def resilience(self):
        out=filedialog.asksaveasfilename(title='Save 100-feature resilience plan',initialfile='armada-resilience-plan.md',defaultextension='.md')
        if out: self.launch('resilience_features.py','plan','--output',out)
    def case(self):
        out=filedialog.askdirectory(title='Choose engagement root')
        if not out: return
        scenario=simpledialog.askstring('Scenario','Enter a safe scenario name:\nphishing-simulation, vishing-tabletop, smishing-simulation, helpdesk-verification, physical-tabletop, osint-passive, vendor-pretext-tabletop, incident-response-inject, executive-tabletop, developer-awareness',parent=self)
        if not scenario: return
        case_id=simpledialog.askstring('Case ID','Enter a case ID, for example case-001:',parent=self)
        if not case_id: return
        self.launch('purple_set_kit.py','init','--root',out,'--case-id',case_id,'--scenario',scenario.strip())
        self.remember('engagement',str(Path(out)/case_id))
    def env_init(self):
        out=filedialog.askdirectory(title='Choose private environment folder')
        if out: self.launch('env_locker.py','init','--path',str(Path(out)/'.env'))
    def launch(self,script,*args):
        cmd=[sys.executable,str(self.root/script),*args]; self.log_line('$ '+' '.join(cmd))
        def run():
            try:
                r=subprocess.run(cmd,cwd=self.root,capture_output=True,text=True)
                msg=(r.stdout or r.stderr).strip().splitlines()[-1:] or ['done']
                self.after(0,lambda:self.status.set(msg[0][:180])); self.after(0,lambda:self.log_line('\n'.join(msg)))
            except Exception as e: self.after(0,lambda:self.log_line(str(e)))
        threading.Thread(target=run,daemon=True).start()
    def help(self):
        messagebox.showinfo('Armada safety','Armada is local and defensive. It never executes imported scripts, sends social-engineering messages, harvests credentials, or contacts targets. Pinned tasks are stored locally in the Armada state file. Keep raw recovery outputs and .env files private. “Bulletproof” is not guaranteed; review scope, backups, permissions, and rollback before production use.')

if __name__=='__main__': Dashboard().mainloop()
