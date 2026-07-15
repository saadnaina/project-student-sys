
from __future__ import annotations

from typing import Any

from config import STUDENT_ID_PREFIX, STUDENT_ID_WIDTH
from validation import Validator


class Student:


    def __init__(
        self,
        first_name: str,
        last_name: str,
        email: str,
        phone_number: str,
        date_of_birth: str,
        gender: str,
        course: str,
        address: str,
        admission_date: str,
        status: str = "Active",
        student_id: str | None = None,
        photo_path: str = "",
    ) -> None:
        self._student_id = student_id or ""
        self.first_name = first_name
        self.last_name = last_name
        self.email = email
        self.phone_number = phone_number
        self.date_of_birth = date_of_birth
        self.gender = gender
        self.course = course
        self.address = address
        self.admission_date = admission_date
        self.status = status
        self.photo_path = photo_path
        Validator.validate_date_order(self.date_of_birth, self.admission_date)

    @property
    def student_id(self) -> str:
        return self._student_id

    @student_id.setter
    def student_id(self, value: str) -> None:
        cleaned = value.strip().upper()
        if not cleaned:
            raise ValueError("Student ID cannot be empty.")
        self._student_id = cleaned

    @property
    def first_name(self) -> str:
        return self._first_name

    @first_name.setter
    def first_name(self, value: str) -> None:
        self._first_name = Validator.validate_name(value, "First name")

    @property
    def last_name(self) -> str:
        return self._last_name

    @last_name.setter
    def last_name(self, value: str) -> None:
        self._last_name = Validator.validate_name(value, "Last name")

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        self._email = Validator.validate_email(value)

    @property
    def phone_number(self) -> str:
        return self._phone_number

    @phone_number.setter
    def phone_number(self, value: str) -> None:
        self._phone_number = Validator.validate_phone(value)

    @property
    def date_of_birth(self) -> str:
        return self._date_of_birth

    @date_of_birth.setter
    def date_of_birth(self, value: str) -> None:
        self._date_of_birth = Validator.validate_date(value, "Date of birth")

    @property
    def gender(self) -> str:
        return self._gender

    @gender.setter
    def gender(self, value: str) -> None:
        self._gender = Validator.validate_gender(value)

    @property
    def course(self) -> str:
        return self._course

    @course.setter
    def course(self, value: str) -> None:
        self._course = Validator.validate_non_empty(value, "Course")

    @property
    def address(self) -> str:
        return self._address

    @address.setter
    def address(self, value: str) -> None:
        self._address = Validator.validate_non_empty(value, "Address")

    @property
    def admission_date(self) -> str:
        return self._admission_date

    @admission_date.setter
    def admission_date(self, value: str) -> None:
        self._admission_date = Validator.validate_date(value, "Admission date")

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str) -> None:
        self._status = Validator.validate_status(value)

    @property
    def photo_path(self) -> str:
        return self._photo_path

    @photo_path.setter
    def photo_path(self, value: str) -> None:
        self._photo_path = value.strip()

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"

    def mark_inactive(self) -> None:

        self.status = "Inactive"

    def restore(self) -> None:

        self.status = "Active"

    def to_dict(self) -> dict[str, str]:

        return {
            "student_id": self.student_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "email": self.email,
            "phone_number": self.phone_number,
            "date_of_birth": self.date_of_birth,
            "gender": self.gender,
            "course": self.course,
            "address": self.address,
            "admission_date": self.admission_date,
            "status": self.status,
            "photo_path": self.photo_path,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Student":

        return cls(
            student_id=str(data.get("student_id", "")) or None,
            first_name=str(data["first_name"]),
            last_name=str(data["last_name"]),
            email=str(data["email"]),
            phone_number=str(data["phone_number"]),
            date_of_birth=str(data["date_of_birth"]),
            gender=str(data["gender"]),
            course=str(data["course"]),
            address=str(data["address"]),
            admission_date=str(data["admission_date"]),
            status=str(data.get("status", "Active")),
            photo_path=str(data.get("photo_path", "")),
        )

    @classmethod
    def generate_id(cls, students: list["Student"]) -> str:

        highest = 0
        for student in students:
            identifier = student.student_id.upper()
            if identifier.startswith(STUDENT_ID_PREFIX):
                suffix = identifier[len(STUDENT_ID_PREFIX) :]
                if suffix.isdigit():
                    highest = max(highest, int(suffix))
        return f"{STUDENT_ID_PREFIX}{highest + 1:0{STUDENT_ID_WIDTH}d}"

    def __str__(self) -> str:
        return f"{self.student_id} - {self.full_name} ({self.course})"
