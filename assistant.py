import tkinter as tk
from tkinter import ttk,filedialog,messagebox
from pathlib import Path
import json,re,os
_guide=json.loads(Path(__file__).with_name('guide.json').read_text(encoding='utf-8'))
GUIDE=_guide['zones'] if isinstance(_guide,dict) else _guide
GUIDE_META=_guide.get('metadata',{}) if isinstance(_guide,dict) else {}
D=[(r.get('label',r.get('zone','')), [x['text'] for x in r['tasks']], GUIDE[i+1].get('label',GUIDE[i+1].get('zone','Endgame')) if i+1<len(GUIDE) else 'Endgame') for i,r in enumerate(GUIDE)]
ACT=[r['act'] for r in GUIDE]

P=Path(os.getenv('APPDATA',str(Path.home())))/'PoE2Assistant'; P.mkdir(exist_ok=True); S=P/'progress_v24.json'
try: state=json.loads(S.read_text(encoding='utf-8'))
except Exception:
 try: state={"log":json.loads((P/"progress.json").read_text(encoding="utf-8")).get("log", "")}
 except Exception: state={}
root=tk.Tk(); root.title('PoE2 Leveling Assistant V3.1 FR/EN'); root.geometry(state.get('geometry','420x420+80+80')); root.overrideredirect(True); root.configure(bg='#211c18'); root.attributes('-topmost',True)
try:root.iconbitmap(default=str(Path(__file__).with_name('assistant.ico')))
except tk.TclError:pass
style=ttk.Style(); style.theme_use('clam'); style.configure('TFrame',background='#211c18'); style.configure('TLabel',background='#211c18',foreground='#f2e9db'); style.configure('TCheckbutton',background='#211c18',foreground='#f2e9db'); style.map('TCheckbutton',background=[('active','#40362c')]); style.configure('TButton',padding=5,background='#302720',foreground='#f2e9db',borderwidth=1); style.map('TButton',background=[('active','#59412c')]); style.configure('Icon.TButton',padding=2,background='#211c18',borderwidth=0); style.configure('TCombobox',fieldbackground='#302720',background='#302720',foreground='#f2e9db',arrowcolor='#dfbf8c'); style.map('TCombobox',fieldbackground=[('readonly','#302720')],foreground=[('readonly','#f2e9db')]); root.option_add('*TCombobox*Listbox.background','#302720'); root.option_add('*TCombobox*Listbox.foreground','#f2e9db')
f=ttk.Frame(root,padding=10); f.pack(fill='both',expand=True)
idx=tk.IntVar(value=min(max(int(state.get('idx',0)),0),len(D)-1)); status=tk.StringVar(value='Select Client.txt to enable detection'); auto=tk.BooleanVar(value=state.get("auto",True)); fast=tk.BooleanVar(value=state.get("fast",False)); log=state.get('log',''); pos=0; carry=b''
font_size=tk.IntVar(value=state.get('font_size',11)); backward=tk.BooleanVar(value=state.get('backward',True)); manual=tk.BooleanVar(value=state.get('manual',False)); fit_enabled=tk.BooleanVar(value=not manual.get()); locked=tk.BooleanVar(value=state.get('locked',False)); frontier=max(idx.get(),state.get('frontier',idx.get())); checks=state.get('checks',{}); taskhost=ttk.Frame(f); canvas=tk.Canvas(taskhost,bg='#211c18',highlightthickness=0,width=345); scroll=ttk.Scrollbar(taskhost,orient='vertical',command=canvas.yview); canvas.configure(yscrollcommand=scroll.set); scroll.pack(side='right',fill='y'); canvas.pack(side='left',fill='x',expand=True); tasks=ttk.Frame(canvas); window=canvas.create_window((0,0),window=tasks,anchor='nw',width=345); tasks.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all'))); canvas.bind_all('<MouseWheel>',lambda e:canvas.yview_scroll(-int(e.delta/120),'units'))
language=tk.StringVar(value=state.get('language','en'))
UI={'Previous':'Précédent','Next':'Suivant','Next: ':'Suivant : ',' objectives':' objectifs','Select Client.txt':'Choisir Client.txt','Prevent backward tracking':'Empêcher le retour automatique','Lock window':'Verrouiller la fenêtre','Automatic window size':'Taille automatique','Automatic detection':'Détection automatique','Hide optional objectives':'Masquer les objectifs facultatifs','Opacity':'Opacité','Text size':'Taille du texte','Detected area: ':'Zone détectée : ','Select Client.txt to enable detection':'Choisir Client.txt pour activer la détection','Log connected — waiting for area':'Journal connecté — en attente de zone','Cannot access log — check path':'Journal inaccessible — vérifier le chemin'}
def tr(t):return UI.get(t,t) if language.get()=='fr' else t
def switch_language(event=None):
 for w,original in localized:w.configure(text=tr(original))
 render()
