

from __future__ import annotations

import tkinter as tk
from datetime import date
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Callable

from config import VALID_GENDERS, VALID_STATUSES
from gui_styles import COLORS, center_window
from models import Student


class StudentFormDialog(tk.Toplevel):

    FIELDS = (
        ("first_name", "First Name"),
        ("last_name", "Last Name"),
        ("email", "Email"),
        ("phone_number", "Phone Number"),
        ("date_of_birth", "Date of Birth (YYYY-MM-DD)"),
        ("gender", "Gender"),
        ("course", "Course"),
        ("address", "Address"),
        ("admission_date", "Admission Date (YYYY-MM-DD)"),
        ("status", "Status"),
        ("photo_path", "Student Photo Path (optional)"),
    )

    def __init__(
        self,
        parent: tk.Misc,
        title: str,
        submit_callback: Callable[[dict[str, str]], None],
        student: Student | None = None,
    ) -> None:
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.configure(background=COLORS["background"])
        self.transient(parent)
        self.grab_set()
        self.submit_callback = submit_callback
        self.student = student
        self.variables: dict[str, tk.StringVar] = {}
        self._build()
        center_window(self, 700, 620)

    def _initial_value(self, name: str) -> str:
        if self.student:
            return str(getattr(self.student, name))
        defaults = {
            "admission_date": date.today().isoformat(),
            "status": "Active",
            "gender": "Male",
        }
        return defaults.get(name, "")

    def _build(self) -> None:
        container = ttk.Frame(self, style="Surface.TFrame", padding=24)
        container.pack(fill="both", expand=True, padx=18, pady=18)
        ttk.Label(
            container,
            text="Student Information",
            style="CardTitle.TLabel",
            font=("Segoe UI Semibold", 15),
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 18))

        for index, (name, label) in enumerate(self.FIELDS):
            row = index // 2 + 1
            column = (index % 2) * 2
            variable = tk.StringVar(value=self._initial_value(name))
            self.variables[name] = variable
            ttk.Label(container, text=label, style="CardTitle.TLabel").grid(
                row=row, column=column, sticky="w", padx=(0, 8), pady=7
            )
            if name == "gender":
                widget = ttk.Combobox(
                    container,
                    textvariable=variable,
                    values=VALID_GENDERS,
                    state="readonly",
                    width=25,
                )
            elif name == "status":
                widget = ttk.Combobox(
                    container,
                    textvariable=variable,
                    values=VALID_STATUSES,
                    state="readonly",
                    width=25,
                )
            else:
                widget = ttk.Entry(container, textvariable=variable, width=28)
            widget.grid(row=row, column=column + 1, sticky="ew", pady=7)

        photo_row = 6
        ttk.Button(
            container,
            text="Browse Photo",
            command=self._choose_photo,
        ).grid(row=photo_row, column=2, sticky="w", padx=(0, 8), pady=7)

        button_row = 8
        controls = ttk.Frame(container, style="Surface.TFrame")
        controls.grid(row=button_row, column=0, columnspan=4, sticky="e", pady=(22, 0))
        ttk.Button(controls, text="Cancel", command=self.destroy).pack(
            side="left", padx=(0, 8)
        )
        ttk.Button(
            controls,
            text="Save Student",
            style="Primary.TButton",
            command=self._submit,
        ).pack(side="left")
        container.columnconfigure(1, weight=1)
        container.columnconfigure(3, weight=1)

    def _choose_photo(self) -> None:
        selected = filedialog.askopenfilename(
            parent=self,
            title="Select Student Photo",
            filetypes=[
                ("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("All files", "*.*"),
            ],
        )
        if selected:
            self.variables["photo_path"].set(selected)

    def _submit(self) -> None:
        data = {name: variable.get().strip() for name, variable in self.variables.items()}
        try:
            self.submit_callback(data)
        except Exception as exc:  # Service exceptions are shown inside the form.
            messagebox.showerror("Unable to Save", str(exc), parent=self)
            return
        self.destroy()


class StudentDetailsDialog(tk.Toplevel):


    def __init__(self, parent: tk.Misc, student: Student) -> None:
        super().__init__(parent)
        self.title(f"Student Details - {student.student_id}")
        self.resizable(False, False)
        self.transient(parent)
        self.configure(background=COLORS["background"])
        self._build(student)
        center_window(self, 600, 560)

    def _build(self, student: Student) -> None:
        container = ttk.Frame(self, style="Surface.TFrame", padding=24)
        container.pack(fill="both", expand=True, padx=18, pady=18)
        ttk.Label(
            container,
            text=student.full_name,
            style="CardTitle.TLabel",
            font=("Segoe UI Semibold", 17),
        ).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 4))
        ttk.Label(
            container,
            text=student.student_id,
            foreground=COLORS["muted"],
            background=COLORS["surface"],
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 18))
        details = (
            ("Email", student.email),
            ("Phone", student.phone_number),
            ("Date of Birth", student.date_of_birth),
            ("Gender", student.gender),
            ("Course", student.course),
            ("Address", student.address),
            ("Admission Date", student.admission_date),
            ("Status", student.status),
            ("Photo Path", student.photo_path or "Not provided"),
        )
        for row, (label, value) in enumerate(details, start=2):
            ttk.Label(container, text=label, style="CardTitle.TLabel").grid(
                row=row, column=0, sticky="nw", padx=(0, 24), pady=8
            )
            ttk.Label(
                container,
                text=value,
                background=COLORS["surface"],
                foreground=COLORS["text"],
                wraplength=350,
            ).grid(row=row, column=1, sticky="w", pady=8)
        ttk.Button(container, text="Close", command=self.destroy).grid(
            row=len(details) + 2, column=0, columnspan=2, sticky="e", pady=(20, 0)
        )


def choose_backup(parent: tk.Misc, backups: list[Path]) -> Path | None:

    dialog = tk.Toplevel(parent)
    dialog.title("Restore Database Backup")
    dialog.transient(parent)
    dialog.grab_set()
    dialog.configure(background=COLORS["background"])
    center_window(dialog, 600, 410)
    selected: dict[str, Path | None] = {"path": None}

    container = ttk.Frame(dialog, style="Surface.TFrame", padding=20)
    container.pack(fill="both", expand=True, padx=16, pady=16)
    ttk.Label(container, text="Available Backups", style="CardTitle.TLabel").pack(
        anchor="w", pady=(0, 10)
    )
    listbox = tk.Listbox(container, height=12, borderwidth=1, relief="solid")
    listbox.pack(fill="both", expand=True)
    for backup in backups:
        listbox.insert("end", backup.name)
    if backups:
        listbox.selection_set(0)

    def confirm() -> None:
        current = listbox.curselection()
        if not current:
            messagebox.showwarning("Select Backup", "Choose a backup first.", parent=dialog)
            return
        selected["path"] = backups[current[0]]
        dialog.destroy()

    controls = ttk.Frame(container, style="Surface.TFrame")
    controls.pack(fill="x", pady=(14, 0))
    ttk.Button(controls, text="Cancel", command=dialog.destroy).pack(side="right")
    ttk.Button(
        controls,
        text="Restore Selected",
        style="Primary.TButton",
        command=confirm,
    ).pack(side="right", padx=(0, 8))
    parent.wait_window(dialog)
    return selected["path"]
