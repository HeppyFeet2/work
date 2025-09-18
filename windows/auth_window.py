from PyQt5.QtWidgets import QMainWindow, QMessageBox, QLineEdit
from new_ui_compiled.auth_ui import Ui_AuthWindow
from database.user import User
from database.db_connector import DatabaseConnector
from windows.guest_window import GuestWindow
from windows.client_window import ClientWindow
from windows.manager_window import ManagerWindow
from windows.admin_window import AdminWindow


class AuthWindow(QMainWindow, Ui_AuthWindow):
    def __init__(self, application):
        super().__init__()
        self.setupUi(self)
        self.application = application

        # Инициализация подключения к БД
        self.db = DatabaseConnector()
        self.user_manager = User(self.db)

        # Подключение сигналов
        self.btn_login.clicked.connect(self.handle_login)
        self.btn_guest.clicked.connect(self.handle_guest)
        self.checkbox_show_password.stateChanged.connect(self.toggle_password_visibility)
        self.btn_forgot.clicked.connect(self.handle_forgot_password)

        # Установка фокуса на поле логина
        self.edit_login.setFocus()

        print("DEBUG: AuthWindow initialized")

    def toggle_password_visibility(self, state):
        if state:
            self.edit_password.setEchoMode(QLineEdit.Normal)
        else:
            self.edit_password.setEchoMode(QLineEdit.Password)

    def handle_login(self):
        login = self.edit_login.text().strip()
        password = self.edit_password.text().strip()

        print(f"DEBUG: Login attempt - login: {login}, password: {password}")

        if not login or not password:
            self.statusbar.showMessage("Заполните все поля", 3000)
            print("DEBUG: Empty fields")
            return

        user = self.user_manager.authenticate_user(login, password)
        if user:
            print(f"DEBUG: Login successful - role: {user['Роль сотрудника']}")
            self.open_role_window(user['Роль сотрудника'], user)
        else:
            print("DEBUG: Login failed")
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")

    def handle_guest(self):
        print("DEBUG: Guest login")
        self.open_role_window('Гость', None)

    def handle_forgot_password(self):
        QMessageBox.information(self, "Восстановление пароля",
                                "Обратитесь к администратору для восстановления пароля")

    def open_role_window(self, role, user_data):
        print(f"DEBUG: Opening role window - role: {role}")

        if role == 'Администратор':
            self.application.show_role_window(AdminWindow, self.db, user_data)
        elif role == 'Менеджер':
            self.application.show_role_window(ManagerWindow, self.db, user_data)
        elif role == 'Клиент':
            self.application.show_role_window(ClientWindow, self.db, user_data)
        else:
            self.application.show_role_window(GuestWindow, self.db)