def save():
 try:S.write_text(json.dumps({'language':language.get(),'auto':auto.get(),'fast':fast.get(),'opacity':float(root.attributes('-alpha')),'idx':idx.get(),'checks':checks,'log':log,'frontier':frontier,'geometry':root.geometry(),'manual':manual.get(),'locked':locked.get(),'backward':backward.get(),'font_size':font_size.get(),'setup_done':state.get('setup_done',bool(log))},ensure_ascii=False),encoding='utf-8')
 except OSError:pass
def render():
 i=idx.get(); actlabel.config(text="ACT "+ACT[i]); combo.current(i); nxt.config(text=tr('Next: ')+(D[i][2] or 'Clearfell Encampment')); [w.destroy() for w in tasks.winfo_children()]
 for j,t in enumerate(D[i][1]):
  kind=GUIDE[i]['tasks'][j]['kind']
  if fast.get() and kind=='optional':continue
  k=f'{i}:{j}'; v=tk.BooleanVar(value=checks.get(k,False)); color='#999999' if v.get() else {'optional':'#82b5ef','permanent':'#81d69b','gem':'#c6a0f6','normal':'#e5c28d'}[kind]
  row=tk.Frame(tasks,bg='#211c18'); row.pack(fill='x',pady=2)
  c=tk.Checkbutton(row,variable=v,command=lambda k=k,v=v:mark(k,v),bg='#211c18',activebackground='#211c18',selectcolor='#302720',fg=color,activeforeground=color,highlightthickness=0,bd=0); c.var=v;c.pack(side='left',anchor='n')
  label_text=GUIDE[i]['tasks'][j].get('fr',t) if language.get()=='fr' else t
  if GUIDE[i]['tasks'][j].get('audit')=='review':label_text='⚠ '+label_text
  label=tk.Label(row,text=label_text,bg='#211c18',fg=color,font=('Segoe UI',font_size.get(),'overstrike' if v.get() else 'normal'),wraplength=max(80,canvas.winfo_width()-38) if canvas.winfo_width()>1 else 290,justify='left',anchor='w',padx=0,pady=2);label.pack(side='left',fill='x',expand=True);row.label=label
  label.bind('<Button-1>',lambda e,k=k,v=v:(v.set(not v.get()),mark(k,v)))
 done=sum(bool(checks.get(f'{q}:{j}')) for q,d in enumerate(D) if ACT[q]==ACT[i] for j,t in enumerate(d[1])); total=sum(len(d[1]) for q,d in enumerate(D) if ACT[q]==ACT[i]); progress.config(text=f'{done}/{total}'+tr(' objectives'));save();schedule_fit()
def mark(k,v):checks[k]=v.get();render()
def move(i):
 global frontier
 idx.set(max(0,min(i,len(D)-1)));frontier=max(frontier,idx.get());render()
