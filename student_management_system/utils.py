

from __future__ import annotations

import logging
from getpass import getpass
from logging.handlers import RotatingFileHandler
from typing import Callable, TypeVar

from config import LOG_FILE, PAGE_SIZE, VALID_GENDERS, ensure_directories
from exceptions import ValidationException
from models import Student
from validation import Validator

T = TypeVar("T")


class Colors:

    HEADER = "\033[95m"
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    RESET = "\033[0m"


def configure_logging() -> None:

    ensure_directories()
    handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    )
    logging.basicConfig(level=logging.INFO, handlers=[handler])


def print_success(message: str) -> None:
    print(f"{Colors.GREEN}{message}{Colors.RESET}")


def print_error(message: str) -> None:
    print(f"{Colors.RED}{message}{Colors.RESET}")


def print_info(message: str) -> None:
    print(f"{Colors.BLUE}{message}{Colors.RESET}")


def print_header(title: str) -> None:
    border = "=" * max(44, len(title) + 8)
    print(
        f"\n{Colors.HEADER}{border}\n"
        f"{title.center(len(border))}\n{border}{Colors.RESET}"
    )


def ask_validated(
    prompt: str,
    validator: Callable[[str], T],
    allow_blank: bool = False,
) -> T | str:

    while True:
        value = input(prompt).strip()
        if allow_blank and not value:
            return ""
        try:
            return validator(value)
        except ValidationException as exc:
            print_error(str(exc))


def ask_password(prompt: str = "Password: ") -> str:

    return getpass(prompt)


def ask_choice(prompt: str, valid_choices: set[str]) -> str:

    while True:
        choice = input(prompt).strip()
        if choice in valid_choices:
            return choice
        print_error(f"Invalid option. Choose: {', '.join(sorted(valid_choices))}")


def ask_yes_no(prompt: str) -> bool:

    while True:
        answer = input(f"{prompt} (y/n): ").strip().lower()
        if answer in {"y", "yes"}:
            return True
        if answer in {"n", "no"}:
            return False
        print_error("Enter y or n.")


def pause() -> None:
    input("\nPress Enter to continue...")


def _shorten(value: str, width: int) -> str:
    return value if len(value) <= width else f"{value[: width - 3]}..."


def display_students(students: list[Student], page_size: int = PAGE_SIZE) -> None:

    if not students:
        print_info("No matching students found.")
        return

    for start in range(0, len(students), page_size):
        page = students[start : start + page_size]
        current = start // page_size + 1
        total = (len(students) + page_size - 1) // page_size
        print(f"\nPage {current}/{total} | Records: {len(students)}")
        print("-" * 98)
        print(
            f"{'ID':<10}{'Name':<24}{'Email':<28}{'Phone':<13}"
            f"{'Course':<15}{'Status':<8}"
        )
        print("-" * 98)
        for student in page:
            print(
                f"{student.student_id:<10}"
                f"{_shorten(student.full_name, 22):<24}"
                f"{_shorten(student.email, 26):<28}"
                f"{student.phone_number:<13}"
                f"{_shorten(student.course, 13):<15}"
                f"{student.status:<8}"
            )
        print("-" * 98)
        if current < total:
            action = input("Enter for next page or q to stop: ").strip().lower()
            if action == "q":
                break


def display_student_details(student: Student) -> None:

    print_header("STUDENT DETAILS")
    labels = {
        "Student ID": student.student_id,
        "First Name": student.first_name,
        "Last Name": student.last_name,
        "Email": student.email,
        "Phone Number": student.phone_number,
        "Date of Birth": student.date_of_birth,
        "Gender": student.gender,
        "Course": student.course,
        "Address": student.address,
        "Admission Date": student.admission_date,
        "Status": student.status,
        "Photo Path": student.photo_path or "Not set",
    }
    for label, value in labels.items():
        print(f"{label:<18}: {value}")


def collect_student_data() -> dict[str, str]:

    first_name = ask_validated(
        "First name: ",
        lambda value: Validator.validate_name(value, "First name"),
    )
    last_name = ask_validated(
        "Last name: ",
        lambda value: Validator.validate_name(value, "Last name"),
    )
    email = ask_validated("Email: ", Validator.validate_email)
    phone = ask_validated(
        "Phone number (10 digits): ", Validator.validate_phone
    )
    birth = ask_validated(
        "Date of birth (YYYY-MM-DD): ",
        lambda value: Validator.validate_date(value, "Date of birth"),
    )
    gender = ask_validated(
        f"Gender ({'/'.join(VALID_GENDERS)}): ", Validator.validate_gender
    )
    course = ask_validated(
        "Course: ",
        lambda value: Validator.validate_non_empty(value, "Course"),
    )
    address = ask_validated(
        "Address: ",
        lambda value: Validator.validate_non_empty(value, "Address"),
    )
    admission = ask_validated(
        "Admission date (YYYY-MM-DD): ",
        lambda value: Validator.validate_date(value, "Admission date"),
    )
    photo = input("Student photo path (optional): ").strip()
    Validator.validate_date_order(str(birth), str(admission))
    return {
        "first_name": str(first_name),
        "last_name": str(last_name),
        "email": str(email),
        "phone_number": str(phone),
        "date_of_birth": str(birth),
        "gender": str(gender),
        "course": str(course),
        "address": str(address),
        "admission_date": str(admission),
        "status": "Active",
        "photo_path": photo,
    }


def collect_student_updates(student: Student) -> dict[str, str]:
    validators = {
        "first_name": (
            "First name",
            lambda value: Validator.validate_name(value, "First name"),
        ),
        "last_name": (
            "Last name",
            lambda value: Validator.validate_name(value, "Last name"),
        ),
        "email": ("Email", Validator.validate_email),
        "phone_number": ("Phone number", Validator.validate_phone),
        "date_of_birth": (
            "Date of birth",
            lambda value: Validator.validate_date(value, "Date of birth"),
        ),
        "gender": ("Gender", Validator.validate_gender),
        "course": (
            "Course",
            lambda value: Validator.validate_non_empty(value, "Course"),
        ),
        "address": (
            "Address",
            lambda value: Validator.validate_non_empty(value, "Address"),
        ),
        "admission_date": (
            "Admission date",
            lambda value: Validator.validate_date(value, "Admission date"),
        ),
        "status": ("Status", Validator.validate_status),
        "photo_path": ("Photo path", lambda value: value.strip()),
    }
    updates: dict[str, str] = {}
    for field, (label, validator) in validators.items():
        value = ask_validated(
            f"{label} [{getattr(student, field)}]: ",
            validator,
            allow_blank=True,
        )
        if value != "":
            updates[field] = str(value)
    return updates
