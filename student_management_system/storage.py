
from __future__ import annotations

import csv
import json
import pickle
import shutil
from datetime import datetime
from pathlib import Path
from typing import Any

from config import BACKUP_DIR, DATABASE_FILE, EXPORT_DIR, ensure_directories
from exceptions import StorageException
from models import Student


class StorageManager:


    def __init__(self, database_file: Path = DATABASE_FILE) -> None:
        self.database_file = Path(database_file)
        ensure_directories()
        self._create_database_if_missing()

    def _create_database_if_missing(self) -> None:

        if not self.database_file.exists():
            self.database_file.parent.mkdir(parents=True, exist_ok=True)
            self.save_students([])

    def load_students(self) -> list[Student]:

        try:
            with self.database_file.open("rb") as file:
                data = pickle.load(file)
        except FileNotFoundError:
            self._create_database_if_missing()
            return []
        except EOFError as exc:
            raise StorageException("The database file is empty or incomplete.") from exc
        except (pickle.PickleError, AttributeError, ImportError) as exc:
            raise StorageException(
                "The database contains invalid pickle data."
            ) from exc
        except OSError as exc:
            raise StorageException(f"Unable to read database: {exc}") from exc

        if not isinstance(data, list) or not all(
            isinstance(item, Student) for item in data
        ):
            raise StorageException("Database format is invalid.")
        return data

    def save_students(self, students: list[Student]) -> None:

        temporary_file = self.database_file.with_suffix(".tmp")
        try:
            with temporary_file.open("wb") as file:
                pickle.dump(students, file, protocol=pickle.HIGHEST_PROTOCOL)
            temporary_file.replace(self.database_file)
        except (pickle.PickleError, OSError) as exc:
            temporary_file.unlink(missing_ok=True)
            raise StorageException(f"Unable to save database: {exc}") from exc

    def create_backup(self) -> Path:

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        backup_file = BACKUP_DIR / f"students_backup_{timestamp}.pkl"
        try:
            shutil.copy2(self.database_file, backup_file)
        except OSError as exc:
            raise StorageException(f"Backup failed: {exc}") from exc
        return backup_file

    def list_backups(self) -> list[Path]:

        return sorted(BACKUP_DIR.glob("students_backup_*.pkl"), reverse=True)

    def restore_backup(self, backup_file: Path) -> None:

        backup_file = Path(backup_file)
        if not backup_file.exists():
            raise StorageException("Selected backup file does not exist.")
        try:
            with backup_file.open("rb") as file:
                data = pickle.load(file)
        except (OSError, EOFError, pickle.PickleError) as exc:
            raise StorageException("Selected backup is invalid or unreadable.") from exc
        if not isinstance(data, list) or not all(
            isinstance(item, Student) for item in data
        ):
            raise StorageException("Selected backup has an invalid format.")
        self.create_backup()
        self.save_students(data)

    def export_json(self, students: list[Student], path: Path | None = None) -> Path:

        target = path or EXPORT_DIR / "students.json"
        try:
            with Path(target).open("w", encoding="utf-8") as file:
                json.dump([item.to_dict() for item in students], file, indent=4)
        except OSError as exc:
            raise StorageException(f"JSON export failed: {exc}") from exc
        return Path(target)

    def read_json(self, path: Path) -> list[dict[str, Any]]:

        try:
            with Path(path).open("r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError) as exc:
            raise StorageException(f"JSON import failed: {exc}") from exc
        if not isinstance(data, list) or not all(
            isinstance(item, dict) for item in data
        ):
            raise StorageException("JSON must contain a list of student objects.")
        return data

    def export_csv(self, students: list[Student], path: Path | None = None) -> Path:

        target = path or EXPORT_DIR / "students.csv"
        rows = [student.to_dict() for student in students]
        fieldnames = [
            "student_id",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "date_of_birth",
            "gender",
            "course",
            "address",
            "admission_date",
            "status",
            "photo_path",
        ]
        try:
            with Path(target).open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(rows)
        except OSError as exc:
            raise StorageException(f"CSV export failed: {exc}") from exc
        return Path(target)

    def read_csv(self, path: Path) -> list[dict[str, str]]:

        try:
            with Path(path).open("r", newline="", encoding="utf-8") as file:
                return list(csv.DictReader(file))
        except OSError as exc:
            raise StorageException(f"CSV import failed: {exc}") from exc
