"""
utils.py
--------
Small, reusable helper functions shared across the whole application:
input validation, date parsing, screen clearing, printing helpers, etc.

Keeping these in one place avoids duplicating the same validation logic
in every manager module.
"""

import os
import re
from datetime import datetime

DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M"


def clear_screen():
    """Clear the terminal screen on both Windows and Unix-like systems."""
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    """Pause execution until the user presses Enter. Used between screens."""
    input("\nPress Enter to continue...")


def print_header(title):
    """Print a consistent, decorated header for each screen/menu."""
    print("\n" + "=" * 60)
    print(title.center(60))
    print("=" * 60)


def print_line():
    """Print a simple divider line."""
    print("-" * 60)


def get_non_empty_input(prompt):
    """Keep asking until the user provides a non-blank string."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty. Please try again.")


def get_optional_input(prompt):
    """Accept input that is allowed to be blank (e.g. optional notes)."""
    return input(prompt).strip()


def get_valid_email(prompt):
    """Keep asking until the user enters a syntactically valid email."""
    pattern = r"^[\w\.\-]+@[\w\-]+\.[\w\.\-]+$"
    while True:
        email = input(prompt).strip()
        if re.match(pattern, email):
            return email
        print("Invalid email format. Example: name@example.com")


def get_valid_date(prompt, allow_blank=False):
    """
    Keep asking until the user enters a date in YYYY-MM-DD format.
    If allow_blank=True, an empty string is accepted and returned as "".
    """
    while True:
        value = input(prompt).strip()
        if allow_blank and value == "":
            return ""
        try:
            datetime.strptime(value, DATE_FORMAT)
            return value
        except ValueError:
            print("Invalid date. Please use the format YYYY-MM-DD (e.g. 2026-07-10).")


def get_valid_time(prompt, allow_blank=False):
    """Keep asking until the user enters a time in HH:MM (24-hour) format."""
    while True:
        value = input(prompt).strip()
        if allow_blank and value == "":
            return ""
        try:
            datetime.strptime(value, TIME_FORMAT)
            return value
        except ValueError:
            print("Invalid time. Please use the format HH:MM (e.g. 14:30).")


def get_valid_int(prompt, min_value=None, max_value=None):
    """Keep asking until the user enters an integer within an optional range."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
            if min_value is not None and value < min_value:
                print(f"Value must be at least {min_value}.")
                continue
            if max_value is not None and value > max_value:
                print(f"Value must be at most {max_value}.")
                continue
            return value
        except ValueError:
            print("Please enter a valid whole number.")


def get_valid_float(prompt, min_value=None):
    """Keep asking until the user enters a valid decimal number (e.g. package/CTC)."""
    while True:
        raw = input(prompt).strip()
        try:
            value = float(raw)
            if min_value is not None and value < min_value:
                print(f"Value must be at least {min_value}.")
                continue
            return value
        except ValueError:
            print("Please enter a valid number.")


def get_choice_from_list(prompt, options):
    """
    Display a numbered list of options and keep asking until the user
    picks a valid number. Returns the chosen option string.
    """
    print(prompt)
    for index, option in enumerate(options, start=1):
        print(f"  {index}. {option}")
    while True:
        raw = input("Enter choice number: ").strip()
        try:
            choice = int(raw)
            if 1 <= choice <= len(options):
                return options[choice - 1]
        except ValueError:
            pass
        print(f"Invalid choice. Please enter a number between 1 and {len(options)}.")


def get_yes_no(prompt):
    """Keep asking until the user answers y/n. Returns True for yes, False for no."""
    while True:
        value = input(prompt + " (y/n): ").strip().lower()
        if value in ("y", "yes"):
            return True
        if value in ("n", "no"):
            return False
        print("Please answer with 'y' or 'n'.")


def timestamp_now():
    """Return the current date and time as a formatted string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
