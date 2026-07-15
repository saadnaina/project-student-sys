

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from config import LOGIN_ATTEMPTS
from exceptions import ValidationException
from gui_styles import COLORS, center_window, configure_styles
from services import AuthenticationService


class AdminLoginWindow:


    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Student Management - Login")
        self.root.resizable(False, False)
        self.root.configure(background=COLORS["background"])
        configure_styles(self.root)
        center_window(self.root, 460, 390)
        self.authenticated = False
        self.attempts = 0
        self.username_var = tk.StringVar(value="admin")
        self.password_var = tk.StringVar()
        self.message_var = tk.StringVar(value="Enter the administrator credentials.")
        self._build()
        self.root.protocol("WM_DELETE_WINDOW", self.root.destroy)

    @classmethod
    def authenticate(cls) -> bool:
        window = cls()
        window.root.mainloop()
        return window.authenticated

    def _build(self) -> None:
        header = tk.Frame(self.root, background=COLORS["navy"], height=112)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text="STUDENT MANAGEMENT",
            background=COLORS["navy"],
            foreground="white",
            font=("Segoe UI Semibold", 18),
        ).pack(pady=(26, 2))
        tk.Label(
            header,
            text="Administrator Login",
            background=COLORS["navy"],
            foreground="#C9D6E5",
            font=("Segoe UI", 10),
        ).pack()

        form = ttk.Frame(self.root, style="Surface.TFrame", padding=28)
        form.pack(fill="both", expand=True, padx=34, pady=24)
        ttk.Label(form, text="Username", style="CardTitle.TLabel").pack(anchor="w")
        username = ttk.Entry(form, textvariable=self.username_var)
        username.pack(fill="x", pady=(5, 14), ipady=5)
        ttk.Label(form, text="Password", style="CardTitle.TLabel").pack(anchor="w")
        password = ttk.Entry(form, textvariable=self.password_var, show="•")
        password.pack(fill="x", pady=(5, 8), ipady=5)
        password.bind("<Return>", lambda _event: self._submit())
        ttk.Label(
            form,
            textvariable=self.message_var,
            foreground=COLORS["muted"],
            background=COLORS["surface"],
            wraplength=340,
        ).pack(anchor="w", pady=(0, 14))
        ttk.Button(
            form,
            text="Sign In",
            style="Primary.TButton",
            command=self._submit,
        ).pack(fill="x")
        password.focus_set()

    def _submit(self) -> None:
        self.attempts += 1
        try:
            valid = AuthenticationService.authenticate(
                self.username_var.get(), self.password_var.get()
            )
        except ValidationException as exc:
            valid = False
            self.message_var.set(str(exc))
        if valid:
            self.authenticated = True
            self.root.destroy()
            return
        remaining = LOGIN_ATTEMPTS - self.attempts
        self.password_var.set("")
        if remaining <= 0:
            messagebox.showerror("Access Denied", "Maximum login attempts reached.")
            self.root.destroy()
            return
        self.message_var.set(f"Invalid credentials. Attempts remaining: {remaining}")
