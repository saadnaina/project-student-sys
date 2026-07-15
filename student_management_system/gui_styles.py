
from __future__ import annotations

import tkinter as tk
from tkinter import ttk


COLORS = {
    "navy": "#16263D",
    "navy_light": "#213B5C",
    "blue": "#2F75B5",
    "blue_dark": "#255E91",
    "background": "#F3F6FA",
    "surface": "#FFFFFF",
    "text": "#1E293B",
    "muted": "#64748B",
    "border": "#D8E0EA",
    "danger": "#B42318",
    "success": "#18794E",
}


def configure_styles(root: tk.Misc) -> None:

    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    root.option_add("*Font", ("Segoe UI", 10))
    style.configure("TFrame", background=COLORS["background"])
    style.configure("Surface.TFrame", background=COLORS["surface"])
    style.configure(
        "Title.TLabel",
        background=COLORS["background"],
        foreground=COLORS["text"],
        font=("Segoe UI Semibold", 20),
    )
    style.configure(
        "Subtitle.TLabel",
        background=COLORS["background"],
        foreground=COLORS["muted"],
    )
    style.configure(
        "CardTitle.TLabel",
        background=COLORS["surface"],
        foreground=COLORS["text"],
        font=("Segoe UI Semibold", 11),
    )
    style.configure(
        "Primary.TButton",
        background=COLORS["blue"],
        foreground="white",
        padding=(14, 8),
        borderwidth=0,
    )
    style.map("Primary.TButton", background=[("active", COLORS["blue_dark"])])
    style.configure("Secondary.TButton", padding=(12, 7))
    style.configure("Danger.TButton", padding=(12, 7))
    style.configure(
        "Treeview",
        background=COLORS["surface"],
        fieldbackground=COLORS["surface"],
        foreground=COLORS["text"],
        rowheight=30,
        borderwidth=0,
    )
    style.configure(
        "Treeview.Heading",
        background="#E9EFF6",
        foreground=COLORS["text"],
        font=("Segoe UI Semibold", 10),
        relief="flat",
        padding=8,
    )
    style.map("Treeview", background=[("selected", COLORS["blue"])])
    style.configure("TNotebook", background=COLORS["background"], borderwidth=0)
    style.configure("TNotebook.Tab", padding=(16, 8))


def center_window(window: tk.Misc, width: int, height: int) -> None:

    window.update_idletasks()
    x_pos = max((window.winfo_screenwidth() - width) // 2, 0)
    y_pos = max((window.winfo_screenheight() - height) // 2, 0)
    window.geometry(f"{width}x{height}+{x_pos}+{y_pos}")
