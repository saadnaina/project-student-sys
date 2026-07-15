
from __future__ import annotations

import logging
import tkinter as tk
from tkinter import messagebox

from gui import StudentManagementGUI
from gui_login import AdminLoginWindow
from utils import configure_logging

LOGGER = logging.getLogger(__name__)


def main() -> None:

    configure_logging()
    try:
        if not AdminLoginWindow.authenticate():
            return
        root = tk.Tk()
        StudentManagementGUI(root)
        root.mainloop()
    except KeyboardInterrupt:
        LOGGER.info("Application closed by user")
    except Exception as exc:  # Final safety net for unexpected GUI failures.
        LOGGER.exception("Unhandled Exception")
        try:
            messagebox.showerror("Application Error", str(exc))
        except tk.TclError:
            pass


if __name__ == "__main__":
    main()
