# Student Management System — Tkinter Edition

A modular **Core Python + Tkinter desktop application** demonstrating OOP, Pickle persistence, regex validation, exception handling, searching, sorting, filtering, backups, logging, and CSV/JSON import/export.

## Admin Login

- Username: `admin`
- Password: `Admin@123`
- Maximum attempts: 3

The password format is validated with regex and the configured password is compared using a SHA-256 hash.

## Project Structure

```text
student_management_system/
├── main.py                 # Tkinter launcher
├── gui.py                  # Main desktop layout
├── gui_actions.py          # GUI event handlers
├── gui_dialogs.py          # Add/update/details dialogs
├── gui_login.py            # Admin login window
├── gui_styles.py           # Shared UI theme
├── gui_table.py            # Table and pagination helpers
├── console_app.py          # Optional console version
├── models.py
├── services.py
├── validation.py
├── storage.py
├── exceptions.py
├── utils.py
├── config.py
├── database/
│   └── students.pkl
├── logs/
│   └── application.log
├── backups/
├── exports/
└── README.md
```

## Run the Tkinter Application

1. Install Python 3.10 or newer.
2. Extract the project ZIP.
3. Open a terminal inside the project folder.
4. Run:

```bash
python main.py
```

Tkinter is included with standard Windows and macOS Python installations. On some Linux systems, install the OS package named `python3-tk` first.

## Optional Console Version

```bash
python console_app.py
```

## Desktop Features

- Three-attempt administrator login
- Dashboard with a paginated student table
- Add, view, update, soft-delete, restore, and undo-delete actions
- Auto-generated IDs such as `STU0001`
- Search by ID, partial name, email, phone, or course
- Case-insensitive partial search
- Sort by name, admission date, course, or student ID
- Ascending and descending order
- Filter by course, gender, active students, or inactive students
- Pickle persistence in `database/students.pkl`
- CSV and JSON import/export using file picker dialogs
- Timestamped backup and restore interface
- Optional student photo path selection
- Double-click a table row to view full details
- Application logging in `logs/application.log`

## Validation Rules

- Names: alphabets and spaces only
- Email: valid email structure, for example `john.doe@yahoo.com`
- Phone: exactly 10 digits
- Password: at least 8 characters with uppercase, lowercase, digit, and special character
- Dates: `YYYY-MM-DD` and not in the future
- Admission date must be later than date of birth
- Email and phone number must be unique

## Design Notes

- `Student` provides validated properties and encapsulation.
- `AuthenticationService` and `Validator` use static methods.
- `StudentService` uses composition with `StorageManager`.
- The Tkinter interface delegates operations to the service layer rather than duplicating business logic.
- Deletion is a soft delete: the status changes to `Inactive`, allowing restoration.
- No database server, external framework, or third-party Python dependency is used.
