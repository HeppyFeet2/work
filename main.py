import sys
import os
from PyQt5.QtWidgets import QApplication
from windows.auth_window import AuthWindow


class Application:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.current_window = None

    def run(self):
        self.show_auth_window()
        sys.exit(self.app.exec_())

    def show_auth_window(self):
        if self.current_window:
            self.current_window.close()
        self.current_window = AuthWindow(self)
        self.current_window.show()

    def show_role_window(self, window_class, db, user_data=None):
        if self.current_window:
            self.current_window.close()
            print("DEBUG: Previous window closed")

        if user_data is not None:
            self.current_window = window_class(db, self, user_data)
            print(f"DEBUG: New window created with user data: {user_data}")
        else:
            self.current_window = window_class(db, self)
            print("DEBUG: New window created without user data")

        self.current_window.show()
        print("DEBUG: New window shown")

def main():
    application = Application()
    application.run()


if __name__ == "__main__":
    main()