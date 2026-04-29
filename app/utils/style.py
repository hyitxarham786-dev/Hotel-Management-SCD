"""
Styling utilities – centralised colour palette and widget helpers.
Changing one constant here re-themes the whole app (Open/Closed Principle).
"""

# ── Palette ────────────────────────────────────────────────────────────────────
PRIMARY   = "#1a3c5e"   # dark navy
SECONDARY = "#2e86ab"   # teal-blue
ACCENT    = "#f6ae2d"   # gold
BG        = "#f0f4f8"   # light grey background
WHITE     = "#ffffff"
TEXT_DARK = "#1e1e2e"
TEXT_LIGHT= "#ffffff"
SUCCESS   = "#2d9e5f"
DANGER    = "#e63946"
WARNING   = "#f4a261"

FONT_TITLE  = ("Segoe UI", 20, "bold")
FONT_HEADER = ("Segoe UI", 13, "bold")
FONT_BODY   = ("Segoe UI", 11)
FONT_SMALL  = ("Segoe UI", 9)
FONT_BUTTON = ("Segoe UI", 11, "bold")


def apply_button_style(btn, kind: str = "primary"):
    """Apply a named colour scheme to a tk.Button."""
    schemes = {
        "primary":  {"bg": SECONDARY,  "fg": WHITE,     "activebackground": PRIMARY},
        "danger":   {"bg": DANGER,     "fg": WHITE,     "activebackground": "#b02a35"},
        "success":  {"bg": SUCCESS,    "fg": WHITE,     "activebackground": "#1f7a47"},
        "warning":  {"bg": WARNING,    "fg": TEXT_DARK, "activebackground": "#d4874e"},
        "neutral":  {"bg": "#8899aa",  "fg": WHITE,     "activebackground": "#667788"},
    }
    scheme = schemes.get(kind, schemes["primary"])
    btn.configure(
        font=FONT_BUTTON,
        relief="flat",
        cursor="hand2",
        padx=12,
        pady=6,
        **scheme,
    )
