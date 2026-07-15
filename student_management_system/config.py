

from __future__ import annotations

import hashlib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"
LOG_DIR = BASE_DIR / "logs"
BACKUP_DIR = BASE_DIR / "backups"
EXPORT_DIR = BASE_DIR / "exports"

DATABASE_FILE = DATABASE_DIR / "students.pkl"
LOG_FILE = LOG_DIR / "application.log"

DATE_FORMAT = "%Y-%m-%d"
STUDENT_ID_PREFIX = "STU"
STUDENT_ID_WIDTH = 4
PAGE_SIZE = 5
LOGIN_ATTEMPTS = 3

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD_HASH = hashlib.sha256("Admin@123".encode("utf-8")).hexdigest()

VALID_GENDERS = ("Male", "Female", "Other")
VALID_STATUSES = ("Active", "Inactive")


def ensure_directories() -> None:
    for directory in (DATABASE_DIR, LOG_DIR, BACKUP_DIR, EXPORT_DIR):
        directory.mkdir(parents=True, exist_ok=True)
