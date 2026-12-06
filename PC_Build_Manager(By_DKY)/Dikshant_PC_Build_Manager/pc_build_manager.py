# Project maintainer: Dikshant Kumar Yadav
# Personal PC parts planner with editable prices and preliminary compatibility checks.

import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, filedialog
from pathlib import Path
from datetime import datetime

APP_NAME = "Dikshant Kumar Yadav - PC Build Manager"
APP_DIR = Path(os.environ.get("APPDATA", str(Path.home()))) / "PCBuildManager"
APP_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = APP_DIR / "pc_build_manager.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS catalog (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category TEXT NOT NULL,
    name TEXT NOT NULL,
    price REAL NOT NULL DEFAULT 0,
    socket TEXT DEFAULT '',
    memory_type TEXT DEFAULT '',
    form_factor TEXT DEFAULT '',
    tdp REAL DEFAULT 0,
    wattage REAL DEFAULT 0,
    connectors TEXT DEFAULT '',
    notes TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS build_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    catalog_id INTEGER,
    category TEXT NOT NULL,
    name TEXT NOT NULL,
    price REAL NOT NULL DEFAULT 0,
    quantity INTEGER NOT NULL DEFAULT 1,
    socket TEXT DEFAULT '',
    memory_type TEXT DEFAULT '',
    form_factor TEXT DEFAULT '',
    tdp REAL DEFAULT 0,
    wattage REAL DEFAULT 0,
    connectors TEXT DEFAULT '',
    notes TEXT DEFAULT ''
);
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT
);
"""

SEED_CATALOG = [
    ("CPU", "AMD Ryzen 5 8500G", 15100, "AM5", "DDR5", "", 65, 0, "", "User-provided price; verify exact listing and BIOS support."),
    ("Motherboard", "MSI PRO A620M-E", 6598, "AM5", "DDR5", "mATX", 0, 0, "", "User-provided price; verify CPU support list and BIOS version."),
    ("RAM", "EVM DDR5 8GB 4800MHz", 10749, "", "DDR5", "", 0, 0, "", "User-provided per-stick price. Quantity 2 in current build."),
    ("Case", "Ant Value Tempered_Glass CV200 Mid-Tower", 2869, "", "", "", 0, 0, "", "User-provided price. Case supported motherboard sizes not prefilled; verify."),
    ("PSU", "Ant Esports VS500L", 2199, "", "", "", 0, 500, "", "User-provided price. Rated 500W assumed from model name; verify label/spec sheet."),
    ("GPU", "NVIDIA GeForce RTX 3050 6GB", 0, "", "", "", 70, 0, "", "Reference placeholder only; enter exact board power and PSU connector for chosen card."),
    ("GPU", "NVIDIA GeForce RTX 3060 12GB", 0, "", "", "", 170, 0, "", "Reference placeholder only; exact model varies."),
    ("GPU", "NVIDIA GeForce RTX 4060 8GB", 0, "", "", "", 115, 0, "", "Reference placeholder only; exact model varies."),
    ("GPU", "AMD Radeon RX 6600 8GB", 0, "", "", "", 132, 0, "", "Reference placeholder only; exact model varies."),
    ("GPU", "AMD Radeon RX 7600 8GB", 0, "", "", "", 165, 0, "", "Reference placeholder only; exact model varies."),
]

def db():
    return sqlite3.connect(DB_PATH)

def init_db():
    con = db()
    con.executescript(SCHEMA)
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) FROM catalog")
    if cur.fetchone()[0] == 0:
        cur.executemany("""INSERT INTO catalog
            (category,name,price,socket,memory_type,form_factor,tdp,wattage,connectors,notes)
            VALUES (?,?,?,?,?,?,?,?,?,?)""", SEED_CATALOG)
    cur.execute("INSERT OR IGNORE INTO settings(key,value) VALUES('budget','80000')")
    cur.execute("SELECT COUNT(*) FROM build_items")
    if cur.fetchone()[0] == 0:
        # Initial build from the user's supplied prices
        items = [
            ("CPU", "AMD Ryzen 5 8500G", 15100, 1, "AM5", "DDR5", "", 65, 0, "", "User-provided price"),
            ("Motherboard", "MSI PRO A620M-E", 6598, 1, "AM5", "DDR5", "mATX", 0, 0, "", "User-provided price"),
            ("RAM", "EVM DDR5 8GB 4800MHz", 10749, 2, "", "DDR5", "", 0, 0, "", "User-provided per-stick price"),
            ("Case", "Ant Value Tempered_Glass CV200 Mid-Tower", 2869, 1, "", "", "", 0, 0, "", "User-provided price; supported board sizes need verification"),
            ("PSU", "Ant Esports VS500L", 2199, 1, "", "", "", 0, 500, "", "500W assumption; verify PSU label/specification"),
        ]
        cur.executemany("""INSERT INTO build_items
            (category,name,price,quantity,socket,memory_type,form_factor,tdp,wattage,connectors,notes)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)""", items)
    con.commit()
    con.close()

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1120x720")
        self.minsize(900, 600)
        self.configure(bg="#f3f5f8")
        self.style = ttk.Style(self)
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass
        self.style.configure("Treeview", rowheight=29, font=("Segoe UI", 9))
        self.style.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"))
        self.style.configure("TNotebook.Tab", padding=(16, 9), font=("Segoe UI", 10, "bold"))
        self.style.configure("Header.TLabel", font=("Segoe UI", 19, "bold"), background="#f3f5f8", foreground="#172033")
        self.style.configure("Sub.TLabel", font=("Segoe UI", 9), background="#f3f5f8", foreground="#687386")
        self.style.configure("Metric.TLabel", font=("Segoe UI", 16, "bold"), background="white", foreground="#172033")
        self.style.configure("MetricTitle.TLabel", font=("Segoe UI", 9), background="white", foreground="#687386")
        self._build_ui()
        self.refresh_all()

    def _build_ui(self):
        top = ttk.Frame(self, padding=(20, 16, 20, 8))
        top.pack(fill="x")
        ttk.Label(top, text="Dikshant Kumar Yadav - PC Build Manager", style="Header.TLabel").pack(anchor="w")
        ttk.Label(top, text="Personal PC parts planner by Dikshant Kumar Yadav. Edit prices, manage hardware and check build compatibility.", style="Sub.TLabel").pack(anchor="w", pady=(3, 0))

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=18, pady=12)
        self.build_tab = ttk.Frame(self.notebook, padding=12)
        self.catalog_tab = ttk.Frame(self.notebook, padding=12)
        self.check_tab = ttk.Frame(self.notebook, padding=12)
        self.notebook.add(self.build_tab, text="  My Build  ")
        self.notebook.add(self.catalog_tab, text="  Hardware Catalogue  ")
        self.notebook.add(self.check_tab, text="  Compatibility  ")
        self._build_build_tab()
        self._build_catalog_tab()
        self._build_check_tab()

    def _metric(self, parent, title, var):
        frame = ttk.Frame(parent, padding=12)
        frame.configure()
        frame.pack(side="left", fill="x", expand=True, padx=(0, 8))
        frame.configure(relief="solid")
        ttk.Label(frame, text=title, style="MetricTitle.TLabel").pack(anchor="w")
        ttk.Label(frame, textvariable=var, style="Metric.TLabel").pack(anchor="w", pady=(5, 0))
        return frame

    def _build_build_tab(self):
        metrics = ttk.Frame(self.build_tab)
        metrics.pack(fill="x", pady=(0, 12))
        self.total_var = tk.StringVar(value="₹0")
        self.budget_var = tk.StringVar(value="₹80,000")
        self.remaining_var = tk.StringVar(value="₹80,000")
        self._metric(metrics, "TOTAL BUILD COST", self.total_var)
        self._metric(metrics, "BUDGET", self.budget_var)
        self._metric(metrics, "BUDGET REMAINING", self.remaining_var)

        controls = ttk.Frame(self.build_tab)
        controls.pack(fill="x", pady=(0, 8))
        ttk.Button(controls, text="＋ Add from catalogue", command=self.add_from_catalog).pack(side="left")
        ttk.Button(controls, text="＋ Custom component", command=self.add_custom).pack(side="left", padx=7)
        ttk.Button(controls, text="Edit selected", command=self.edit_build_item).pack(side="left")
        ttk.Button(controls, text="Remove selected", command=self.remove_build_item).pack(side="left", padx=7)
        ttk.Button(controls, text="Set budget", command=self.set_budget).pack(side="right")

        cols = ("category", "name", "price", "qty", "subtotal")
        self.build_tree = ttk.Treeview(self.build_tab, columns=cols, show="headings", selectmode="browse")
        for c, title, width, anchor in [
            ("category", "TYPE", 120, "w"), ("name", "COMPONENT", 430, "w"),
            ("price", "UNIT PRICE", 130, "e"), ("qty", "QTY", 70, "center"),
            ("subtotal", "SUBTOTAL", 140, "e")
        ]:
            self.build_tree.heading(c, text=title)
            self.build_tree.column(c, width=width, anchor=anchor)
        self.build_tree.pack(fill="both", expand=True)
        self.build_tree.bind("<Double-1>", lambda e: self.edit_build_item())
        ttk.Label(self.build_tab, text="Tip: double-click a component to edit its name, price, quantity and compatibility specifications.", style="Sub.TLabel").pack(anchor="w", pady=(8, 0))

    def _build_catalog_tab(self):
        controls = ttk.Frame(self.catalog_tab)
        controls.pack(fill="x", pady=(0, 8))
        ttk.Button(controls, text="＋ Add hardware", command=self.add_catalog_item).pack(side="left")
        ttk.Button(controls, text="Edit selected", command=self.edit_catalog_item).pack(side="left", padx=7)
        ttk.Button(controls, text="Delete selected", command=self.delete_catalog_item).pack(side="left")
        ttk.Button(controls, text="Import CSV", command=self.import_csv).pack(side="right")
        ttk.Button(controls, text="Export CSV", command=self.export_csv).pack(side="right", padx=7)
        cols = ("category", "name", "price", "socket", "memory", "form", "tdp", "wattage")
        self.catalog_tree = ttk.Treeview(self.catalog_tab, columns=cols, show="headings")
        headers = [("category","TYPE",95),("name","MODEL",260),("price","PRICE",95),("socket","CPU SOCKET",95),
                   ("memory","RAM TYPE",90),("form","FORM FACTOR",100),("tdp","TDP (W)",75),("wattage","PSU W",75)]
        for c, title, width in headers:
            self.catalog_tree.heading(c, text=title)
            self.catalog_tree.column(c, width=width, anchor="w" if c in ("category","name") else "center")
        self.catalog_tree.pack(fill="both", expand=True)
        ttk.Label(self.catalog_tab, text="Catalogue entries are editable. Unknown specifications can be left blank; the checker will report them as unknown rather than guessing.", style="Sub.TLabel", wraplength=950).pack(anchor="w", pady=(8,0))

    def _build_check_tab(self):
        bar = ttk.Frame(self.check_tab)
        bar.pack(fill="x", pady=(0, 10))
        ttk.Button(bar, text="Run compatibility check", command=self.run_checks).pack(side="left")
        ttk.Label(bar, text="Checks are based on the specifications entered in your build.", style="Sub.TLabel").pack(side="left", padx=12)
        self.check_text = tk.Text(self.check_tab, wrap="word", font=("Segoe UI", 10), padx=12, pady=12, bg="white", relief="flat")
        self.check_text.pack(fill="both", expand=True)
        self.check_text.tag_configure("ok", foreground="#16794b")
        self.check_text.tag_configure("warn", foreground="#a15c00")
        self.check_text.tag_configure("bad", foreground="#b42318")
        self.check_text.tag_configure("head", font=("Segoe UI", 11, "bold"), foreground="#172033")
        self.check_text.insert("end", "Click “Run compatibility check” to analyse your current build.\n")
        self.check_text.configure(state="disabled")

    def query(self, sql, params=(), one=False):
        con = db()
        cur = con.cursor()
        cur.execute(sql, params)
        rows = cur.fetchall()
        con.commit()
        con.close()
        return rows[0] if one and rows else (None if one else rows)

    def refresh_all(self):
        self.refresh_build()
        self.refresh_catalog()
        self.run_checks()

    def refresh_build(self):
        for i in self.build_tree.get_children():
            self.build_tree.delete(i)
        rows = self.query("SELECT id,category,name,price,quantity FROM build_items ORDER BY id")
        total = 0
        for rid, cat, name, price, qty in rows:
            subtotal = float(price) * int(qty)
            total += subtotal
            self.build_tree.insert("", "end", iid=str(rid), values=(cat, name, f"₹{price:,.2f}", qty, f"₹{subtotal:,.2f}"))
        budget_row = self.query("SELECT value FROM settings WHERE key='budget'", one=True)
        budget = float(budget_row[0]) if budget_row else 80000
        self.total_var.set(f"₹{total:,.2f}")
        self.budget_var.set(f"₹{budget:,.2f}")
        self.remaining_var.set(f"₹{budget-total:,.2f}")

    def refresh_catalog(self):
        for i in self.catalog_tree.get_children():
            self.catalog_tree.delete(i)
        rows = self.query("SELECT id,category,name,price,socket,memory_type,form_factor,tdp,wattage FROM catalog ORDER BY category,name")
        for rid, cat, name, price, socket, mem, form, tdp, watts in rows:
            self.catalog_tree.insert("", "end", iid=str(rid), values=(cat, name, f"₹{price:,.2f}", socket or "—", mem or "—", form or "—", tdp or "—", watts or "—"))

    def _component_dialog(self, title, initial=None, include_qty=False):
        initial = initial or {}
        win = tk.Toplevel(self)
        win.title(title)
        win.transient(self)
        win.grab_set()
        win.resizable(False, False)
        fields = [
            ("category", "Category", "CPU, GPU, RAM, Motherboard, PSU, Case, Storage, Cooler, Other"),
            ("name", "Component / model", ""),
            ("price", "Unit price (₹)", "0"),
            ("socket", "CPU socket", "e.g. AM5, LGA1700"),
            ("memory_type", "Memory type", "e.g. DDR4, DDR5"),
            ("form_factor", "Form factor", "e.g. ATX, mATX, ITX"),
            ("tdp", "Power draw / TDP (W)", "0"),
            ("wattage", "PSU rated wattage (W)", "0"),
            ("connectors", "Power connectors", "e.g. 1x8-pin PCIe, 2x8-pin"),
            ("notes", "Notes / source", ""),
        ]
        entries = {}
        frame = ttk.Frame(win, padding=14)
        frame.pack(fill="both", expand=True)
        for r, (key, label, hint) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=r, column=0, sticky="w", padx=(0,12), pady=4)
            ent = ttk.Entry(frame, width=48)
            ent.grid(row=r, column=1, sticky="ew", pady=4)
            value = initial.get(key, "")
            if value is None: value = ""
            if key in ("price","tdp","wattage") and value == "": value = "0"
            ent.insert(0, str(value))
            entries[key] = ent
        if include_qty:
            ttk.Label(frame, text="Quantity").grid(row=len(fields), column=0, sticky="w", padx=(0,12), pady=4)
            qty_ent = ttk.Entry(frame, width=48)
            qty_ent.grid(row=len(fields), column=1, sticky="ew", pady=4)
            qty_ent.insert(0, str(initial.get("quantity", 1)))
            entries["quantity"] = qty_ent
        result = {}
        def save():
            data = {k: e.get().strip() for k,e in entries.items()}
            if not data.get("category") or not data.get("name"):
                messagebox.showerror("Missing information", "Category and component name are required.", parent=win); return
            try:
                for k in ("price","tdp","wattage"):
                    data[k] = float(data.get(k) or 0)
                if include_qty:
                    data["quantity"] = int(data.get("quantity") or 1)
                    if data["quantity"] < 1: raise ValueError()
            except ValueError:
                messagebox.showerror("Invalid number", "Price, wattage, TDP and quantity must be valid numbers.", parent=win); return
            result.update(data)
            win.destroy()
        buttons = ttk.Frame(frame)
        buttons.grid(row=len(fields)+(1 if include_qty else 0), column=0, columnspan=2, sticky="e", pady=(12,0))
        ttk.Button(buttons, text="Cancel", command=win.destroy).pack(side="right")
        ttk.Button(buttons, text="Save", command=save).pack(side="right", padx=7)
        frame.columnconfigure(1, weight=1)
        win.wait_window()
        return result or None

    def add_custom(self):
        data = self._component_dialog("Add custom build component", include_qty=True)
        if not data: return
        self.query("""INSERT INTO build_items
            (category,name,price,quantity,socket,memory_type,form_factor,tdp,wattage,connectors,notes)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (data["category"],data["name"],data["price"],data["quantity"],data["socket"],data["memory_type"],data["form_factor"],data["tdp"],data["wattage"],data["connectors"],data["notes"]))
        self.refresh_all()

    def add_catalog_item(self):
        data = self._component_dialog("Add hardware to catalogue")
        if not data: return
        self.query("""INSERT INTO catalog
            (category,name,price,socket,memory_type,form_factor,tdp,wattage,connectors,notes)
            VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (data["category"],data["name"],data["price"],data["socket"],data["memory_type"],data["form_factor"],data["tdp"],data["wattage"],data["connectors"],data["notes"]))
        self.refresh_catalog()

    def add_from_catalog(self):
        rows = self.query("SELECT id,category,name,price,socket,memory_type,form_factor,tdp,wattage,connectors,notes FROM catalog ORDER BY category,name")
        if not rows:
            messagebox.showinfo("Catalogue empty", "Add a hardware item to the catalogue first."); return
        win = tk.Toplevel(self); win.title("Add from catalogue"); win.geometry("650x420"); win.transient(self); win.grab_set()
        ttk.Label(win, text="Choose a component, then set its quantity and price.", padding=12).pack(anchor="w")
        tree = ttk.Treeview(win, columns=("cat","name","price"), show="headings")
        for c,t,w in [("cat","TYPE",110),("name","COMPONENT",380),("price","UNIT PRICE",110)]:
            tree.heading(c,text=t); tree.column(c,width=w)
        tree.pack(fill="both",expand=True,padx=12)
        byid = {str(r[0]):r for r in rows}
        for r in rows: tree.insert("","end",iid=str(r[0]),values=(r[1],r[2],f"₹{r[3]:,.2f}"))
        bottom=ttk.Frame(win,padding=12); bottom.pack(fill="x")
        ttk.Label(bottom,text="Quantity").pack(side="left")
        qty=tk.StringVar(value="1"); ttk.Entry(bottom,textvariable=qty,width=7).pack(side="left",padx=6)
        def add():
            sel=tree.selection()
            if not sel: messagebox.showwarning("Select item","Choose a catalogue item."); return
            try: q=int(qty.get()); assert q>0
            except: messagebox.showerror("Invalid quantity","Enter a positive whole number."); return
            r=byid[sel[0]]
            self.query("""INSERT INTO build_items
                (catalog_id,category,name,price,quantity,socket,memory_type,form_factor,tdp,wattage,connectors,notes)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?)""",(r[0],r[1],r[2],r[3],q,r[4],r[5],r[6],r[7],r[8],r[9],r[10]))
            win.destroy(); self.refresh_all()
        ttk.Button(bottom,text="Add to build",command=add).pack(side="right")
        ttk.Button(bottom,text="Cancel",command=win.destroy).pack(side="right",padx=7)

    def edit_build_item(self):
        sel=self.build_tree.selection()
        if not sel: return
        rid=int(sel[0])
        row=self.query("SELECT category,name,price,quantity,socket,memory_type,form_factor,tdp,wattage,connectors,notes FROM build_items WHERE id=?",(rid,),one=True)
        keys=["category","name","price","quantity","socket","memory_type","form_factor","tdp","wattage","connectors","notes"]
        data=self._component_dialog("Edit build component",dict(zip(keys,row)),include_qty=True)
        if not data:return
        self.query("""UPDATE build_items SET category=?,name=?,price=?,quantity=?,socket=?,memory_type=?,form_factor=?,tdp=?,wattage=?,connectors=?,notes=? WHERE id=?""",
            (data["category"],data["name"],data["price"],data["quantity"],data["socket"],data["memory_type"],data["form_factor"],data["tdp"],data["wattage"],data["connectors"],data["notes"],rid))
        self.refresh_all()

    def remove_build_item(self):
        sel=self.build_tree.selection()
        if not sel:return
        if messagebox.askyesno("Remove component","Remove selected component from this build?"):
            self.query("DELETE FROM build_items WHERE id=?",(int(sel[0]),)); self.refresh_all()

    def set_budget(self):
        row=self.query("SELECT value FROM settings WHERE key='budget'",one=True)
        val=simpledialog.askfloat("Set build budget","Budget in ₹:",initialvalue=float(row[0]) if row else 80000,minvalue=0,parent=self)
        if val is not None:
            self.query("INSERT OR REPLACE INTO settings(key,value) VALUES('budget',?)",(str(val),)); self.refresh_build()

    def edit_catalog_item(self):
        sel=self.catalog_tree.selection()
        if not sel:return
        rid=int(sel[0])
        row=self.query("SELECT category,name,price,socket,memory_type,form_factor,tdp,wattage,connectors,notes FROM catalog WHERE id=?",(rid,),one=True)
        keys=["category","name","price","socket","memory_type","form_factor","tdp","wattage","connectors","notes"]
        data=self._component_dialog("Edit catalogue item",dict(zip(keys,row)))
        if not data:return
        self.query("""UPDATE catalog SET category=?,name=?,price=?,socket=?,memory_type=?,form_factor=?,tdp=?,wattage=?,connectors=?,notes=? WHERE id=?""",
            (data["category"],data["name"],data["price"],data["socket"],data["memory_type"],data["form_factor"],data["tdp"],data["wattage"],data["connectors"],data["notes"],rid))
        self.refresh_catalog()

    def delete_catalog_item(self):
        sel=self.catalog_tree.selection()
        if not sel:return
        if messagebox.askyesno("Delete catalogue item","Delete selected item from catalogue? Existing build entries will not be removed."):
            self.query("DELETE FROM catalog WHERE id=?",(int(sel[0]),)); self.refresh_catalog()

    def run_checks(self):
        items=self.query("SELECT category,name,quantity,socket,memory_type,form_factor,tdp,wattage,connectors,notes FROM build_items")
        bycat={}
        for r in items: bycat.setdefault(r[0].strip().lower(),[]).append(r)
        findings=[]
        def add(level,msg): findings.append((level,msg))
        cpus=bycat.get("cpu",[]); boards=bycat.get("motherboard",[]); rams=bycat.get("ram",[]); cases=bycat.get("case",[]); psus=bycat.get("psu",[]); gpus=bycat.get("gpu",[])
        if cpus and boards:
            for cpu in cpus:
                for board in boards:
                    if cpu[3] and board[3]:
                        if cpu[3].strip().lower()!=board[3].strip().lower():
                            add("bad",f"CPU socket mismatch: {cpu[1]} uses {cpu[3]}, but {board[1]} lists {board[3]}.")
                        else:add("ok",f"CPU socket matches: {cpu[3]}.")
                    else:add("warn",f"Cannot verify CPU socket for {cpu[1]} or {board[1]}: specification missing.")
        else:add("warn","CPU and/or motherboard missing; socket compatibility not checked.")
        if boards and rams:
            for board in boards:
                for ram in rams:
                    if board[4] and ram[4]:
                        if board[4].strip().lower()!=ram[4].strip().lower():
                            add("bad",f"Memory generation mismatch: board lists {board[4]}, RAM is {ram[4]}.")
                        else:add("ok",f"Memory generation matches: {board[4]}.")
                    else:add("warn",f"Cannot verify RAM generation for {board[1]} or {ram[1]}.")
        else:add("warn","Motherboard and/or RAM missing; memory compatibility not checked.")
        if boards and cases:
            for board in boards:
                for case in cases:
                    if board[5] and case[5]:
                        supported=[x.strip().lower() for x in case[5].replace("/",",").split(",")]
                        if board[5].strip().lower() in supported:
                            add("ok",f"Case form factor appears supported: {board[5]}.")
                        else:add("bad",f"Case form-factor mismatch: case lists {case[5]}, board is {board[5]}.")
                    else:add("warn",f"Cannot verify case fit: add supported motherboard sizes to case and form factor to board.")
        total_draw=sum((float(r[6] or 0)*int(r[2] or 1)) for r in cpus+gpus)
        if psus:
            known=[r for r in psus if float(r[7] or 0)>0]
            if known:
                psu_w=max(float(r[7]) for r in known)
                if total_draw:
                    estimated=total_draw+100
                    if estimated > psu_w:
                        add("bad",f"Estimated CPU+GPU draw plus 100W headroom is about {estimated:.0f}W, above the entered PSU rating of {psu_w:.0f}W.")
                    elif estimated > psu_w*0.8:
                        add("warn",f"Estimated CPU+GPU draw plus 100W headroom is about {estimated:.0f}W ({estimated/psu_w:.0%} of {psu_w:.0f}W PSU). Check quality, 12V capacity and transient requirements.")
                    else:add("ok",f"Basic wattage estimate: about {estimated:.0f}W including 100W headroom against {psu_w:.0f}W PSU.")
                else:add("warn","CPU/GPU power draw not entered; PSU capacity cannot be estimated.")
            else:add("warn","PSU wattage is unknown. Enter the actual rated wattage from its label/specification.")
        else:add("warn","No PSU in build.")
        if gpus and boards:
            add("warn","GPU slot/clearance and PCIe lane details vary by exact GPU and motherboard. Confirm GPU length, thickness, slot interface and case clearance before purchase.")
        if not gpus:
            add("warn","No dedicated GPU in the current build. The Ryzen 5 8500G has integrated graphics; a dedicated GPU can be added later.")
        add("warn","This is a rule-based pre-check, not a guarantee. It does not automatically verify BIOS versions, RAM QVL, exact GPU dimensions, PSU connector pinouts, cooler clearance or manufacturer revisions.")
        self.check_text.configure(state="normal"); self.check_text.delete("1.0","end")
        self.check_text.insert("end","COMPATIBILITY REPORT\n","head")
        self.check_text.insert("end",f"Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}\n\n")
        for level,msg in findings:
            prefix={"ok":"✓  ","warn":"!  ","bad":"✕  "}[level]
            self.check_text.insert("end",prefix+msg+"\n\n",level)
        self.check_text.configure(state="disabled")

    def export_csv(self):
        path=filedialog.asksaveasfilename(defaultextension=".csv",filetypes=[("CSV files","*.csv")],initialfile="pc_hardware_catalogue.csv")
        if not path:return
        import csv
        rows=self.query("SELECT category,name,price,socket,memory_type,form_factor,tdp,wattage,connectors,notes FROM catalog")
        with open(path,"w",newline="",encoding="utf-8-sig") as f:
            w=csv.writer(f); w.writerow(["category","name","price","socket","memory_type","form_factor","tdp","wattage","connectors","notes"]); w.writerows(rows)
        messagebox.showinfo("Export complete","Catalogue exported successfully.")

    def import_csv(self):
        path=filedialog.askopenfilename(filetypes=[("CSV files","*.csv")])
        if not path:return
        import csv
        try:
            with open(path,newline="",encoding="utf-8-sig") as f:
                reader=csv.DictReader(f)
                required={"category","name","price"}
                if not required.issubset(set(reader.fieldnames or [])):
                    raise ValueError("CSV must include category, name and price columns.")
                con=db(); cur=con.cursor()
                for r in reader:
                    cur.execute("""INSERT INTO catalog(category,name,price,socket,memory_type,form_factor,tdp,wattage,connectors,notes)
                        VALUES(?,?,?,?,?,?,?,?,?,?)""",(r.get("category","Other"),r.get("name",""),float(r.get("price") or 0),r.get("socket",""),r.get("memory_type",""),r.get("form_factor",""),float(r.get("tdp") or 0),float(r.get("wattage") or 0),r.get("connectors",""),r.get("notes","")))
                con.commit(); con.close()
            self.refresh_catalog(); messagebox.showinfo("Import complete","Catalogue imported successfully.")
        except Exception as e:
            messagebox.showerror("Import failed",str(e))

if __name__ == "__main__":
    init_db()
    App().mainloop()
