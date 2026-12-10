import csv
import sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, font as tkfont
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
from preference_core import preference_distance

DISPLAY_SIZES=('Auto','75%','90%','100%','125%','150%','175%','200%')
BASE_WIDTH,BASE_HEIGHT=850,550

def auto_scale(width,height):
    return max(.75,min(2.,width/BASE_WIDTH,height/BASE_HEIGHT))

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Preference Distance — Research Preview v0.2.1')
        self.geometry(f'{min(1400,int(self.winfo_screenwidth()*.94))}x{min(900,int(self.winfo_screenheight()*.87))}')
        self.minsize(420,320)
        self.scale=1.
        self.display_size=tk.StringVar(value='Auto')
        self.ui_font=tkfont.Font(self,family='Segoe UI',size=-13)
        self.title_font=tkfont.Font(self,family='Segoe UI',size=-17,weight='bold')
        self.text_font=tkfont.Font(self,family='Consolas',size=-14)
        self.style=ttk.Style(self)
        self._min_width=BASE_WIDTH;self._min_height=BASE_HEIGHT
        controls=ttk.Frame(self,padding=5);controls.pack(fill='x')
        ttk.Label(controls,text='Display size').pack(side='left',padx=(0,5))
        zoom=ttk.Combobox(controls,textvariable=self.display_size,values=DISPLAY_SIZES,state='readonly',width=8)
        zoom.pack(side='left');zoom.bind('<<ComboboxSelected>>',lambda _e:self.apply_scale())
        ttk.Button(controls,text='Fit',command=self.fit_display).pack(side='left',padx=5)
        shell=ttk.Frame(self);shell.pack(fill='both',expand=True)
        shell.rowconfigure(0,weight=1);shell.columnconfigure(0,weight=1)
        self.viewport=tk.Canvas(shell,highlightthickness=0,borderwidth=0)
        sy=ttk.Scrollbar(shell,orient='vertical',command=self.viewport.yview)
        sx=ttk.Scrollbar(shell,orient='horizontal',command=self.viewport.xview)
        self.viewport.configure(xscrollcommand=sx.set,yscrollcommand=sy.set)
        self.viewport.grid(row=0,column=0,sticky='nsew');sy.grid(row=0,column=1,sticky='ns');sx.grid(row=1,column=0,sticky='ew')
        self.page=ttk.Frame(self.viewport)
        self.content_window=self.viewport.create_window(0,0,window=self.page,anchor='nw')
        self.page.columnconfigure(0,weight=1);self.page.rowconfigure(2,weight=1)
        self.heading=ttk.Label(self.page,text='Preference Distance (VBA-compatible pairwise ordering)',font=self.title_font,justify='center')
        self.heading.grid(row=0,column=0,pady=12)
        self.instructions=ttk.Label(self.page,text='One ranking per line, or comma/space separated. Ties are supported.',justify='center')
        self.instructions.grid(row=1,column=0)
        self.panel=ttk.Frame(self.page);self.panel.grid(row=2,column=0,sticky='nsew',padx=16,pady=8)
        self.panel.columnconfigure(0,weight=1,uniform='rankings');self.panel.columnconfigure(1,weight=1,uniform='rankings');self.panel.rowconfigure(0,weight=1)
        self.inputs=[]
        for j,title in enumerate(('Preference 1','Preference 2')):
            side=ttk.Frame(self.panel);side.grid(row=0,column=j,sticky='nsew',padx=7)
            ttk.Label(side,text=title).pack(anchor='w')
            editor=ttk.Frame(side);editor.pack(fill='both',expand=True)
            editor.rowconfigure(0,weight=1);editor.columnconfigure(0,weight=1)
            t=tk.Text(editor,height=12,width=24,font=self.text_font,wrap='none')
            vy=ttk.Scrollbar(editor,orient='vertical',command=t.yview)
            hx=ttk.Scrollbar(editor,orient='horizontal',command=t.xview)
            t.configure(yscrollcommand=vy.set,xscrollcommand=hx.set)
            t.grid(row=0,column=0,sticky='nsew');vy.grid(row=0,column=1,sticky='ns');hx.grid(row=1,column=0,sticky='ew')
            self.inputs.append(t)
            ttk.Button(side,text='Load TXT/CSV...',command=lambda k=j:self.load(k)).pack(pady=5)
        self.inputs[0].insert('1.0','1\n1\n5\n1\n2\n3\n4')
        self.inputs[1].insert('1.0','1\n2\n2\n2\n3\n4\n5')
        buttons=ttk.Frame(self.page);buttons.grid(row=3,column=0,pady=4)
        ttk.Button(buttons,text='Calculate',command=self.calc).pack(side='left',padx=8)
        ttk.Button(buttons,text='Save result (CSV)',command=self.save).pack(side='left',padx=8)
        self.output=tk.StringVar(value='Click Calculate to compare the two rankings.')
        self.output_label=ttk.Label(self.page,textvariable=self.output,font=self.text_font,justify='center')
        self.output_label.grid(row=4,column=0,pady=10)
        self.footer=ttk.Label(self.page,text='Research Preview: validates the VBA distance calculation, not an inferential statistical test.',foreground='gray',justify='center')
        self.footer.grid(row=5,column=0,pady=4)
        self.result=None
        self.viewport.bind('<Configure>',self.viewport_changed)
        for event in ('<MouseWheel>','<Button-4>','<Button-5>'):
            self.bind(event,self.scroll_view,add='+')
        self.after_idle(self.fit_display)

    def fit_display(self):
        self.display_size.set('Auto');self.apply_scale()

    def apply_scale(self):
        self.update_idletasks()
        value=self.display_size.get()
        self.scale=auto_scale(self.viewport.winfo_width(),self.viewport.winfo_height()) if value=='Auto' else float(value.rstrip('%'))/100
        z=self.scale;px=lambda v:max(1,round(v*z))
        self.ui_font.configure(size=-max(10,px(13)))
        self.title_font.configure(size=-max(12,px(17)))
        self.text_font.configure(size=-max(10,px(14)))
        for name in ('.','TLabel','TButton','TCombobox'):
            self.style.configure(name,font=self.ui_font)
        self.style.configure('TButton',padding=(px(7),px(4)))
        self.option_add('*TCombobox*Listbox.font',self.ui_font)
        for label in (self.heading,self.instructions,self.output_label,self.footer):
            label.configure(wraplength=px(790))
        self.update_idletasks()
        self._min_width=max(px(BASE_WIDTH),self.page.winfo_reqwidth()+px(12))
        self._min_height=max(px(BASE_HEIGHT),self.page.winfo_reqheight()+px(8))
        self.layout_content(self.viewport.winfo_width(),self.viewport.winfo_height())
        self.viewport.xview_moveto(0);self.viewport.yview_moveto(0)

    def layout_content(self,width,height):
        width=max(width,self._min_width);height=max(height,self._min_height)
        self.viewport.itemconfigure(self.content_window,width=width,height=height)
        self.viewport.configure(scrollregion=(0,0,width,height))

    def viewport_changed(self,event):
        self.layout_content(event.width,event.height)

    def scroll_view(self,event):
        if isinstance(event.widget,(tk.Text,ttk.Combobox,ttk.Entry,ttk.Scrollbar)):
            return
        direction=-1 if getattr(event,'num',None)==4 or getattr(event,'delta',0)>0 else 1
        if event.state & 1:self.viewport.xview_scroll(direction*3,'units')
        else:self.viewport.yview_scroll(direction*3,'units')
        return 'break'

    def load(self,k):
        path=filedialog.askopenfilename(filetypes=[('Text/CSV','*.txt *.csv'),('All files','*.*')])
        if path:
            try:
                contents=Path(path).read_text(encoding='utf-8-sig')
            except UnicodeDecodeError:
                contents=Path(path).read_text(encoding='cp1252')
            self.inputs[k].delete('1.0','end');self.inputs[k].insert('1.0',contents)
    def parse(self,k):
        import re
        content=self.inputs[k].get('1.0','end').strip()
        values=[float(z) for z in re.split(r'[,;\s]+',content) if z]
        return values
    def calc(self):
        try:
            self.result=preference_distance(self.parse(0),self.parse(1))
            self.output.set(f"Cosine = {self.result['cosine']:.9f}     Angular distance = {self.result['distance']:.9f}")
        except Exception as exc:
            self.result=None;messagebox.showerror('Invalid data',str(exc))
    def save(self):
        if self.result is None:
            messagebox.showinfo('No result','Calculate first.');return
        p=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')])
        if p:
            with open(p,'w',newline='',encoding='utf-8-sig') as f:
                w=csv.writer(f);w.writerow(['metric','value']);w.writerows(self.result.items())
if __name__=='__main__': App().mainloop()
