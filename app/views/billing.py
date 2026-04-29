"""
Billing view – embedded inside the dashboard content area.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from app.models.billing import BillingModel
from app.models.booking import BookingModel
from app.utils.style import (
    PRIMARY, SECONDARY, BG, WHITE, TEXT_DARK, DANGER, SUCCESS,
    FONT_HEADER, FONT_BODY, FONT_SMALL,
)


def _btn_cfg(bg):
    return {"bg": bg, "fg": WHITE, "font": ("Segoe UI", 10, "bold"),
            "relief": "flat", "cursor": "hand2", "padx": 10, "pady": 6,
            "activebackground": PRIMARY, "activeforeground": WHITE}


class BillingView:
    """Injected into the dashboard content frame."""

    def __init__(self, parent: tk.Frame):
        self._bm  = BillingModel()
        self._bkm = BookingModel()
        self._parent = parent
        self._build()

    def _build(self):
        frame = self._parent

        bar = tk.Frame(frame, bg=BG); bar.pack(fill="x", padx=15, pady=10)
        tk.Label(bar, text="Billing & Payments", font=FONT_HEADER,
                 bg=BG, fg=PRIMARY).pack(side="left")
        tk.Button(bar, text="+ Generate Bill", command=self._add_bill,
                  **_btn_cfg(SECONDARY)).pack(side="right")

        # ── Treeview
        style = ttk.Style(); style.theme_use("clam")
        style.configure("Treeview", background=WHITE, foreground=TEXT_DARK,
                        rowheight=26, fieldbackground=WHITE, font=FONT_SMALL)
        style.configure("Treeview.Heading", background=PRIMARY, foreground=WHITE,
                        font=("Segoe UI", 10, "bold"))

        cols = ("ID","Customer","Room","Check-In","Check-Out",
                "Room Charge","Extras","Discount","Total Paid","Method","Paid At")
        tree_frame = tk.Frame(frame, bg=BG); tree_frame.pack(fill="both", expand=True, padx=10)
        self._tree = ttk.Treeview(tree_frame, columns=cols, show="headings", height=14)
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self._tree.yview)
        self._tree.configure(yscrollcommand=vsb.set)
        self._tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        widths = (40,140,70,90,90,100,80,80,100,80,120)
        for c, w in zip(cols, widths):
            self._tree.heading(c, text=c)
            self._tree.column(c, width=w, anchor="center")

        self._refresh()

        bar2 = tk.Frame(frame, bg=BG); bar2.pack(pady=4)
        tk.Button(bar2, text="✏ Edit Bill",  command=self._edit_bill,   **_btn_cfg(SECONDARY)).pack(side="left", padx=4)
        tk.Button(bar2, text="🗑 Delete",     command=self._delete_bill,  **_btn_cfg(DANGER)).pack(side="left", padx=4)
        tk.Button(bar2, text="🔄 Refresh",    command=self._refresh,      **_btn_cfg("#607080")).pack(side="left", padx=4)

    def _refresh(self):
        self._tree.delete(*self._tree.get_children())
        for b in self._bm.get_all():
            self._tree.insert("", "end", values=(
                b["id"], b["full_name"], b["room_number"],
                str(b["check_in"]), str(b["check_out"]),
                f"Rs {float(b['room_charge'] or 0):,.0f}",
                f"Rs {float(b['extra_charges'] or 0):,.0f}",
                f"Rs {float(b['discount'] or 0):,.0f}",
                f"Rs {float(b['total_paid'] or 0):,.0f}",
                b["payment_method"], str(b["paid_at"])[:16]))

    def _add_bill(self):
        bookings = self._bkm.get_all()
        billed_ids = {b["booking_id"] for b in self._bm.get_all()}
        unbilled = [b for b in bookings
                    if b["id"] not in billed_ids
                    and b["status"] in ("CheckedIn","CheckedOut")]
        if not unbilled:
            messagebox.showinfo("Info","No checked-in/out bookings available to bill."); return
        self._bill_form(None, unbilled)

    def _bill_form(self, bill_data, bookings=None):
        win = tk.Toplevel(); win.title("Billing"); win.geometry("440x380")
        win.configure(bg=WHITE); win.grab_set()
        inner = tk.Frame(win, bg=WHITE, padx=20, pady=15)
        inner.pack(fill="both", expand=True); inner.columnconfigure(1, weight=1)

        extra_v  = tk.StringVar(value=str(bill_data["extra_charges"]) if bill_data else "0")
        disc_v   = tk.StringVar(value=str(bill_data["discount"])      if bill_data else "0")
        method_v = tk.StringVar(value=bill_data["payment_method"]     if bill_data else "Cash")
        total_v  = tk.StringVar(value="0")

        if not bill_data and bookings:
            book_map = {f"Booking #{b['id']} – {b['full_name']} – Rs{b['total_amount']:.0f}": b
                        for b in bookings}
            bsel_v = tk.StringVar(value=list(book_map.keys())[0])
            tk.Label(inner, text="Booking", font=FONT_BODY, bg=WHITE).grid(row=0, column=0, sticky="w", pady=5)
            ttk.Combobox(inner, textvariable=bsel_v, values=list(book_map.keys()),
                         state="readonly", font=FONT_BODY).grid(row=0, column=1, sticky="ew", padx=5)
        else:
            bsel_v = None; book_map = {}

        row_offset = 1 if not bill_data else 0

        tk.Label(inner, text="Extra Charges", font=FONT_BODY, bg=WHITE).grid(row=row_offset, column=0, sticky="w", pady=5)
        tk.Entry(inner, textvariable=extra_v, font=FONT_BODY, relief="solid", bd=1
                 ).grid(row=row_offset, column=1, sticky="ew", ipady=5, padx=5)

        tk.Label(inner, text="Discount",      font=FONT_BODY, bg=WHITE).grid(row=row_offset+1, column=0, sticky="w", pady=5)
        tk.Entry(inner, textvariable=disc_v,  font=FONT_BODY, relief="solid", bd=1
                 ).grid(row=row_offset+1, column=1, sticky="ew", ipady=5, padx=5)

        tk.Label(inner, text="Payment Method",font=FONT_BODY, bg=WHITE).grid(row=row_offset+2, column=0, sticky="w", pady=5)
        ttk.Combobox(inner, textvariable=method_v, values=["Cash","Card","Online"],
                     state="readonly", font=FONT_BODY).grid(row=row_offset+2, column=1, sticky="ew", padx=5)

        total_lbl = tk.Label(inner, textvariable=total_v, font=("Segoe UI",13,"bold"),
                             bg=WHITE, fg=SUCCESS)
        total_lbl.grid(row=row_offset+3, column=0, columnspan=2, pady=8)

        def calc(*_):
            try:
                room_charge = 0.0
                if bsel_v:
                    room_charge = float(book_map[bsel_v.get()]["total_amount"])
                elif bill_data:
                    room_charge = float(bill_data.get("room_charge", 0))
                total = room_charge + float(extra_v.get() or 0) - float(disc_v.get() or 0)
                total_v.set(f"Total Payable: Rs {total:,.0f}")
            except Exception:
                total_v.set("–")

        extra_v.trace_add("write", calc); disc_v.trace_add("write", calc)
        if bsel_v: bsel_v.trace_add("write", calc)
        calc()

        def save():
            try:
                extra = float(extra_v.get() or 0)
                disc  = float(disc_v.get()  or 0)
                if bsel_v:
                    booking = book_map[bsel_v.get()]
                    room_charge = float(booking["total_amount"])
                    total = room_charge + extra - disc
                    ok = self._bm.create(booking["id"], extra, disc, total, method_v.get())
                else:
                    room_charge = float(bill_data.get("room_charge", 0))
                    total = room_charge + extra - disc
                    ok = self._bm.update(bill_data["id"], extra, disc, total, method_v.get())
                if ok: win.destroy(); self._refresh()
                else:  messagebox.showerror("Error","Could not save bill.", parent=win)
            except Exception as e:
                messagebox.showerror("Error", str(e), parent=win)

        tk.Button(inner, text="Save Bill", command=save,
                  **_btn_cfg(SECONDARY)).grid(row=row_offset+4, column=0,
                                              columnspan=2, pady=10, sticky="ew")

    def _edit_bill(self):
        sel = self._tree.selection()
        if not sel: messagebox.showwarning("Select","Pick a bill."); return
        bid = int(self._tree.item(sel[0])["values"][0])
        bill = self._bm.get_by_booking(None)  # we'll fetch by id below

        # Fetch all bills and find the one with matching id
        all_bills = self._bm.get_all()
        bill_data = next((b for b in all_bills if b["id"] == bid), None)
        if bill_data:
            self._bill_form(bill_data)

    def _delete_bill(self):
        sel = self._tree.selection()
        if not sel: messagebox.showwarning("Select","Pick a bill."); return
        bid = int(self._tree.item(sel[0])["values"][0])
        if messagebox.askyesno("Delete","Delete this bill?"):
            self._bm.delete(bid); self._refresh()
