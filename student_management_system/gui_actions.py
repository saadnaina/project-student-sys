
from __future__ import annotations

from pathlib import Path
from tkinter import filedialog, messagebox

from exceptions import EmptyDatabaseException, StudentManagementError
from gui_dialogs import StudentDetailsDialog, StudentFormDialog, choose_backup


class StudentActionsMixin:
    def refresh_students(self, students=None, message: str = "Students loaded.") -> None:

        if students is None:
            try:
                students = self.service.list_students()
            except EmptyDatabaseException:
                students = []
        self.current_students = list(students)
        self.current_page = 0
        self.render_page()
        self.set_status(message)

    def add_student(self) -> None:
        def save(data: dict[str, str]) -> None:
            student = self.service.add_student(data)
            self.refresh_students(message=f"Student {student.student_id} added.")

        StudentFormDialog(self.root, "Add Student", save)

    def update_student(self) -> None:

        student = self.selected_student()
        if not student:
            return

        def save(data: dict[str, str]) -> None:
            updated = self.service.update_student(student.student_id, data)
            self.refresh_students(message=f"Student {updated.student_id} updated.")

        StudentFormDialog(self.root, "Update Student", save, student)

    def view_details(self, _event=None) -> None:

        student = self.selected_student(show_warning=_event is None)
        if student:
            StudentDetailsDialog(self.root, student)

    def delete_student(self) -> None:
        student = self.selected_student()
        if not student:
            return
        confirmed = messagebox.askyesno(
            "Delete Student",
            f"Mark {student.full_name} ({student.student_id}) as inactive?",
            parent=self.root,
        )
        if not confirmed:
            return
        self._run_action(
            lambda: self.service.delete_student(student.student_id),
            f"Student {student.student_id} marked inactive.",
        )

    def restore_student(self) -> None:

        student = self.selected_student()
        if student:
            self._run_action(
                lambda: self.service.restore_student(student.student_id),
                f"Student {student.student_id} restored.",
            )

    def undo_delete(self) -> None:

        self._run_action(self.service.undo_last_delete, "Last deletion undone.")

    def search_students(self) -> None:

        query = self.search_var.get().strip()
        if not query:
            self.refresh_students(message="Showing all students.")
            return
        field = self.SEARCH_MAP[self.search_field_var.get()]
        try:
            results = self.service.search_students(field, query)
            self.refresh_students(results, f"Found {len(results)} matching student(s).")
        except StudentManagementError as exc:
            self.show_error(exc)

    def sort_students(self) -> None:

        try:
            field = self.SORT_MAP[self.sort_field_var.get()]
            descending = self.sort_order_var.get() == "Descending"
            results = self.service.sort_students(field, descending)
            self.refresh_students(results, "Students sorted.")
        except StudentManagementError as exc:
            self.show_error(exc)

    def filter_students(self) -> None:

        filter_name = self.filter_field_var.get()
        value = self.filter_value_var.get().strip()
        if filter_name == "All Students":
            self.refresh_students(message="Showing all students.")
            return
        mapping = {
            "Course": ("course", value),
            "Gender": ("gender", value),
            "Active Students": ("status", "Active"),
            "Inactive Students": ("status", "Inactive"),
        }
        filter_type, filter_value = mapping[filter_name]
        try:
            results = self.service.filter_students(filter_type, filter_value)
            self.refresh_students(results, f"Showing {len(results)} filtered student(s).")
        except StudentManagementError as exc:
            self.show_error(exc)

    def update_filter_controls(self, _event=None) -> None:
        filter_name = self.filter_field_var.get()
        values = ()
        state = "disabled"
        if filter_name == "Gender":
            values = ("Male", "Female", "Other")
            state = "readonly"
        elif filter_name == "Course":
            state = "normal"
        self.filter_value_combo.configure(values=values, state=state)
        if state == "disabled":
            self.filter_value_var.set("")
        elif values:
            self.filter_value_var.set(values[0])
        else:
            self.filter_value_var.set("")

    def backup_database(self) -> None:

        try:
            path = self.service.backup_database()
            messagebox.showinfo("Backup Created", f"Saved as:\n{path}", parent=self.root)
            self.set_status(f"Backup created: {path.name}")
        except StudentManagementError as exc:
            self.show_error(exc)

    def restore_backup(self) -> None:

        backups = self.service.available_backups()
        if not backups:
            messagebox.showinfo("Restore Backup", "No backups are available.", parent=self.root)
            return
        selected = choose_backup(self.root, backups)
        if not selected:
            return
        confirmed = messagebox.askyesno(
            "Confirm Restore",
            "Restore this backup? The current database will be backed up first.",
            parent=self.root,
        )
        if not confirmed:
            return
        self._run_action(
            lambda: self.service.restore_backup(selected),
            f"Backup {selected.name} restored.",
        )

    def export_json(self) -> None:

        self._export("json")

    def export_csv(self) -> None:

        self._export("csv")

    def _export(self, file_type: str) -> None:
        extension = f".{file_type}"
        target = filedialog.asksaveasfilename(
            parent=self.root,
            title=f"Export Students to {file_type.upper()}",
            defaultextension=extension,
            filetypes=[(f"{file_type.upper()} files", f"*{extension}")],
        )
        if not target:
            return
        try:
            path = (
                self.service.export_json(Path(target))
                if file_type == "json"
                else self.service.export_csv(Path(target))
            )
            messagebox.showinfo("Export Complete", f"Saved to:\n{path}", parent=self.root)
            self.set_status(f"Students exported to {path.name}.")
        except StudentManagementError as exc:
            self.show_error(exc)

    def import_data(self) -> None:

        source = filedialog.askopenfilename(
            parent=self.root,
            title="Import Students",
            filetypes=[("CSV or JSON", "*.csv *.json"), ("All files", "*.*")],
        )
        if not source:
            return
        try:
            path = Path(source)
            if path.suffix.lower() == ".json":
                imported, skipped = self.service.import_json(path)
            elif path.suffix.lower() == ".csv":
                imported, skipped = self.service.import_csv(path)
            else:
                raise ValueError("Choose a CSV or JSON file.")
            self.refresh_students(message=f"Imported {imported}; skipped {skipped} record(s).")
            messagebox.showinfo(
                "Import Complete",
                f"Imported: {imported}\nSkipped: {skipped}",
                parent=self.root,
            )
        except (StudentManagementError, ValueError) as exc:
            self.show_error(exc)

    def _run_action(self, action, success_message: str) -> None:
        try:
            action()
            self.refresh_students(message=success_message)
        except StudentManagementError as exc:
            self.show_error(exc)
