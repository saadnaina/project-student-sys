
from __future__ import annotations

import logging
import math
from tkinter import messagebox

from config import PAGE_SIZE
from exceptions import StudentManagementError

LOGGER = logging.getLogger(__name__)


class StudentTableMixin:


    def render_page(self) -> None:

        self.table.delete(*self.table.get_children())
        total_pages = max(1, math.ceil(len(self.current_students) / PAGE_SIZE))
        self.current_page = min(self.current_page, total_pages - 1)
        start = self.current_page * PAGE_SIZE
        for student in self.current_students[start : start + PAGE_SIZE]:
            self.table.insert(
                "",
                "end",
                iid=student.student_id,
                values=(
                    student.student_id,
                    student.full_name,
                    student.email,
                    student.phone_number,
                    student.course,
                    student.gender,
                    student.admission_date,
                    student.status,
                ),
                tags=(student.status.lower(),),
            )
        self.table.tag_configure("inactive", foreground="#8A94A3")
        self.page_var.set(f"Page {self.current_page + 1} of {total_pages}")

    def selected_student(self, show_warning: bool = True):

        selected = self.table.selection()
        if not selected:
            if show_warning:
                messagebox.showwarning(
                    "Select Student", "Select a student first.", parent=self.root
                )
            return None
        try:
            return self.service.get_student(selected[0])
        except StudentManagementError as exc:
            self.show_error(exc)
            return None

    def previous_page(self) -> None:

        if self.current_page > 0:
            self.current_page -= 1
            self.render_page()

    def next_page(self) -> None:

        total_pages = max(1, math.ceil(len(self.current_students) / PAGE_SIZE))
        if self.current_page < total_pages - 1:
            self.current_page += 1
            self.render_page()

    def set_status(self, message: str) -> None:

        self.status_var.set(
            f"{message}  Total records: {len(self.current_students)}"
        )

    def show_error(self, error: Exception) -> None:

        LOGGER.warning("GUI operation failed: %s", error)
        messagebox.showerror("Operation Failed", str(error), parent=self.root)
        self.set_status("Operation failed.")

    def reset_search(self) -> None:

        self.search_var.set("")
        self.refresh_students(message="Showing all students.")

    def close_application(self) -> None:

        confirmed = messagebox.askokcancel(
            "Exit", "Close the Student Management System?", parent=self.root
        )
        if confirmed:
            self.root.destroy()
