
from __future__ import annotations

import logging
from pathlib import Path

from config import LOGIN_ATTEMPTS
from exceptions import StudentManagementError, ValidationException
from services import AuthenticationService, StudentService
from storage import StorageManager
from utils import (
    ask_choice,
    ask_password,
    ask_yes_no,
    collect_student_data,
    collect_student_updates,
    configure_logging,
    display_student_details,
    display_students,
    pause,
    print_error,
    print_header,
    print_info,
    print_success,
)

LOGGER = logging.getLogger(__name__)


class StudentManagementApp:


    def __init__(self) -> None:
        self.service = StudentService(StorageManager())

    def run(self) -> None:

        if not self._login():
            print_error("Maximum login attempts reached. Access denied.")
            return
        while True:
            self._show_main_menu()
            choice = ask_choice(
                "Select an option: ",
                {"1", "2", "3", "4", "5", "6", "7", "8", "9", "10"},
            )
            actions = {
                "1": self._add_student,
                "2": self._student_data_menu,
                "3": self._search_student,
                "4": self._update_student,
                "5": self._delete_restore_menu,
                "6": self._sort_students,
                "7": self._filter_students,
                "8": self._backup_database,
                "9": self._restore_backup,
            }
            if choice == "10":
                print_success("Goodbye.")
                break
            self._execute(actions[choice])

    def _login(self) -> bool:
        print_header("ADMIN LOGIN")
        for attempt in range(1, LOGIN_ATTEMPTS + 1):
            username = input("Username: ").strip()
            password = ask_password()
            try:
                if AuthenticationService.authenticate(username, password):
                    print_success("Login successful.")
                    return True
                print_error("Invalid username or password.")
            except ValidationException as exc:
                LOGGER.info("Login Failed: password format invalid")
                print_error(str(exc))
            remaining = LOGIN_ATTEMPTS - attempt
            if remaining:
                print_info(f"Attempts remaining: {remaining}")
        return False

    @staticmethod
    def _show_main_menu() -> None:
        print(
            "\n========== STUDENT MANAGEMENT ==========\n"
            "1. Add Student\n"
            "2. View Students\n"
            "3. Search Student\n"
            "4. Update Student\n"
            "5. Delete Student\n"
            "6. Sort Students\n"
            "7. Filter Students\n"
            "8. Backup Database\n"
            "9. Restore Backup\n"
            "10. Exit\n"
            "========================================"
        )

    @staticmethod
    def _execute(action) -> None:
        try:
            action()
        except StudentManagementError as exc:
            print_error(str(exc))
        except ValueError as exc:
            print_error(f"Invalid value: {exc}")
        except KeyboardInterrupt:
            print_error("Operation cancelled.")
        except Exception as exc:
            LOGGER.exception("Unhandled Exception")
            print_error(f"Unexpected error: {exc}")
        finally:
            pause()

    def _add_student(self) -> None:
        print_header("ADD STUDENT")
        student = self.service.add_student(collect_student_data())
        print_success(f"Student added with ID {student.student_id}.")

    def _student_data_menu(self) -> None:
        print_header("STUDENT DATA")
        print(
            "1. View all students\n2. View student details\n"
            "3. Export JSON\n4. Import JSON\n"
            "5. Export CSV\n6. Import CSV"
        )
        choice = ask_choice("Select: ", set("123456"))
        if choice == "1":
            display_students(self.service.list_students())
        elif choice == "2":
            selected = self.service.get_student(input("Student ID: "))
            display_student_details(selected)
        elif choice == "3":
            print_success(f"Exported to {self.service.export_json()}")
        elif choice == "4":
            json_path = Path(input("JSON path: ").strip())
            imported, skipped = self.service.import_json(json_path)
            print_success(f"Imported {imported}; skipped {skipped}.")
        elif choice == "5":
            print_success(f"Exported to {self.service.export_csv()}")
        else:
            csv_path = Path(input("CSV path: ").strip())
            imported, skipped = self.service.import_csv(csv_path)
            print_success(f"Imported {imported}; skipped {skipped}.")

    def _search_student(self) -> None:
        print_header("SEARCH STUDENT")
        print("1. Student ID\n2. Name\n3. Email\n4. Phone Number\n5. Course")
        search_fields = {
            "1": "id",
            "2": "name",
            "3": "email",
            "4": "phone",
            "5": "course",
        }
        field = search_fields[ask_choice("Search by: ", set("12345"))]
        results = self.service.search_students(field, input("Search text: "))
        display_students(results)
        if results and ask_yes_no("View full details for one result?"):
            display_student_details(self.service.get_student(input("Student ID: ")))

    def _update_student(self) -> None:
        print_header("UPDATE STUDENT")
        student = self.service.get_student(input("Student ID: "))
        display_student_details(student)
        print_info("Press Enter to keep the current value.")
        updates = collect_student_updates(student)
        if not updates:
            print_info("No changes entered.")
            return
        updated = self.service.update_student(student.student_id, updates)
        print_success(f"Student {updated.student_id} updated.")

    def _delete_restore_menu(self) -> None:
        print_header("DELETE / RESTORE")
        print(
            "1. Delete student\n"
            "2. Restore deleted student\n"
            "3. Undo last delete"
        )
        choice = ask_choice("Select: ", set("123"))
        if choice == "1":
            student_id = input("Student ID: ")
            if ask_yes_no("Mark this student as inactive?"):
                student = self.service.delete_student(student_id)
                print_success(
                    f"Student {student.student_id} deleted (set inactive)."
                )
        elif choice == "2":
            student = self.service.restore_student(input("Student ID: "))
            print_success(f"Student {student.student_id} restored.")
        else:
            student = self.service.undo_last_delete()
            print_success(f"Deletion undone for {student.student_id}.")

    def _sort_students(self) -> None:
        print_header("SORT STUDENTS")
        print("1. Name\n2. Admission Date\n3. Course\n4. Student ID")
        sort_fields = {
            "1": "name",
            "2": "admission_date",
            "3": "course",
            "4": "student_id",
        }
        field = sort_fields[ask_choice("Sort by: ", set("1234"))]
        order = ask_choice("1. Ascending  2. Descending: ", {"1", "2"})
        descending = order == "2"
        display_students(self.service.sort_students(field, descending))

    def _filter_students(self) -> None:
        print_header("FILTER STUDENTS")
        print("1. Course\n2. Gender\n3. Active Students\n4. Inactive Students")
        choice = ask_choice("Filter by: ", set("1234"))
        if choice == "1":
            results = self.service.filter_students("course", input("Course: "))
        elif choice == "2":
            results = self.service.filter_students("gender", input("Gender: "))
        else:
            results = self.service.filter_students(
                "status", "Active" if choice == "3" else "Inactive"
            )
        display_students(results)

    def _backup_database(self) -> None:
        path = self.service.backup_database()
        print_success(f"Backup created: {path}")

    def _restore_backup(self) -> None:
        backups = self.service.available_backups()
        if not backups:
            print_info("No backups are available.")
            return
        print_header("AVAILABLE BACKUPS")
        for index, backup in enumerate(backups, start=1):
            print(f"{index}. {backup.name}")
        selection = input("Backup number (Enter for latest): ").strip()
        index = 0 if not selection else int(selection) - 1
        if index < 0 or index >= len(backups):
            raise ValidationException("Invalid backup number.")
        if ask_yes_no("Restore this backup? Current data will be backed up first"):
            self.service.restore_backup(backups[index])
            print_success("Backup restored successfully.")


def main() -> None:

    configure_logging()
    try:
        StudentManagementApp().run()
    except KeyboardInterrupt:
        print_error("\nApplication closed by user.")
    except EOFError:
        LOGGER.exception("EOFError")
        print_error("Input stream ended unexpectedly.")
    except Exception as exc:
        LOGGER.exception("Unhandled Exception")
        print_error(f"Application error: {exc}")


if __name__ == "__main__":
    main()
