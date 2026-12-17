#!/usr/bin/env python3
"""DLSU DECEE Thesis Configuration V11 editor. Python 3.9+, standard library only."""
from pathlib import Path
import re
import os
import subprocess
import sys
import tempfile
import tkinter as tk
import calendar
from datetime import date, datetime
from tkinter import simpledialog
from dlsu_academic_catalog import DEGREE_TYPES, PROGRAMS, infer_program, DECEE, GCOE, LADDER, MEP, BS, MS, PHD
from tkinter import ttk, messagebox, filedialog

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / 'DLSUdtp_out' / '_LaTeX' / 'manuscript' / '00config.tex'
META = [('document-type','Document type'),('college','College'),('department','Department'),('degree-type','Degree type'),('degree','Degree'),('degree-abbreviation','Degree abbreviation'),('group-id','Group ID'),('title','Thesis title'),('keywords','Keywords'),('defense-date','Defense date (or today)')]
PEOPLE = [('adviser','Adviser'),('chair','Panel chair'),('examiner-a','Examiner A'),('examiner-b','Examiner B'),('examiner-c','Examiner C (PhD)'),('examiner-d','Examiner D (PhD)'),('rasd-name','Department Chair (graduate approval)'),('dean','Dean')]
BOOLS = [('draft','Show writing guides'),('line-numbers','Show line numbers'),('figures','Show figures'),('show-group-id','Show group ID'),('finished','Finished Document'),('signed-approval-sheet','Include signed approval sheet'),('graduate','Graduate manuscript'),('phd','PhD dissertation'),('results-and-discussions','Results and discussions'),('conclusions','Conclusions'),('publications','Publication list'),('vita','Author biographies'),('index','Index')]
OTHER = [('approval-undergraduate','Undergraduate approval PDF'),('approval-graduate','Graduate approval PDF'),('hyphenation','Custom hyphenation')]
PARTS = [('M06','Introduction'),('M07','Literature review'),('M08','Theoretical considerations'),('M09','Design considerations'),('M10','Methodology'),('M11','Results and discussions'),('M12','Conclusions')]
STAGES = {'PRO1': tuple(k for k,_ in PARTS[:2]), 'PRO2': tuple(k for k,_ in PARTS[:5]), 'PRO3': tuple(k for k,_ in PARTS)}
CHAPTER_FILES = {
    'M06': 'M06introduction.tex',
    'M07': 'M07literature_review.tex',
    'M08': 'M08theoretical_considerations.tex',
    'M09': 'M09design_considerations.tex',
    'M10': 'M10methodology.tex',
    'M11': 'M11results_and_discussions.tex',
    'M12': 'M12conclusions.tex',
}
CHAPTER_UNLOCK = {key: next(stage for stage, ids in STAGES.items() if key in ids)
                  for key, _ in PARTS}

def chapter_access(stage, key):
    if key in STAGES.get(stage, ()):
        return True, ''
    if stage not in STAGES:
        return False, 'Select a PRO stage'
    return False, 'Unlocked at ' + CHAPTER_UNLOCK[key]

def infer_stage(include_only):
    if include_only == 'all': return 'PRO3'
    main = {p.strip() for p in include_only.split(',') if p.strip().startswith('M')}
    return next((stage for stage, ids in STAGES.items() if main == set(ids)), '')

DEFAULT_APPENDICES=[('A01ethics_clearance','Student Research Ethics Clearance'),('A02answers_to_questions','Answers to Questions'),('A03revisions_to_the_proposal','Revisions to the Proposal'),('A04revisions_to_the_final','Revisions to the Final'),('A05usage_examples','Usage Examples'),('A06publication','Publication List and Award'),('A07vita','Vita'),('A08article_papers','Article Paper(s)')]
APPENDIX_DEFAULT = ', '.join('{'+a+'}{'+b+'}' for a,b in DEFAULT_APPENDICES)
def document_type(degree_type, proposal):
    return ('Dissertation' if degree_type == PHD else 'Thesis') + (' Proposal' if proposal else '')

def title_key(k): return 'rasd-title' if k == 'rasd-name' else k + '-title'
KEYS = {k for k,_ in META+BOOLS+OTHER} | {k for k,_ in PEOPLE} | {title_key(k) for k,_ in PEOPLE} | {'authors','bibliography-style','include-only'}

def escaped(s, i):
    n = 0
    while i > 0 and s[i-1] == '\\': n += 1; i -= 1
    return n % 2 == 1

def mask_comments(s):
    out = list(s); i = 0
    while i < len(s):
        if s[i] == '%' and not escaped(s,i):
            while i < len(s) and s[i] not in '\r\n': out[i] = ' '; i += 1
        else: i += 1
    return ''.join(out)

def group_end(s, start):
    depth = 0
    for i in range(start,len(s)):
        if escaped(s,i): continue
        if s[i]=='{': depth += 1
        elif s[i]=='}':
            depth -= 1
            if depth == 0: return i
    raise ValueError('Unbalanced braces in configuration.')

def split_spans(s, start, end):
    depth = 0; a = start
    for i in range(start,end):
        if escaped(s,i): continue
        c=s[i]
        if c=='{': depth += 1
        elif c=='}': depth -= 1
        elif c==',' and depth==0:
            yield a,i; a=i+1
    yield a,end

