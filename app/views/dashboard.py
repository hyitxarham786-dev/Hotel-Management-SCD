"""
Dashboard – main window after login. Houses the sidebar and swappable content frames.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from app.utils.style import (
    PRIMARY, SECONDARY, ACCENT, BG, WHITE, TEXT_DARK, TEXT_LIGHT,
    FONT_TITLE, FONT_HEADER, FONT_BODY, FONT_BUTTON, FONT_SMALL,
    SUCCESS, DANGER, WARNING, apply_button_style,
)
from app.models.room     import RoomModel
from app.models.customer import CustomerModel
from app.models.booking  import BookingModel
from app.models.billing  import BillingModel
from app.models.feedback import FeedbackModel


# ── Helpers ───────────────────────────────────────────────────────────────────

def _labeled_entry(parent, label: str, row: int,
                   var: tk.Variable, show: str = "") -> tk.Entry:
    tk.Label(parent, text=label, font=FONT_BODY, bg=WHITE, fg=TEXT_DARK
             ).grid(row=row, column=0, sticky="w", pady=4, padx=5)
    e = tk.Entry(parent, textvariable=var, font=FONT_BODY,
                 relief="solid", bd=1, show=show)
    e.grid(row=row, column=1, sticky="ew", pady=4, padx=5, ipady=5)
    return e


def _make_tree(parent, columns: tuple, heights: int = 14) -> ttk.Treeview:
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview",
                    background=WHITE, foreground=TEXT_DARK,
                    rowheight=26, fieldbackground=WHITE, font=FONT_SMALL)
    style.configure("Treeview.Heading",
                    background=PRIMARY, foreground=WHITE,
                    font=("Segoe UI", 10, "bold"))
    style.map("Treeview", background=[("selected", SECONDARY)])

    frame = tk.Frame(parent, bg=BG)
    frame.pack(fill="both", expand=True, padx=10, pady=5)

    tree = ttk.Treeview(frame, columns=columns, show="headings", height=heights)
    vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)
    tree.pack(side="left", fill="both", expand=True)
    vsb.pack(side="right", fill="y")
    return tree


# ── Dashboard Window ──────────────────────────────────────────────────────────

class DashboardView(tk.Tk):

    def __init__(self, user: dict):
        super().__init__()
        self._user = user
        self.title(f"Hotel Management System  –  {user['username']} ({user['role']})")
        self.geometry("1100x680")
        self.configure(bg=BG)
        self.minsize(900, 600)
        self._build_layout()
        self._show_panel("rooms")

    # ── Layout ───────────────────────────────────────────────────────────────

    def _build_layout(self):
        # ---- Sidebar ----
        sidebar = tk.Frame(self, bg=PRIMARY, width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="🏨", font=("Segoe UI", 28),
                 bg=PRIMARY, fg=ACCENT).pack(pady=(20, 2))
        tk.Label(sidebar, text="Grand Palace", font=("Segoe UI", 12, "bold"),
                 bg=PRIMARY, fg=WHITE).pack()
        tk.Label(sidebar, text=f"@{self._user['username']}",
                 font=FONT_SMALL, bg=PRIMARY, fg="#a8c5da").pack(pady=(2, 20))

        tk.Frame(sidebar, bg="#2e4a6a", height=1).pack(fill="x", padx=15, pady=5)

        nav_items = [
            ("🛏  Rooms",       "rooms"),
            ("👤  Customers",   "customers"),
            ("📅  Bookings",    "bookings"),
            ("🏁  Check-In/Out","checkin"),
            ("💳  Billing",     "billing"),
            ("⭐  Feedback",    "feedback"),
            ("📊  Reports",     "reports"),
        ]
        self._nav_buttons = {}
        for label, key in nav_items:
            btn = tk.Button(
                sidebar, text=label, anchor="w",
                font=("Segoe UI", 11), bg=PRIMARY, fg=WHITE,
                activebackground=SECONDARY, activeforeground=WHITE,
                relief="flat", cursor="hand2", padx=20, pady=10,
                command=lambda k=key: self._show_panel(k),
            )
            btn.pack(fill="x")
            self._nav_buttons[key] = btn

        tk.Frame(sidebar, bg="#2e4a6a", height=1).pack(fill="x", padx=15, pady=10)
        tk.Button(sidebar, text="🚪  Logout", anchor="w",
                  font=("Segoe UI", 11), bg=PRIMARY, fg="#ff8888",
                  activebackground=DANGER, activeforeground=WHITE,
                  relief="flat", cursor="hand2", padx=20, pady=10,
                  command=self._logout).pack(fill="x")

        # ---- Content area ----
        self._content = tk.Frame(self, bg=BG)
        self._content.pack(side="left", fill="both", expand=True)

    def _clear_content(self):
        for w in self._content.winfo_children():
            w.destroy()

    def _show_panel(self, key: str):
        # Highlight active nav button
        for k, b in self._nav_buttons.items():
            b.configure(bg=SECONDARY if k == key else PRIMARY)
        self._clear_content()
        panels = {
            "rooms":     self._panel_rooms,
            "customers": self._panel_customers,
            "bookings":  self._panel_bookings,
            "checkin":   self._panel_checkin,
            "billing":   self._panel_billing,
            "feedback":  self._panel_feedback,
            "reports":   self._panel_reports,
        }
        panels[key]()

    def _logout(self):
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.destroy()
            from app.views.login import LoginView
            LoginView().mainloop()

    # ═══════════════════════════════════════════════════════════════════════
    # ROOMS PANEL
    # ═══════════════════════════════════════════════════════════════════════

    def _panel_rooms(self):
        model = RoomModel()
        frame = self._content

        # ── Title bar
        bar = tk.Frame(frame, bg=BG)
        bar.pack(fill="x", padx=15, pady=10)
        tk.Label(bar, text="Room Management", font=FONT_HEADER,
                 bg=BG, fg=PRIMARY).pack(side="left")
        tk.Button(bar, text="+ Add Room", command=lambda: _room_form(None),
                  **_btn_cfg(SECONDARY)).pack(side="right")

        # ── Tree
        cols = ("ID","Number","Type","Price","Status","Description")
        tree = _make_tree(frame, cols)
        widths = (40, 70, 80, 80, 100, 300)
        for c, w in zip(cols, widths):
            tree.heading(c, text=c)
            tree.column(c, width=w, anchor="center" if c != "Description" else "w")

        def refresh():
            tree.delete(*tree.get_children())
            for r in model.get_all():
                color = {"Available": SUCCESS, "Booked": DANGER,
                         "Maintenance": WARNING}.get(r["status"], TEXT_DARK)
                tree.insert("", "end",
                            values=(r["id"], r["room_number"], r["room_type"],
                                    f"Rs {r['price']:,.0f}", r["status"], r["description"]),
                            tags=(r["status"],))
            tree.tag_configure("Available",   foreground=SUCCESS)
            tree.tag_configure("Booked",      foreground=DANGER)
            tree.tag_configure("Maintenance", foreground=WARNING)

        refresh()

        # ── Action buttons
        btn_row = tk.Frame(frame, bg=BG)
        btn_row.pack(pady=5)

        def _room_form(room_data):
            """Reusable Add/Edit form."""
            win = tk.Toplevel(self)
            win.title("Add Room" if not room_data else "Edit Room")
            win.geometry("420x380")
            win.configure(bg=WHITE)
            win.grab_set()

            vars_ = {
                "number": tk.StringVar(value=room_data["room_number"] if room_data else ""),
                "type":   tk.StringVar(value=room_data["room_type"]   if room_data else "Single"),
                "price":  tk.StringVar(value=str(room_data["price"])  if room_data else ""),
                "status": tk.StringVar(value=room_data["status"]      if room_data else "Available"),
                "desc":   tk.StringVar(value=room_data["description"] if room_data else ""),
            }

            inner = tk.Frame(win, bg=WHITE, padx=20, pady=15)
            inner.pack(fill="both", expand=True)
            inner.columnconfigure(1, weight=1)

            tk.Label(inner, text="Room Number", font=FONT_BODY, bg=WHITE).grid(row=0, column=0, sticky="w", pady=5)
            tk.Entry(inner, textvariable=vars_["number"], font=FONT_BODY, relief="solid", bd=1).grid(row=0, column=1, sticky="ew", ipady=5, padx=5)

            tk.Label(inner, text="Type", font=FONT_BODY, bg=WHITE).grid(row=1, column=0, sticky="w", pady=5)
            ttk.Combobox(inner, textvariable=vars_["type"],
                         values=["Single","Double","Suite"], state="readonly",
                         font=FONT_BODY).grid(row=1, column=1, sticky="ew", padx=5)

            tk.Label(inner, text="Price (Rs)", font=FONT_BODY, bg=WHITE).grid(row=2, column=0, sticky="w", pady=5)
            tk.Entry(inner, textvariable=vars_["price"], font=FONT_BODY, relief="solid", bd=1).grid(row=2, column=1, sticky="ew", ipady=5, padx=5)

            tk.Label(inner, text="Status", font=FONT_BODY, bg=WHITE).grid(row=3, column=0, sticky="w", pady=5)
            ttk.Combobox(inner, textvariable=vars_["status"],
                         values=["Available","Booked","Maintenance"], state="readonly",
                         font=FONT_BODY).grid(row=3, column=1, sticky="ew", padx=5)

            tk.Label(inner, text="Description", font=FONT_BODY, bg=WHITE).grid(row=4, column=0, sticky="w", pady=5)
            tk.Entry(inner, textvariable=vars_["desc"], font=FONT_BODY, relief="solid", bd=1).grid(row=4, column=1, sticky="ew", ipady=5, padx=5)

            def save():
                try:
                    price = float(vars_["price"].get())
                except ValueError:
                    messagebox.showerror("Error", "Price must be a number.", parent=win); return
                if room_data:
                    ok = model.update(room_data["id"], vars_["number"].get(),
                                      vars_["type"].get(), price,
                                      vars_["status"].get(), vars_["desc"].get())
                else:
                    ok = model.create(vars_["number"].get(), vars_["type"].get(),
                                      price, vars_["status"].get(), vars_["desc"].get())
                if ok:
                    win.destroy(); refresh()
                else:
                    messagebox.showerror("Error", "Could not save. Room number may already exist.", parent=win)

            tk.Button(inner, text="Save", command=save,
                      **_btn_cfg(SECONDARY)).grid(row=5, column=0, columnspan=2,
                                                  pady=15, sticky="ew")

        def edit_room():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Select", "Please select a room."); return
            rid = int(tree.item(sel[0])["values"][0])
            _room_form(model.get_by_id(rid))

        def delete_room():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Select", "Please select a room."); return
            rid = int(tree.item(sel[0])["values"][0])
            if messagebox.askyesno("Delete", "Delete this room?"):
                model.delete(rid); refresh()

        tk.Button(btn_row, text="✏ Edit",   command=edit_room,   **_btn_cfg(SECONDARY)).pack(side="left", padx=5)
        tk.Button(btn_row, text="🗑 Delete", command=delete_room, **_btn_cfg(DANGER)).pack(side="left", padx=5)
        tk.Button(btn_row, text="🔄 Refresh", command=refresh,   **_btn_cfg("#607080")).pack(side="left", padx=5)

    # ═══════════════════════════════════════════════════════════════════════
    # CUSTOMERS PANEL
    # ═══════════════════════════════════════════════════════════════════════

    def _panel_customers(self):
        model = CustomerModel()
        frame = self._content

        bar = tk.Frame(frame, bg=BG)
        bar.pack(fill="x", padx=15, pady=10)
        tk.Label(bar, text="Customer Management", font=FONT_HEADER,
                 bg=BG, fg=PRIMARY).pack(side="left")

        search_var = tk.StringVar()
        tk.Entry(bar, textvariable=search_var, font=FONT_BODY,
                 relief="solid", bd=1, width=22).pack(side="right", ipady=4)
        tk.Label(bar, text="Search:", font=FONT_BODY, bg=BG).pack(side="right", padx=5)

        cols = ("ID","Name","Email","Phone","CNIC","Address")
        tree = _make_tree(frame, cols)
        widths = (40, 140, 180, 110, 130, 200)
        for c, w in zip(cols, widths):
            tree.heading(c, text=c); tree.column(c, width=w)

        def refresh(keyword=""):
            tree.delete(*tree.get_children())
            data = model.search(keyword) if keyword else model.get_all()
            for c in data:
                tree.insert("", "end", values=(
                    c["id"], c["full_name"], c["email"],
                    c["phone"], c["cnic"], c["address"] or ""))

        refresh()
        search_var.trace_add("write", lambda *_: refresh(search_var.get()))

        def _cust_form(cdata):
            win = tk.Toplevel(self); win.title("Customer"); win.geometry("430x370")
            win.configure(bg=WHITE); win.grab_set()
            v = {k: tk.StringVar(value=cdata.get(f, "") if cdata else "")
                 for k, f in [("name","full_name"),("email","email"),
                               ("phone","phone"),("cnic","cnic"),("addr","address")]}
            inner = tk.Frame(win, bg=WHITE, padx=20, pady=15)
            inner.pack(fill="both", expand=True); inner.columnconfigure(1, weight=1)
            rows = [("Full Name","name"),("Email","email"),("Phone","phone"),
                    ("CNIC","cnic"),("Address","addr")]
            for i,(lbl,key) in enumerate(rows):
                tk.Label(inner, text=lbl, font=FONT_BODY, bg=WHITE).grid(row=i, column=0, sticky="w", pady=4)
                tk.Entry(inner, textvariable=v[key], font=FONT_BODY, relief="solid", bd=1
                         ).grid(row=i, column=1, sticky="ew", ipady=5, padx=5)

            def save():
                if cdata:
                    ok = model.update(cdata["id"], v["name"].get(), v["email"].get(),
                                      v["phone"].get(), v["cnic"].get(), v["addr"].get())
                else:
                    ok = model.create(v["name"].get(), v["email"].get(),
                                      v["phone"].get(), v["cnic"].get(), v["addr"].get())
                if ok: win.destroy(); refresh()
                else:  messagebox.showerror("Error","Email may already exist.", parent=win)

            tk.Button(inner, text="Save", command=save,
                      **_btn_cfg(SECONDARY)).grid(row=5, column=0, columnspan=2, pady=15, sticky="ew")

        bar2 = tk.Frame(frame, bg=BG); bar2.pack(pady=4)
        tk.Button(bar2, text="+ Add",    command=lambda: _cust_form(None), **_btn_cfg(SECONDARY)).pack(side="left", padx=4)
        tk.Button(bar2, text="✏ Edit",   command=lambda: _edit(),          **_btn_cfg(SECONDARY)).pack(side="left", padx=4)
        tk.Button(bar2, text="🗑 Delete", command=lambda: _delete(),        **_btn_cfg(DANGER)).pack(side="left", padx=4)

        def _edit():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Select","Pick a customer."); return
            cid = int(tree.item(sel[0])["values"][0])
            _cust_form(model.get_by_id(cid))

        def _delete():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Select","Pick a customer."); return
            cid = int(tree.item(sel[0])["values"][0])
            if messagebox.askyesno("Delete","Delete this customer?"):
                model.delete(cid); refresh()

    # ═══════════════════════════════════════════════════════════════════════
    # BOOKINGS PANEL
    # ═══════════════════════════════════════════════════════════════════════

    def _panel_bookings(self):
        bmodel = BookingModel()
        rmodel = RoomModel()
        cmodel = CustomerModel()
        frame  = self._content

        bar = tk.Frame(frame, bg=BG); bar.pack(fill="x", padx=15, pady=10)
        tk.Label(bar, text="Booking Management", font=FONT_HEADER, bg=BG, fg=PRIMARY).pack(side="left")
        tk.Button(bar, text="+ New Booking", command=lambda: _book_form(None),
                  **_btn_cfg(SECONDARY)).pack(side="right")

        cols = ("ID","Customer","Room","Check-In","Check-Out","Amount","Status")
        tree = _make_tree(frame, cols)
        for c, w in zip(cols, (40,150,80,100,100,100,100)):
            tree.heading(c, text=c); tree.column(c, width=w, anchor="center")

        def refresh():
            tree.delete(*tree.get_children())
            for b in bmodel.get_all():
                tree.insert("", "end", values=(
                    b["id"], b["full_name"], b["room_number"],
                    str(b["check_in"]), str(b["check_out"]),
                    f"Rs {b['total_amount']:,.0f}", b["status"]))

        refresh()

        def _book_form(bdata):
            win = tk.Toplevel(self); win.title("New Booking"); win.geometry("460x420")
            win.configure(bg=WHITE); win.grab_set()
            inner = tk.Frame(win, bg=WHITE, padx=20, pady=15)
            inner.pack(fill="both", expand=True); inner.columnconfigure(1, weight=1)

            customers = cmodel.get_all()
            rooms     = rmodel.get_available()
            if not customers: messagebox.showinfo("Info","Add customers first.",parent=win); win.destroy(); return
            if not rooms:     messagebox.showinfo("Info","No available rooms.",parent=win); win.destroy(); return

            cust_map = {f"{c['full_name']} (ID:{c['id']})": c["id"] for c in customers}
            room_map = {f"{r['room_number']} – {r['room_type']} Rs{r['price']:.0f}": r for r in rooms}

            cv = tk.StringVar(value=list(cust_map.keys())[0])
            rv = tk.StringVar(value=list(room_map.keys())[0])
            ci = tk.StringVar(); co = tk.StringVar()

            tk.Label(inner, text="Customer",   font=FONT_BODY, bg=WHITE).grid(row=0, column=0, sticky="w", pady=5)
            ttk.Combobox(inner, textvariable=cv, values=list(cust_map.keys()),
                         state="readonly", font=FONT_BODY).grid(row=0, column=1, sticky="ew", padx=5)

            tk.Label(inner, text="Room",       font=FONT_BODY, bg=WHITE).grid(row=1, column=0, sticky="w", pady=5)
            ttk.Combobox(inner, textvariable=rv, values=list(room_map.keys()),
                         state="readonly", font=FONT_BODY).grid(row=1, column=1, sticky="ew", padx=5)

            tk.Label(inner, text="Check-In (YYYY-MM-DD)", font=FONT_BODY, bg=WHITE).grid(row=2, column=0, sticky="w", pady=5)
            tk.Entry(inner, textvariable=ci, font=FONT_BODY, relief="solid", bd=1
                     ).grid(row=2, column=1, sticky="ew", ipady=5, padx=5)

            tk.Label(inner, text="Check-Out (YYYY-MM-DD)", font=FONT_BODY, bg=WHITE).grid(row=3, column=0, sticky="w", pady=5)
            tk.Entry(inner, textvariable=co, font=FONT_BODY, relief="solid", bd=1
                     ).grid(row=3, column=1, sticky="ew", ipady=5, padx=5)

            total_lbl = tk.Label(inner, text="Total: Rs 0", font=FONT_HEADER, bg=WHITE, fg=SECONDARY)
            total_lbl.grid(row=4, column=0, columnspan=2, pady=10)

            def calc_total(*_):
                try:
                    from datetime import date
                    ci_d = date.fromisoformat(ci.get())
                    co_d = date.fromisoformat(co.get())
                    nights = (co_d - ci_d).days
                    price  = room_map[rv.get()]["price"]
                    total_lbl.config(text=f"Total: Rs {nights * float(price):,.0f}  ({nights} nights)")
                except Exception:
                    total_lbl.config(text="Total: –")

            ci.trace_add("write", calc_total)
            co.trace_add("write", calc_total)
            rv.trace_add("write", calc_total)

            def save():
                try:
                    from datetime import date
                    ci_d = date.fromisoformat(ci.get())
                    co_d = date.fromisoformat(co.get())
                    nights = (co_d - ci_d).days
                    if nights <= 0: raise ValueError
                    room = room_map[rv.get()]
                    total = nights * float(room["price"])
                    cid = cust_map[cv.get()]
                    bid = bmodel.create(cid, room["id"], ci.get(), co.get(), total)
                    if bid:
                        rmodel.update_status(room["id"], "Booked")
                        win.destroy(); refresh()
                        messagebox.showinfo("Success", f"Booking #{bid} confirmed!")
                    else:
                        messagebox.showerror("Error","Could not create booking.", parent=win)
                except ValueError:
                    messagebox.showerror("Error","Invalid dates.", parent=win)

            tk.Button(inner, text="Confirm Booking", command=save,
                      **_btn_cfg(SECONDARY)).grid(row=5, column=0, columnspan=2, pady=10, sticky="ew")

        def _cancel():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Select","Pick a booking."); return
            bid = int(tree.item(sel[0])["values"][0])
            if messagebox.askyesno("Cancel","Cancel this booking?"):
                b = bmodel.get_by_id(bid)
                bmodel.update_status(bid, "Cancelled")
                rmodel.update_status(b["room_id"] if b else 0, "Available")
                refresh()

        def _delete():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Select","Pick a booking."); return
            bid = int(tree.item(sel[0])["values"][0])
            if messagebox.askyesno("Delete","Permanently delete this booking?"):
                bmodel.delete(bid); refresh()

        bar2 = tk.Frame(frame, bg=BG); bar2.pack(pady=4)
        tk.Button(bar2, text="❌ Cancel Booking", command=_cancel,  **_btn_cfg(WARNING)).pack(side="left", padx=4)
        tk.Button(bar2, text="🗑 Delete",          command=_delete,  **_btn_cfg(DANGER)).pack(side="left", padx=4)
        tk.Button(bar2, text="🔄 Refresh",         command=refresh,  **_btn_cfg("#607080")).pack(side="left", padx=4)

    # ═══════════════════════════════════════════════════════════════════════
    # CHECK-IN / CHECK-OUT PANEL
    # ═══════════════════════════════════════════════════════════════════════

    def _panel_checkin(self):
        bmodel = BookingModel()
        rmodel = RoomModel()
        frame  = self._content

        tk.Label(frame, text="Check-In / Check-Out", font=FONT_HEADER,
                 bg=BG, fg=PRIMARY).pack(anchor="w", padx=15, pady=10)

        cols = ("ID","Customer","Phone","Room","Check-In","Check-Out","Status")
        tree = _make_tree(frame, cols)
        for c, w in zip(cols, (40,150,110,80,100,100,110)):
            tree.heading(c, text=c); tree.column(c, width=w, anchor="center")

        def refresh():
            tree.delete(*tree.get_children())
            for b in bmodel.get_active():
                tree.insert("", "end", values=(
                    b["id"], b["full_name"], b["phone"],
                    b["room_number"], str(b["check_in"]),
                    str(b["check_out"]), b["status"]))

        refresh()

        def check_in():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Select","Pick a booking."); return
            bid = int(tree.item(sel[0])["values"][0])
            bmodel.update_status(bid, "CheckedIn")
            refresh(); messagebox.showinfo("Done","Guest checked in ✓")

        def check_out():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Select","Pick a booking."); return
            bid   = int(tree.item(sel[0])["values"][0])
            bdata = bmodel.get_by_id(bid)
            bmodel.update_status(bid, "CheckedOut")
            rmodel.update_status(bdata["room_id"], "Available")
            refresh(); messagebox.showinfo("Done","Guest checked out ✓")

        bar = tk.Frame(frame, bg=BG); bar.pack(pady=5)
        tk.Button(bar, text="✅ Check-In",  command=check_in,  **_btn_cfg(SUCCESS)).pack(side="left", padx=5)
        tk.Button(bar, text="🏁 Check-Out", command=check_out, **_btn_cfg(WARNING)).pack(side="left", padx=5)
        tk.Button(bar, text="🔄 Refresh",   command=refresh,   **_btn_cfg("#607080")).pack(side="left", padx=5)

    # ═══════════════════════════════════════════════════════════════════════
    # BILLING PANEL
    # ═══════════════════════════════════════════════════════════════════════

    def _panel_billing(self):
        from app.views.billing import BillingView
        BillingView(self._content)

    # ═══════════════════════════════════════════════════════════════════════
    # FEEDBACK PANEL
    # ═══════════════════════════════════════════════════════════════════════

    def _panel_feedback(self):
        fmodel = FeedbackModel()
        cmodel = CustomerModel()
        bmodel = BookingModel()
        frame  = self._content

        bar = tk.Frame(frame, bg=BG); bar.pack(fill="x", padx=15, pady=10)
        tk.Label(bar, text="Customer Feedback & Reviews", font=FONT_HEADER,
                 bg=BG, fg=PRIMARY).pack(side="left")

        cols = ("ID","Customer","Room","Rating","Comments","Date")
        tree = _make_tree(frame, cols)
        for c, w in zip(cols, (40,150,80,70,300,150)):
            tree.heading(c, text=c); tree.column(c, width=w)

        def refresh():
            tree.delete(*tree.get_children())
            for f in fmodel.get_all():
                stars = "★" * f["rating"] + "☆" * (5 - f["rating"])
                tree.insert("", "end", values=(
                    f["id"], f["full_name"], f["room_number"],
                    stars, f["comments"] or "", str(f["created_at"])[:10]))

        refresh()

        def add_feedback():
            win = tk.Toplevel(self); win.title("Add Feedback"); win.geometry("430x340")
            win.configure(bg=WHITE); win.grab_set()
            inner = tk.Frame(win, bg=WHITE, padx=20, pady=15)
            inner.pack(fill="both", expand=True); inner.columnconfigure(1, weight=1)

            bookings = bmodel.get_all()
            checked_out = [b for b in bookings if b["status"] == "CheckedOut"]
            if not checked_out:
                messagebox.showinfo("Info","No completed bookings yet.",parent=win)
                win.destroy(); return

            book_map = {f"Booking #{b['id']} – {b['full_name']}": b for b in checked_out}
            bv = tk.StringVar(value=list(book_map.keys())[0])
            rv = tk.IntVar(value=5)
            cv = tk.StringVar()

            tk.Label(inner, text="Booking",  font=FONT_BODY, bg=WHITE).grid(row=0, column=0, sticky="w", pady=5)
            ttk.Combobox(inner, textvariable=bv, values=list(book_map.keys()),
                         state="readonly", font=FONT_BODY).grid(row=0, column=1, sticky="ew", padx=5)

            tk.Label(inner, text="Rating (1-5)", font=FONT_BODY, bg=WHITE).grid(row=1, column=0, sticky="w", pady=5)
            ttk.Combobox(inner, textvariable=rv, values=[1,2,3,4,5],
                         state="readonly", font=FONT_BODY).grid(row=1, column=1, sticky="ew", padx=5)

            tk.Label(inner, text="Comments", font=FONT_BODY, bg=WHITE).grid(row=2, column=0, sticky="w", pady=5)
            tk.Entry(inner, textvariable=cv, font=FONT_BODY, relief="solid", bd=1
                     ).grid(row=2, column=1, sticky="ew", ipady=5, padx=5)

            def save():
                booking = book_map[bv.get()]
                ok = fmodel.create(booking["customer_id"], booking["id"], rv.get(), cv.get())
                if ok: win.destroy(); refresh()
                else:  messagebox.showerror("Error","Could not save feedback.",parent=win)

            tk.Button(inner, text="Submit Feedback", command=save,
                      **_btn_cfg(SECONDARY)).grid(row=3, column=0, columnspan=2, pady=15, sticky="ew")

        def delete_fb():
            sel = tree.selection()
            if not sel: messagebox.showwarning("Select","Pick a feedback."); return
            fid = int(tree.item(sel[0])["values"][0])
            if messagebox.askyesno("Delete","Delete this feedback?"):
                fmodel.delete(fid); refresh()

        bar2 = tk.Frame(frame, bg=BG); bar2.pack(pady=4)
        tk.Button(bar2, text="+ Add Feedback", command=add_feedback, **_btn_cfg(SECONDARY)).pack(side="left", padx=4)
        tk.Button(bar2, text="🗑 Delete",       command=delete_fb,   **_btn_cfg(DANGER)).pack(side="left", padx=4)
        tk.Button(bar2, text="🔄 Refresh",      command=refresh,     **_btn_cfg("#607080")).pack(side="left", padx=4)

    # ═══════════════════════════════════════════════════════════════════════
    # REPORTS PANEL
    # ═══════════════════════════════════════════════════════════════════════

    def _panel_reports(self):
        from app.models.billing import BillingModel
        bmodel  = BillingModel()
        bomodel = BookingModel()
        rmodel  = RoomModel()
        frame   = self._content

        tk.Label(frame, text="Reports & Analytics", font=FONT_HEADER,
                 bg=BG, fg=PRIMARY).pack(anchor="w", padx=15, pady=10)

        # ── Revenue summary cards
        rev = bmodel.revenue_summary()
        cards_frame = tk.Frame(frame, bg=BG); cards_frame.pack(fill="x", padx=15, pady=5)

        def _card(parent, title, value, color):
            c = tk.Frame(parent, bg=color, padx=15, pady=10)
            c.pack(side="left", fill="both", expand=True, padx=5)
            tk.Label(c, text=title, font=FONT_SMALL, bg=color, fg=WHITE).pack()
            tk.Label(c, text=value, font=FONT_HEADER, bg=color, fg=WHITE).pack()

        total_rev = f"Rs {float(rev['total_revenue'] or 0):,.0f}"
        total_bills = str(rev["total_bills"] or 0)
        avg_bill  = f"Rs {float(rev['avg_bill'] or 0):,.0f}"

        bookings = bomodel.get_all()
        total_bk  = len(bookings)
        active_bk = sum(1 for b in bookings if b["status"] in ("Confirmed","CheckedIn"))

        rooms = rmodel.get_all()
        avail = sum(1 for r in rooms if r["status"] == "Available")

        _card(cards_frame, "Total Revenue",   total_rev,    PRIMARY)
        _card(cards_frame, "Total Bills",      total_bills,  SECONDARY)
        _card(cards_frame, "Avg Bill",         avg_bill,     "#5e548e")
        _card(cards_frame, "Active Bookings",  str(active_bk), SUCCESS)
        _card(cards_frame, "Available Rooms",  str(avail),   "#2196a3")

        # ── Recent bookings table
        tk.Label(frame, text="All Bookings", font=FONT_BODY, bg=BG, fg=TEXT_DARK
                 ).pack(anchor="w", padx=15, pady=(10,2))

        cols = ("ID","Customer","Room","Check-In","Check-Out","Amount","Status")
        tree = _make_tree(frame, cols, heights=10)
        for c, w in zip(cols, (40,150,80,100,100,100,100)):
            tree.heading(c, text=c); tree.column(c, width=w, anchor="center")

        for b in bookings:
            tree.insert("", "end", values=(
                b["id"], b["full_name"], b["room_number"],
                str(b["check_in"]), str(b["check_out"]),
                f"Rs {b['total_amount']:,.0f}", b["status"]))


# ── Small helper to create button kwargs ──────────────────────────────────────

def _btn_cfg(bg: str) -> dict:
    return {
        "bg": bg, "fg": WHITE, "font": ("Segoe UI", 10, "bold"),
        "relief": "flat", "cursor": "hand2", "padx": 10, "pady": 6,
        "activebackground": PRIMARY, "activeforeground": WHITE,
    }
