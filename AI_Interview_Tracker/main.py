"""
main.py
-------
Entry point for the AI Interview Tracker console application.

Run with:
    python main.py
"""

from storage import ensure_data_files_exist
from menu import Menu


def main():
    # Make sure the data/ folder and all required JSON files exist
    # before anything else tries to read or write them.
    ensure_data_files_exist()

    app = Menu()
    try:
        app.run()
    except KeyboardInterrupt:
        print("\n\nApplication interrupted. Goodbye!")
    except Exception as error:
        # Top-level safety net so the whole program never crashes with
        # an ugly traceback in front of the user.
        print(f"\n[Fatal Error] An unexpected error occurred: {error}")


if __name__ == "__main__":
    main()
