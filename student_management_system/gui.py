

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from gui_actions import StudentActionsMixin
from gui_table import StudentTableMixin
from gui_styles import COLORS, center_window, configure_styles
from services import StudentService
from storage import StorageManager



class StudentManagementGUI(StudentActionsMixin, StudentTableMixin):

    SEARCH_MAP = {
        "Student ID": "id",
        "Name": "name",
        "Email": "email",
        "Phone Number": "phone",
        "Course": "course",
    }
    SORT_MAP = {
        "Name": "name",
        "Admission Date": "admission_date",
        "Course": "course",
        "Student ID": "student_id",
    }
    TABLE_COLUMNS = (
        ("student_id", "Student ID", 100),
        ("name", "Name", 175),
        ("email", "Email", 210),
        ("phone", "Phone", 115),
        ("course", "Course", 140),
        ("gender", "Gender", 90),
        ("admission", "Admission", 105),
        ("status", "Status", 90),
    )

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.service = StudentService(StorageManager())
        self.current_students = []
        self.current_page = 0
        self.status_var = tk.StringVar(value="Ready")
        self.page_var = tk.StringVar(value="Page 1 of 1")
        self.search_field_var = tk.StringVar(value="Name")
        self.search_var = tk.StringVar()
        self.sort_field_var = tk.StringVar(value="Name")
        self.sort_order_var = tk.StringVar(value="Ascending")
        self.filter_field_var = tk.StringVar(value="All Students")
        self.filter_value_var = tk.StringVar()
        self._configure_window()
        self._build_layout()
        self.refresh_students()

    def _configure_window(self) -> None:
        self.root.title("Student Management System")
        self.root.minsize(1080, 650)
        self.root.configure(background=COLORS["background"])
        configure_styles(self.root)
        center_window(self.root, 1320, 760)
        self.root.protocol("WM_DELETE_WINDOW", self.close_application)

    def _build_layout(self) -> None:
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)
        self._build_sidebar()
        content = ttk.Frame(self.root, padding=(24, 20, 24, 14))
        content.grid(row=0, column=1, sticky="nsew")
        content.columnconfigure(0, weight=1)
        content.rowconfigure(3, weight=1)
        self._build_header(content)
        self._build_search_bar(content)
        self._build_sort_filter_bar(content)
        self._build_table(content)
        self._build_footer(content)

    def _build_sidebar(self) -> None:
        sidebar = tk.Frame(self.root, width=220, background=COLORS["navy"])
        sidebar.grid(row=0, column=0, sticky="ns")
        sidebar.grid_propagate(False)
        tk.Label(
            sidebar,
            text="SMS",
            background=COLORS["navy"],
            foreground="white",
            font=("Segoe UI Semibold", 27),
        ).pack(anchor="w", padx=22, pady=(24, 0))
        tk.Label(
            sidebar,
            text="Student Management",
            background=COLORS["navy"],
            foreground="#B9C8DA",
            font=("Segoe UI", 10),
        ).pack(anchor="w", padx=22, pady=(0, 24))

        actions = (
            ("＋  Add Student", self.add_student),
            ("✎  Update Student", self.update_student),
            ("◉  View Details", self.view_details),
            ("−  Delete Student", self.delete_student),
            ("↺  Restore Student", self.restore_student),
            ("↶  Undo Delete", self.undo_delete),
            ("▣  Backup Database", self.backup_database),
            ("⇩  Restore Backup", self.restore_backup),
            ("⇧  Import Data", self.import_data),
            ("{}  Export JSON", self.export_json),
            ("▤  Export CSV", self.export_csv),
        )
        for text, command in actions:
            button = tk.Button(
                sidebar,
                text=text,
                command=command,
                anchor="w",
                relief="flat",
                borderwidth=0,
                background=COLORS["navy"],
                foreground="white",
                activebackground=COLORS["navy_light"],
                activeforeground="white",
                font=("Segoe UI", 10),
                padx=22,
                pady=9,
                cursor="hand2",
            )
            button.pack(fill="x")
        tk.Button(
            sidebar,
            text="Exit",
            command=self.close_application,
            relief="flat",
            borderwidth=0,
            background=COLORS["navy_light"],
            foreground="white",
            activebackground=COLORS["blue_dark"],
            activeforeground="white",
            font=("Segoe UI Semibold", 10),
            pady=10,
            cursor="hand2",
        ).pack(side="bottom", fill="x")

    def _build_header(self, parent: ttk.Frame) -> None:
        header = ttk.Frame(parent)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 15))
        ttk.Label(header, text="Students", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Manage student records, status, files, and backups.",
            style="Subtitle.TLabel",
        ).pack(anchor="w")

    def _build_search_bar(self, parent: ttk.Frame) -> None:
        bar = ttk.Frame(parent, style="Surface.TFrame", padding=14)
        bar.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        bar.columnconfigure(2, weight=1)
        ttk.Label(bar, text="Search by", style="CardTitle.TLabel").grid(
            row=0, column=0, padx=(0, 8)
        )
        ttk.Combobox(
            bar,
            textvariable=self.search_field_var,
            values=tuple(self.SEARCH_MAP),
            state="readonly",
            width=16,
        ).grid(row=0, column=1, padx=(0, 8))
        search_entry = ttk.Entry(bar, textvariable=self.search_var)
        search_entry.grid(row=0, column=2, sticky="ew", padx=(0, 8), ipady=4)
        search_entry.bind("<Return>", lambda _event: self.search_students())
        ttk.Button(bar, text="Search", style="Primary.TButton", command=self.search_students).grid(
            row=0, column=3, padx=(0, 8)
        )
        ttk.Button(bar, text="Reset", command=self.reset_search).grid(
            row=0, column=4
        )

    def _build_sort_filter_bar(self, parent: ttk.Frame) -> None:
        bar = ttk.Frame(parent, style="Surface.TFrame", padding=14)
        bar.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        ttk.Label(bar, text="Sort", style="CardTitle.TLabel").pack(side="left")
        ttk.Combobox(
            bar,
            textvariable=self.sort_field_var,
            values=tuple(self.SORT_MAP),
            state="readonly",
            width=16,
        ).pack(side="left", padx=(8, 6))
        ttk.Combobox(
            bar,
            textvariable=self.sort_order_var,
            values=("Ascending", "Descending"),
            state="readonly",
            width=12,
        ).pack(side="left", padx=(0, 6))
        ttk.Button(bar, text="Apply Sort", command=self.sort_students).pack(side="left")
        ttk.Separator(bar, orient="vertical").pack(side="left", fill="y", padx=16)
        ttk.Label(bar, text="Filter", style="CardTitle.TLabel").pack(side="left")
        filter_combo = ttk.Combobox(
            bar,
            textvariable=self.filter_field_var,
            values=(
                "All Students",
                "Course",
                "Gender",
                "Active Students",
                "Inactive Students",
            ),
            state="readonly",
            width=17,
        )
        filter_combo.pack(side="left", padx=(8, 6))
        filter_combo.bind("<<ComboboxSelected>>", self.update_filter_controls)
        self.filter_value_combo = ttk.Combobox(
            bar,
            textvariable=self.filter_value_var,
            state="disabled",
            width=15,
        )
        self.filter_value_combo.pack(side="left", padx=(0, 6))
        ttk.Button(bar, text="Apply Filter", command=self.filter_students).pack(side="left")

    def _build_table(self, parent: ttk.Frame) -> None:
        frame = ttk.Frame(parent, style="Surface.TFrame", padding=1)
        frame.grid(row=3, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        columns = [column[0] for column in self.TABLE_COLUMNS]
        self.table = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")
        for name, heading, width in self.TABLE_COLUMNS:
            self.table.heading(name, text=heading)
            self.table.column(name, width=width, minwidth=70, anchor="w")
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.table.bind("<Double-1>", self.view_details)
        self.table.bind("<Delete>", lambda _event: self.delete_student())

    def _build_footer(self, parent: ttk.Frame) -> None:
        footer = ttk.Frame(parent)
        footer.grid(row=4, column=0, sticky="ew", pady=(10, 0))
        footer.columnconfigure(1, weight=1)
        ttk.Label(footer, textvariable=self.status_var, style="Subtitle.TLabel").grid(
            row=0, column=0, sticky="w"
        )
        controls = ttk.Frame(footer)
        controls.grid(row=0, column=2, sticky="e")
        ttk.Button(controls, text="Previous", command=self.previous_page).pack(side="left")
        ttk.Label(controls, textvariable=self.page_var, style="Subtitle.TLabel").pack(
            side="left", padx=12
        )
        ttk.Button(controls, text="Next", command=self.next_page).pack(side="left")