def unbrace(s):
    s=s.strip()
    if s.startswith('{') and group_end(s,0)==len(s)-1: return s[1:-1].strip()
    return s

def parse(text):
    masked=mask_comments(text)
    matches=list(re.finditer(r'\\ThesisSetup\s*\{',masked))
    if len(matches)!=1: raise ValueError('Expected exactly one active \\ThesisSetup{...} block (Configuration V2).')
    start=matches[0].end()-1; end=group_end(masked,start)
    values={}; spans={}
    for a,b in split_spans(masked,start+1,end):
        if not masked[a:b].strip(): continue
        m=re.match(r'\s*([a-z][a-z0-9-]*)\s*=\s*',masked[a:b])
        if not m: raise ValueError('Unsupported configuration entry: '+masked[a:b].strip()[:80])
        k=m.group(1); x=a+m.end(); y=b
        while y>x and masked[y-1].isspace(): y-=1
        if k in values: raise ValueError('Duplicate setting: '+k)
        # A zero-length unbraced value is supported.
        x=min(x,y)
        values[k]=unbrace(masked[x:y]); spans[k]=(x,y)
    missing=KEYS-values.keys()
    if missing: raise ValueError('Missing V2 settings: '+', '.join(sorted(missing)))
    values.setdefault('appendices',APPENDIX_DEFAULT)
    return values,spans

def authors_parse(s):
    result=[]
    for a,b in split_spans(s,0,len(s)):
        item=s[a:b].strip()
        if not item: continue
        pair=[]
        for _ in range(2):
            if not item.startswith('{'): raise ValueError('Invalid author pair: '+item)
            e=group_end(item,0); pair.append(item[1:e]); item=item[e+1:].strip()
        if item: raise ValueError('Unexpected text in author pair: '+item)
        result.append(tuple(pair))
    if not result: raise ValueError('At least one author is required.')
    return result

def author_value(rows):
    return '\n    '+',\n    '.join('{'+a+'}{'+b+'}' for a,b in rows)+'\n  '

def validate_tex(s, name):
    depth=0
    for i,c in enumerate(s):
        if escaped(s,i): continue
        if c=='%': raise ValueError(f'{name}: use \\% for a percent sign, or enable plain-text escaping.')
        if c=='{': depth+=1
        elif c=='}': depth-=1
        if depth<0: raise ValueError(f'{name}: unmatched closing brace.')
    if depth: raise ValueError(f'{name}: unmatched opening brace.')
    if len(s)-len(s.rstrip('\\')) & 1: raise ValueError(f'{name}: trailing backslash.')

ESCAPES={'&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','\\':r'\textbackslash{}'}
def escape_plain(s): return ''.join(ESCAPES.get(c,c) for c in s)

def patch(text, updates):
    old,spans=parse(text)
    replacements=[]
    for k,v in updates.items():
        if k not in old: raise ValueError('Unknown setting: '+k)
        if v.strip()==old[k]: continue
        validate_tex(v,k)
        if k not in spans:
            masked=mask_comments(text); start=re.search(r'\\ThesisSetup\s*\{',masked).end()-1; end=group_end(masked,start)
            pos=end
            prefix='' if masked[start+1:end].rstrip().endswith(',') else ','
            replacements.append((pos,pos,prefix+'\n  '+k+' = {'+v+'}\n'))
        else:
            x,y=spans[k]
            replacements.append((x,y,'{'+v+'}'))
    for x,y,v in sorted(replacements,reverse=True): text=text[:x]+v+text[y:]
    actual,_=parse(text)
    for k,v in updates.items():
        if actual[k]!=v.strip(): raise ValueError('Could not safely serialize '+k)
    return text