def reset_campaign():
 global frontier,pos,carry
 if not messagebox.askyesno(tr('Reset campaign'),tr('Clear all checked objectives and restart at Riverbank? Settings will be kept.'),parent=options):return
 checks.clear();frontier=0;idx.set(0);carry=b''
 try:pos=Path(log).stat().st_size if log else 0
 except OSError:pos=0
 status.set(tr('Campaign reset — waiting for next area'));render();canvas.yview_moveto(0)
def choose():
 global log,pos,carry
 p=filedialog.askopenfilename(title='Select Client.txt',filetypes=[('PoE2 log','*.txt'),('All files','*.*')]);
 if p:
  if not valid_log(p):messagebox.showerror('Client.txt',tr('Invalid Client.txt'));return
  log=p;pos=0;carry=b'';auto.set(True);status.set(tr('Log connected — waiting for area'));save()
def normalize(name):
 name=re.sub(r"^the\s+", "", name.strip(), flags=re.I)
 return re.sub(r"[^\w]+", " ", name.casefold(), flags=re.UNICODE).strip()
def pick_area(matches,current,high,protect,area):
 def pending(i):return any(not checks.get(f'{i}:{j}',False) for j in range(len(D[i][1])))
 if not protect:return min(matches,key=lambda i:(not pending(i),abs(i-current)))
 future=[i for i in matches if i>high]
 if future:return min(future)
 if current in matches and pending(current):return current
 old=[i for i in matches if i<high and pending(i)]
 return max(old) if old else None
def poll():
 global pos,carry
 if log:
  try:
   p=Path(log); size=p.stat().st_size
   if size<pos:pos=0;carry=b''
   with p.open('rb') as h:
    if pos==0:h.seek(max(0,size-300000))
    else:h.seek(pos)
    data=carry+h.read();pos=h.tell()
   lines=data.split(b'\n');carry=lines.pop(); found=None
   for line in lines:
    text=line.decode('utf-8',errors='replace').strip()
    m=re.search(r'\[SCENE\] Set Source \[([^\]]+)\]',text)
    if m:
     name=m.group(1).strip()
     if not name.startswith('(') and not re.fullmatch(r'Act \d+|Interlude',name,re.I):found=name
    else:
     m=re.search(r'You have entered\s+(.+?)\.?\s*$',text,re.I)
     if m:found=m.group(1).strip().rstrip('.')
   if found:
    matches=[i for i,row in enumerate(GUIDE) if any(normalize(alias)==normalize(found) for alias in row.get('area_names',[row.get('zone','')]) if alias)];status.set(tr('Detected area: ')+found)
    if matches and auto.get():
     target=pick_area(matches,idx.get(),frontier,backward.get(),normalize(found))
     if target is not None and target!=idx.get():move(target)
   elif status.get() in (tr('Select Client.txt to enable detection'),tr('Waiting for Client.txt — launch the game once'),tr('Cannot access log — check path')):status.set(tr('Log connected — waiting for area'))
  except FileNotFoundError:status.set(tr('Waiting for Client.txt — launch the game once'))
  except OSError:status.set(tr('Cannot access log — check path'))
 root.after(1000,poll)
fit_job=None
def schedule_fit():
 global fit_job
 if fit_job is not None:root.after_cancel(fit_job)
 fit_job=root.after(120,fit)
def fit():
 global fit_job
 fit_job=None
 if manual.get() or locked.get():return
 height=min(max(65,tasks.winfo_reqheight()),max(150,root.winfo_screenheight()-380))
 if int(canvas.cget('height'))!=height:canvas.configure(height=height)
 target=min(root.winfo_screenheight()-80,max(260,f.winfo_reqheight()))
 if abs(root.winfo_height()-target)>2:root.geometry(f'{max(320,root.winfo_width())}x{target}')
 root.after(100,save)
def drag_start(e):
 root.drag=(e.x_root-root.winfo_x(),e.y_root-root.winfo_y())
def drag_move(e):
 if locked.get():return
 x,y=root.drag; root.geometry(f'+{e.x_root-x}+{e.y_root-y}')
