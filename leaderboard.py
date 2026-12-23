import json
import queue
import threading
import tkinter as tk
from tkinter import ttk
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BG, PANEL, FG, MUTED, MINT = '#101a22', '#1c2c37', '#edf4f6', '#9eb2bf', '#68e1bf'


REGIONS = {'Global': None, 'Dalen': 12, 'Evara': 14, 'Hexalis': 13,
           'Keldan': 18, 'Morven': 17, 'Ossura': 8, 'Serek': 9,
           'Talora': 7, 'Veska': 19}


def fetch(skill, name='', region=None):
    params = dict(sortBy=skill, sortOrder='desc', pageSize=100 if name else 30)
    if region is not None:
        params['regionId'] = region
    if name:
        params['search'] = name
    url = 'https://bitjita.com/api/leaderboard/skills?' + urlencode(params)
    req = Request(url, headers={'User-Agent': 'Leaderboard/0.3.1 (github.com/milkdudz-21/leaderboard)'})
    with urlopen(req, timeout=15) as response:
        return json.load(response)


def style_title_bar(window):
    """Keep native resize, snap and caption controls on Windows."""
    import ctypes as ct
    from ctypes import wintypes as wt

    if not hasattr(ct, 'windll'):
        return
    window.update_idletasks()
    parent = ct.windll.user32.GetParent
    parent.argtypes = [wt.HWND]
    parent.restype = wt.HWND
    hwnd = parent(window.winfo_id())
    set_attr = ct.windll.dwmapi.DwmSetWindowAttribute
    set_attr.argtypes = [wt.HWND, wt.DWORD, ct.c_void_p, wt.DWORD]
    # Dark controls, border, caption and text. Older Windows ignores unsupported attributes.
    for attr, color in [(20, None), (34, PANEL), (35, BG), (36, MINT)]:
        value = wt.DWORD(int.from_bytes(bytes.fromhex(color[1:]), 'little') if color else 1)
        set_attr(hwnd, attr, ct.byref(value), ct.sizeof(value))


