from PyQt5.QtWidgets import QMainWindow
from ui_compiled.auth_ui import Ui_AuthWindow
from database.user import User
from database.db_connector import DatabaseConnector


class AuthWindow(QMainWindow, Ui_AuthWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        # Инициализация подключения к БД
        self.db = DatabaseConnector()
        self.user_manager = User(self.db)

        # Подключение сигналов
        self.btn_login.clicked.connect(self.handle_login)
        self.btn_guest.clicked.connect(self.handle_guest)

    def handle_login(self):
        login = self.edit_login.text()
        password = self.edit_password.text()

        user = self.user_manager.authenticate_user(login, password)
        if user:
            self.open_role_window(user['Роль сотрудника'])
        else:
            self.statusbar.showMessage("Неверный логин или пароль", 3000)

    def handle_guest(self):
        self.open_role_window('Гость')

    def open_role_window(self, role):
        from windows.guest_window import GuestWindow
        from windows.client_window import ClientWindow
        from windows.manager_window import ManagerWindow
        from windows.admin_window import AdminWindow

        self.close()

        if role == 'Администратор':
            window = AdminWindow(self.db)
        elif role == 'Менеджер':
            window = ManagerWindow(self.db)
        elif role == 'Клиент':
            window = ClientWindow(self.db)
        else:
            window = GuestWindow(self.db)

        window.show()