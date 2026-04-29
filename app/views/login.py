"""
Login window – first screen the user sees.
"""

import tkinter as tk
from tkinter import messagebox
from app.services.auth import AuthService
from app.utils.style import (
    PRIMARY, SECONDARY, ACCENT, BG, WHITE, TEXT_DARK,
    FONT_TITLE, FONT_BODY, FONT_BUTTON,
)


class LoginView(tk.Tk):
    """Root window – shown at startup. Destroyed and replaced by DashboardView."""

    def __init__(self):
        super().__init__()
        self.title("Hotel Management System – Login")
        self.geometry("460x500")
        self.resizable(False, False)
        self.configure(bg=PRIMARY)
        self._auth = AuthService()
        self._build_ui()
        self.eval("tk::PlaceWindow . center")

    # ── UI Construction ──────────────────────────────────────────────────────

    def _build_ui(self):
        # Header bar
        header = tk.Frame(self, bg=PRIMARY, pady=30)
        header.pack(fill="x")

        tk.Label(header, text="🏨", font=("Segoe UI", 40),
                 bg=PRIMARY, fg=ACCENT).pack()
        tk.Label(header, text="Grand Palace Hotel",
                 font=FONT_TITLE, bg=PRIMARY, fg=WHITE).pack()
        tk.Label(header, text="Management System",
                 font=("Segoe UI", 11), bg=PRIMARY, fg="#a8c5da").pack()

        # Card frame
        card = tk.Frame(self, bg=WHITE, bd=0, relief="flat",
                        padx=40, pady=30)
        card.pack(fill="both", expand=True, padx=30, pady=(0, 30))

        tk.Label(card, text="Sign In", font=("Segoe UI", 16, "bold"),
                 bg=WHITE, fg=TEXT_DARK).pack(anchor="w")
        tk.Label(card, text="Enter your credentials to continue",
                 font=("Segoe UI", 9), bg=WHITE, fg="#888").pack(anchor="w", pady=(0, 20))

        # Username
        tk.Label(card, text="Username", font=FONT_BODY,
                 bg=WHITE, fg=TEXT_DARK).pack(anchor="w")
        self._username_var = tk.StringVar()
        tk.Entry(card, textvariable=self._username_var, font=FONT_BODY,
                 relief="solid", bd=1).pack(fill="x", ipady=6, pady=(2, 12))

        # Password
        tk.Label(card, text="Password", font=FONT_BODY,
                 bg=WHITE, fg=TEXT_DARK).pack(anchor="w")
        self._password_var = tk.StringVar()
        tk.Entry(card, textvariable=self._password_var, show="*",
                 font=FONT_BODY, relief="solid", bd=1).pack(fill="x", ipady=6, pady=(2, 20))

        # Login button
        btn = tk.Button(card, text="LOGIN", command=self._handle_login,
                        bg=SECONDARY, fg=WHITE, font=FONT_BUTTON,
                        relief="flat", cursor="hand2", pady=10)
        btn.pack(fill="x")

        tk.Label(card, text="Default: admin / admin123",
                 font=("Segoe UI", 8), bg=WHITE, fg="#aaa").pack(pady=(10, 0))

        self.bind("<Return>", lambda _: self._handle_login())

    # ── Logic ────────────────────────────────────────────────────────────────

    def _handle_login(self):
        username = self._username_var.get().strip()
        password = self._password_var.get().strip()

        user = self._auth.login(username, password)
        if user:
            self.destroy()
            from app.views.dashboard import DashboardView
            app = DashboardView(user)
            app.mainloop()
        else:
            messagebox.showerror("Login Failed",
                                 "Invalid username or password.\nPlease try again.")
            self._password_var.set("")
