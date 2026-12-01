import tkinter as tk
from tkinter import ttk,filedialog,messagebox,simpledialog
from pathlib import Path
import json,re,os,math
import webbrowser
from build_plan import load_build, build_text, gem_name, passive_rows, passive_groups, zone_level, estimated_level, campaign_points
from itertools import count,groupby
from queue import Empty,SimpleQueue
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
build_path=state.get('build_path','')
build_data=None
if build_path:
 try:build_data=load_build(build_path)
 except (OSError, ValueError, TypeError):pass
DEFAULT_AUTO_DETECTION=True
DEFAULT_PREVENT_BACKWARD_TRACKING=True
DEFAULT_FIT_WINDOW_TO_CONTENT=True
if os.name=='nt':
 import ctypes
 user32=ctypes.windll.user32
 # Set the process DPI mode before Tk creates any windows.
 user32.SetProcessDPIAware()

root=tk.Tk()
display_scale=root.winfo_fpixels('1i')/96 if os.name=='nt' else 1
default_size=round(420*display_scale)
root.title('PoE2 Leveling Assistant V3.1 FR/EN'); root.geometry(state.get('geometry',f'{default_size}x{default_size}+80+80')); root.overrideredirect(True); root.configure(bg='#211c18'); root.attributes('-topmost',True)
try:root.iconbitmap(default=str(Path(__file__).with_name('assistant.ico')))
except tk.TclError:pass
style=ttk.Style(); style.theme_use('clam'); style.configure('TFrame',background='#211c18'); style.configure('TLabel',background='#211c18',foreground='#f2e9db'); style.configure('TCheckbutton',background='#211c18',foreground='#f2e9db'); style.map('TCheckbutton',background=[('active','#40362c')]); style.configure('TButton',padding=5,background='#302720',foreground='#f2e9db',borderwidth=1); style.map('TButton',background=[('active','#59412c')]); style.configure('TCombobox',fieldbackground='#302720',background='#302720',foreground='#f2e9db',arrowcolor='#dfbf8c',selectbackground='#302720',selectforeground='#f2e9db'); style.map('TCombobox',fieldbackground=[('readonly','#302720')],foreground=[('readonly','#f2e9db')]); root.option_add('*TCombobox*Listbox.background','#302720'); root.option_add('*TCombobox*Listbox.foreground','#f2e9db'); root.option_add('*TCombobox*selectBackground','#302720'); root.option_add('*TCombobox*selectForeground','#f2e9db')
style.configure('Primary.TButton',background='#765332',foreground='#fff4e5',padding=(10,6));style.map('Primary.TButton',background=[('active','#966b42')]);style.configure('TSeparator',background='#66513a');style.configure('Heading.TLabel',foreground='#dfbf8c',font=('Segoe UI',9,'bold'));style.configure('Muted.TLabel',foreground='#c0b1a0',font=('Segoe UI',9))
style.configure('Tool.TButton',background='#211c18',foreground='#f2e9db',borderwidth=0,relief='flat',anchor='w',padding=(2,6));style.map('Tool.TButton',background=[('pressed','#40362c'),('active','#302720'),('focus','#302720')])
style.configure('Regex.Tool.TButton',background='#302720',anchor='center',padding=(6,4))
style.map('Regex.Tool.TButton',background=[('pressed','#514236'),('active','#40362c'),('focus','#40362c')])
style.configure('Build.TNotebook',background='#211c18',bordercolor='#211c18',
 lightcolor='#211c18',darkcolor='#211c18',borderwidth=0)
style.layout('Build.TNotebook.Tab',[])
style.configure('Horizontal.TScale',background='#806e58',troughcolor='#302720',
 bordercolor='#302720',lightcolor='#806e58',darkcolor='#806e58',arrowsize=9,gripcount=0,sliderlength=20)
style.map('Horizontal.TScale',background=[('pressed','#a68e71'),('active','#a68e71')],
 lightcolor=[('pressed','#a68e71'),('active','#a68e71')],
 darkcolor=[('pressed','#a68e71'),('active','#a68e71')])
style.configure('Overlay.TCombobox',bordercolor='#211c18',lightcolor='#211c18',darkcolor='#211c18',background='#211c18',selectbackground='#211c18',padding=(0,4))
style.map('Overlay.TCombobox',fieldbackground=[('readonly','#211c18')],
 background=[('pressed','#302720'),('active','#302720')],
 bordercolor=[('pressed','#dfbf8c'),('active','#66513a')])
style.layout('Vertical.TScrollbar',[
 ('Vertical.Scrollbar.trough',{'sticky':'ns','children':[('Vertical.Scrollbar.thumb',{'sticky':'nswe'})]})
])
style.configure('Vertical.TScrollbar',background='#806e58',troughcolor='#302720',
 bordercolor='#302720',lightcolor='#806e58',darkcolor='#806e58',arrowsize=9,gripcount=0)
style.map('Vertical.TScrollbar',background=[('pressed','#a68e71'),('active','#a68e71')],
 lightcolor=[('pressed','#a68e71'),('active','#a68e71')],
 darkcolor=[('pressed','#a68e71'),('active','#a68e71')])
style.configure('ComboboxPopdownFrame',bordercolor='#66513a')

style.configure('Objective.TCheckbutton',background='#211c18',indicatorsize=14,
 indicatormargin=(0,0,8,0),indicatorbackground='#211c18',indicatorforeground='#211c18',
 upperbordercolor='#a99c8e',lowerbordercolor='#a99c8e')
style.map('Objective.TCheckbutton',background=[('active','#211c18')],
 indicatorbackground=[('selected','#dfbf8c'),('active','#302720')],
 upperbordercolor=[('focus','#dfbf8c'),('active','#dfbf8c'),('selected','#dfbf8c')],
 lowerbordercolor=[('focus','#dfbf8c'),('active','#dfbf8c'),('selected','#dfbf8c')])
TASK_KINDS={
 'normal':('Main objective','#dfbf8c'),
 'optional':('Optional','#a8c5dc'),
 'permanent':('Permanent reward','#a8d6a3'),
 'gem':('Gem reward','#cbb7e8'),
 'cue':('Navigation cue','#e3c17d'),
 'travel':('Travel / portal','#f0a3a3'),
 'first_character':('1st character','#f5d58b'),
}
app_body=ttk.Frame(root); app_body.pack(fill='both',expand=True)
f=ttk.Frame(app_body,padding=10); f.pack(side='left',fill='both',expand=True)
idx=tk.IntVar(value=min(max(int(state.get('idx',0)),0),len(D)-1)); status=tk.StringVar(value='Select Client.txt to enable detection'); auto=tk.BooleanVar(value=state.get("auto",DEFAULT_AUTO_DETECTION)); fast=tk.BooleanVar(value=state.get("fast",False)); log=state.get('log',''); pos=0; carry=b''
font_size=tk.IntVar(value=state.get('font_size',11)); backward=tk.BooleanVar(value=state.get('backward',DEFAULT_PREVENT_BACKWARD_TRACKING)); manual=tk.BooleanVar(value=state.get('manual',not DEFAULT_FIT_WINDOW_TO_CONTENT)); fit_enabled=tk.BooleanVar(value=not manual.get()); locked=tk.BooleanVar(value=state.get('locked',False)); frontier=max(idx.get(),state.get('frontier',idx.get())); checks=state.get('checks',{}); taskhost=ttk.Frame(f); canvas=tk.Canvas(taskhost,bg='#211c18',highlightthickness=0,width=345); scroll=ttk.Scrollbar(taskhost,orient='vertical',command=canvas.yview); canvas.configure(yscrollcommand=scroll.set); scroll.pack(side='right',fill='y'); canvas.pack(side='left',fill='x',expand=True); tasks=ttk.Frame(canvas); window=canvas.create_window((0,0),window=tasks,anchor='nw',width=345); task_scroll_visible=True
REGEX_PRESETS=(
 ('Life/Spirit', '"ent sp|m li|spirit" "!sceptre"'),
 ('ES/Spirit', r'"\+.*energy shield|%.*energy shield|spirit"'),
 ('Speed boots', r'"\d+% i.+mov"'),
)
mini_mode=tk.BooleanVar(value=False)
tool_visibility={key:tk.BooleanVar(value=state.get('show_'+key,True)) for key in ('regex','build','other')}
full_geometry=None
mini_area=tk.StringVar()
regex_message=tk.StringVar()
regex_copy_icon=tk.PhotoImage(width=14,height=14)
for y, pixels in enumerate((
 '.......######.',
 '.......#....#.',
 '.......#....#.',
 '..########..#.',
 '..#......#..#.',
 '..#......#..#.',
 '..#......####.',
 '..#......#....',
 '..#......#....',
 '..#......#....',
 '..#......#....',
 '..########....',
)):
 for x, pixel in enumerate(pixels):
  if pixel=='#':regex_copy_icon.put('#dfbf8c',(x,y))
def update_task_scrollbar(event=None):
 global task_scroll_visible
 viewport_height=canvas.winfo_height()
 if viewport_height<=1:return
 content_height=tasks.winfo_reqheight()
 needs_scroll=content_height>viewport_height
 # A scroll region shorter than the viewport lets Tk shift its contents away from the top.
 canvas.configure(scrollregion=(0,0,canvas.winfo_width(),max(content_height,viewport_height)))
 if not needs_scroll:canvas.yview_moveto(0)
 if needs_scroll==task_scroll_visible:return
 task_scroll_visible=needs_scroll
 if needs_scroll:scroll.pack(side='right',fill='y')
 else:scroll.pack_forget()
tasks.bind('<Configure>',update_task_scrollbar)
def scroll_wheel(event):
 if isinstance(event.widget,str):return
 widget=event.widget
 while widget is not None:
  if hasattr(widget,'build_scroll'):
   widget.build_scroll.yview_scroll(-int(event.delta/120),'units')
   return
  widget=widget.master
 target=settings_canvas if event.widget.winfo_toplevel()==options else canvas
 if target is canvas and tasks.winfo_reqheight()<=canvas.winfo_height():return
 target.yview_scroll(-int(event.delta/120),'units')
 if target is settings_canvas:
  clamp_settings_scroll()