def resize_start(e):
 root.resize_origin=(e.x_root,e.y_root,root.winfo_width(),root.winfo_height())
def resize_move(e):
 if locked.get():return
 x,y,w,h=root.resize_origin;manual.set(True);fit_enabled.set(False);taskhost.pack_configure(fill='both',expand=True);canvas.pack_configure(fill='both',expand=True);root.geometry(f'{max(320,w+e.x_root-x)}x{max(260,h+e.y_root-y)}')
def auto_size():
 manual.set(not fit_enabled.get())
 if fit_enabled.get():taskhost.pack_configure(fill='x',expand=False);canvas.pack_configure(fill='x',expand=True);schedule_fit()
 else:taskhost.pack_configure(fill='both',expand=True);canvas.pack_configure(fill='both',expand=True)
 save()
def resized(e):
 if int(float(canvas.itemcget(window,"width")))!=e.width:canvas.itemconfigure(window,width=e.width)
 for w in tasks.winfo_children():
  width=max(80,e.width-38)
  if int(w.label.cget("wraplength"))!=width:w.label.configure(wraplength=width)
 nxt.configure(wraplength=max(200,e.width))
canvas.bind('<Configure>',resized)
def update_lock_controls():
 is_locked=locked.get()
 lock_button.configure(text='🔒' if is_locked else '🔓')
 grip.configure(fg='#806b4d' if is_locked else '#e5c28d',cursor='arrow' if is_locked else ('size_nw_se' if os.name=='nt' else 'bottom_right_corner'))
def toggle_lock():
 locked.set(not locked.get())
 update_lock_controls()
 if not locked.get():schedule_fit()
 save()
def toggle_options():
 if options.state()=='withdrawn':
  options.deiconify(); options.lift()
 else: options.withdraw()
header=ttk.Frame(f);header.pack(fill='x')
actlabel=ttk.Label(header,foreground='#d9b477',font=('Georgia',12,'bold'));actlabel.pack(side='left')
for w in (header,actlabel):
 w.bind('<ButtonPress-1>',drag_start);w.bind('<B1-Motion>',drag_move)
ttk.Button(header,text='×',width=3,style='Icon.TButton',command=root.destroy).pack(side='right')
ttk.Button(header,text='⚙',width=3,style='Icon.TButton',command=toggle_options).pack(side='right')
lock_button=ttk.Button(header,width=3,style='Icon.TButton',command=toggle_lock);lock_button.pack(side='right')
combo=ttk.Combobox(f,state='readonly',font=('Georgia',14,'bold'),values=[ACT[i]+' · '+d[0] for i,d in enumerate(D)]);combo.pack(fill='x',pady=(4,0));combo.bind('<<ComboboxSelected>>',lambda e:move(combo.current()))
footer=ttk.Frame(f);footer.pack(side='bottom',fill='x');taskhost.pack(fill='x',pady=6);nxt=ttk.Label(footer,foreground='#d9b477',wraplength=360);nxt.pack(anchor='w');progress=ttk.Label(footer);progress.pack(anchor='w');bar=ttk.Frame(footer);bar.pack(fill='x',pady=4);ttk.Button(bar,text='‹ Previous',command=lambda:move(idx.get()-1)).pack(side='left');ttk.Button(bar,text='Next ›',command=lambda:move(idx.get()+1)).pack(side='right');ttk.Label(footer,textvariable=status,wraplength=360,foreground='#aab3c2').pack(anchor='w')
# Windows global hotkey, no keyboard hook or game injection.
if os.name=='nt':
 import ctypes
 from ctypes import wintypes
 user32=ctypes.windll.user32
 if user32.RegisterHotKey(None,1,0x4000,0x77):
  def hotkey():
   msg=wintypes.MSG()
   while user32.PeekMessageW(ctypes.byref(msg),None,0x0312,0x0312,1):
    if root.state()=='withdrawn':root.deiconify()
    else:root.withdraw()
   root.after(100,hotkey)
  root.after(100,hotkey)
  root.protocol('WM_DELETE_WINDOW',lambda:(user32.UnregisterHotKey(None,1),root.destroy()))
