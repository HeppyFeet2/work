import sys
import os
from PyQt5.QtWidgets import QApplication
from windows.auth_window import AuthWindow


def main():
    app = QApplication(sys.argv)

    # Создаем и показываем окно авторизации
    auth_window = AuthWindow()
    auth_window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()