root.bind_all('<MouseWheel>',scroll_wheel)
language=tk.StringVar(value=state.get('language','en'))
UI={'Previous':'Précédent','Next':'Suivant','Next: ':'Suivant : ',' objectives':' objectifs','Select Client.txt':'Choisir Client.txt','Prevent backward tracking':'Empêcher le retour automatique','Lock window':'Verrouiller la fenêtre','Locked':'VERROUILLÉ','Automatic window size':'Taille automatique','Automatic detection':'Détection automatique','Hide optional objectives':'Masquer les objectifs facultatifs','Opacity':'Opacité','Text size':'Taille du texte','Detected area: ':'Zone détectée : ','Select Client.txt to enable detection':'Choisir Client.txt pour activer la détection','Log connected — waiting for area':'Journal connecté — en attente de zone','Cannot access log — check path':'Journal inaccessible — vérifier le chemin'}
UI.update({'OBJECTIVES':'OBJECTIFS',' completed':' terminés',' of ':' sur ','Main objective':'Objectif principal','Optional':'Facultatif','Permanent reward':'Récompense permanente','Gem reward':'Récompense de gemme','Navigation cue':'Repère visuel','Travel / portal':'Trajet / portail','1st character':'1er personnage','CURRENT AREA':'ZONE ACTUELLE','Settings':'Paramètres','Done':'Terminé','GUIDE':'GUIDE','AREA DETECTION':'DÉTECTION DE ZONE','WINDOW':'FENÊTRE','CAMPAIGN':'CAMPAGNE','TOOLS':'OUTILS','Regex tool':'Outil regex','Boots with movement speed':'Bottes avec vitesse de déplacement','Copy regex':'Copier la regex','Copied — paste it in the game.':'Copiée — colle-la dans le jeu.','Language / Langue':'Language / Langue','Guide and interface language':'Langue du guide et de l’interface','Show only essential objectives':'Afficher seulement les objectifs essentiels','Follow areas from Client.txt':'Suivre les zones depuis Client.txt','Keep your place when revisiting areas':'Garder sa progression lors des retours','Adjust one point at a time':'Ajuster un point à la fois','Automatically adjust height up to the screen limit':'Ajuster la hauteur automatiquement dans la limite de l’écran','Choose Client.txt…':'Choisir Client.txt…','Reset campaign…':'Réinitialiser la campagne…','⚠ marks claims needing in-game confirmation.':'⚠ indique une information à vérifier en jeu.'})
UI.update({'Life/Spirit':'Vie/Esprit','ES/Spirit':'Bouclier d’énergie/Esprit','Speed boots':'Bottes rapides','Define custom':'Créer une regex'})
UI.update({'Mini Mode':'Mode mini','Show one unchecked objective at a time (Ctrl+M)':'Afficher un seul objectif non coché à la fois (Ctrl+M)','Area complete':'Zone terminée','Guide complete':'Guide terminé'})
UI.update({'Detected':'Détecté','Manual':'Manuel','Endgame':'Fin de campagne'})
area_detected=False
last_detected_zone=None
last_detected_level=None
def tr(t):return UI.get(t,t) if language.get()=='fr' else t
status.set(tr(status.get()))
def switch_language(event=None):
 current_status=status.get()
 for english,french in UI.items():
  if current_status.startswith(english) or current_status.startswith(french):
   prefix=english if current_status.startswith(english) else french
   status.set(tr(english)+current_status[len(prefix):]);break
 for w,original in localized:w.configure(text=tr(original))
 for button,title,content in tool_sections.values():
  button.configure(text=('▾ ' if content.winfo_manager() else '▸ ')+tr(title))
 render_tool_panel();render_build();render()
def save():
 visibility={'show_'+key:visible.get() for key,visible in tool_visibility.items()}
 try:S.write_text(json.dumps({'language':language.get(),'build_path':build_path,'auto':auto.get(),'fast':fast.get(),'opacity':float(root.attributes('-alpha')),'idx':idx.get(),'checks':checks,'log':log,'frontier':frontier,'geometry':full_geometry or root.geometry(),'manual':manual.get(),'locked':locked.get(),'backward':backward.get(),'font_size':font_size.get(),'setup_done':state.get('setup_done',bool(log)),'shortcuts':shortcut_keys,**visibility},ensure_ascii=False),encoding='utf-8')
 except OSError:pass
def render():
 i=idx.get(); combo.current(i); combo.selection_clear()
 area_source.configure(text=tr('Detected' if area_detected and auto.get() else 'Manual'))
 previous.configure(text='‹ '+D[i-1][0] if i else '',state='normal' if i else 'disabled')
 nxt.configure(text=(D[i][2] if i+1<len(D) else tr('Endgame'))+' ›',state='normal' if i+1<len(D) else 'disabled')
 for widget in tasks.winfo_children():widget.destroy()
 visible=[j for j,task in enumerate(GUIDE[i]['tasks']) if task['kind']!='cue' and not (fast.get() and task['kind']=='optional')]
 if mini_mode.get():
  mini_area.set(D[i][0])
  pending=next((j for j in visible if not checks.get(f'{i}:{j}')),None)
  if pending is None:
   complete=ttk.Frame(tasks);complete.pack(fill='x',pady=6)
   complete.label=ttk.Label(complete,text=tr('Area complete' if i+1<len(D) else 'Guide complete'));complete.label.pack(side='left',fill='x',expand=True)
   if i+1<len(D):ttk.Button(complete,text=tr('Next'),command=lambda:move(i+1)).pack(side='right')
  steps=[] if pending is None else [(pending,D[i][1][pending])]
 else:
  steps=enumerate(D[i][1])
 for j,t in steps:
  kind=GUIDE[i]['tasks'][j]['kind']
  if fast.get() and kind=='optional':continue
  is_navigation_cue=kind=='cue'; k=f'{i}:{j}'; v=tk.BooleanVar(value=checks.get(k,False)); color='#a99c8e' if v.get() else '#f2e9db'
  kind_text,kind_color=TASK_KINDS[kind]
  row=tk.Frame(tasks,bg='#211c18');row.pack(fill='x')
  if is_navigation_cue:
   tk.Label(row,text='↳',bg='#211c18',fg=kind_color,font=('Segoe UI',font_size.get(),'bold'),width=2,anchor='w').pack(side='left',anchor='n',pady=6)
  else:
   c=ttk.Checkbutton(row,style='Objective.TCheckbutton',variable=v,command=lambda k=k,v=v:mark(k,v))
   c.var=v;c.pack(side='left',anchor='n',pady=9)
  content=tk.Frame(row,bg='#211c18');content.pack(side='left',fill='x',expand=True,pady=6)
  label_text=GUIDE[i]['tasks'][j].get('fr',t) if language.get()=='fr' else t
  if GUIDE[i]['tasks'][j].get('audit')=='review':label_text='⚠ '+label_text
  label_font=('Segoe UI',font_size.get(),'italic') if is_navigation_cue else ('Segoe UI',font_size.get(),'overstrike' if v.get() else 'normal')
  label=tk.Label(content,text=label_text,bg='#211c18',fg=kind_color if is_navigation_cue else color,font=label_font,wraplength=max(80,canvas.winfo_width()-38) if canvas.winfo_width()>1 else 290,justify='left',anchor='w',padx=0,pady=0);label.pack(fill='x');row.label=label
  if not is_navigation_cue:
   detail=tk.Label(content,text=tr(kind_text),bg='#211c18',fg=kind_color,font=('Segoe UI',max(8,font_size.get()-2),'bold'),anchor='w',padx=0,pady=0);detail.pack(anchor='w');detail.bind('<Button-1>',lambda e,k=k,v=v:(v.set(not v.get()),mark(k,v)))
   label.bind('<Button-1>',lambda e,k=k,v=v:(v.set(not v.get()),mark(k,v)))
 update_build_passives()
 done=sum(bool(checks.get(f'{i}:{j}')) for j in visible);progress.config(text=f'{done}'+tr(' of ')+f'{len(visible)}'+tr(' completed'));save();schedule_fit();root.after_idle(update_task_scrollbar)
def mark(k,v):checks[k]=v.get();render()
def remember_detected_zone(i):
 global last_detected_zone,last_detected_level
 last_detected_zone=i
 last_detected_level=zone_level(GUIDE[i]) or last_detected_level

def clear_detected_level():
 global last_detected_zone,last_detected_level
 last_detected_zone=last_detected_level=None

def move(i, detected=False):
 global frontier,area_detected
 area_detected=detected
 idx.set(max(0,min(i,len(D)-1)));frontier=max(frontier,idx.get())
 if detected:remember_detected_zone(idx.get())
 render()
def keyboard_move(delta):
 move(idx.get()+delta)
 return 'break'
def reset_campaign():
 global frontier,pos,carry,area_detected
 if not messagebox.askyesno(tr('Reset campaign'),tr('Clear all checked objectives and restart at Riverbank? Settings will be kept.'),parent=options):return
 area_detected=False
 clear_detected_level()
 checks.clear();frontier=0;idx.set(0);carry=b''
 try:pos=Path(log).stat().st_size if log else 0
 except OSError:pos=0
 status.set(tr('Campaign reset — waiting for next area'));render();canvas.yview_moveto(0)
def choose():
 global log,pos,carry
 p=filedialog.askopenfilename(title='Select Client.txt',filetypes=[('PoE2 log','*.txt'),('All files','*.*')]);
 if p:
  if not valid_log(p):messagebox.showerror('Client.txt',tr('Invalid Client.txt'));return
  if p!=log:clear_detected_level()
  log=p;pos=0;carry=b'';auto.set(True);status.set(tr('Log connected — waiting for area'));render()
def normalize(name):
 name=re.sub(r"^the\s+", "", name.strip(), flags=re.I)
 return re.sub(r"[^\w]+", " ", name.casefold(), flags=re.UNICODE).strip()
