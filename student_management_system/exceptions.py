


class StudentManagementError(Exception):
    """Base exception for application-specific errors."""


class ValidationException(StudentManagementError):
    """Raised when user input fails validation."""


class DuplicateEmailException(StudentManagementError):
    """Raised when an email address already exists."""


class DuplicatePhoneException(StudentManagementError):
    """Raised when a phone number already exists."""


class StudentNotFoundException(StudentManagementError):
    """Raised when a requested student cannot be found."""


class EmptyDatabaseException(StudentManagementError):
    """Raised when an operation requires students but storage is empty."""


class StorageException(StudentManagementError):
    """Raised when persistent storage cannot be read or written."""


class AuthenticationException(StudentManagementError):
    """Raised when authentication cannot be completed."""
