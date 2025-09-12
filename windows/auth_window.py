<<<<<<< HEAD
import sys
from PyQt5 import  QtWidgets
from PyQt5.QtWidgets import (QMainWindow, QMessageBox, QApplication)
from PyQt5.QtCore import Qt

# Импортируем сгенерированный интерфейс
from new_ui_compiled.auth_ui import Ui_AuthWindow

# Импортируем наши модули
from database.db_connector import DatabaseConnector
from database.user import User
from windows.admin_window import AdminWindow
from windows.manager_window import ManagerWindow
from windows.client_window import ClientWindow
from windows.guest_window import GuestWindow


class AuthWindow(QMainWindow, Ui_AuthWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)

        # Инициализация базы данных
        self.db_connector = DatabaseConnector()
        self.user_manager = User(self.db_connector)

        # Настройка интерфейса
        self.setup_ui()

        # Подключение сигналов
        self.connect_signals()

        # Текущий пользователь
        self.current_user = None

    def setup_ui(self):
        """Настройка внешнего вида интерфейса"""
        self.setWindowTitle("Обувной магазин - Авторизация")
        self.statusbar.showMessage("Готово к работе")

        # Устанавливаем фокус на поле логина
        self.edit_login.setFocus()

    def connect_signals(self):
        """Подключение обработчиков событий"""
        self.btn_login.clicked.connect(self.handle_login)
        self.btn_guest.clicked.connect(self.handle_guest_login)
        self.btn_forgot.clicked.connect(self.handle_forgot_password)
        self.checkbox_show_password.stateChanged.connect(self.toggle_password_visibility)

        # Обработка нажатия Enter в полях ввода
        self.edit_login.returnPressed.connect(self.handle_login)
        self.edit_password.returnPressed.connect(self.handle_login)

    def toggle_password_visibility(self, state):
        """Переключение видимости пароля"""
        if state == Qt.Checked:
            self.edit_password.setEchoMode(QtWidgets.QLineEdit.Normal)
        else:
            self.edit_password.setEchoMode(QtWidgets.QLineEdit.Password)

    def handle_login(self):
        """Обработка попытки входа"""
        login = self.edit_login.text().strip()
        password = self.edit_password.text().strip()

        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Пожалуйста, заполните все поля")
            return

        # Показываем индикатор загрузки
        self.statusbar.showMessage("Проверка данных...")
        QApplication.processEvents()

        # Аутентификация пользователя
        user = self.user_manager.authenticate_user(login, password)

        if user:
            self.current_user = user
            self.statusbar.showMessage(f"Добро пожаловать, {user['ФИО']}!")
            self.open_role_specific_window(user)
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
            self.statusbar.showMessage("Ошибка авторизации")
            # Очищаем поле пароля
            self.edit_password.clear()
            self.edit_password.setFocus()

    def handle_guest_login(self):
        """Обработка входа как гостя"""
        self.current_user = None
        self.open_guest_window()

    def handle_forgot_password(self):
        """Обработка восстановления пароля"""
        QMessageBox.information(self, "Восстановление пароля",
                                "Для восстановления пароля обратитесь к администратору системы.")

    def open_role_specific_window(self, user):
        """Открытие окна в зависимости от роли пользователя"""
        role = user['Роль сотрудника'].lower()

        try:
            if 'админ' in role or 'administrator' in role:
                self.open_admin_window(user)
            elif 'менеджер' in role or 'manager' in role:
                self.open_manager_window(user)
            elif 'клиент' in role or 'client' in role or 'покупатель' in role:
                self.open_client_window(user)
            else:
                QMessageBox.warning(self, "Ошибка", f"Неизвестная роль: {role}")
                return

            # Скрываем окно авторизации
            self.hide()

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Не удалось открыть окно: {str(e)}")
            print(f"Error opening window: {e}")

    def open_admin_window(self, user):
        """Открытие окна администратора"""
        self.admin_window = AdminWindow(user, self)
        self.admin_window.show()
        self.admin_window.closed.connect(self.handle_window_closed)

    def open_manager_window(self, user):
        """Открытие окна менеджера"""
        self.manager_window = ManagerWindow(user, self)
        self.manager_window.show()
        self.manager_window.closed.connect(self.handle_window_closed)

    def open_client_window(self, user):
        """Открытие окна клиента"""
        self.client_window = ClientWindow(user, self)
        self.client_window.show()
        self.client_window.closed.connect(self.handle_window_closed)

    def open_guest_window(self):
        """Открытие окна гостя"""
        self.guest_window = GuestWindow(None, self)
        self.guest_window.show()
        self.guest_window.closed.connect(self.handle_window_closed)

    def handle_window_closed(self):
        """Обработка закрытия дочернего окна"""
        # Показываем окно авторизации снова
        self.show()
        # Очищаем поля
        self.edit_login.clear()
        self.edit_password.clear()
        self.edit_login.setFocus()
        self.statusbar.showMessage("Готово к работе")

    def closeEvent(self, event):
        """Обработка закрытия окна"""
        reply = QMessageBox.question(self, 'Подтверждение',
                                     'Вы уверены, что хотите выйти?',
                                     QMessageBox.Yes | QMessageBox.No,
                                     QMessageBox.No)

        if reply == QMessageBox.Yes:
            # Закрываем соединение с БД
            if hasattr(self, 'db_connector'):
                self.db_connector.disconnect()
            event.accept()
        else:
            event.ignore()


if __name__ == "__main__":
    app = QApplication(sys.argv)

    auth_window = AuthWindow()
    auth_window.show()

    sys.exit(app.exec_())
=======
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
>>>>>>> 86ec8be2851bc71465700d839221d630a2f0cd9f