def pick_area(matches,current,high,protect,area):
 def pending(i):return any(task['kind']!='cue' and not checks.get(f'{i}:{j}',False) for j,task in enumerate(GUIDE[i]['tasks']))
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
     if target is not None and (target!=idx.get() or not area_detected):move(target,detected=True)
     else:
      anchor=last_detected_zone if last_detected_zone is not None else idx.get()
      remember_detected_zone(target if target is not None else min(matches,key=lambda i:abs(i-anchor)))
      update_build_passives()
   elif status.get() in (tr('Select Client.txt to enable detection'),tr('Waiting for Client.txt — launch the game once'),tr('Cannot access log — check path')):status.set(tr('Log connected — waiting for area'))
  except FileNotFoundError:status.set(tr('Waiting for Client.txt — launch the game once'))
  except OSError:status.set(tr('Cannot access log — check path'))
 root.after(1000,poll)
fit_job=None
def schedule_fit():
 global fit_job
 if fit_job is not None:root.after_cancel(fit_job)
 fit_job=root.after(120,fit)
def fit(extra_height=0,settle=True):
 global fit_job
 if fit_job is not None:root.after_cancel(fit_job)
 fit_job=None
 if not mini_mode.get() and (manual.get() or locked.get()):return
 if settle:root.update_idletasks()
 other_height=app_body.winfo_reqheight()-canvas.winfo_reqheight()+extra_height
 minimum_task_height=1 if mini_mode.get() else 65
 height=min(max(minimum_task_height,tasks.winfo_reqheight()),max(minimum_task_height,root.winfo_screenheight()-80-other_height))
 if int(canvas.cget('height'))!=height:canvas.configure(height=height)
 target=min(root.winfo_screenheight()-80,max(1 if mini_mode.get() else 260,other_height+height))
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
 if mini_mode.get():save();return
 if fit_enabled.get():taskhost.pack_configure(fill='x',expand=False);canvas.pack_configure(fill='x',expand=True);schedule_fit()
 else:taskhost.pack_configure(fill='both',expand=True);canvas.pack_configure(fill='both',expand=True)
 save()
def resized(e):
 if int(float(canvas.itemcget(window,"width")))!=e.width:canvas.itemconfigure(window,width=e.width)
 for w in tasks.winfo_children():
  width=max(80,e.width-38)
  if int(w.label.cget("wraplength"))!=width:w.label.configure(wraplength=width)
 root.after_idle(update_task_scrollbar)
canvas.bind('<Configure>',resized)
def update_lock_controls():
 is_locked=locked.get()
 lock_button.redraw('lock' if is_locked else 'unlock',active=is_locked)
 if is_locked:
  lock_status.configure(text='  '+tr('Locked').upper()+'  ')
  lock_status.pack(side='right',padx=(0,6))
 else:lock_status.pack_forget()
 if mini_mode.get():lock_status.pack_forget()
 if is_locked or mini_mode.get():grip.place_forget()
 else:grip.place(relx=1,rely=1,anchor='se')
def toggle_lock():
 locked.set(not locked.get())
 update_lock_controls()
 if not locked.get():schedule_fit()
 save()
def toggle_options():
 if options.state()=='withdrawn':
  options.deiconify(); options.lift()
 else: options.withdraw()

def copy_regex(pattern):
 root.clipboard_clear();root.clipboard_append(pattern);root.update()
 content=tool_sections['regex'][2]
 old_height=content.winfo_reqheight()
 regex_message.set(tr('Copied — paste it in the game.'))
 regex_feedback.grid()
 fit_tool_content(content,old_height)
def render_tool_panel():
 global regex_feedback
 if 'tool_sections' not in globals():return
 tool_content=tool_sections['regex'][2]
 for child in tool_content.winfo_children():child.destroy()
 columns=2
 for index, (name, pattern) in enumerate(REGEX_PRESETS):
  row,column=divmod(index,columns)
  ttk.Button(tool_content,text=tr(name),image=regex_copy_icon,compound='right',
   style='Regex.Tool.TButton',command=lambda pattern=pattern:copy_regex(pattern)).grid(row=row,column=column,sticky='w',padx=(0,4))
 custom_row=(len(REGEX_PRESETS)+columns-1)//columns
 ttk.Button(tool_content,text=tr('Define custom')+' ↗',style='Regex.Tool.TButton',
  command=lambda:webbrowser.open_new_tab('https://poe2.re/vendor')).grid(row=custom_row,column=0,columnspan=columns,sticky='w',pady=(4,0))
 regex_feedback=ttk.Label(tool_content,textvariable=regex_message,style='Muted.TLabel',wraplength=280,justify='left')
 regex_feedback.grid(row=custom_row+1,column=0,columnspan=columns,sticky='w',pady=(4,0))
 if not regex_message.get():regex_feedback.grid_remove()
def toggle_tool(key):
 button,title,content=tool_sections[key]
 opening=not content.winfo_manager()
 padding=6
 root.update_idletasks()
 extra_height=content.winfo_reqheight()+2*padding
 if not opening:extra_height=-extra_height
 # Set the final window size before changing which footer widgets are visible.
 if manual.get() or locked.get():
  height=min(root.winfo_screenheight()-80,max(260,root.winfo_height()+extra_height))
  root.geometry(f'{root.winfo_width()}x{height}')
  root.after_idle(save)
 else:fit(extra_height)
 if opening:content.pack(fill='x',padx=padding,pady=padding)
 else:content.pack_forget()
 button.configure(text=('▾ ' if opening else '▸ ')+tr(title))

# Draw the title-bar controls instead of relying on platform emoji glyphs.  Windows
# renders the lock, gear and close emoji with different colours and baselines.
def icon_button(parent,icon,command):
 canvas=tk.Canvas(parent,width=28,height=28,bg='#211c18',highlightthickness=0,bd=0,takefocus=1,cursor='hand2')
 state={'hover':False,'focus':False,'icon':icon,'active':False}
 def redraw(icon=None,active=None):
  if icon is not None:state['icon']=icon
  if active is not None:state['active']=active
  canvas.delete('all')
  active=state['active']
  if active or state['hover'] or state['focus']:
   canvas.create_rectangle(2,2,26,26,fill='#694a2c' if active else '#302720',outline='#dfbf8c' if active else '#66513a',width=2 if active else 1)
  color='#fff0c7' if active else ('#f0c98e' if state['hover'] or state['focus'] else '#b89769')
  kind=state['icon']
  if kind in ('lock','unlock'):
   if kind=='lock':canvas.create_arc(8,5,20,17,start=0,extent=180,style='arc',outline=color,width=2)
   else:
    canvas.create_arc(7,5,19,17,start=25,extent=235,style='arc',outline=color,width=2)
    canvas.create_line(18,11,22,11,fill=color,width=2)
   canvas.create_rectangle(7,12,21,22,outline=color,width=2)
   canvas.create_oval(13,15,15,17,fill=color,outline=color)
   canvas.create_line(14,17,14,20,fill=color,width=2)
  elif kind=='settings':
   for angle in range(0,360,45):
    x=math.cos(math.radians(angle));y=math.sin(math.radians(angle))
    canvas.create_line(14+x*6,14+y*6,14+x*9,14+y*9,fill=color,width=2)
   canvas.create_oval(8,8,20,20,outline=color,width=2)
   canvas.create_oval(12,12,16,16,outline=color,width=2)
  else:
   canvas.create_line(9,9,19,19,fill=color,width=2)
   canvas.create_line(19,9,9,19,fill=color,width=2)
 def set_hover(value):
  state['hover']=value;redraw()
 canvas.bind('<Enter>',lambda event:set_hover(True))
 canvas.bind('<Leave>',lambda event:set_hover(False))
 canvas.bind('<FocusIn>',lambda event:(state.__setitem__('focus',True),redraw()))
 canvas.bind('<FocusOut>',lambda event:(state.__setitem__('focus',False),redraw()))
 canvas.bind('<Button-1>',lambda event:command())
 canvas.bind('<Return>',lambda event:command())
 canvas.bind('<space>',lambda event:command())
 canvas.redraw=redraw
 redraw()
 return canvas
header=ttk.Frame(f);header.pack(fill='x')
move_handle=tk.Canvas(header,width=18,height=28,bg='#211c18',highlightthickness=0,bd=0,cursor='fleur')
for x in (6,11):
 for y in (8,13,18):
  move_handle.create_oval(x,y,x+2,y+2,fill='#b89769',outline='')
move_handle.pack(side='left',padx=(0,4))
close_button=icon_button(header,'close',lambda:close_overlay());close_button.pack(side='right')
settings_button=icon_button(header,'settings',toggle_options);settings_button.pack(side='right',padx=2)
lock_button=icon_button(header,'unlock',toggle_lock);lock_button.pack(side='right',padx=(0,2))
lock_status=tk.Label(header,bg='#694a2c',fg='#fff0c7',font=('Segoe UI',8,'bold'),relief='solid',bd=1)
actlabel=ttk.Label(header,style='Muted.TLabel',anchor='w')
combo=ttk.Combobox(header,state='readonly',style='Overlay.TCombobox',width=1,font=('Georgia',15),values=['A'+ACT[i]+' · '+d[0]+('  ·  '+GUIDE[i]['expected_level'] if GUIDE[i].get('expected_level') else '') for i,d in enumerate(D)])
combo.pack(side='left',fill='x',expand=True,padx=(0,8))
combo.bind('<<ComboboxSelected>>',lambda e:move(combo.current()))
area_source=ttk.Label(f,style='Muted.TLabel',anchor='w')
area_source.pack(fill='x',pady=(0,8))
for w in (header,move_handle,actlabel,area_source):
 w.bind('<ButtonPress-1>',drag_start);w.bind('<B1-Motion>',drag_move)
 w.bind('<ButtonRelease-1>',lambda e:save())
