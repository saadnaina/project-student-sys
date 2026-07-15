

from __future__ import annotations

import hashlib
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

from config import ADMIN_PASSWORD_HASH, ADMIN_USERNAME, DATE_FORMAT
from exceptions import (
    DuplicateEmailException,
    DuplicatePhoneException,
    EmptyDatabaseException,
    StudentNotFoundException,
    ValidationException,
)
from models import Student
from storage import StorageManager
from validation import Validator

LOGGER = logging.getLogger(__name__)


class AuthenticationService:


    @staticmethod
    def authenticate(username: str, password: str) -> bool:

        Validator.validate_password(password)
        password_hash = hashlib.sha256(password.encode("utf-8")).hexdigest()
        authenticated = username.strip() == ADMIN_USERNAME and (
            password_hash == ADMIN_PASSWORD_HASH
        )
        LOGGER.info("Login Success" if authenticated else "Login Failed")
        return authenticated


class StudentService:


    SEARCH_FIELDS = {"id", "name", "email", "phone", "course"}
    SORT_FIELDS = {"name", "admission_date", "course", "student_id"}

    def __init__(self, storage: StorageManager) -> None:
        self._storage = storage
        self._last_deleted_id: str | None = None

    def _students(self, require_data: bool = False) -> list[Student]:
        students = self._storage.load_students()
        if require_data and not students:
            raise EmptyDatabaseException("No students are available.")
        return students

    @staticmethod
    def _find_index(students: list[Student], student_id: str) -> int:
        normalized = student_id.strip().upper()
        for index, student in enumerate(students):
            if student.student_id == normalized:
                return index
        raise StudentNotFoundException(f"Student {normalized} was not found.")

    @staticmethod
    def _ensure_unique(
        students: list[Student],
        email: str,
        phone_number: str,
        excluding_id: str | None = None,
    ) -> None:
        normalized_email = email.lower()
        for student in students:
            if excluding_id and student.student_id == excluding_id:
                continue
            if student.email.lower() == normalized_email:
                raise DuplicateEmailException("That email address already exists.")
            if student.phone_number == phone_number:
                raise DuplicatePhoneException("That phone number already exists.")

    def add_student(self, data: dict[str, str]) -> Student:

        students = self._students()
        candidate = Student(**data)
        self._ensure_unique(students, candidate.email, candidate.phone_number)
        candidate.student_id = Student.generate_id(students)
        students.append(candidate)
        self._storage.save_students(students)
        LOGGER.info("Student Added: %s", candidate.student_id)
        return candidate

    def list_students(self, include_inactive: bool = True) -> list[Student]:

        students = self._students(require_data=True)
        if include_inactive:
            return students
        return [student for student in students if student.status == "Active"]

    def get_student(self, student_id: str) -> Student:

        students = self._students(require_data=True)
        return students[self._find_index(students, student_id)]

    def search_students(self, field: str, query: str) -> list[Student]:

        normalized_field = field.strip().lower()
        if normalized_field not in self.SEARCH_FIELDS:
            raise ValidationException("Unsupported search field.")
        needle = query.strip().lower()
        if not needle:
            raise ValidationException("Search text cannot be empty.")
        students = self._students(require_data=True)

        def value_for(student: Student) -> str:
            values = {
                "id": student.student_id,
                "name": student.full_name,
                "email": student.email,
                "phone": student.phone_number,
                "course": student.course,
            }
            return values[normalized_field]

        return [
            student for student in students if needle in value_for(student).lower()
        ]

    def update_student(self, student_id: str, updates: dict[str, str]) -> Student:

        students = self._students(require_data=True)
        index = self._find_index(students, student_id)
        original = students[index]
        merged = original.to_dict()
        merged.update(updates)
        updated = Student.from_dict(merged)
        self._ensure_unique(
            students,
            updated.email,
            updated.phone_number,
            excluding_id=original.student_id,
        )
        students[index] = updated
        self._storage.save_students(students)
        LOGGER.info("Student Updated: %s", updated.student_id)
        return updated

    def delete_student(self, student_id: str) -> Student:

        students = self._students(require_data=True)
        index = self._find_index(students, student_id)
        student = students[index]
        if student.status == "Inactive":
            raise ValidationException("Student is already inactive.")
        student.mark_inactive()
        self._last_deleted_id = student.student_id
        self._storage.save_students(students)
        LOGGER.info("Student Deleted: %s", student.student_id)
        return student

    def restore_student(self, student_id: str) -> Student:
        students = self._students(require_data=True)
        index = self._find_index(students, student_id)
        student = students[index]
        if student.status == "Active":
            raise ValidationException("Student is already active.")
        student.restore()
        self._storage.save_students(students)
        LOGGER.info("Student Restored: %s", student.student_id)
        return student

    def undo_last_delete(self) -> Student:

        if not self._last_deleted_id:
            raise ValidationException("There is no deletion to undo in this session.")
        student = self.restore_student(self._last_deleted_id)
        self._last_deleted_id = None
        LOGGER.info("Last Delete Undone: %s", student.student_id)
        return student

    def sort_students(self, field: str, descending: bool = False) -> list[Student]:

        normalized = field.strip().lower()
        if normalized not in self.SORT_FIELDS:
            raise ValidationException("Unsupported sort field.")
        students = self._students(require_data=True)
        key_functions = {
            "name": lambda item: item.full_name.lower(),
            "admission_date": lambda item: datetime.strptime(
                item.admission_date, DATE_FORMAT
            ),
            "course": lambda item: item.course.lower(),
            "student_id": lambda item: item.student_id,
        }
        return sorted(students, key=key_functions[normalized], reverse=descending)

    def filter_students(self, filter_type: str, value: str = "") -> list[Student]:

        normalized = filter_type.strip().lower()
        students = self._students(require_data=True)
        if normalized == "course":
            course = value.strip().lower()
            return [item for item in students if item.course.lower() == course]
        if normalized == "gender":
            gender = Validator.validate_gender(value)
            return [item for item in students if item.gender == gender]
        if normalized == "status":
            status = Validator.validate_status(value)
            return [item for item in students if item.status == status]
        raise ValidationException("Unsupported filter type.")

    def backup_database(self) -> Path:
        """Create and log a database backup."""
        path = self._storage.create_backup()
        LOGGER.info("Database Backup Created: %s", path.name)
        return path

    def restore_backup(self, backup_file: Path) -> None:
        """Restore a database backup."""
        self._storage.restore_backup(backup_file)
        LOGGER.info("Database Backup Restored: %s", Path(backup_file).name)

    def available_backups(self) -> list[Path]:

        return self._storage.list_backups()

    def export_json(self, path: Path | None = None) -> Path:

        path = self._storage.export_json(self._students(), path)
        LOGGER.info("Students Exported to JSON: %s", path)
        return path

    def export_csv(self, path: Path | None = None) -> Path:

        path = self._storage.export_csv(self._students(), path)
        LOGGER.info("Students Exported to CSV: %s", path)
        return path

    def _import_records(self, records: list[dict[str, Any]]) -> tuple[int, int]:
        students = self._students()
        imported = 0
        skipped = 0
        for record in records:
            try:
                record = dict(record)
                record.pop("student_id", None)
                candidate = Student.from_dict(record)
                self._ensure_unique(students, candidate.email, candidate.phone_number)
                candidate.student_id = Student.generate_id(students)
                students.append(candidate)
                imported += 1
            except (KeyError, ValueError, ValidationException,
                    DuplicateEmailException, DuplicatePhoneException):
                skipped += 1
        self._storage.save_students(students)
        LOGGER.info("Students Imported: %s; Skipped: %s", imported, skipped)
        return imported, skipped

    def import_json(self, path: Path) -> tuple[int, int]:

        return self._import_records(self._storage.read_json(path))

    def import_csv(self, path: Path) -> tuple[int, int]:

        return self._import_records(self._storage.read_csv(path))
