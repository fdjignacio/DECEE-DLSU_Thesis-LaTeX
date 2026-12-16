#!/usr/bin/env python3
"""DLSU DECEE Thesis Configuration V5 editor. Python 3.9+, standard library only."""
from pathlib import Path
import re
import os
import tempfile
import tkinter as tk
import calendar
from datetime import date, datetime
from tkinter import simpledialog
from dlsu_academic_catalog import DEPARTMENTS, DEGREES, DEGREE_TYPES, DECEE, GCOE, LADDER, MEP, BS, MS, PHD
from tkinter import ttk, messagebox, filedialog

ROOT = Path(__file__).resolve().parent
CONFIG = ROOT / 'DLSUdtp_out' / '_LaTeX' / 'manuscript' / '00config.tex'
META = [('document-type','Document type'),('college','College'),('department','Department'),('degree-type','Degree type'),('degree','Degree'),('degree-abbreviation','Degree abbreviation'),('group-id','Group ID'),('title','Thesis title'),('keywords','Keywords'),('defense-date','Defense date (or today)')]
PEOPLE = [('adviser','Adviser'),('chair','Panel chair'),('examiner-a','Examiner A'),('examiner-b','Examiner B'),('examiner-c','Examiner C (PhD)'),('examiner-d','Examiner D (PhD)'),('rasd-name','Department Chair (graduate approval)'),('dean','Dean')]
BOOLS = [('draft','Show writing guides'),('line-numbers','Show line numbers'),('figures','Render figures'),('show-group-id','Show group ID'),('finished','Final manuscript mode'),('signed-approval-sheet','Include signed approval sheet'),('graduate','Graduate manuscript'),('phd','PhD dissertation'),('results-and-discussions','Results and discussions'),('conclusions','Conclusions'),('publications','Publication list'),('vita','Author biographies'),('index','Index')]
OTHER = [('approval-undergraduate','Undergraduate approval PDF'),('approval-graduate','Graduate approval PDF'),('hyphenation','Custom hyphenation')]
PARTS = [('M06','Introduction'),('M07','Literature review'),('M08','Theoretical considerations'),('M09','Design considerations'),('M10','Methodology'),('M11','Results and discussions'),('M12','Conclusions')]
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
        ttk.Checkbutton(bottom,text='Escape edited prose as literal text (not LaTeX)',variable=self.plain).pack(anchor='w')
        ttk.Label(bottom,text='Off: existing LaTeX notation is preserved; use \\&, \\%, etc. as needed.').pack(anchor='w',pady=(0,6))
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
        self.vars={}; self.author_rows=[]; self.author_origins={}; self.part_vars={}; self.appendix_widgets=[]; self.signatory_rows={}; self.approval_rows={}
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
        self.proposal=tk.BooleanVar(value=self.values['document-type'].strip().lower().endswith('proposal'))
        ttk.Checkbutton(f,text='Proposal',variable=self.proposal).grid(row=0,column=0,sticky='w',pady=4)
        ttk.Label(f,textvariable=self.vars['document-type']).grid(row=0,column=1,sticky='w',pady=4)
        self.college_combo=self.combo(f,1,'college','College / school',list(DEPARTMENTS))
        self.dept_combo=self.combo(f,2,'department','Department',[])
        self.type_combo=self.combo(f,3,'degree-type','Degree type',DEGREE_TYPES,True)
        if self.vars['degree-type'].get()=='Master of Engineering': self.vars['degree-type'].set(MEP)
        self.degree_combo=self.combo(f,4,'degree','Degree',[])
        self.abbr_entry=self.entry(f,5,'degree-abbreviation','Degree abbreviation')
        for i,(k,l) in enumerate([('group-id','Group ID'),('title','Thesis title'),('keywords','Keywords')],6): self.entry(f,i,k,l)
        self.date_entry=self.entry(f,9,'defense-date','Defense date')
        controls=ttk.Frame(f); controls.grid(row=10,column=1,sticky='w')
        self.today=tk.BooleanVar(value=self.values['defense-date']=='today')
        ttk.Checkbutton(controls,text='Today (at compilation)',variable=self.today,command=self.toggle_date).pack(side='left')
        self.calendar_button=ttk.Button(controls,text='Choose date…',command=self.calendar_popup); self.calendar_button.pack(side='left',padx=8)
        self.toggle_date(initial=True)
        self.entry(f,11,'hyphenation','Custom hyphenation')
        ttk.Label(f,text='Document options',font=('TkDefaultFont',12,'bold')).grid(row=12,column=0,columnspan=2,sticky='w',pady=(14,5))
        flags=ttk.Frame(f); flags.grid(row=13,column=0,columnspan=2,sticky='w')
        for i,(k,l) in enumerate(BOOLS):
            v=tk.BooleanVar(value=self.values[k]=='true'); self.vars[k]=v
            if k in ('graduate','phd'): continue
            ttk.Checkbutton(flags,text=l,variable=v).grid(row=i//2,column=i%2,sticky='w',padx=(0,25),pady=3)
        ttk.Label(f,text='Graduate / PhD mode follows the selected degree type. Known degrees fill the abbreviation automatically; custom degrees may be typed.',wraplength=650).grid(row=14,column=0,columnspan=2,sticky='w',pady=8)
        self.ladder_format=ttk.Checkbutton(f,text='Ladderized program: use graduate manuscript and approval format',variable=self.vars['graduate'],command=self.update_level_visibility)
        self.ladder_format.grid(row=15,column=0,columnspan=2,sticky='w',pady=5)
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
        self.vars['signed-approval-sheet'].trace_add('write',lambda *_:self.update_signatories()); self.vars['finished'].trace_add('write',lambda *_:self.update_signatories())
        for w,fn in [(self.college_combo,self.college_changed),(self.type_combo,self.degree_changed),(self.degree_combo,self.degree_changed)]: w.bind('<<ComboboxSelected>>',fn)
        self.vars['college'].trace_add('write',lambda *_:self.refresh_catalog())
        self.proposal.trace_add('write',lambda *_:self.document_changed())
        self.vars['degree-type'].trace_add('write',lambda *_:self.degree_changed())
        self.vars['degree'].trace_add('write',lambda *_:self.degree_changed())
        if self.vars['degree'].get()=='Electronics and Communications Engineering' and self.vars['degree-type'].get() in (BS,LADDER): self.vars['degree'].set('Electronics Engineering')
        self.refresh_catalog(); self.degree_changed()
        f=self.tab('References & files'); f.columnconfigure(1,weight=1)
        self.combo(f,0,'bibliography-style','Bibliography style',['apalike','IEEEtr'],True)
        for i,(k,l) in enumerate(OTHER[:2],1):
            entry=self.entry(f,i,k,l)
            label=f.grid_slaves(row=i,column=0)[0]
            browse=ttk.Button(f,text='Browse…',command=lambda key=k:self.browse_pdf(key)); browse.grid(row=i,column=2,pady=5)
            self.approval_rows[k]=[label,entry,browse]
        ttk.Label(f,text='Only the approval PDF for the active manuscript format is shown. Doctoral manuscripts use the graduate PDF. Paths are relative to the _LaTeX folder.',wraplength=680).grid(row=4,column=0,columnspan=3,sticky='w',pady=12)
        self.update_level_visibility()
        f=self.tab('Partial build'); self.full=tk.BooleanVar(value=self.values['include-only']=='all')
        ttk.Checkbutton(f,text='Compile entire manuscript',variable=self.full,command=self.toggle_parts).pack(anchor='w')
        self.parts_frame=self.scroll_area(f); self.part_widgets=[]
        for i,(k,l) in enumerate(PARTS):
            v=tk.BooleanVar(value=self.full.get() or k in parts); self.part_vars[k]=v
            w=ttk.Checkbutton(self.parts_frame,text=k+' — '+l,variable=v); w.grid(row=i,column=0,sticky='w',pady=2); self.part_widgets.append(w)
        bar=ttk.Frame(self.parts_frame); bar.grid(row=8,column=0,sticky='w',pady=(12,4))
        ttk.Label(bar,text='Appendices',font=('TkDefaultFont',11,'bold')).pack(side='left',padx=(0,10))
        ttk.Button(bar,text='+ Add existing .tex',command=self.add_appendix).pack(side='left',padx=3)
        ttk.Button(bar,text='+ Create appendix',command=self.create_appendix).pack(side='left',padx=3)
        self.appendix_frame=ttk.Frame(self.parts_frame); self.appendix_frame.grid(row=9,column=0,sticky='ew')
        self.appendix_vars={a:tk.BooleanVar(value=self.full.get() or a[:3] in parts or a in parts or ('appendices' not in parse(self.text)[1] and a[:3] in ('A01','A08'))) for a,b in self.appendices}
        self.render_appendices(); self.toggle_parts()
    def refresh_catalog(self):
        college=self.vars['college'].get(); self.dept_combo.configure(values=DEPARTMENTS.get(college,[]))
        self.type_combo.configure(values=DEGREE_TYPES)
        self.degree_combo.configure(values=list(DEGREES.get(college,{}).get(self.vars['degree-type'].get(),{})))
    def college_changed(self,event=None):
        self.refresh_catalog(); opts=DEPARTMENTS.get(self.vars['college'].get(),[])
        if self.vars['department'].get() not in opts: self.vars['department'].set(opts[0] if opts else '')
        self.vars['degree'].set(''); self.vars['degree-abbreviation'].set('')
    def degree_changed(self,event=None):
        self.refresh_catalog(); kind=self.vars['degree-type'].get(); degree=self.vars['degree'].get()
        code=DEGREES.get(self.vars['college'].get(),{}).get(kind,{}).get(degree)
        was_readonly=self.abbr_entry.instate(['readonly']); self.abbr_entry.configure(state='normal')
        if code: self.vars['degree-abbreviation'].set(code); self.abbr_entry.configure(state='readonly')
        elif was_readonly: self.vars['degree-abbreviation'].set('')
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
    def document_changed(self,event=None):
        # Derive the existing configuration key; no LaTeX changes needed.
        self.vars['document-type'].set(document_type(self.vars['degree-type'].get(), self.proposal.get()))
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
        for w in self.part_widgets+getattr(self,'appendix_widgets',[]): w.state(['disabled'] if self.full.get() else ['!disabled'])
    def browse_pdf(self,key):
        base=self.path.parent.parent; name=filedialog.askopenfilename(parent=self.root,initialdir=base/'figure',filetypes=[('PDF files','*.pdf')]);
        if not name: return
        try: relative=Path(name).resolve().relative_to(base.resolve())
        except ValueError: messagebox.showerror('Choose repository file','Copy the PDF into the _LaTeX folder first so GitHub can access it.',parent=self.root); return
        self.vars[key].set('./'+relative.as_posix())
    def collect(self,check=True):
        self.document_changed()
        updates={}; boolkeys={k for k,_ in BOOLS}; prose={k for k,_ in META+PEOPLE}|{title_key(k) for k,_ in PEOPLE}
        for k,v in self.vars.items():
            s=('true' if v.get() else 'false') if k in boolkeys else v.get().strip()
            if self.plain.get() and k in prose and s!=self.values[k]: s=escape_plain(s)
            updates[k]=s
        rows=[(a.get().strip(),b.get().strip()) for _,a,b in self.author_rows]
        if check and (not rows or len(rows)>5 or any(not a or not b for a,b in rows)): raise ValueError('Each author needs a surname and given names/initials.')
        if self.plain.get():
            rows=[tuple(escape_plain(v) if v!=self.author_origins[row][j] else v for j,v in enumerate(pair)) for (row,_,_),pair in zip(self.author_rows,rows)]
        if rows!=self.author_baseline: updates['authors']=author_value(rows)
        selected=[k for k,_ in PARTS if self.part_vars[k].get()]+[a for a,b in self.appendices if self.appendix_vars[a].get()]
        if self.appendices!=self.appendix_baseline: updates['appendices']=author_value(self.appendices) if self.appendices else ''
        if self.full.get(): updates['include-only']='all'
        else:
            if check and not selected: raise ValueError('Select at least one section or enable full compilation.')
            # Preserve an unchanged selection's original formatting and order.
            updates['include-only']=', '.join(selected)
        if check:
            if updates['phd']=='true' and updates['graduate']!='true': raise ValueError('PhD mode requires graduate mode.')
            if not updates['title'] or not updates['document-type']: raise ValueError('Thesis title and document type are required.')
            if updates['degree-type'] not in DEGREE_TYPES: raise ValueError('Select one of the five supported degree types.')
            if not updates['degree'] or not updates['degree-abbreviation'] or not updates['degree-type']: raise ValueError('Select a degree and enter its abbreviation if no preset is available.')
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