objective_header=ttk.Frame(f);objective_header.pack(fill='x');objective_title=ttk.Label(objective_header,text=tr('OBJECTIVES'),font=('Segoe UI',9,'bold'));objective_title.pack(side='left');progress=ttk.Label(objective_header,style='Muted.TLabel');progress.pack(side='right')
footer=ttk.Frame(f);footer.pack(side='bottom',fill='x');taskhost.pack(fill='x',pady=(0,6))
ttk.Separator(footer,orient='horizontal').pack(fill='x')
bar=ttk.Frame(footer);bar.pack(fill='x',pady=(3,0))
bar.columnconfigure((0,1),weight=1,uniform='route')
nav_button_options={
 'bg':'#211c18','activebackground':'#302720','activeforeground':'#fff4e5',
 'disabledforeground':'#a99c8e','relief':'flat','bd':0,'highlightthickness':1,
 'highlightbackground':'#211c18','highlightcolor':'#dfbf8c','padx':3,'pady':5,
 'wraplength':140,'cursor':'hand2',
}
previous=tk.Button(bar,command=lambda:move(idx.get()-1),fg='#f2e9db',justify='left',**nav_button_options)
previous.grid(row=0,column=0,sticky='w')
nxt=tk.Button(bar,command=lambda:move(idx.get()+1),fg='#dfbf8c',justify='right',**nav_button_options)
nxt.grid(row=0,column=1,sticky='e')
def wrap_route_labels(event):
 width=max(40,event.width//2-12)
 for button in (previous,nxt):
  if int(button.cget('wraplength'))!=width:button.configure(wraplength=width)
bar.bind('<Configure>',wrap_route_labels)
tools_panel=ttk.Frame(footer);tools_panel.pack(fill='x');tools_panel.columnconfigure(0,weight=1)
section=ttk.Frame(tools_panel);section.grid(row=0,column=0,sticky='ew')
ttk.Separator(section,orient='horizontal').pack(fill='x',pady=(3,0))
button=ttk.Button(section,text='▸ '+tr('Regex tool'),style='Tool.TButton',command=lambda:toggle_tool('regex'));button.pack(fill='x')
content=ttk.Frame(section)
tool_sections={'regex':(button,'Regex tool',content)}
render_tool_panel()
UI.update({
 'Build':'Build', 'Choose .build file…':'Choisir un fichier .build…',
 'Build file (optional)':'Fichier .build (facultatif)',
 'No build file selected':'Aucun fichier .build sélectionné',
 'Could not read this build file.':'Impossible de lire ce fichier .build.',
 'Remove build':'Retirer le build', 'Skills':'Compétences', 'Passives':'Passifs',
 'Gear':'Équipement', 'No support gems listed':'Aucune gemme de soutien indiquée',
 'Area estimate':'Estimation par zone', 'Character level':'Niveau du personnage',
 'Est. Lv {level}':'Niv. estimé {level}', 'Lv {level}':'Niv. {level}',
 '{budget} pts ({earned} level + {points} quest)':
  '{budget} pts ({earned} niv. + {points} quêtes)',
 'Level':'Niveau',
 'Ascendancy':'Ascendance',
 'No passives listed for this level':'Aucun passif indiqué pour ce niveau',
 'Weapons':'Armes', 'Armour':'Armure', 'Jewellery':'Bijoux', 'Charms & Flasks':'Charmes et fioles',
 'Weapon':'Arme', 'Off-hand':'Main gauche', 'Helmet':'Casque', 'Body':'Torse',
 'Gloves':'Gants', 'Boots':'Bottes', 'Amulet':'Amulette', 'Ring':'Anneau',
 'Belt':'Ceinture', 'Charm':'Charme', 'Flask':'Fiole',
})

build_selection=tk.StringVar()
build_level=tk.StringVar()
build_panel=ttk.Frame(tools_panel);build_panel.grid(row=1,column=0,sticky='ew')
ttk.Separator(build_panel,orient='horizontal').pack(fill='x')
build_button=ttk.Button(build_panel,text='▸ '+tr('Build'),style='Tool.TButton',
 command=lambda:toggle_tool('build'))
build_button.pack(fill='x')
build_content=ttk.Frame(build_panel)
tool_sections['build']=(build_button,'Build',build_content)
UI.update({
 'Other tools':'Autres outils',
 'Item filter (sync to your account) ↗':'Filtre d’objets (synchroniser avec ton compte) ↗',
 'Crafting solver ↗':'Solveur de craft ↗',
 'Trade Tool ↗':'Outil de commerce ↗',
})
other_tools_panel=ttk.Frame(tools_panel);other_tools_panel.grid(row=2,column=0,sticky='ew')
ttk.Separator(other_tools_panel,orient='horizontal').pack(fill='x')
other_tools_button=ttk.Button(other_tools_panel,text='▸ '+tr('Other tools'),style='Tool.TButton',
 command=lambda:toggle_tool('other'))
other_tools_button.pack(fill='x')
other_tools_content=ttk.Frame(other_tools_panel)
tool_sections['other']=(other_tools_button,'Other tools',other_tools_content)
def update_tool_visibility():
 for key,(button,_,_) in tool_sections.items():
  if tool_visibility[key].get():button.master.grid()
  else:button.master.grid_remove()
 if any(visible.get() for visible in tool_visibility.values()):tools_panel.pack(fill='x')
 else:tools_panel.pack_forget()

def change_tool_visibility():
 update_tool_visibility()
 schedule_fit()
 save()

update_tool_visibility()
other_tool_links=[]
for label,url in (
 ('Item filter (sync to your account) ↗','https://poe2filter.com/presets'),
 ('Crafting solver ↗','https://poecraftingsolver.com/'),
 ('Trade Tool ↗','https://kvan7.github.io/Exiled-Exchange-2/download'),
):
 link=ttk.Button(other_tools_content,text=tr(label),style='Regex.Tool.TButton',
  command=lambda url=url:webbrowser.open_new_tab(url))
 link.pack(anchor='w',pady=2)
 other_tool_links.append((link,label))
passive_list=None
passive_summary=None
build_tabs=None

def build_label(parent,text,style='TLabel'):
 label=ttk.Label(parent,text=text,style=style,wraplength=270,justify='left')
 label.pack(fill='x',anchor='w',pady=1)
 label.bind('<Configure>',lambda event:label.configure(wraplength=event.width)
  if event.width!=int(label.cget('wraplength')) else None)
 return label

def choose_build(parent):
 global build_path,build_data
 path=filedialog.askopenfilename(parent=parent,title=tr('Choose .build file…'),
  filetypes=[('Build','*.build')])
 if not path:return
 try:plan=load_build(path)
 except (OSError,ValueError):
  messagebox.showerror(tr('Build'),tr('Could not read this build file.'),parent=parent)
  return
 build_path,build_data=path,plan
 refresh_build_selection()

def remove_build():
 global build_path,build_data
 build_path,build_data='',None
 refresh_build_selection()

def refresh_build_selection():
 old_height=build_content.winfo_reqheight()
 render_build();save()
 fit_tool_content(build_content,old_height)

def fit_tool_content(content,old_height):
 if content.winfo_manager():
  root.update_idletasks()
  if manual.get() or locked.get():
   height=root.winfo_height()+content.winfo_reqheight()-old_height
   root.geometry(f'{root.winfo_width()}x{min(root.winfo_screenheight()-80,max(260,height))}')
   root.after_idle(save)
  else:schedule_fit()

def update_build_passives(*_):
 if passive_list is None:return
 for widget in passive_list.winfo_children():widget.destroy()
 level_text=build_level.get()
 entered=level_text.isascii() and level_text.isdecimal() and 1<=int(level_text)<=100
 level=int(level_text) if entered else estimated_level(GUIDE,idx.get(),last_detected_level)
 points=campaign_points(GUIDE,idx.get())
 earned=level-1
 budget=earned+points
 level_label=tr('Lv {level}' if entered else 'Est. Lv {level}').format(level=level)
 breakdown=tr('{budget} pts ({earned} level + {points} quest)')
 passive_summary.configure(text=level_label+' · '+breakdown.format(budget=budget,earned=earned,points=points))
 rows=[]
 ascendancy_steps=set()
 spent=0
 affordable=0
 for step,name,entry in passive_rows(build_data['passives']):
  low,high=entry['level_interval']
  if not low<=level<=high:continue
  if entry['id'].startswith('Ascendancy'):
   ascendancy_steps.add(step)
  else:
   spent+=1
   if spent<=budget:affordable=len(rows)+1
  rows.append((step,name,entry))
 if not rows:build_label(passive_list,tr('No passives listed for this level'))
 if not rows:return
 last_affordable_step=rows[affordable-1][0] if affordable else 0
 groups=passive_groups(rows)
 upcoming=next((i for i,(travel,target) in enumerate(groups)
                if (target or travel[-1])[0]>last_affordable_step),len(groups))
 previous=next((i for i in range(upcoming-1,-1,-1) if groups[i][1]),upcoming)
 for travel,target in groups[previous:upcoming+2]:
  step=(target or travel[-1])[0]
  lead=(name for number,name in travel if number>last_affordable_step or step<=last_affordable_step)
  parts=[]
  for name,nodes in groupby(lead):
   count=sum(1 for _ in nodes)
   short=name.replace('Area of Effect','AoE').replace('Damage','Dmg')
   parts.append(f'{short} ×{count}' if count>1 else short)
  prefix=', '.join(parts)
  row=ttk.Frame(passive_list);row.pack(fill='x',pady=2)
  if prefix or not target:build_label(row,prefix or f'{step}.','Muted.TLabel')
  if target:build_label(row,target[1],'Heading.TLabel')
  if step in ascendancy_steps:
   build_label(row,tr('Ascendancy'),'Muted.TLabel')

def build_page(title,hide_unused_scrollbar=False):
 page=ttk.Frame(build_tabs)
 build_tabs.add(page,text=tr(title))
 view=tk.Canvas(page,bg='#211c18',height=1,width=270,highlightthickness=0)
 bar=ttk.Scrollbar(page,orient='vertical',command=view.yview)
 if not hide_unused_scrollbar:bar.pack(side='right',fill='y')
 view.pack(side='left',fill='both',expand=True)
 view.configure(yscrollcommand=bar.set)
 body=ttk.Frame(view,padding=(4,4))
 item=view.create_window((0,0),window=body,anchor='nw')
 def update_scrollregion(event=None):
  content_height=body.winfo_height()
  viewport_height=view.winfo_height()
  view.configure(scrollregion=(0,0,view.winfo_width(),max(content_height,viewport_height)))
  needs_scroll=content_height>viewport_height
  if not needs_scroll:view.yview_moveto(0)
  if hide_unused_scrollbar and viewport_height>1:
   if needs_scroll and not bar.winfo_manager():bar.pack(side='right',fill='y',before=view)
   elif not needs_scroll and bar.winfo_manager():bar.pack_forget()
 def resize_body(event):
  view.itemconfigure(item,width=event.width)
  update_scrollregion()
 body.bind('<Configure>',update_scrollregion)
 view.bind('<Configure>',resize_body)
 page.build_scroll=view
 return body

def build_tab_bar(bar,notebook,resize,fit_page):
 def select(tab):
  if tab==notebook.select():return
  fit_page(notebook.index(tab))
  notebook.select(tab)
 buttons=[]
 for tab in notebook.tabs():
  button=tk.Button(bar,text=notebook.tab(tab,'text'),command=lambda tab=tab:select(tab),
   bg='#211c18',fg='#c0b1a0',activebackground='#302720',activeforeground='#f2e9db',
   highlightbackground='#211c18',highlightcolor='#dfbf8c',highlightthickness=1,
   relief='flat',bd=0,padx=11,pady=4,font=('Segoe UI',9,'bold'),cursor='hand2')
  button.pack(side='left',padx=(0,2))
  buttons.append((tab,button))
 def mark_selected(event=None):
  for tab,button in buttons:
   selected=tab==notebook.select()
   button.configure(bg='#40362c' if selected else '#211c18',fg='#dfbf8c' if selected else '#c0b1a0')
  resize()
 notebook.bind('<<NotebookTabChanged>>',mark_selected)
 mark_selected()

def level_range(entry):
 low,high=entry['level_interval']
 return f'  ·  {low}–{high}' if (low,high)!=(1,100) else ''

def toggle_build_details(button,details,title):
 if details.winfo_manager():
  details.pack_forget()
  button.configure(text='▸ '+title)
 else:
  details.pack(fill='x',padx=(14,0))
  button.configure(text='▾ '+title)

def build_expander(parent,title,on_open=None):
 row=ttk.Frame(parent);row.pack(fill='x')
 details=ttk.Frame(row)
 button=ttk.Button(row,text='▸ '+title,style='Tool.TButton')
 def toggle():
  if on_open is not None and not details.winfo_manager():
   on_open(button,details,title)
  toggle_build_details(button,details,title)
 button.configure(command=toggle)
 button.pack(fill='x')
 return details

GEAR_SLOTS={
 'Weapons':{'Weapon':'Weapon','Offhand':'Off-hand'},
 'Armour':{'Helm':'Helmet','BodyArmour':'Body','Gloves':'Gloves','Boots':'Boots'},
 'Jewellery':{'Amulet':'Amulet','Ring':'Ring','Belt':'Belt'},
 'Charms & Flasks':{'Trinket':'Charm','Flask':'Flask'},
}

def render_build_gear(gear):
 categories={}
 positions={}
 for kind in ('Trinket','Flask'):
  positions[kind]=sorted({(entry.get('slot_x',0),entry.get('slot_y',0))
   for entry in build_data['inventory_slots'] if entry['inventory_id'].startswith(kind)})
 for entry in build_data['inventory_slots']:
  slot=re.fullmatch(r'(.+?)(\d*)',entry['inventory_id'])
  kind,number=slot.groups() if slot else (entry['inventory_id'],'')
  category=next((name for name,slots in GEAR_SLOTS.items() if kind in slots),'Gear')
  if kind in ('Trinket','Flask'):
   number=str(positions[kind].index((entry.get('slot_x',0),entry.get('slot_y',0)))+1)
  label=tr(GEAR_SLOTS.get(category,{}).get(kind,kind))
  if number and (number!='1' or kind in ('Weapon','Offhand','Ring','Trinket','Flask')):
   label+=' '+number
  categories.setdefault(category,{}).setdefault(label,[]).append(entry)
 for category in (*GEAR_SLOTS,'Gear'):
  if category not in categories:continue
  slots=build_expander(gear,tr(category))
  for slot,entries in categories[category].items():
   details=build_expander(slots,slot)
   for entry in entries:
    lines=build_text(entry.get('additional_text','')).splitlines()
    title=entry.get('unique_name') or (lines[0] if lines else entry['inventory_id'])
    build_label(details,title+level_range(entry),'Heading.TLabel')
    priorities=[line.strip() for line in lines[1:] if re.match(r'^\s*\d+\.',line)]
    if not priorities:priorities=[line.strip() for line in lines[1:] if line.strip()][:2]
    if priorities:build_label(details,'\n'.join(priorities[:3]),'Muted.TLabel')

def render_build():
 global build_tabs,passive_list,passive_summary
 selected=build_tabs.index('current') if build_tabs is not None else 0
 for widget in build_content.winfo_children():widget.destroy()
 passive_list=None
 build_tabs=None
 build_selection.set(Path(build_path).name if build_path else tr('No build file selected'))
 if build_data is None:
  build_label(build_content,tr('Could not read this build file.' if build_path else 'No build file selected'))
  ttk.Button(build_content,text=tr('Choose .build file…'),command=lambda:choose_build(root)).pack(anchor='w')
  return
 build_label(build_content,build_data['name'],'Heading.TLabel')
 tabs_bar=ttk.Frame(build_content);tabs_bar.pack(fill='x',pady=(4,4))
 build_tabs=ttk.Notebook(build_content,style='Build.TNotebook',height=1)
 build_tabs.pack(fill='x')
 skills=build_page('Skills',hide_unused_scrollbar=True)
 passives=build_page('Passives')
 gear=build_page('Gear')
 open_skill=None
 def open_skill_details(button,details,title):
  nonlocal open_skill
  if open_skill is not None and open_skill[1].winfo_manager():
   toggle_build_details(*open_skill)
  open_skill=button,details,title
 for skill in build_data['skills']:
  title=gem_name(skill['id'])+level_range(skill)
  details=build_expander(skills,title,open_skill_details)
  supports=skill.get('support_skills',[])
  for support in supports:build_label(details,gem_name(support['id'])+level_range(support))
  if not supports:build_label(details,tr('No support gems listed'),'Muted.TLabel')
 header=ttk.Frame(passives);header.pack(fill='x')
 level_row=ttk.Frame(passives)
 def toggle_level_controls():
  if level_row.winfo_manager():
   level_row.pack_forget()
  else:
   level_row.pack(fill='x',before=passive_list,pady=(2,4))
   level_entry.focus_set()
 ttk.Button(header,text='⋯',width=3,style='Regex.Tool.TButton',
  command=toggle_level_controls).pack(side='right')
 passive_summary=build_label(header,'','Heading.TLabel')
 ttk.Label(level_row,text=tr('Level')).pack(side='left')
 level_entry=tk.Entry(level_row,width=4,textvariable=build_level,justify='center',
  bg='#302720',fg='#f2e9db',insertbackground='#dfbf8c',selectbackground='#66513a',
  relief='flat',bd=4,highlightthickness=1,highlightbackground='#40362c',highlightcolor='#dfbf8c',
  validate='key',validatecommand=(level_row.register(
   lambda value:not value or (len(value)<=3 and value.isascii() and value.isdecimal())), '%P'))
 level_entry.pack(side='left',padx=(6,3))
 ttk.Button(level_row,text=tr('Area estimate'),style='Regex.Tool.TButton',
  command=lambda:build_level.set('')).pack(side='left',padx=4)
 passive_list=ttk.Frame(passives);passive_list.pack(fill='x')
 update_build_passives()
 render_build_gear(gear)

 notebook=build_tabs
 bodies=(skills,passives,gear)
 resize_job=None
 initialized=False
 def resize():
  nonlocal resize_job
  if resize_job is not None:return
  resize_job=notebook.after_idle(fit_selected_page)
 def fit_page(index):
  nonlocal initialized
  body=bodies[index]
  if body is passives:
   height=body.winfo_reqheight()
  else:
   # Only the collapsed row buttons contribute to Skills and Gear height.
   height=8+sum(row.winfo_children()[-1].winfo_reqheight() for row in body.winfo_children())
  height=min(height,root.winfo_screenheight()//2)
  extra_height=height-int(notebook.cget('height'))
  if extra_height:
   # Request the window and tab heights together, before Tk redraws either.
   if initialized and build_content.winfo_ismapped():
    if manual.get() or locked.get():
     target=min(root.winfo_screenheight()-80,max(260,root.winfo_height()+extra_height))
     if target!=root.winfo_height():root.geometry(f'{root.winfo_width()}x{target}')
     root.after_idle(save)
    else:fit(extra_height,settle=False)
   notebook.configure(height=height)
  initialized=True
 def fit_selected_page():
  nonlocal resize_job
  resize_job=None
  fit_page(notebook.index('current'))
 passives.bind('<Configure>',lambda event:resize(),add='+')
 notebook.bind('<Destroy>',lambda event:notebook.after_cancel(resize_job) if resize_job is not None else None)
 notebook.select(selected)
 build_tab_bar(tabs_bar,notebook,resize,fit_page)

build_level.trace_add('write',update_build_passives)
render_build()
close_overlay=root.destroy
root.protocol('WM_DELETE_WINDOW',close_overlay)
root.attributes('-alpha',float(state.get('opacity',0.94)))
grip=tk.Canvas(root,width=18,height=18,bg='#211c18',highlightthickness=0,cursor='size_nw_se' if os.name=='nt' else 'bottom_right_corner')
for offset in (4,8,12):
 grip.create_line(16-offset,16,16,16-offset,fill='#9f8a71',tags='marks')
grip.bind('<Enter>',lambda e:grip.itemconfigure('marks',fill='#dfbf8c'))
grip.bind('<Leave>',lambda e:grip.itemconfigure('marks',fill='#9f8a71'))
grip.bind('<ButtonPress-1>',resize_start);grip.bind('<B1-Motion>',resize_move);grip.bind('<ButtonRelease-1>',lambda e:save())
update_lock_controls()
if manual.get():taskhost.pack_configure(fill='both',expand=True);canvas.pack_configure(fill='both',expand=True)
def toggle_mini_mode():
 global full_geometry
 if mini_mode.get():
  full_geometry=root.geometry()
  for widget in (combo,area_source,objective_header,footer,lock_button,lock_status):
   widget.pack_forget()
  actlabel.configure(textvariable=mini_area)
  actlabel.pack(side='left',fill='x',expand=True)
  grip.place_forget()
  taskhost.pack_configure(fill='x',expand=False)
  canvas.pack_configure(fill='x',expand=True)
 else:
  actlabel.pack_forget()
  combo.pack(side='left',fill='x',expand=True,padx=(0,8))
  area_source.pack(before=taskhost,fill='x',pady=(0,8))
  objective_header.pack(before=taskhost,fill='x')
  footer.pack(before=taskhost,side='bottom',fill='x')
  lock_button.pack(before=combo,side='right',padx=(0,2))
  update_lock_controls()
  root.geometry(full_geometry)
  full_geometry=None
  root.update_idletasks()
  auto_size()
 render()

options=tk.Toplevel(root)
options.withdraw(); options.title('Settings / Paramètres'); options.configure(bg='#211c18'); options.attributes('-topmost',True); options.geometry(f'{min(round(780*display_scale),root.winfo_screenwidth()-40)}x{min(round(570*display_scale),root.winfo_screenheight()-100)}'); options.minsize(340,260); options.protocol('WM_DELETE_WINDOW',options.withdraw)
settings_canvas=tk.Canvas(options,bg='#211c18',highlightthickness=0);settings_scroll=ttk.Scrollbar(options,orient='vertical',command=settings_canvas.yview);settings_canvas.configure(yscrollcommand=settings_scroll.set);settings_scroll.pack(side='right',fill='y');settings_canvas.pack(side='left',fill='both',expand=True)
settings=ttk.Frame(settings_canvas,padding=18);settings_window=settings_canvas.create_window((0,0),window= settings,anchor='nw')
def clamp_settings_scroll():
 bounds=settings_canvas.bbox(settings_window)
 if not bounds:return
 top,bottom=bounds[1],bounds[3]
 viewport_top=settings_canvas.canvasy(0)
 viewport_bottom=settings_canvas.canvasy(settings_canvas.winfo_height())
 if bottom-top<=settings_canvas.winfo_height() or viewport_top<top:
  settings_canvas.yview_moveto(0)
 elif viewport_bottom>bottom:
  settings_canvas.yview_moveto(1)
def update_settings_scrollregion(event=None):
 settings_canvas.configure(scrollregion=settings_canvas.bbox('all'))
 clamp_settings_scroll()
settings.bind('<Configure>',update_settings_scrollregion)
def reveal_setting_focus(event):
 widget=event.widget
 if widget.winfo_toplevel()!=options:return
 top=widget.winfo_rooty()-settings_canvas.winfo_rooty();bottom=top+widget.winfo_height();height=settings_canvas.winfo_height()
 if top<0 or bottom>height:
  total=settings.winfo_reqheight();offset=settings_canvas.canvasy(0)+(top if top<0 else bottom-height);settings_canvas.yview_moveto(max(0,offset)/max(1,total))
options.bind('<FocusIn>',reveal_setting_focus,add='+')
localized=other_tool_links.copy()
localized.append((objective_title,'OBJECTIVES'))
def local_label(parent,text,**kw):
 w=ttk.Label(parent,text=tr(text),**kw);localized.append((w,text));return w
settings_header=ttk.Frame(settings);settings_header.pack(fill='x');local_label(settings_header,'Settings',font=('Georgia',19,'bold')).pack(side='left');done_button=ttk.Button(settings_header,text=tr('Done'),command=options.withdraw);done_button.pack(side='right');localized.append((done_button,'Done'));ttk.Separator(settings,orient='horizontal').pack(fill='x',pady=(10,4))
settings_columns=ttk.Frame(settings);settings_columns.pack(fill='x')
settings_left=ttk.Frame(settings_columns);settings_right=ttk.Frame(settings_columns)
settings_columns.columnconfigure((0,1),weight=1,uniform='settings')
def resize_settings(event):
 settings_canvas.itemconfigure(settings_window,width=event.width)
 if event.width>=36+20+2*max(settings_left.winfo_reqwidth(),settings_right.winfo_reqwidth()):
  settings_left.grid(row=0,column=0,columnspan=1,sticky='new',padx=(0,10))
  settings_right.grid(row=0,column=1,columnspan=1,sticky='new',padx=(10,0))
 else:
  settings_left.grid(row=0,column=0,columnspan=2,sticky='new',padx=0)
  settings_right.grid(row=1,column=0,columnspan=2,sticky='new',padx=0)
settings_canvas.bind('<Configure>',resize_settings)
def group(parent,text):local_label(parent,text,style='Heading.TLabel').pack(anchor='w',pady=(14,5))
def settings_toggle(parent,variable,command):
 canvas=tk.Canvas(parent,width=18,height=18,bg='#211c18',highlightthickness=0,bd=0,takefocus=1,cursor='hand2')
 def redraw(*_):
  canvas.delete('all');canvas.create_rectangle(2,2,15,15,fill='#f2e9db',outline='#c0b1a0')
  if variable.get():
   canvas.create_line(5,9,8,12,13,6,fill='#211c18',width=2)
 def invoke(event=None):
  variable.set(not variable.get());command()
 canvas.bind('<Button-1>',invoke);canvas.bind('<Return>',invoke);canvas.bind('<space>',invoke)
 canvas.invoke=invoke;variable.trace_add('write',redraw);redraw()
 return canvas
def setting(parent,text,description,variable,command):
 row=ttk.Frame(parent);row.pack(fill='x',pady=4);toggle=settings_toggle(row,variable,command);toggle.pack(side='right',padx=(12,0));labels=ttk.Frame(row);labels.pack(side='left',fill='x',expand=True);title=local_label(labels,text);title.pack(anchor='w');note=local_label(labels,description,style='Muted.TLabel',wraplength=290);note.pack(anchor='w');title.bind('<Button-1>',lambda e:toggle.invoke());note.bind('<Button-1>',lambda e:toggle.invoke())
group(settings_left,'GUIDE')
langrow=ttk.Frame(settings_left);langrow.pack(fill='x',pady=4);langlabels=ttk.Frame(langrow);langlabels.pack(side='left');local_label(langlabels,'Language / Langue').pack(anchor='w');local_label(langlabels,'Guide and interface language',style='Muted.TLabel').pack(anchor='w');selector=ttk.Combobox(langrow,textvariable=language,values=('en','fr'),state='readonly',width=6);selector.pack(side='right');selector.bind('<<ComboboxSelected>>',switch_language)
def toggle_mini_mode_shortcut(event=None):
 mini_mode.set(not mini_mode.get())
 toggle_mini_mode()
 return 'break'
UI['Show one unchecked objective at a time']='Afficher un seul objectif non coché à la fois'
setting(settings_left,'Mini Mode','Show one unchecked objective at a time',mini_mode,toggle_mini_mode)
setting(settings_left,'Hide optional objectives','Show only essential objectives',fast,render)
group(settings_left,'AREA DETECTION')
setting(settings_left,'Automatic detection','Follow areas from Client.txt',auto,render)
ttk.Label(settings_left,textvariable=status,style='Muted.TLabel',wraplength=300).pack(anchor='w')
setting(settings_left,'Prevent backward tracking','Keep your place when revisiting areas',backward,save)
choose_button=ttk.Button(settings_left,text=tr('Choose Client.txt…'),command=choose);choose_button.pack(fill='x',pady=4);localized.append((choose_button,'Choose Client.txt…'))
group(settings_left,'Build file (optional)')
ttk.Label(settings_left,textvariable=build_selection,wraplength=300).pack(anchor='w')
build_picker=ttk.Button(settings_left,command=lambda:choose_build(options));build_picker.pack(fill='x',pady=4)
localized.append((build_picker,'Choose .build file…'))
build_remove=ttk.Button(settings_left,command=remove_build);build_remove.pack(fill='x',pady=4)
localized.append((build_remove,'Remove build'))
UI['Show this section in the main window']='Afficher cette section dans la fenêtre principale'
group(settings_right,'TOOLS')
for key,(_,title,_) in tool_sections.items():
 setting(settings_right,title,'Show this section in the main window',tool_visibility[key],change_tool_visibility)
group(settings_right,'WINDOW')
setting(settings_right,'Fit window to content','Automatically adjust height up to the screen limit',fit_enabled,auto_size)

UI.update({'Reset campaign':'Réinitialiser la campagne','Clear all checked objectives and restart at Riverbank? Settings will be kept.':'Effacer toutes les cases cochées et recommencer à Riverbank ? Les réglages seront conservés.','Campaign reset — waiting for next area':'Campagne réinitialisée — en attente de la prochaine zone'})
opacity=ttk.Frame(settings_right);opacity.pack(fill='x',pady=5);ol=ttk.Label(opacity,text=tr('Opacity'));ol.pack(side='left');localized.append((ol,'Opacity'));ttk.Scale(opacity,from_=0.55,to=1.0,value=float(state.get('opacity',0.94)),command=lambda v:(root.attributes('-alpha',float(v)),save())).pack(side='right',fill='x',expand=True)
def change_font(delta):
 font_size.set(max(9,min(18,font_size.get()+delta)));render()
fonts=ttk.Frame(settings_right);fonts.pack(fill='x',pady=5);fl=ttk.Label(fonts,text=tr('Text size'));fl.pack(side='left');localized.append((fl,'Text size'));ttk.Button(fonts,text='+',width=3,command=lambda:change_font(1)).pack(side='right');ttk.Label(fonts,textvariable=font_size,width=3,anchor='center').pack(side='right');ttk.Button(fonts,text='−',width=3,command=lambda:change_font(-1)).pack(side='right')
def toggle_overlay_visibility():
 if root.state()=='withdrawn':root.deiconify()
 else:root.withdraw()

SHORTCUTS={
 'visibility':('Show / hide overlay','F8',toggle_overlay_visibility),
 'mini':('Toggle Mini Mode','Ctrl+M',toggle_mini_mode_shortcut),
 'previous':('Previous area','Ctrl+Left',lambda:keyboard_move(-1)),
 'next':('Next area','Ctrl+Right',lambda:keyboard_move(1)),
}
SHORTCUT_MODIFIERS={'Ctrl':(0x0002,'Control'),'Alt':(0x0001,'Alt'),'Shift':(0x0004,'Shift')}
SHORTCUT_VIRTUAL_KEYS={'Left':0x25,'Up':0x26,'Right':0x27,'Down':0x28}
SHORTCUT_VIRTUAL_KEYS.update({f'F{i}':0x6f+i for i in range(1,13)})
SHORTCUT_VIRTUAL_KEYS.update({key:ord(key) for key in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'})

def parse_shortcut(text):
 if not isinstance(text,str):return None
 *modifiers,key=(part.strip().title() for part in text.split('+'))
 key=key.upper() if len(key)==1 else key
 if key not in SHORTCUT_VIRTUAL_KEYS or len(set(modifiers))!=len(modifiers):return None
 if any(modifier not in SHORTCUT_MODIFIERS for modifier in modifiers):return None
 if not key.startswith('F') or len(key)==1:
  if 'Ctrl' not in modifiers and 'Alt' not in modifiers:return None
 ordered=[name for name in SHORTCUT_MODIFIERS if name in modifiers]
 mask=sum(SHORTCUT_MODIFIERS[name][0] for name in ordered)
 return '+'.join([*ordered,key]),mask,SHORTCUT_VIRTUAL_KEYS[key]

shortcut_keys={name:default for name,(_,default,_) in SHORTCUTS.items()}
saved_shortcuts=state.get('shortcuts')
if isinstance(saved_shortcuts,dict):
 for name in shortcut_keys:
  parsed=parse_shortcut(saved_shortcuts.get(name))
  if parsed:shortcut_keys[name]=parsed[0]
 if len(set(shortcut_keys.values()))!=len(shortcut_keys):
  shortcut_keys={name:default for name,(_,default,_) in SHORTCUTS.items()}

shortcut_requests=SimpleQueue()
shortcut_buttons={}
unavailable_shortcuts=set()
UI.update({
 'SHORTCUTS':'RACCOURCIS','Show / hide overlay':'Afficher / masquer la fenêtre',
 'Toggle Mini Mode':'Activer ou désactiver le mode mini','Previous area':'Zone précédente','Next area':'Zone suivante',
 'Enter a shortcut such as Ctrl+Shift+M or F9. Use Left, Right, Up or Down for arrows. Leave blank for the default ({default}).':
 'Saisissez un raccourci comme Ctrl+Shift+M ou F9. Utilisez Left, Right, Up ou Down pour les flèches. Laissez vide pour rétablir le raccourci par défaut ({default}).',
 'Use F1–F12, or combine a letter, digit or arrow with Ctrl or Alt. Add Shift for an extra modifier.':
 'Utilisez F1 à F12, ou combinez une lettre, un chiffre ou une flèche avec Ctrl ou Alt. Vous pouvez ajouter Shift.',
 'This shortcut is already assigned to another action.':'Ce raccourci est déjà attribué à une autre action.',
 'Windows could not register {keys}. Try a different shortcut.':'Windows n’a pas pu enregistrer {keys}. Essayez un autre raccourci.',
 '⚠ Windows could not register these shortcuts. Close other copies of the helper and reopen this one, or choose different keys.':
 '⚠ Windows n’a pas pu enregistrer ces raccourcis. Fermez les autres fenêtres de l’assistant puis relancez celle-ci, ou choisissez d’autres touches.',
})

def edit_shortcut(name):
 title,default,_=SHORTCUTS[name]
 prompt=tr('Enter a shortcut such as Ctrl+Shift+M or F9. Use Left, Right, Up or Down for arrows. Leave blank for the default ({default}).')
 text=simpledialog.askstring(tr(title),prompt.format(default=default),initialvalue=shortcut_keys[name],parent=options)
 if text is None:return
 parsed=parse_shortcut(text.strip() or default)
 if not parsed:
  messagebox.showerror(tr(title),tr('Use F1–F12, or combine a letter, digit or arrow with Ctrl or Alt. Add Shift for an extra modifier.'),parent=options)
  return
 keys=parsed[0]
 if any(other!=name and assigned==keys for other,assigned in shortcut_keys.items()):
  messagebox.showerror(tr(title),tr('This shortcut is already assigned to another action.'),parent=options)
  return
 if os.name=='nt':
  for button in shortcut_buttons.values():button.state(['disabled'])
  shortcut_requests.put((name,parsed))
 else:
  bind_local_shortcut(name,shortcut_keys[name],remove=True)
  bind_local_shortcut(name,keys)
  finish_shortcut_edit(name,keys,True)

def finish_shortcut_edit(name,keys,registered):
 for button in shortcut_buttons.values():button.state(['!disabled'])
 if registered:
  shortcut_keys[name]=keys
  shortcut_buttons[name].configure(text=keys)
  unavailable_shortcuts.discard(name)
  if not unavailable_shortcuts:shortcut_warning.grid_remove()
  save()
 else:
  messagebox.showerror(tr(SHORTCUTS[name][0]),tr('Windows could not register {keys}. Try a different shortcut.').format(keys=keys),parent=options)

def bind_local_shortcut(name,keys,remove=False):
 *modifiers,key=keys.split('+')
 if len(key)==1 and key.isalpha():key=key.lower() if 'Shift' not in modifiers else key
 sequence='<'+ '-'.join([*(SHORTCUT_MODIFIERS[m][1] for m in modifiers),key])+'>'
 if remove:root.unbind(sequence)
 else:root.bind(sequence,lambda event:SHORTCUTS[name][2]())

group(settings_right,'SHORTCUTS')
shortcut_rows=ttk.Frame(settings_right)
shortcut_rows.pack(fill='x')
shortcut_rows.columnconfigure(0,weight=1)
for row,(name,(action,_,_)) in enumerate(SHORTCUTS.items()):
 if name=='visibility' and os.name!='nt':continue
 local_label(shortcut_rows,action).grid(row=row,column=0,sticky='w',pady=3)
 button=ttk.Button(shortcut_rows,text=shortcut_keys[name],command=lambda name=name:edit_shortcut(name))
 button.grid(row=row,column=1,sticky='ew',padx=(12,0),pady=3)
 shortcut_buttons[name]=button
shortcut_warning=local_label(shortcut_rows,
 '⚠ Windows could not register these shortcuts. Close other copies of the helper and reopen this one, or choose different keys.',
 style='Muted.TLabel',wraplength=280)
shortcut_warning.grid(row=len(SHORTCUTS),column=0,columnspan=2,sticky='w',pady=(4,0))
shortcut_warning.grid_remove()

def show_unavailable_shortcut(name):
 unavailable_shortcuts.add(name)
 shortcut_buttons[name].configure(text=shortcut_keys[name]+' ⚠')
 shortcut_warning.grid()

group(settings_right,'CAMPAIGN')
reset_button=ttk.Button(settings_right,text=tr('Reset campaign…'),command=reset_campaign);reset_button.pack(fill='x',pady=4);localized.append((reset_button,'Reset campaign…'))
setup_button=ttk.Button(settings_right,text=tr('Setup / Welcome'),command=lambda:open_setup());setup_button.pack(fill='x',pady=4);localized.append((setup_button,'Setup / Welcome'))
if GUIDE_META:
 ttk.Label(settings,text=f"Guide {GUIDE_META.get('guide_version','')} · {GUIDE_META.get('game_version','')} · {GUIDE_META.get('reviewed_on','')}",style='Muted.TLabel',wraplength=340).pack(anchor='w',pady=(8,0))
 local_label(settings,'⚠ marks claims needing in-game confirmation.',style='Muted.TLabel',wraplength=340).pack(anchor='w')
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
UI.update({'Welcome!':'Bienvenue !','Log not created yet. Launch the game once; the helper will connect automatically.':'Journal pas encore créé. Lance le jeu une fois ; l’assistant se connectera automatiquement.'})
UI.update({
 'Welcome to the PoE2 Woah Helper':'Bienvenue dans PoE2 Woah Helper',
 'Keep your leveling checklist beside you as you play Path of Exile 2.':'Garde ta liste d’objectifs à portée de main pendant que tu joues à Path of Exile 2.',
 'Set up area detection':'Configurer la détection de zone',
 'Connect your game folder to see the right checklist as you enter each area.':'Choisis le dossier du jeu pour afficher les bons objectifs quand tu entres dans une zone.',
 'Standalone':'Client indépendant',
 'Browse…':'Parcourir…',
 'Choose your game installation folder.':'Choisis le dossier d’installation du jeu.',
 'Steam and Standalone were found. Steam is suggested. Choose the one you play.':'Les installations Steam et indépendante ont été trouvées. Steam est suggéré. Choisis celle que tu utilises.',
 'Where is my game folder?':'Où se trouve le dossier du jeu ?',
 'In Steam, right-click Path of Exile 2 and choose Manage → Browse local files. For Standalone, select the folder where you installed the game.':'Dans Steam, fais un clic droit sur Path of Exile 2 et choisis Gérer → Parcourir les fichiers locaux. Pour le client indépendant, sélectionne le dossier où tu as installé le jeu.',
 'Continue with manual tracking':'Continuer avec le suivi manuel',
})
setup=None
def open_setup():
 global setup
 if setup is not None and setup.winfo_exists():setup.lift();return
 setup=tk.Toplevel(root);setup.title('PoE2 Woah Helper — Setup / Configuration');setup.configure(bg='#211c18');setup.attributes('-topmost',True);setup.resizable(False,False)
 setup.minsize(780,1)
 body=ttk.Frame(setup,padding=28);body.pack(fill='both',expand=True)
 widgets=[]
 def label(parent,text,wrap,**options):
  w=ttk.Label(parent,text=tr(text),wraplength=wrap,justify='left',**options)
  widgets.append((w,text))
  return w

 intro=ttk.Frame(body,width=225);intro.pack(side='left',padx=(0,24))
 try:
  setup.logo=tk.PhotoImage(file=str(Path(__file__).with_name('logo.png')))
  ttk.Label(intro,image=setup.logo).pack(anchor='w',pady=(0,14))
 except tk.TclError:pass
 label(intro,'Welcome to the PoE2 Woah Helper',225,font=('Georgia',21,'bold')).pack(anchor='w')
 label(intro,'Keep your leveling checklist beside you as you play Path of Exile 2.',225,style='Muted.TLabel').pack(anchor='w',pady=(8,0))
 ttk.Separator(body,orient='vertical').pack(side='left',fill='y')
 form=ttk.Frame(body,padding=(24,0,0,0));form.pack(side='left',fill='both',expand=True)
 label(form,'Set up area detection',420,font=('Georgia',18,'bold')).pack(anchor='w')
 label(form,'Connect your game folder to see the right checklist as you enter each area.',420,style='Muted.TLabel').pack(anchor='w',pady=(5,12))

 fields=ttk.Frame(form);fields.pack(fill='x')
 language_field=ttk.Frame(fields);language_field.pack(side='left',fill='x',expand=True,padx=(0,8))
 label(language_field,'Language / Langue',180).pack(anchor='w',pady=(0,4))
 lang=ttk.Combobox(language_field,textvariable=language,values=('en','fr'),state='readonly',width=10);lang.pack(fill='x')
 installation_field=ttk.Frame(fields);installation_field.pack(side='left',fill='x',expand=True)
 label(installation_field,'Installation type',180).pack(anchor='w',pady=(0,4))
 choices=('Steam','Standalone','Browse…')
 kind=ttk.Combobox(installation_field,values=tuple(tr(choice) for choice in choices),state='readonly',width=14);kind.pack(fill='x')

 label(form,'Game installation folder',420).pack(anchor='w',pady=(12,4))
 folder_row=ttk.Frame(form);folder_row.pack(fill='x')
 selected=tk.StringVar()
 paths=ttk.Combobox(folder_row,textvariable=selected,width=32);paths.pack(side='left',fill='x',expand=True)
 note=tk.StringVar()
 ttk.Label(form,textvariable=note,wraplength=420,justify='left',style='Muted.TLabel').pack(fill='x',pady=(6,0))
 note_key=''
 def show_note(text):
  nonlocal note_key
  note_key=text
  note.set(tr(text))

 def describe_folder():
  if not selected.get():
   show_note('Choose your game installation folder.')
  elif not Path(selected.get()).is_dir():
   show_note('Select a readable game installation folder.')
  elif valid_log(str(Path(selected.get())/'logs'/'Client.txt')):
   show_note('Log found and ready.')
  else:
   show_note('Log not created yet. Launch the game once; the helper will connect automatically.')

 def browse():
  path=filedialog.askdirectory(parent=setup,title=tr('Game installation folder'))
  if path:
   select_installation('Browse…',path)

 def select_installation(choice,folder=''):
  kind.current(choices.index(choice))
  matches=folders.get(choice,[])
  paths.configure(values=matches)
  selected.set(folder or (matches[0] if matches else ''))
  describe_folder()
  if choice!='Browse…' and not matches:
   show_note('No installation found. Browse for the game folder.')

 def change_installation(event):
  choice=choices[kind.current()]
  if choice=='Browse…':
   select_installation(choice,selected.get())
   browse()
  else:
   select_installation(choice)

 def finish():
  global log,pos,carry
  if not selected.get() or not Path(selected.get()).is_dir():show_note('Select a readable game installation folder.');return
  selected_log=str(Path(selected.get())/'logs'/'Client.txt')
  if selected_log!=log:clear_detected_level()
  log=selected_log;pos=0;carry=b'';auto.set(True);state['setup_done']=True;status.set(tr('Log connected — waiting for area') if valid_log(log) else tr('Waiting for Client.txt — launch the game once'));render();setup.destroy()

 def skip():
  auto.set(False);state['setup_done']=True;save();setup.destroy()

 def change(event):
  switch_language()
  for w,t in widgets:w.configure(text=tr(t))
  choice_index=kind.current()
  kind.configure(values=tuple(tr(choice) for choice in choices))
  kind.current(choice_index)
  note.set(tr(note_key))

 browse_button=ttk.Button(folder_row,text=tr('Browse…'),command=browse)
 browse_button.pack(side='left',padx=(6,0));widgets.append((browse_button,'Browse…'))
 help_text=label(form,'In Steam, right-click Path of Exile 2 and choose Manage → Browse local files. For Standalone, select the folder where you installed the game.',420,style='Muted.TLabel')
 def toggle_help():
  if help_text.winfo_manager():help_text.pack_forget()
  else:help_text.pack(fill='x',before=divider,pady=(4,0))
 help_button=ttk.Button(form,text=tr('Where is my game folder?'),command=toggle_help)
 help_button.pack(anchor='w',pady=(8,0));widgets.append((help_button,'Where is my game folder?'))
 divider=ttk.Separator(form,orient='horizontal');divider.pack(fill='x',pady=(14,10))
 label(form,'Build file (optional)',420).pack(anchor='w')
 build_picker=ttk.Button(form,text=tr('Choose .build file…'),command=lambda:choose_build(setup))
 build_picker.pack(anchor='w',pady=4);widgets.append((build_picker,'Choose .build file…'))
 ttk.Label(form,textvariable=build_selection,style='Muted.TLabel',wraplength=420).pack(anchor='w',pady=(0,8))
 final_actions=ttk.Frame(form);final_actions.pack(fill='x')
 for text,command,button_style in (('Continue with manual tracking',skip,'TButton'),('Finish setup',finish,'Primary.TButton')):
  w=ttk.Button(final_actions,text=tr(text),command=command,style=button_style);w.pack(side='left',fill='x',expand=True,padx=3);widgets.append((w,text))

 lang.bind('<<ComboboxSelected>>',change)
 kind.bind('<<ComboboxSelected>>',change_installation)
 paths.bind('<<ComboboxSelected>>',lambda event:describe_folder())
 paths.bind('<FocusOut>',lambda event:describe_folder())
 folders={choice:[str(Path(p).parent.parent) for p in discover_logs(choice)] for choice in choices[:2]}
 if log:
  saved_folder=str(Path(log).parent.parent)
  saved_type=next((choice for choice, matches in folders.items() if saved_folder in matches),'Browse…')
  select_installation(saved_type,saved_folder)
 else:
  detected=[choice for choice,matches in folders.items() if matches]
  select_installation(detected[0] if detected else 'Browse…')
  if len(detected)==2:show_note('Steam and Standalone were found. Steam is suggested. Choose the one you play.')
  if not detected:show_note('No installation found. Browse for the game folder.')
 setup.lift()

def start_windows_shortcuts():
 from ctypes import wintypes
 from threading import Event, Thread

 no_repeat=0x4000
 wm_hotkey=0x0312
 remove_message=1
 pending=SimpleQueue()
 stop=Event()
 initial={name:parse_shortcut(keys) for name,keys in shortcut_keys.items()}

 def listen():
  registered={}
  actions={}
  ids=count(1)

  def register(name,parsed):
   keys,modifiers,key=parsed
   old_id,old_keys=registered.get(name,(None,None))
   if keys==old_keys:return True
   shortcut_id=next(ids)
   if not user32.RegisterHotKey(None,shortcut_id,modifiers|no_repeat,key):return False
   if old_id is not None:
    user32.UnregisterHotKey(None,old_id)
    del actions[old_id]
   registered[name]=(shortcut_id,keys)
   actions[shortcut_id]=SHORTCUTS[name][2]
   return True

  try:
   for name,parsed in initial.items():
    if not register(name,parsed):
     pending.put(lambda name=name:show_unavailable_shortcut(name))
   message=wintypes.MSG()
   while not stop.is_set():
    while True:
     try:name,parsed=shortcut_requests.get_nowait()
     except Empty:break
     success=register(name,parsed)
     pending.put(lambda name=name,keys=parsed[0],success=success:finish_shortcut_edit(name,keys,success))
    while user32.PeekMessageW(ctypes.byref(message),None,wm_hotkey,wm_hotkey,remove_message):
     action=actions.get(message.wParam)
     if action is not None:pending.put(action)
    stop.wait(0.05)
  finally:
   for shortcut_id in actions:user32.UnregisterHotKey(None,shortcut_id)

 def run_pending():
  while True:
   try:action=pending.get_nowait()
   except Empty:break
   action()
  root.after(50,run_pending)

 def stop_listener(event):
  if event.widget is root:stop.set()

 # Tk pumps its own Windows messages. Give hotkeys a separate message queue.
 root.bind('<Destroy>',stop_listener,add='+')
 Thread(target=listen,daemon=True).start()
 root.after(50,run_pending)

for w,original in localized:w.configure(text=tr(original))
render();root.deiconify();root.lift();root.after(300,poll)
if not state.get('setup_done',bool(log)):root.after(500,open_setup)
if os.name=='nt':start_windows_shortcuts()
else:
 for name in shortcut_buttons:bind_local_shortcut(name,shortcut_keys[name])
root.mainloop()