root.attributes('-alpha',float(state.get('opacity',0.94)))
grip=tk.Label(root,text='◢',bg='#211c18',fg='#e5c28d',cursor='size_nw_se' if os.name=='nt' else 'bottom_right_corner');grip.place(relx=1,rely=1,anchor='se');grip.bind('<ButtonPress-1>',resize_start);grip.bind('<B1-Motion>',resize_move);grip.bind('<ButtonRelease-1>',lambda e:save())
update_lock_controls()
for w in (header,actlabel):w.bind('<ButtonRelease-1>',lambda e:save())
if manual.get():taskhost.pack_configure(fill='both',expand=True);canvas.pack_configure(fill='both',expand=True)
options=tk.Toplevel(root)
options.withdraw(); options.title('Settings / Paramètres'); options.configure(bg='#211c18'); options.attributes('-topmost',True); options.resizable(False,False); options.protocol('WM_DELETE_WINDOW',options.withdraw)
settings=ttk.Frame(options,padding=14); settings.pack(fill='both',expand=True)
if GUIDE_META:
 ttk.Label(settings,text=f"Guide {GUIDE_META.get('guide_version','')} · game data {GUIDE_META.get('game_version','')} · reviewed {GUIDE_META.get('reviewed_on','')}",wraplength=340,justify='left').pack(anchor='w',pady=(0,8))
 ttk.Label(settings,text='⚠ marks reward or route claims needing in-game confirmation.',wraplength=340,justify='left',foreground='#e5c28d').pack(anchor='w',pady=(0,8))
localized=[]
for w,original in zip(bar.winfo_children(),('‹ Previous','Next ›')): localized.append((w,original))
UI.update({'‹ Previous':'‹ Précédent','Next ›':'Suivant ›'})
langrow=ttk.Frame(settings);langrow.pack(fill='x',pady=(0,10));ttk.Label(langrow,text='Language / Langue').pack(side='left'); selector=ttk.Combobox(langrow,textvariable=language,values=('en','fr'),state='readonly',width=6);selector.pack(side='right');selector.bind('<<ComboboxSelected>>',switch_language)
def setting(cls,text,**kw):
 w=cls(settings,text=tr(text),**kw);localized.append((w,text));w.pack(fill='x' if cls==ttk.Button else 'none',anchor='w',pady=3)

UI.update({'Reset campaign':'Réinitialiser la campagne','Clear all checked objectives and restart at Riverbank? Settings will be kept.':'Effacer toutes les cases cochées et recommencer à Riverbank ? Les réglages seront conservés.','Campaign reset — waiting for next area':'Campagne réinitialisée — en attente de la prochaine zone'})
setting(ttk.Button,'Select Client.txt',command=choose)
setting(ttk.Button,'Reset campaign',command=reset_campaign)
setting(ttk.Checkbutton,'Prevent backward tracking',variable=backward,command=save)
setting(ttk.Checkbutton,'Fit window to content',variable=fit_enabled,command=auto_size)
setting(ttk.Checkbutton,'Automatic detection',variable=auto,command=save)
setting(ttk.Checkbutton,'Hide optional objectives',variable=fast,command=render)
opacity=ttk.Frame(settings);opacity.pack(fill='x',pady=5);ol=ttk.Label(opacity,text=tr('Opacity'));ol.pack(side='left');localized.append((ol,'Opacity'));ttk.Scale(opacity,from_=0.55,to=1.0,value=float(state.get('opacity',0.94)),command=lambda v:(root.attributes('-alpha',float(v)),save())).pack(side='right',fill='x',expand=True)
def change_font(delta):
 font_size.set(max(9,min(18,font_size.get()+delta)));render()
