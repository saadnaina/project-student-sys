

from __future__ import annotations

import re
from datetime import datetime

from config import DATE_FORMAT, VALID_GENDERS, VALID_STATUSES
from exceptions import ValidationException


class Validator:

    EMAIL_PATTERN = re.compile(
        r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
        r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
        r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$"
    )
    PASSWORD_PATTERN = re.compile(
        r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^\w\s]).{8,}$"
    )
    PHONE_PATTERN = re.compile(r"^\d{10}$")
    NAME_PATTERN = re.compile(r"^[A-Za-z ]+$")

    @staticmethod
    def validate_name(value: str, field_name: str = "Name") -> str:
        cleaned = value.strip()
        if not cleaned or not Validator.NAME_PATTERN.fullmatch(cleaned):
            raise ValidationException(
                f"{field_name} must contain only alphabets and spaces."
            )
        return " ".join(cleaned.split())

    @staticmethod
    def validate_email(value: str) -> str:
        """Validate and normalize an email address."""
        cleaned = value.strip().lower()
        if not Validator.EMAIL_PATTERN.fullmatch(cleaned):
            raise ValidationException("Enter a valid email address.")
        return cleaned

    @staticmethod
    def validate_phone(value: str) -> str:
        cleaned = value.strip()
        if not Validator.PHONE_PATTERN.fullmatch(cleaned):
            raise ValidationException("Phone number must contain exactly 10 digits.")
        return cleaned

    @staticmethod
    def validate_password(value: str) -> str:
        if not Validator.PASSWORD_PATTERN.fullmatch(value):
            raise ValidationException(
                "Password needs 8+ characters, uppercase, lowercase, "
                "digit, and special character."
            )
        return value

    @staticmethod
    def validate_date(
        value: str,
        field_name: str,
        allow_future: bool = False,
    ) -> str:
        cleaned = value.strip()
        try:
            parsed = datetime.strptime(cleaned, DATE_FORMAT).date()
        except ValueError as exc:
            raise ValidationException(
                f"{field_name} must use YYYY-MM-DD format."
            ) from exc
        if not allow_future and parsed > datetime.today().date():
            raise ValidationException(f"{field_name} cannot be in the future.")
        return parsed.strftime(DATE_FORMAT)

    @staticmethod
    def validate_gender(value: str) -> str:
        cleaned = value.strip().title()
        if cleaned not in VALID_GENDERS:
            raise ValidationException(
                f"Gender must be one of: {', '.join(VALID_GENDERS)}."
            )
        return cleaned

    @staticmethod
    def validate_status(value: str) -> str:
        cleaned = value.strip().title()
        if cleaned not in VALID_STATUSES:
            raise ValidationException(
                f"Status must be one of: {', '.join(VALID_STATUSES)}."
            )
        return cleaned

    @staticmethod
    def validate_non_empty(value: str, field_name: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValidationException(f"{field_name} cannot be empty.")
        return cleaned

    @staticmethod
    def validate_date_order(date_of_birth: str, admission_date: str) -> None:

        birth = datetime.strptime(date_of_birth, DATE_FORMAT).date()
        admission = datetime.strptime(admission_date, DATE_FORMAT).date()
        if admission <= birth:
            raise ValidationException(
                "Admission date must be later than date of birth."
            )