class Editor:
    def __init__(self, root):
        self.root=root; self.path=CONFIG; self.original=None; self.values={}; self.vars={}; self.author_rows=[]; self.part_vars={}; self.author_baseline=[]
        root.title('DLSU DECEE | Thesis configurator'); root.geometry('960x720'); root.minsize(720,560)
        style=ttk.Style(root)
        if 'vista' in style.theme_names(): style.theme_use('vista')
        top=ttk.Frame(root,padding=(18,14)); top.pack(fill='x')
        ttk.Label(top,text='Thesis configurator',font=('TkDefaultFont',19,'bold')).pack(anchor='w')
        self.path_label=ttk.Label(top,text=''); self.path_label.pack(anchor='w')
        ttk.Label(top,text='Edit settings here, save, then commit 00config.tex to GitHub.').pack(anchor='w',pady=(5,0))
        self.tabs=ttk.Notebook(root); self.tabs.pack(fill='both',expand=True,padx=18,pady=(0,8))
        bottom=ttk.Frame(root,padding=(18,8)); bottom.pack(fill='x')
        self.plain=tk.BooleanVar(value=False)
        ttk.Checkbutton(bottom,text='Treat edited titles and names as plain text (escape LaTeX symbols)',variable=self.plain).pack(anchor='w')
        ttk.Label(bottom,text='On: type & or % normally. Off: LaTeX commands and escapes are allowed. Chapter files are unaffected.').pack(anchor='w',pady=(0,6))
        self.status=tk.StringVar(value=''); ttk.Label(bottom,textvariable=self.status,wraplength=580).pack(side='left',fill='x',expand=True)
        self.save_btn=ttk.Button(bottom,text='Save configuration',command=self.save); self.save_btn.pack(side='right',padx=(8,0))
        ttk.Button(bottom,text='Reload',command=self.reload).pack(side='right',padx=(8,0))
        ttk.Button(bottom,text='Open config…',command=self.open_file).pack(side='right')
        root.protocol('WM_DELETE_WINDOW',self.close)
        try: self.load(self.path)
        except (OSError,ValueError) as e:
            self.save_btn.state(['disabled']); self.status.set(str(e)); messagebox.showerror('Cannot load configuration',str(e),parent=root)

    def tab(self,name):
        frame=ttk.Frame(self.tabs,padding=14); self.tabs.add(frame,text=name); return frame
    def entry(self,frame,row,key,label,col=0,width=None):
        ttk.Label(frame,text=label).grid(row=row,column=col,sticky='w',padx=(0,10),pady=5)
        var=tk.StringVar(value=self.values[key]); self.vars[key]=var
        ent=ttk.Entry(frame,textvariable=var,width=width or 55); ent.grid(row=row,column=col+1,sticky='ew',pady=5,padx=(0,8)); return ent
    def load(self,path):
        raw=path.read_bytes(); text=raw.decode('utf-8-sig'); values,_=parse(text); authors=authors_parse(values['authors'])
        for k,_ in BOOLS:
            if values[k] not in ('true','false'): raise ValueError('Invalid Boolean: '+k)
        if values['bibliography-style'] not in ('apalike','IEEEtr'): raise ValueError('Unsupported bibliography style.')
        parts=[] if values['include-only']=='all' else [p.strip() for p in values['include-only'].split(',') if p.strip()]
        appendices=authors_parse(values['appendices']) if values['appendices'].strip() else []
        if len(authors)>5: raise ValueError('At most five authors are supported. Edit 00config.tex to resolve this.')
        if set(parts)-({p for p,_ in PARTS}|{a[:3] for a,b in appendices}|{a for a,b in appendices}): raise ValueError('Unknown partial-build section.')
        self.appendices=appendices; self.appendix_baseline=list(appendices)
        self.path=path; self.original=raw; self.text=text; self.values=values; self.author_baseline=authors
        self.vars={}; self.author_rows=[]; self.author_origins={}; self.part_vars={}; self.appendix_widgets=[]; self.signatory_rows={}; self.approval_rows={}; self.stage=None; self.last_stage=None
        for tab in self.tabs.tabs(): self.tabs.nametowidget(tab).destroy()
        self.path_label.config(text=str(path)); self.build(authors,parts)
        self.save_btn.state(['!disabled']); self.status.set('Loaded. No changes saved yet.')
    def scroll_area(self, parent):
        canvas=tk.Canvas(parent,highlightthickness=0); sb=ttk.Scrollbar(parent,orient='vertical',command=canvas.yview)
        canvas.configure(yscrollcommand=sb.set); sb.pack(side='right',fill='y'); canvas.pack(side='left',fill='both',expand=True)
        f=ttk.Frame(canvas,padding=4); win=canvas.create_window((0,0),window=f,anchor='nw')
        f.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all'))); canvas.bind('<Configure>',lambda e:canvas.itemconfigure(win,width=e.width))
        return f
    def combo(self,f,i,k,l,options,readonly=False):
        ttk.Label(f,text=l).grid(row=i,column=0,sticky='w',padx=(0,10),pady=4)
        v=tk.StringVar(value=self.values[k]); self.vars[k]=v
        w=ttk.Combobox(f,textvariable=v,values=options,state='readonly' if readonly else 'normal',width=60); w.grid(row=i,column=1,sticky='ew',pady=4); return w
    def build(self,authors,parts):
        f=self.scroll_area(self.tab('Thesis details')); f.columnconfigure(1,weight=1)
        self.values_for_ui=dict(self.values)
        self.vars['document-type']=tk.StringVar(value=self.values['document-type'])
        self.vars['finished']=tk.BooleanVar(value=self.values['finished']=='true')
        status_controls=ttk.Frame(f); status_controls.grid(row=0,column=0,columnspan=2,sticky='w',pady=4)
        ttk.Label(status_controls,text='Document type (automatic): ').pack(side='left')
        ttk.Label(status_controls,textvariable=self.vars['document-type']).pack(side='left')
        # These institutional fields are fixed for the DECEE template.
        for row,key,label,value in [(1,'college','College',GCOE),(2,'department','Department',DECEE)]:
            self.vars[key]=tk.StringVar(value=value)
            ttk.Label(f,text=label).grid(row=row,column=0,sticky='w',padx=(0,10),pady=4)
            ttk.Label(f,textvariable=self.vars[key],wraplength=650).grid(row=row,column=1,sticky='w',pady=4)
        self.program = tk.StringVar(value=infer_program(self.values['degree'], self.values['degree-abbreviation']))
        ttk.Label(f,text='Engineering program').grid(row=3,column=0,sticky='w',padx=(0,10),pady=4)
        self.program_combo=ttk.Combobox(f,textvariable=self.program,values=list(PROGRAMS),state='readonly',width=60)
        self.program_combo.grid(row=3,column=1,sticky='ew',pady=4)
        self.type_combo=self.combo(f,4,'degree-type','Degree type',list(PROGRAMS[self.program.get()]),True)
        if self.vars['degree-type'].get()=='Master of Engineering': self.vars['degree-type'].set(MEP)
        self.degree_entry=self.entry(f,5,'degree','Degree')
        self.degree_entry.configure(state='readonly')
        self.abbr_entry=self.entry(f,6,'degree-abbreviation','Degree abbreviation')
        self.abbr_entry.configure(state='readonly')
        for i,(k,l) in enumerate([('group-id','Group ID'),('title','Thesis title'),('keywords','Keywords')],7): self.entry(f,i,k,l)
        self.date_entry=self.entry(f,10,'defense-date','Defense date')
        controls=ttk.Frame(f); controls.grid(row=11,column=1,sticky='w')
        self.today=tk.BooleanVar(value=self.values['defense-date']=='today')
        ttk.Checkbutton(controls,text='Today (at compilation)',variable=self.today,command=self.toggle_date).pack(side='left')
        self.calendar_button=ttk.Button(controls,text='Choose date…',command=self.calendar_popup); self.calendar_button.pack(side='left',padx=8)
        self.toggle_date(initial=True)
        self.entry(f,12,'hyphenation','Custom hyphenation')
        ttk.Label(f,text='Document options',font=('TkDefaultFont',12,'bold')).grid(row=13,column=0,columnspan=2,sticky='w',pady=(14,5))
        flags=ttk.Frame(f); flags.grid(row=14,column=0,columnspan=2,sticky='w')
        i=0
        for k,l in BOOLS:
            if k=='finished': continue  # Initialized above; displayed in Build & Files.
            v=tk.BooleanVar(value=self.values[k]=='true'); self.vars[k]=v
            if k in ('graduate','phd','results-and-discussions','conclusions','signed-approval-sheet'): continue
            ttk.Checkbutton(flags,text=l,variable=v).grid(row=i//2,column=i%2,sticky='w',padx=(0,25),pady=3)
            i+=1
        ttk.Label(f,text='Available degree types follow the engineering program. Degree title, abbreviation, and graduate / PhD mode are automatic.',wraplength=650).grid(row=15,column=0,columnspan=2,sticky='w',pady=8)
        self.ladder_format=ttk.Checkbutton(f,text='Ladderized program: use graduate manuscript and approval format',variable=self.vars['graduate'],command=self.update_level_visibility)
        self.ladder_format.grid(row=16,column=0,columnspan=2,sticky='w',pady=5)
        self.ladder_format.grid_remove()
        f=self.tab('Authors'); self.add_btn=ttk.Button(f,text='+ Add author',command=self.add_author); self.add_btn.pack(anchor='w')
        ttk.Label(f,text='One to five authors. Author count is calculated automatically.').pack(anchor='w',pady=5)
        self.author_frame=ttk.Frame(f); self.author_frame.pack(fill='both',expand=True)
        for a,b in authors: self.add_author(a,b)
        f=self.tab('Signatories'); f.columnconfigure(2,weight=1); self.signatory_rows={}
        ttk.Label(f,text='Role').grid(row=0,column=0,sticky='w'); ttk.Label(f,text='Title').grid(row=0,column=1,sticky='w'); ttk.Label(f,text='Name').grid(row=0,column=2,sticky='w')
        for i,(k,l) in enumerate(PEOPLE,1):
            widgets=[ttk.Label(f,text=l)]; widgets[0].grid(row=i,column=0,sticky='w',pady=6,padx=(0,10))
            for c,key,w in [(1,title_key(k),10),(2,k,45)]:
                v=tk.StringVar(value=self.values[key]); self.vars[key]=v
                ent=ttk.Combobox(f,textvariable=v,width=w,values=['Engr.','Dr.'],state='readonly') if c==1 else ttk.Entry(f,textvariable=v,width=w)
                ent.grid(row=i,column=c,sticky='ew',padx=(0,8),pady=6); widgets.append(ent)
            self.signatory_rows[k]=widgets
        self.vars['signed-approval-sheet'].trace_add('write',lambda *_:self.update_signatories()); self.vars['finished'].trace_add('write',lambda *_:self.status_changed('finished'))
        self.vars['degree-type'].trace_add('write',lambda *_:self.degree_changed())
        self.program.trace_add('write',lambda *_:self.program_changed())
        self.program_changed()
        f=self.scroll_area(self.tab('Build & Files')); f.columnconfigure(1,weight=1)
        self.stage=tk.StringVar(value=infer_stage(self.values['include-only']))
        self.last_stage=self.stage.get()
        ttk.Label(f,text='Thesis stage').grid(row=0,column=0,sticky='w',padx=(0,10),pady=5)
        stage_combo=ttk.Combobox(f,textvariable=self.stage,values=list(STAGES),state='readonly',width=20)
        stage_combo.grid(row=0,column=1,sticky='w',pady=5)
        self.finished_checkbox=ttk.Checkbutton(f,text='Finished Document',variable=self.vars['finished'])
        self.finished_checkbox.grid(row=0,column=2,sticky='w',padx=(10,0),pady=5)
        self.finished_checkbox.grid_remove()
        self.stage_summary=tk.StringVar()
        ttk.Label(f,textvariable=self.stage_summary,wraplength=680,justify='left').grid(row=1,column=0,columnspan=3,sticky='w',pady=6)
        chapters=ttk.LabelFrame(f,text='Manuscript chapters',padding=(10,6))
        chapters.grid(row=2,column=0,columnspan=3,sticky='ew',pady=8)
        chapters.columnconfigure(0,weight=1)
        self.chapter_widgets={}
        for i,(key,label) in enumerate(PARTS,1):
            button=ttk.Button(chapters,text=f'{i}. {label}',
                              command=lambda part=key:self.open_chapter(part))
            button.grid(row=i-1,column=0,sticky='ew',padx=(0,12),pady=2)
            hint=ttk.Label(chapters,text='',foreground='#777777',width=22)
            hint.grid(row=i-1,column=1,sticky='w',pady=2)
            self.chapter_widgets[key]=(button,hint)

        self.combo(f,3,'bibliography-style','Bibliography style',['apalike','IEEEtr'],True)
        ttk.Label(f,text='Bibliography source: manuscript/M13references.bib').grid(row=4,column=0,columnspan=3,sticky='w',pady=4)
        ttk.Checkbutton(f,text='Include signed approval sheet (requires Finished Document)',variable=self.vars['signed-approval-sheet']).grid(row=5,column=0,columnspan=3,sticky='w',pady=4)
        for i,(k,l) in enumerate(OTHER[:2],6):
            entry=self.entry(f,i,k,l)
            label=f.grid_slaves(row=i,column=0)[0]
            browse=ttk.Button(f,text='Browse…',command=lambda key=k:self.browse_pdf(key)); browse.grid(row=i,column=2,pady=5)
            self.approval_rows[k]=[label,entry,browse]
        ttk.Label(f,text='Place the signed PDF in _LaTeX/figure/ (or another folder inside _LaTeX). Only the active degree format is shown. Commit the PDF with the configuration.',wraplength=680).grid(row=8,column=0,columnspan=3,sticky='w',pady=6)
        self.update_level_visibility()
        ttk.Separator(f).grid(row=9,column=0,columnspan=3,sticky='ew',pady=8)
        bar=ttk.Frame(f); bar.grid(row=10,column=0,columnspan=3,sticky='w',pady=(8,4))
        ttk.Label(bar,text='Appendices',font=('TkDefaultFont',11,'bold')).pack(side='left',padx=(0,10))
        ttk.Button(bar,text='+ Add existing .tex',command=self.add_appendix).pack(side='left',padx=3)
        ttk.Button(bar,text='+ Create appendix',command=self.create_appendix).pack(side='left',padx=3)
        ttk.Label(f,text='PRO1 / PRO2: select optional appendices. PRO3: all registered appendices are eligible; publication and vita switches still apply. Remove unregisters a file without deleting it.',wraplength=680).grid(row=11,column=0,columnspan=3,sticky='w',pady=4)
        self.appendix_frame=ttk.Frame(f); self.appendix_frame.grid(row=12,column=0,columnspan=3,sticky='ew')
        self.appendix_vars={a:tk.BooleanVar(value=self.stage.get()=='PRO3' or a[:3] in parts or a in parts) for a,b in self.appendices}
        self.render_appendices()
        self.stage.trace_add('write',lambda *_:self.stage_changed())
        self.stage_changed(initial=True)
    def stage_changed(self,initial=False):
        stage=self.stage.get()
        self.update_chapter_buttons()
        if stage != 'PRO3':
            self.finished_checkbox.grid_remove()
            if self.vars['finished'].get(): self.vars['finished'].set(False)
        else:
            self.finished_checkbox.grid()
        self.document_changed()
        if stage not in STAGES:
            self.stage_summary.set('The existing custom selection does not match a PRO preset. Choose a stage before saving.')
            return
        if not initial and stage!=self.last_stage and self.last_stage=='PRO3':
            for v in self.appendix_vars.values(): v.set(False)
        self.vars['results-and-discussions'].set(stage=='PRO3')
        self.vars['conclusions'].set(stage=='PRO3')
        status='Proposal' if stage=='PRO1' else 'Non-proposal manuscript'
        self.stage_summary.set(status+'. Included chapters: '+', '.join(l for k,l in PARTS if k in STAGES[stage])+'.'+(' Finished Document is available only in PRO3.' if stage!='PRO3' else ''))
        self.last_stage=stage
        self.toggle_parts()
    def update_chapter_buttons(self):
        for key,(button,hint) in self.chapter_widgets.items():
            enabled,reason=chapter_access(self.stage.get(),key)
            button.state(['!disabled'] if enabled else ['disabled'])
            hint.configure(text=reason)

    def open_chapter(self,key):
        # A chapter shortcut never changes the current stage or manuscript.
        if not chapter_access(self.stage.get(),key)[0]:
            return
        path=self.path.parent/CHAPTER_FILES[key]
        if not path.is_file():
            messagebox.showerror('Chapter file not found',str(path),parent=self.root)
            return
        try:
            path=path.resolve()
            if sys.platform=='win32':
                os.startfile(str(path))
            else:
                subprocess.Popen(['open' if sys.platform=='darwin' else 'xdg-open',str(path)])
            self.status.set('Requested opening '+path.name+' in your default editor.')
        except OSError as e:
            messagebox.showerror('Cannot open chapter',
                f'{path}\n\n{e}\n\nOpen the file in your LaTeX editor manually, or associate .tex files with it.',
                parent=self.root)

    def program_changed(self,event=None):
        presets=PROGRAMS[self.program.get()]
        self.type_combo.configure(values=list(presets))
        if self.vars['degree-type'].get() not in presets:
            self.vars['degree-type'].set(BS)
        else:
            self.degree_changed()
    def degree_changed(self,event=None):
        kind=self.vars['degree-type'].get()
        degree,code=PROGRAMS[self.program.get()].get(kind, ('',''))
        self.vars['degree'].set(degree)
        self.vars['degree-abbreviation'].set(code)
        doctoral=kind==PHD
        if kind!=LADDER: self.vars['graduate'].set(kind in (MEP,MS,PHD))
        self.vars['phd'].set(doctoral)
        self.document_changed()
        self.update_level_visibility()
    def update_level_visibility(self):
        ladder=self.vars['degree-type'].get()==LADDER
        if ladder: self.ladder_format.grid()
        else: self.ladder_format.grid_remove()
        self.update_signatories()
        active='approval-graduate' if self.vars['graduate'].get() else 'approval-undergraduate'
        for k,widgets in self.approval_rows.items():
            for w in widgets: w.grid() if k==active else w.grid_remove()
    def status_changed(self,source):
        stage=self.stage.get() if self.stage is not None else infer_stage(self.values['include-only'])
        if stage!='PRO3' and self.vars['finished'].get():
            self.vars['finished'].set(False)
        self.document_changed()
        self.update_signatories()
    def document_changed(self,event=None):
        # Only PRO1 is a proposal. Degree type determines thesis/dissertation.
        stage=self.stage.get() if self.stage is not None else infer_stage(self.values['include-only'])
        self.vars['document-type'].set(document_type(self.vars['degree-type'].get(),stage=='PRO1'))
    def update_signatories(self):
        if not hasattr(self,'signatory_rows'): return
        for k,widgets in self.signatory_rows.items():
            visible=(k not in ('examiner-c','examiner-d') or self.vars['phd'].get()) and (k!='rasd-name' or (self.vars['graduate'].get() and self.vars['finished'].get() and not self.vars['signed-approval-sheet'].get()))
            for w in widgets: w.grid() if visible else w.grid_remove()
    def toggle_date(self,initial=False):
        if self.today.get(): self.vars['defense-date'].set('today')
        elif self.vars['defense-date'].get()=='today': self.vars['defense-date'].set(date.today().strftime('%B %d, %Y'))
        state='disabled' if self.today.get() else 'normal'; self.date_entry.configure(state=state); self.calendar_button.configure(state=state)
    def calendar_popup(self):
        try: selected=datetime.strptime(self.vars['defense-date'].get(),'%B %d, %Y').date()
        except ValueError: selected=date.today()
        win=tk.Toplevel(self.root); win.title('Choose defense date'); win.transient(self.root); win.grab_set(); year=selected.year; month=selected.month
        head=ttk.Frame(win,padding=8); head.pack(fill='x'); lbl=ttk.Label(head,width=20,anchor='center'); grid=ttk.Frame(win,padding=8); grid.pack()
        def render():
            lbl.config(text=f'{calendar.month_name[month]} {year}')
            for w in grid.winfo_children(): w.destroy()
            for i,d in enumerate(['Mo','Tu','We','Th','Fr','Sa','Su']): ttk.Label(grid,text=d).grid(row=0,column=i)
            for r,week in enumerate(calendar.monthcalendar(year,month),1):
                for c,d in enumerate(week):
                    if d: ttk.Button(grid,text=str(d),width=4,command=lambda n=d:choose(n)).grid(row=r,column=c,padx=2,pady=2)
        def move(delta):
            nonlocal month,year
            year,offset=divmod(year*12+month-1+delta,12); month=offset+1; render()
        def choose(d): self.vars['defense-date'].set(f'{calendar.month_name[month]} {d}, {year}'); win.destroy()
        ttk.Button(head,text='<',width=4,command=lambda:move(-1)).pack(side='left'); lbl.pack(side='left'); ttk.Button(head,text='>',width=4,command=lambda:move(1)).pack(side='left'); render()
    def render_appendices(self):
        for w in self.appendix_frame.winfo_children(): w.destroy()
        self.appendix_widgets=[]
        for i,(a,b) in enumerate(self.appendices):
            w=ttk.Checkbutton(self.appendix_frame,text=a+' — '+b,variable=self.appendix_vars[a]); w.grid(row=i,column=0,sticky='w',pady=2); self.appendix_widgets.append(w)
            ttk.Button(self.appendix_frame,text='Remove',command=lambda name=a:self.remove_appendix(name)).grid(row=i,column=1,padx=8)
        self.toggle_parts()
    def remove_appendix(self,name):
        self.appendices=[(a,b) for a,b in self.appendices if a!=name]; self.appendix_vars.pop(name,None); self.render_appendices()
    def register_appendix(self,stem,title):
        if not re.fullmatch(r'A[0-9]{2,}[A-Za-z_][A-Za-z0-9_-]*',stem): raise ValueError('Use a filename such as A09test_results.tex.')
        if any(a==stem or re.match(r'A\d+',a).group()==re.match(r'A\d+',stem).group() for a,b in self.appendices): raise ValueError('Appendix filename or number already registered.')
        if not title.strip(): raise ValueError('Appendix title is required.')
        validate_tex(title,'Appendix title'); self.appendices.append((stem,title)); self.appendices.sort(key=lambda item:int(re.match(r'A(\d+)',item[0]).group(1))); self.appendix_vars[stem]=tk.BooleanVar(value=True); self.render_appendices()
    def add_appendix(self):
        name=filedialog.askopenfilename(parent=self.root,initialdir=self.path.parent,filetypes=[('LaTeX','*.tex')]);
        if not name: return
        p=Path(name)
        try:
            if p.resolve().parent!=self.path.parent.resolve(): raise ValueError('Choose an A-prefixed file in manuscript/.')
            known=dict(DEFAULT_APPENDICES); title=known.get(p.stem)
            if title is None:
                title=simpledialog.askstring('Appendix title','Title (file should contain body only, no chapter command):',initialvalue=re.sub(r'^A\d+','',p.stem).replace('_',' ').title(),parent=self.root)
                if title is None: return
                title=escape_plain(title)
            self.register_appendix(p.stem,title)
        except ValueError as e: messagebox.showerror('Appendix',str(e),parent=self.root)
    def create_appendix(self):
        title=simpledialog.askstring('New appendix','Appendix title:',parent=self.root)
        if not title: return
        slug=re.sub(r'[^A-Za-z0-9]+','_',title).strip('_').lower()
        if not slug: messagebox.showerror('Appendix','Use at least one Latin letter or digit in the title.',parent=self.root); return
        nums=[int(re.match(r'A(\d+)',p.stem).group(1)) for p in self.path.parent.glob('A*.tex') if re.match(r'A(\d+)',p.stem)]
        stem=f'A{max(nums+[8])+1:02d}_'+slug; p=self.path.parent/(stem+'.tex')
        try:
            with p.open('x',encoding='utf-8') as out: out.write('% Appendix body. The chapter heading is generated automatically.\n')
            self.register_appendix(stem,escape_plain(title)); self.status.set('Created '+p.name+'; save configuration to register it.')
        except (OSError,ValueError) as e: messagebox.showerror('Appendix',str(e),parent=self.root)
    def add_author(self,a='',b=''):
        if len(self.author_rows)>=5: return
        row=ttk.Frame(self.author_frame); row.pack(fill='x',pady=4); va=tk.StringVar(value=a); vb=tk.StringVar(value=b)
        ttk.Label(row,text='Surname').pack(side='left'); ttk.Entry(row,textvariable=va,width=20).pack(side='left',padx=6,fill='x',expand=True); ttk.Label(row,text='Given names / initials').pack(side='left'); ttk.Entry(row,textvariable=vb,width=25).pack(side='left',padx=6,fill='x',expand=True)
        item=(row,va,vb); self.author_rows.append(item); self.author_origins[row]=(a,b)
        def remove():
            if len(self.author_rows)==1: messagebox.showwarning('Authors','At least one author is required.',parent=self.root); return
            self.author_rows.remove(item); self.author_origins.pop(row,None); row.destroy(); self.add_btn.state(['!disabled'])
        ttk.Button(row,text='Remove',command=remove).pack(side='left')
        self.add_btn.state(['disabled'] if len(self.author_rows)>=5 else ['!disabled'])
    def toggle_parts(self):
        full=self.stage.get()=='PRO3'
        for v in self.appendix_vars.values():
            if full: v.set(True)
        for w in self.appendix_widgets: w.state(['disabled'] if full else ['!disabled'])
    def browse_pdf(self,key):
        base=self.path.parent.parent; name=filedialog.askopenfilename(parent=self.root,initialdir=base/'figure',filetypes=[('PDF files','*.pdf')]);
        if not name: return
        try: relative=Path(name).resolve().relative_to(base.resolve())
        except ValueError: messagebox.showerror('Choose repository file','Copy the PDF into the _LaTeX folder first so GitHub can access it.',parent=self.root); return
        self.vars[key].set('./'+relative.as_posix())
    def collect(self,check=True):
        self.document_changed()
        updates={}; boolkeys={k for k,_ in BOOLS}; prose={'title','keywords','group-id'}|{k for k,_ in PEOPLE}|{title_key(k) for k,_ in PEOPLE}
        for k,v in self.vars.items():
            s=('true' if v.get() else 'false') if k in boolkeys else v.get().strip()
            if self.plain.get() and k in prose and s!=self.values[k]: s=escape_plain(s)
            updates[k]=s
        rows=[(a.get().strip(),b.get().strip()) for _,a,b in self.author_rows]
        if check and (not rows or len(rows)>5 or any(not a or not b for a,b in rows)): raise ValueError('Each author needs a surname and given names/initials.')
        if self.plain.get():
            rows=[tuple(escape_plain(v) if v!=self.author_origins[row][j] else v for j,v in enumerate(pair)) for (row,_,_),pair in zip(self.author_rows,rows)]
        if rows!=self.author_baseline: updates['authors']=author_value(rows)
        stage=self.stage.get()
        if stage not in STAGES:
            if check: raise ValueError('Choose PRO1, PRO2 or PRO3 before saving.')
            selected=[]
        else:
            selected=list(STAGES[stage])+[a for a,b in self.appendices if self.appendix_vars[a].get()]
        if self.appendices!=self.appendix_baseline: updates['appendices']=author_value(self.appendices) if self.appendices else ''
        if stage=='PRO3': updates['include-only']='all'
        elif stage in STAGES: updates['include-only']=', '.join(selected)
        else: updates['include-only']=self.values['include-only']
        if check:
            if updates['finished']=='true' and stage!='PRO3': raise ValueError('Finished Document requires PRO3.')
            if updates['document-type']!=document_type(updates['degree-type'],stage=='PRO1'): raise ValueError('Document type does not match the PRO stage.')
            if updates['phd']=='true' and updates['graduate']!='true': raise ValueError('PhD mode requires graduate mode.')
            if not updates['title'] or not updates['document-type']: raise ValueError('Thesis title and document type are required.')
            presets=PROGRAMS[self.program.get()]
            if updates['degree-type'] not in presets: raise ValueError('Select a supported degree type for this engineering program.')
            if (updates['degree'],updates['degree-abbreviation'])!=presets[updates['degree-type']]: raise ValueError('Degree metadata does not match the selected program and degree type.')
            if (updates['college'],updates['department'])!=(GCOE,DECEE): raise ValueError('This configurator is for GCOE DECEE only.')
            if updates['finished']=='true' and updates['signed-approval-sheet']=='true':
                key='approval-graduate' if updates['graduate']=='true' else 'approval-undergraduate'
                base=self.path.parent.parent.resolve(); pdf=(base/updates[key]).resolve()
                if not pdf.is_relative_to(base) or not pdf.is_file() or pdf.suffix.lower()!='.pdf':
                    raise ValueError('Select an existing approval PDF inside the _LaTeX folder.')
            for a,b in self.appendices:
                if not (self.path.parent/(a+'.tex')).is_file(): raise ValueError('Missing registered appendix: '+a+'.tex')
            for k,v in updates.items():
                if v!=self.values[k]: validate_tex(v,k)
        return updates
    def dirty(self):
        if self.original is None: return False
        try: return any(v.strip()!=self.values[k] for k,v in self.collect(False).items())
        except Exception: return True
    def confirm_discard(self): return not self.dirty() or messagebox.askyesno('Unsaved changes','Discard unsaved changes?',parent=self.root)
    def reload(self):
        if self.confirm_discard():
            try: self.load(self.path)
            except (OSError,ValueError) as e: messagebox.showerror('Reload failed',str(e),parent=self.root)
    def open_file(self):
        if not self.confirm_discard(): return
        name=filedialog.askopenfilename(parent=self.root,initialdir=self.path.parent,filetypes=[('LaTeX configuration','*.tex')]);
        if name:
            try: self.load(Path(name))
            except (OSError,ValueError) as e: messagebox.showerror('Open failed',str(e),parent=self.root)
    def save(self):
        tmp=None
        try:
            if self.path.read_bytes()!=self.original: raise ValueError('The configuration changed on disk. Reload it before saving; unsaved edits will not be written.')
            new=patch(self.text,self.collect())
            if new==self.text: self.status.set('No changes to save.'); return
            # Preserve existing UTF-8 BOM and line endings; atomically replace only the config.
            if '\r\n' in self.text: new=new.replace('\r\n','\n').replace('\n','\r\n')
            data=new.encode('utf-8-sig' if self.original.startswith(b'\xef\xbb\xbf') else 'utf-8')
            with tempfile.NamedTemporaryFile(dir=self.path.parent,prefix='.thesis-config-',delete=False) as f: tmp=Path(f.name); f.write(data)
            os.chmod(tmp,self.path.stat().st_mode & 0o777); os.replace(tmp,self.path); tmp=None
            self.load(self.path); self.status.set('Saved 00config.tex. Review the Git diff, commit, and push.')
        except (OSError,ValueError) as e: messagebox.showerror('Save failed',str(e),parent=self.root)
        finally:
            if tmp is not None: tmp.unlink(missing_ok=True)
    def close(self):
        if self.confirm_discard(): self.root.destroy()

def main():
    root=tk.Tk(); Editor(root); root.mainloop()

if __name__=='__main__': main()