class Overlay(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('BitCraft  •  Leaderboard')
        self.attributes('-topmost', True)
        self.configure(bg=BG, padx=15, pady=12)
        self.geometry('415x625')
        self.minsize(390, 410)
        self.names = {'Forestry': '2'}
        self.player = ''
        self.results = queue.Queue()
        self.version = 0
        self.option_add('*Font', '{Segoe UI} 10')
        self.option_add('*Listbox.background', PANEL)
        self.option_add('*Listbox.foreground', FG)
        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('TCombobox', padding=5, arrowsize=14, arrowcolor=MINT,
                        background=PANEL, bordercolor=PANEL)
        style.map('TCombobox', fieldbackground=[('readonly', PANEL)],
                  selectbackground=[('readonly', PANEL)], selectforeground=[('readonly', FG)],
                  foreground=[('readonly', FG)])
        style.configure('Treeview', rowheight=29, background=BG, fieldbackground=BG,
                        foreground=FG, borderwidth=0, font=('Segoe UI', 10))
        style.configure('Treeview.Heading', background=BG, foreground=MUTED,
                        font=('Segoe UI', 9, 'bold'), relief='flat', padding=4)
        style.map('Treeview.Heading', background=[('active', BG)])
        style.map('Treeview', background=[('selected', '#255445')])
        style.configure('Vertical.TScrollbar', background=PANEL, troughcolor=BG,
                        arrowcolor=MUTED, borderwidth=0, arrowsize=11)
        header = self.row()
        tk.Label(header, text='◆  BITCRAFT', bg=BG, fg=MINT,
                 font=('Segoe UI', 10, 'bold')).pack(side='left')
        self.button(header, 'Refresh', self.refresh).pack(side='right')
        controls = self.row()
        tk.Label(controls, text='Top 30', bg=BG, fg=FG,
                 font=('Segoe UI', 19, 'bold')).pack(side='left')
        self.skill = ttk.Combobox(controls, state='readonly', width=19)
        self.skill.set('Forestry')
        self.skill.pack(side='right')
        self.skill.bind('<<ComboboxSelected>>', self.refresh)
        scope = self.row()
        tk.Label(scope, text='Region', bg=BG, fg=MUTED,
                 font=('Segoe UI', 11, 'bold')).pack(side='left')
        self.region = ttk.Combobox(scope, state='readonly', width=19, values=list(REGIONS))
        self.region.set('Global')
        self.region.pack(side='right')
        self.region.bind('<<ComboboxSelected>>', self.refresh)
        search = self.row()
        self.button(search, 'Find rank', self.find, True).pack(side='right')
        self.button(search, '×', self.clear).pack(side='right', padx=5)
        self.entry = tk.Entry(search, bg=PANEL, fg=FG, insertbackground=MINT,
                              relief='flat', highlightthickness=1, highlightbackground=PANEL,
                              highlightcolor=MINT)
        self.entry.pack(fill='x', ipady=5)
        self.entry.bind('<Return>', self.find)
        self.bind('<Escape>', self.clear)
        self.bind('<F5>', self.refresh)
        self.bind('<Control-f>', self.focus_search)
        self.info = tk.Label(self, bg='#183633', fg=MINT, anchor='w', padx=8,
                             pady=6, font=('Segoe UI', 10, 'bold'))
        self.info.pack(fill='x', pady=(0, 8))
        self.status = tk.Label(self, bg=BG, fg=MUTED, anchor='w', font=('Segoe UI', 9))
        self.status.pack(side='bottom', fill='x', pady=(7, 0))
        tree = self.tree = ttk.Treeview(self, columns=('Rank','Player','Lv','XP'), show='headings')
        for col, width, anchor in [('Rank',52,'center'),('Player',142,'w'),('Lv',42,'center'),('XP',104,'e')]:
            tree.heading(col, text=col, anchor=anchor)
            tree.column(col, width=width, stretch=col=='Player', anchor=anchor)
        bar = ttk.Scrollbar(self, command=tree.yview)
        tree.configure(yscrollcommand=bar.set)
        bar.pack(side='right', fill='y')
        tree.pack(fill='both', expand=True)
        tree.tag_configure('odd', background='#15232e')
        tree.tag_configure('podium', foreground='#ffcf78')
        tree.tag_configure('me', background='#20504a', foreground=MINT)
        style_title_bar(self)
        self.refresh()
        self.after(80, self.poll)

    def row(self):
        frame = tk.Frame(self, bg=BG)
        frame.pack(fill='x', pady=(0,10))
        return frame

    def button(self, parent, text, command, primary=False):
        return tk.Button(parent, text=text, command=command, relief='flat', cursor='hand2',
                         padx=10, pady=3, bg=MINT if primary else PANEL,
                         fg=BG if primary else FG, activebackground='#96e8d4')

    def focus_search(self, event):
        self.entry.focus_set()
        self.entry.select_range(0, 'end')

    def clear(self, event=None):
        self.entry.delete(0, 'end')
        self.find()

    def find(self, event=None):
        self.player = self.entry.get().strip()
        self.refresh()

    def refresh(self, event=None):
        self.version += 1
        self.tree.delete(*self.tree.get_children())
        self.info.config(text='Loading ' + self.skill.get() + '…')
        self.status.config(text=f'Bitjita   /   {self.region.get()} rankings')
        threading.Thread(target=self.load, args=(self.version, self.names[self.skill.get()],
                                                self.player, REGIONS[self.region.get()]), daemon=True).start()

    def load(self, version, skill, name, region):
        board, match, error = None, None, False
        try:
            board = fetch(skill, region=region)
            if name:
                match = self.exact(board, name)
                if not match:
                    match = self.exact(fetch(skill, name, region), name)
        except Exception:
            error = True
        self.results.put((version, skill, board, match, error))

    @staticmethod
    def exact(data, name):
        return next((p for p in data['players'] if p['username'].casefold()==name.casefold()), None)

    def poll(self):
        self.after(80, self.poll)
        while not self.results.empty():
            version, key, data, match, error = self.results.get()
            if version != self.version:
                continue
            if not data:
                self.info.config(text='Could not load rankings. Press F5 to retry.')
                continue
            if not data.get('players'):
                self.info.config(text='No rankings available for this region.')
                continue
            self.names = {v:k for k,v in data['skillNames'].items()}
            self.skill.configure(values=sorted(self.names))
            for i, p in enumerate(data['players'][:30]):
                tags = ['odd'] if i%2 else []
                if p == match:
                    tags = ['me']
                elif i < 3:
                    tags.append('podium')
                self.tree.insert('', 'end', values=(p['rank'], p['username'],
                    p['skills'].get(key, '–'), format(p['skillXP'].get(key,0), ',')), tags=tags)
            message = 'Enter a player name to see their rank'
            if error:
                message = 'Player lookup failed. Press F5 to retry.'
            elif match:
                xp = match['skillXP'].get(key, 0)
                rank = f"#{match['rank']:,}" if xp else 'Unranked'
                message = f"{rank}   •   {match['username']}   •   {xp:,} XP"
            elif self.player:
                message = 'No exact match. Check the name or region.'
            self.info.config(text=message)
            self.status.config(text=f'Bitjita   /   {self.region.get()} XP         Ctrl+F  Search     Esc  Clear')

if __name__ == '__main__':
    Overlay().mainloop()

