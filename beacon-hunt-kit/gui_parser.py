#!/usr/bin/env python3
"""Cross-platform GUI for the read-only evidence parser.

Uses only Python standard-library Tkinter and the local parse_evidence module.
No input file is executed or modified.
"""
from __future__ import annotations
import json, os, queue, subprocess, sys, threading, traceback
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import parse_evidence
import code_review

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Beacon Hunt AIO — WSL + Windows Evidence Parser')
        self.geometry('850x620')
        self.minsize(720, 500)
        self.events = queue.Queue()
        self.worker = None
        self._build()
        self.after(100, self._drain_events)

    def _build(self):
        pad = {'padx': 10, 'pady': 6}
        top = ttk.Frame(self); top.pack(fill='x', **pad)
        ttk.Label(top, text='Input folder or file:').grid(row=0, column=0, sticky='w')
        self.input_var = tk.StringVar()
        ttk.Entry(top, textvariable=self.input_var).grid(row=0, column=1, sticky='ew', padx=6)
        ttk.Button(top, text='Browse…', command=self.choose_input).grid(row=0, column=2)
        ttk.Label(top, text='Output folder:').grid(row=1, column=0, sticky='w')
        self.output_var = tk.StringVar(value=str(Path.cwd() / 'parsed-output'))
        ttk.Entry(top, textvariable=self.output_var).grid(row=1, column=1, sticky='ew', padx=6)
        ttk.Button(top, text='Choose…', command=self.choose_output).grid(row=1, column=2)
        top.columnconfigure(1, weight=1)

        options = ttk.LabelFrame(self, text='Options')
        options.pack(fill='x', **pad)
        self.all_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(options, text='Parse all regular files (otherwise recognized extensions only)', variable=self.all_var).pack(anchor='w', padx=8, pady=4)
        row = ttk.Frame(options); row.pack(fill='x', padx=8, pady=4)
        ttk.Label(row, text='Maximum file size (MiB):').pack(side='left')
        self.max_var = tk.StringVar(value='50')
        ttk.Entry(row, textvariable=self.max_var, width=8).pack(side='left', padx=8)
        ttk.Label(row, text='Outputs include files.jsonl/csv, tokens.jsonl/csv, summary.json').pack(side='left')

        actions = ttk.Frame(self); actions.pack(fill='x', **pad)
        self.run_button = ttk.Button(actions, text='Run read-only parse', command=self.start)
        self.run_button.pack(side='left')
        ttk.Button(actions, text='Syntax / placeholders', command=self.open_code_review).pack(side='left', padx=8)
        ttk.Button(actions, text='Open output folder', command=self.open_output).pack(side='left', padx=8)
        ttk.Button(actions, text='About / safety', command=self.about).pack(side='right')

        self.progress = ttk.Progressbar(self, mode='indeterminate')
        self.progress.pack(fill='x', **pad)
        self.status = tk.StringVar(value='Ready. Input is never executed or modified.')
        ttk.Label(self, textvariable=self.status).pack(anchor='w', **pad)
        frame = ttk.LabelFrame(self, text='Run summary / messages')
        frame.pack(fill='both', expand=True, **pad)
        self.log = tk.Text(frame, wrap='word', state='disabled', height=20)
        self.log.pack(side='left', fill='both', expand=True)
        scroll = ttk.Scrollbar(frame, command=self.log.yview); scroll.pack(side='right', fill='y')
        self.log.configure(yscrollcommand=scroll.set)

    def write_log(self, text):
        self.log.configure(state='normal'); self.log.insert('end', text + '\n'); self.log.see('end'); self.log.configure(state='disabled')

    def choose_input(self):
        path = filedialog.askdirectory(title='Select evidence folder')
        if path: self.input_var.set(path)

    def choose_output(self):
        path = filedialog.askdirectory(title='Select output folder')
        if path: self.output_var.set(path)

    def start(self):
        if self.worker and self.worker.is_alive(): return
        source = self.input_var.get().strip()
        if not source or not Path(source).exists():
            messagebox.showerror('Input required', 'Choose an existing Windows or WSL-accessible file/folder.\n\nWindows examples: C:\\Evidence or \\\\wsl$\\Ubuntu\\home\\user\\evidence\nWSL examples: /mnt/c/Evidence or /home/user/evidence')
            return
        try: limit = int(self.max_var.get()); assert limit > 0
        except Exception:
            messagebox.showerror('Invalid size', 'Maximum file size must be a positive integer in MiB.'); return
        self.run_button.configure(state='disabled'); self.progress.start(10); self.status.set('Parsing read-only…')
        self.write_log('Input: ' + source)
        self.worker = threading.Thread(target=self._run, args=(Path(source), Path(self.output_var.get()), self.all_var.get(), limit), daemon=True)
        self.worker.start()

    def _run(self, source, output, include_all, limit):
        try:
            parse_evidence.MAX_FILE = limit * 1024 * 1024
            root = source.resolve(); out = output.expanduser().resolve(); out.mkdir(parents=True, exist_ok=True)
            files = [root] if root.is_file() else [p for p in root.rglob('*') if p.is_file()]
            if not include_all:
                files = [p for p in files if p.suffix.lower() in parse_evidence.TEXT_EXTS or p.suffix.lower() in {'.exe','.dll','.bin','.dat','.pdf'}]
            rows=[]; token_rows=[]
            for i, p in enumerate(sorted(files), 1):
                try:
                    row=parse_evidence.parse_file(p, root if root.is_dir() else p.parent, include_raw=True)
                    token_rows.extend(row.pop('_token_findings', [])); rows.append(row)
                    if i % 25 == 0: self.events.put(('log', f'Processed {i}/{len(files)} files'))
                except Exception as e:
                    rows.append({'path':str(p), 'read_status':'error', 'error':str(e)})
            with (out/'files.jsonl').open('w', encoding='utf-8') as f:
                for r in rows: f.write(json.dumps(r, ensure_ascii=False)+'\n')
            fields=['path','name','extension','size','sha256','modified_utc','read_status','urls','ipv4','domains','beacon_terms','token_count','token_types','possible_secret_keys']
            import csv
            with (out/'files.csv').open('w', newline='', encoding='utf-8') as f:
                w=csv.DictWriter(f, fieldnames=fields); w.writeheader()
                for r in rows: w.writerow({k: json.dumps(r.get(k,[]), ensure_ascii=False) if isinstance(r.get(k),list) else r.get(k,'') for k in fields})
            with (out/'tokens.jsonl').open('w', encoding='utf-8') as f:
                for r in token_rows: f.write(json.dumps(r, ensure_ascii=False)+'\n')
            tf=['token_type','path','line','sha256','masked','raw_value','metadata']
            with (out/'tokens.csv').open('w', newline='', encoding='utf-8') as f:
                w=csv.DictWriter(f, fieldnames=tf); w.writeheader()
                for r in token_rows: w.writerow({k: json.dumps(r.get(k,{}), ensure_ascii=False) if isinstance(r.get(k),dict) else r.get(k,'') for k in tf})
            from collections import Counter
            summary={'input':str(root),'files_seen':len(rows),'token_findings':len(token_rows),'token_types':Counter(r['token_type'] for r in token_rows),'raw_values_included':True,'outputs':['files.jsonl','files.csv','tokens.jsonl','tokens.csv','summary.json']}
            (out/'summary.json').write_text(json.dumps(summary, indent=2, default=dict)+'\n')
            self.events.put(('done', out, summary))
        except Exception:
            self.events.put(('error', traceback.format_exc()))

    def _drain_events(self):
        try:
            while True:
                event=self.events.get_nowait()
                if event[0]=='log': self.write_log(event[1])
                elif event[0]=='done':
                    _, out, summary=event; self.progress.stop(); self.run_button.configure(state='normal'); self.status.set('Complete — read-only parse finished.')
                    self.write_log(json.dumps(summary, indent=2, default=dict)); self.write_log('Output: '+str(out))
                    messagebox.showinfo('Parse complete', f"Processed {summary['files_seen']} files.\nFound {summary['token_findings']} token/PII candidates.\n\nOutput: {out}")
                elif event[0]=='error':
                    self.progress.stop(); self.run_button.configure(state='normal'); self.status.set('Failed.'); self.write_log(event[1]); messagebox.showerror('Parse failed', event[1])
        except queue.Empty: pass
        self.after(100, self._drain_events)

    def open_output(self):
        p=Path(self.output_var.get()).expanduser()
        if not p.exists(): messagebox.showinfo('Output not found', 'Run a parse first or choose an existing output folder.'); return
        try:
            if sys.platform.startswith('win'): os.startfile(str(p))
            elif sys.platform == 'darwin': subprocess.Popen(['open', str(p)])
            else: subprocess.Popen(['xdg-open', str(p)])
        except Exception as e: messagebox.showerror('Cannot open folder', str(e))

    def open_code_review(self):
        win=tk.Toplevel(self); win.title('Syntax, placeholders, and safe formatting fixes'); win.geometry('780x520')
        box=ttk.Frame(win); box.pack(fill='x', padx=10, pady=10)
        src=tk.StringVar(value=self.input_var.get()); report=tk.StringVar(value=str(Path.cwd()/'code-review.json')); fixed=tk.StringVar(value=str(Path.cwd()/'fixed-source'))
        ttk.Label(box,text='Script/file folder:').grid(row=0,column=0,sticky='w'); ttk.Entry(box,textvariable=src).grid(row=0,column=1,sticky='ew',padx=6); ttk.Button(box,text='Browse…',command=lambda: src.set(filedialog.askdirectory())).grid(row=0,column=2)
        ttk.Label(box,text='Report JSON:').grid(row=1,column=0,sticky='w'); ttk.Entry(box,textvariable=report).grid(row=1,column=1,sticky='ew',padx=6); ttk.Button(box,text='Save as…',command=lambda: report.set(filedialog.asksaveasfilename(defaultextension='.json'))).grid(row=1,column=2)
        fix=tk.BooleanVar(value=True); ttk.Checkbutton(box,text='Write safe formatted copies (trailing whitespace/newlines only)',variable=fix).grid(row=2,column=1,sticky='w')
        box.columnconfigure(1,weight=1)
        log=tk.Text(win,wrap='word',state='disabled'); log.pack(fill='both',expand=True,padx=10,pady=6)
        def put(s): log.configure(state='normal'); log.insert('end',s+'\n'); log.see('end'); log.configure(state='disabled')
        def run():
            if not src.get() or not Path(src.get()).exists(): messagebox.showerror('Input required','Choose an existing script file or folder.',parent=win); return
            button.configure(state='disabled'); put('Checking without executing source files…')
            def work():
                try:
                    fixed_dir=Path(fixed.get()) if fix.get() else None
                    result=code_review.scan_path(Path(src.get()),fixed_dir)
                    Path(report.get()).expanduser().write_text(json.dumps(result,indent=2)+'\n')
                    win.after(0,lambda: (put(json.dumps(result,indent=2)),put('Report: '+report.get()),button.configure(state='normal')))
                except Exception as e: win.after(0,lambda: (put(str(e)),button.configure(state='normal')))
            threading.Thread(target=work,daemon=True).start()
        button=ttk.Button(win,text='Check scripts',command=run); button.pack(pady=8)

    def about(self):
        messagebox.showinfo('Safety', 'This tool is a local parser. It never executes input files, JavaScript, binaries, shell commands, or embedded documents, and it makes no network connections. Token reports include raw values for personal-file recovery; keep the output folder private.')

if __name__ == '__main__':
    try: App().mainloop()
    except tk.TclError as e:
        print('Tkinter GUI could not start:', e, file=sys.stderr); sys.exit(2)