fonts=ttk.Frame(settings);fonts.pack(fill='x',pady=5);fl=ttk.Label(fonts,text=tr('Text size'));fl.pack(side='left');localized.append((fl,'Text size'));ttk.Button(fonts,text='+',width=3,command=lambda:change_font(1)).pack(side='right');ttk.Label(fonts,textvariable=font_size,width=3,anchor='center').pack(side='right');ttk.Button(fonts,text='−',width=3,command=lambda:change_font(-1)).pack(side='right')
UI.update({'Fit window to content':'Adapter la fenêtre au contenu','Waiting for Client.txt — launch the game once':'En attente de Client.txt — lance le jeu une première fois'})

def valid_log(path):
 try:
  p=Path(path)
  if p.name.casefold()!='client.txt' or not p.is_file():return False
  with p.open('rb') as h:h.read(1)
  return True
 except (OSError,ValueError,TypeError):return False

def discover_logs(install_type):
 roots=[]; candidates=[]
 for key in ('ProgramFiles','ProgramFiles(x86)','ProgramW6432'):
  base=os.environ.get(key)
  if base:
   roots.append(Path(base)/'Steam')
   if install_type=='Standalone':candidates.append(Path(base)/'Grinding Gear Games'/'Path of Exile 2'/'logs'/'Client.txt')
 if os.name=='nt':
  import winreg
  for hive,key in ((winreg.HKEY_CURRENT_USER,r'Software\Valve\Steam'),(winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\WOW6432Node\Valve\Steam')):
   try:
    with winreg.OpenKey(hive,key) as k:
     for name in ('SteamPath','InstallPath'):
      try:roots.append(Path(winreg.QueryValueEx(k,name)[0]))
      except OSError:pass
   except OSError:pass
 for rootpath in list(roots):
  try:
   data=(rootpath/'steamapps'/'libraryfolders.vdf').read_text(encoding='utf-8',errors='replace')
   roots.extend(Path(x.replace(chr(92)*2,chr(92))) for x in re.findall(r'"path"\s+"([^"\n]+)"',data))
  except OSError:pass
 if install_type=='Steam':
  for base in roots:candidates.append(base/'steamapps'/'common'/'Path of Exile 2'/'logs'/'Client.txt')
 return list(dict.fromkeys(str(x) for x in candidates if x.parent.parent.is_dir()))

UI.update({'Setup / Welcome':'Configuration / Bienvenue','Invalid Client.txt':'Fichier Client.txt inaccessible ou incorrect','Welcome to Woah!':'Bienvenue sur Woah !','Choose your language and select the PoE2 log to enable automatic area detection.':'Choisis ta langue et sélectionne le journal PoE2 pour activer la détection automatique.','Steam: Library > Path of Exile 2 > Manage > Browse local files > logs > Client.txt':'Steam : Bibliothèque > Path of Exile 2 > Gérer > Parcourir les fichiers locaux > logs > Client.txt','Standalone: open your game installation folder > logs > Client.txt':'Client indépendant : ouvre le dossier du jeu > logs > Client.txt','Search automatically':'Rechercher automatiquement','Browse manually':'Parcourir manuellement','Finish setup':'Terminer la configuration','Continue without detection':'Continuer sans détection','No file found. Browse manually.':'Aucun fichier trouvé. Sélectionne-le manuellement.','Select a detected file or browse manually.':'Sélectionne un fichier détecté ou parcours les dossiers.','Select a readable Client.txt first.':'Sélectionne d’abord un Client.txt accessible.'})
UI.update({'Choose your installation and game folder to enable automatic area detection.':'Choisis ton installation et le dossier du jeu pour activer la détection automatique.','Installation type':'Type d’installation','Game installation folder':'Dossier d’installation du jeu','Browse folder':'Choisir un dossier','No installation found. Browse for the game folder.':'Installation introuvable. Choisis le dossier du jeu.','Choose an installation folder first.':'Choisis d’abord un dossier d’installation.','Log found and ready.':'Journal trouvé et prêt.','Log not created yet. Launch the game once; Woah will connect automatically.':'Journal pas encore créé. Lance le jeu une fois ; Woah se connectera automatiquement.','Select a readable game installation folder.':'Choisis un dossier d’installation du jeu accessible.'})
setup=None
def open_setup():
 global setup
 if setup is not None and setup.winfo_exists():setup.lift();return
 setup=tk.Toplevel(root);setup.title('Woah — Setup / Configuration');setup.configure(bg='#211c18');setup.attributes('-topmost',True);setup.resizable(False,False)
 body=ttk.Frame(setup,padding=18);body.pack(fill='both',expand=True)
 try:
  setup.logo=tk.PhotoImage(file=str(Path(__file__).with_name('logo.png')));ttk.Label(body,image=setup.logo).pack()
 except tk.TclError:pass
 widgets=[]
 def label(text):
  w=ttk.Label(body,text=tr(text),wraplength=460,justify='left');w.pack(fill='x',pady=4);widgets.append((w,text))
 def button(text,command):
  w=ttk.Button(body,text=tr(text),command=command);w.pack(fill='x',pady=3);widgets.append((w,text))
 label('Welcome to Woah!')
 lang=ttk.Combobox(body,textvariable=language,values=('en','fr'),state='readonly',width=8);lang.pack()
 label('Choose your installation and game folder to enable automatic area detection.')
 label('Installation type')
 install_type=tk.StringVar(value='Steam');kind=ttk.Combobox(body,textvariable=install_type,values=('Steam','Standalone'),state='readonly');kind.pack(fill='x')
 label('Game installation folder')
 selected=tk.StringVar(value=str(Path(log).parent.parent) if log else '')
 paths=ttk.Combobox(body,textvariable=selected,width=58);paths.pack(fill='x',pady=6)
 note=tk.StringVar();ttk.Label(body,textvariable=note,wraplength=460).pack(fill='x')
 def search():
  found=[str(Path(p).parent.parent) for p in discover_logs(install_type.get())];paths.configure(values=found)
  if found:selected.set(found[0])
  else:selected.set('')
  note.set(tr('Log found and ready.' if found and valid_log(str(Path(found[0])/'logs'/'Client.txt')) else 'Log not created yet. Launch the game once; Woah will connect automatically.' if found else 'No installation found. Browse for the game folder.'))
 def browse():
  path=filedialog.askdirectory(parent=setup,title=tr('Game installation folder'))
  if path:
   selected.set(path);note.set(tr('Log found and ready.' if valid_log(str(Path(path)/'logs'/'Client.txt')) else 'Log not created yet. Launch the game once; Woah will connect automatically.'))
 def finish():
  global log,pos,carry
  if not selected.get() or not Path(selected.get()).is_dir():note.set(tr('Select a readable game installation folder.'));return
  log=str(Path(selected.get())/'logs'/'Client.txt');pos=0;carry=b'';auto.set(True);state['setup_done']=True;status.set(tr('Log connected — waiting for area') if valid_log(log) else tr('Waiting for Client.txt — launch the game once'));save();setup.destroy()
 def skip():
  auto.set(False);state['setup_done']=True;save();setup.destroy()
 def change(event=None):
  switch_language()
  for w,t in widgets:w.configure(text=tr(t))
  if selected.get():note.set(tr('Log found and ready.' if valid_log(str(Path(selected.get())/'logs'/'Client.txt')) else 'Log not created yet. Launch the game once; Woah will connect automatically.'))
 lang.bind('<<ComboboxSelected>>',change)
 kind.bind('<<ComboboxSelected>>',lambda e:search())
 button('Search automatically',search);button('Browse folder',browse);button('Finish setup',finish);button('Continue without detection',skip)
 if not selected.get():search()
 setup.lift()

setting(ttk.Button,'Setup / Welcome',command=open_setup)
for w,original in localized:w.configure(text=tr(original))
render();root.deiconify();root.lift();root.after(300,poll)
if not state.get('setup_done',bool(log)):root.after(500,open_setup)
root.mainloop()
