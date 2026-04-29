"""
Application entry point.
Run with:  python -m app.main
"""

from app.utils.db import initialize_database
from app.views.login import LoginView


def main():
    initialize_database()
    app = LoginView()
    app.mainloop()


if __name__ == "__main__":
    main()
