from PyQt5.QtWidgets import (QMainWindow, QMessageBox, QTableWidgetItem, QHeaderView, QPushButton,
                             QCheckBox, QWidget, QHBoxLayout, QTableWidget, QDialog, QVBoxLayout,
                             QLabel, QLineEdit, QComboBox, QDialogButtonBox, QFileDialog, QTextEdit,
                             QFormLayout, QGroupBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon
from new_ui_compiled.admin_ui import Ui_AdminWindow
from database.db_connector import DatabaseConnector
from database.tovar import Tovar
from database.user import User
import mysql.connector
from mysql.connector import Error
import pandas as pd
import os


class AddProductDialog(QDialog):
    """Диалог добавления товара"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавление товара")
        self.setModal(True)
        self.setFixedSize(500, 600)

        layout = QVBoxLayout()

        # Основная информация
        info_group = QGroupBox("Основная информация")
        info_layout = QFormLayout(info_group)

        self.article_edit = QLineEdit()
        self.name_edit = QLineEdit()
        self.unit_edit = QLineEdit()
        self.price_edit = QLineEdit()
        self.category_edit = QLineEdit()

        info_layout.addRow("Артикул:", self.article_edit)
        info_layout.addRow("Наименование:", self.name_edit)
        info_layout.addRow("Единица измерения:", self.unit_edit)
        info_layout.addRow("Цена:", self.price_edit)
        info_layout.addRow("Категория:", self.category_edit)

        # Дополнительная информация
        details_group = QGroupBox("Дополнительная информация")
        details_layout = QFormLayout(details_group)

        self.supplier_edit = QLineEdit()
        self.manufacturer_edit = QLineEdit()
        self.discount_edit = QLineEdit()
        self.quantity_edit = QLineEdit()

        details_layout.addRow("Поставщик:", self.supplier_edit)
        details_layout.addRow("Производитель:", self.manufacturer_edit)
        details_layout.addRow("Скидка (%):", self.discount_edit)
        details_layout.addRow("Количество:", self.quantity_edit)

        # Описание
        desc_group = QGroupBox("Описание")
        desc_layout = QVBoxLayout(desc_group)

        self.description_edit = QTextEdit()
        self.description_edit.setMaximumHeight(100)
        desc_layout.addWidget(self.description_edit)

        layout.addWidget(info_group)
        layout.addWidget(details_group)
        layout.addWidget(desc_group)

        # Кнопки
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

        self.setLayout(layout)

    def get_product_data(self):
        """Получение данных товара из формы"""
        return {
            'article': self.article_edit.text().strip(),
            'name': self.name_edit.text().strip(),
            'unit': self.unit_edit.text().strip(),
            'price': self.price_edit.text().strip(),
            'category': self.category_edit.text().strip(),
            'supplier': self.supplier_edit.text().strip(),
            'manufacturer': self.manufacturer_edit.text().strip(),
            'discount': self.discount_edit.text().strip(),
            'quantity': self.quantity_edit.text().strip(),
            'description': self.description_edit.toPlainText().strip()
        }


class AddUserDialog(QDialog):
    """Диалог добавления пользователя"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Добавление пользователя")
        self.setModal(True)
        self.setFixedSize(400, 300)

        layout = QVBoxLayout()

        form_layout = QFormLayout()

        self.role_combo = QComboBox()
        self.role_combo.addItems(["Администратор", "Менеджер", "Авторизированный клиент"])

        self.fullname_edit = QLineEdit()
        self.login_edit = QLineEdit()
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)

        form_layout.addRow("Роль:", self.role_combo)
        form_layout.addRow("ФИО:", self.fullname_edit)
        form_layout.addRow("Логин:", self.login_edit)
        form_layout.addRow("Пароль:", self.password_edit)

        layout.addLayout(form_layout)

        # Кнопки
        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

        self.setLayout(layout)

    def get_user_data(self):
        """Получение данных пользователя из формы"""
        return {
            'role': self.role_combo.currentText(),
            'full_name': self.fullname_edit.text().strip(),
            'login': self.login_edit.text().strip(),
            'password': self.password_edit.text().strip()
        }


class EditUserDialog(AddUserDialog):
    """Диалог редактирования пользователя"""

    def __init__(self, user_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Редактирование пользователя")

        # Заполняем поля данными пользователя
        self.role_combo.setCurrentText(user_data.get('Роль сотрудника', ''))
        self.fullname_edit.setText(user_data.get('ФИО', ''))
        self.login_edit.setText(user_data.get('Логин', ''))
        self.password_edit.setText(user_data.get('Пароль', ''))
        self.original_login = user_data.get('Логин', '')


class EditProductDialog(AddProductDialog):
    """Диалог редактирования товара"""

    def __init__(self, product_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Редактирование товара")

        # Заполняем поля данными товара
        self.article_edit.setText(str(product_data.get('Артикул', '')))
        self.article_edit.setReadOnly(True)  # Артикул нельзя менять
        self.name_edit.setText(product_data.get('Наименование товара', ''))
        self.unit_edit.setText(product_data.get('Единица измерения', ''))
        self.price_edit.setText(str(product_data.get('Цена', '')))
        self.category_edit.setText(product_data.get('Категория товара', ''))
        self.supplier_edit.setText(product_data.get('Поставщик', ''))
        self.manufacturer_edit.setText(product_data.get('Производитель', ''))
        self.discount_edit.setText(str(product_data.get('Действующая скидка', '')))
        self.quantity_edit.setText(str(product_data.get('Кол-во на складе', '')))
        self.description_edit.setPlainText(product_data.get('Описание товара', ''))


class AdminWindow(QMainWindow, Ui_AdminWindow):
    def __init__(self, db, application, user_data):
        super().__init__()
        self.setupUi(self)
        self.db = db
        self.application = application
        self.user_data = user_data
        self.tovar_manager = Tovar(self.db)
        self.user_manager = User(self.db)

        print("DEBUG: AdminWindow initialized")
        print(f"DEBUG: User data: {user_data}")

        # Настройка интерфейса
        self.setup_ui()

        # Подключение сигналов
        self.btn_logout.clicked.connect(self.handle_logout)
        self.tabWidget.currentChanged.connect(self.handle_tab_changed)
        self.btn_add_product.clicked.connect(self.handle_add_product)
        self.btn_add_user.clicked.connect(self.handle_add_user)
        self.btn_export.clicked.connect(self.handle_export)
        self.btn_import.clicked.connect(self.handle_import)

        # Загрузка данных
        self.load_products()
        self.load_users()
        self.load_orders()

    def setup_ui(self):
        """Настройка интерфейса"""
        # Устанавливаем информацию о пользователе
        user_name = self.user_data.get('ФИО сотрудника', 'Администратор') if self.user_data else 'Администратор'
        self.label_user.setText(user_name)

        # Настройка таблицы товаров
        self.table_products.setColumnCount(11)
        self.table_products.setHorizontalHeaderLabels([
            '✅', 'Артикул', 'Наименование', 'Ед. изм.', 'Цена', 'Поставщик',
            'Производитель', 'Категория', 'Скидка', 'Количество', 'Действия'
        ])
        self.table_products.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table_products.setColumnWidth(0, 40)
        self.table_products.setColumnWidth(1, 80)
        self.table_products.setColumnWidth(2, 200)
        self.table_products.setColumnWidth(3, 60)
        self.table_products.setColumnWidth(4, 80)
        self.table_products.setColumnWidth(5, 120)
        self.table_products.setColumnWidth(6, 120)
        self.table_products.setColumnWidth(7, 100)
        self.table_products.setColumnWidth(8, 60)
        self.table_products.setColumnWidth(9, 80)
        self.table_products.setColumnWidth(10, 120)

        # Настройка таблицы пользователей
        self.table_users.setColumnCount(5)
        self.table_users.setHorizontalHeaderLabels([
            'Логин', 'ФИО', 'Роль', 'Статус', 'Действия'
        ])
        self.table_users.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Настройка таблицы заказов
        self.table_orders = self.create_orders_table()
        self.verticalLayout.insertWidget(2, self.table_orders)
        self.table_orders.setVisible(False)

    def create_orders_table(self):
        """Создание таблицы заказов"""
        table = QTableWidget()
        table.setColumnCount(8)
        table.setHorizontalHeaderLabels([
            'Номер заказа', 'Артикул', 'Дата заказа', 'Дата доставки',
            'Пункт выдачи', 'Клиент', 'Код получения', 'Статус'
        ])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        return table

    def handle_logout(self):
        print("DEBUG: Admin logout")
        self.application.show_auth_window()

    def handle_tab_changed(self, index):
        """Обработка смены вкладки"""
        tab_name = self.tabWidget.tabText(index)
        print(f"DEBUG: Tab changed to: {tab_name}")

        # Показываем/скрываем таблицы в зависимости от вкладки
        self.table_products.setVisible(tab_name == "Товары")
        self.table_users.setVisible(tab_name == "Пользователи")
        self.table_orders.setVisible(tab_name == "Заказы")

        if tab_name == "Товары":
            self.load_products()
        elif tab_name == "Пользователи":
            self.load_users()
        elif tab_name == "Заказы":
            self.load_orders()

    def load_products(self):
        """Загрузка товаров из базы данных"""
        try:
            products = self.tovar_manager.get_all_tovars()
            print(f"DEBUG: Loaded {len(products)} products")

            self.table_products.setRowCount(len(products))

            for row, product in enumerate(products):
                # Чекбокс
                checkbox_item = QTableWidgetItem()
                checkbox_item.setCheckState(Qt.Unchecked)
                self.table_products.setItem(row, 0, checkbox_item)

                # Артикул
                self.table_products.setItem(row, 1, QTableWidgetItem(str(product.get('Артикул', ''))))

                # Наименование
                self.table_products.setItem(row, 2, QTableWidgetItem(product.get('Наименование товара', '')))

                # Единица измерения
                self.table_products.setItem(row, 3, QTableWidgetItem(product.get('Единица измерения', '')))

                # Цена
                price = product.get('Цена', 0)
                self.table_products.setItem(row, 4, QTableWidgetItem(f"{price:.2f} руб."))

                # Поставщик
                self.table_products.setItem(row, 5, QTableWidgetItem(product.get('Поставщик', '')))

                # Производитель
                self.table_products.setItem(row, 6, QTableWidgetItem(product.get('Производитель', '')))

                # Категория
                self.table_products.setItem(row, 7, QTableWidgetItem(product.get('Категория товара', '')))

                # Скидка
                discount = product.get('Действующая скидка', 0)
                self.table_products.setItem(row, 8, QTableWidgetItem(f"{discount}%"))

                # Количество
                quantity = product.get('Кол-во на складе', 0)
                self.table_products.setItem(row, 9, QTableWidgetItem(str(quantity)))

                # Кнопки действий
                actions_widget = QWidget()
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(5, 2, 5, 2)

                edit_btn = QPushButton("✏️")
                edit_btn.setFixedSize(30, 25)
                edit_btn.clicked.connect(lambda checked, art=product.get('Артикул'): self.edit_product(art))

                delete_btn = QPushButton("🗑️")
                delete_btn.setFixedSize(30, 25)
                delete_btn.clicked.connect(lambda checked, art=product.get('Артикул'): self.delete_product(art))

                actions_layout.addWidget(edit_btn)
                actions_layout.addWidget(delete_btn)
                actions_layout.addStretch()

                self.table_products.setCellWidget(row, 10, actions_widget)

        except Exception as e:
            print(f"DEBUG: Error loading products: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить товары: {e}")

    def load_users(self):
        """Загрузка пользователей из базы данных"""
        try:
            users = self.get_all_users()
            print(f"DEBUG: Loaded {len(users)} users")

            self.table_users.setRowCount(len(users))

            for row, user in enumerate(users):
                self.table_users.setItem(row, 0, QTableWidgetItem(user.get('Логин', '')))
                self.table_users.setItem(row, 1, QTableWidgetItem(user.get('ФИО', '')))
                self.table_users.setItem(row, 2, QTableWidgetItem(user.get('Роль сотрудника', '')))
                self.table_users.setItem(row, 3, QTableWidgetItem(user.get('Статус', 'Активен')))

                # Кнопки действий
                actions_widget = QWidget()
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(5, 2, 5, 2)

                edit_btn = QPushButton("✏️")
                edit_btn.setFixedSize(30, 25)
                edit_btn.clicked.connect(lambda checked, login=user.get('Логин'): self.edit_user(login))

                delete_btn = QPushButton("🗑️")
                delete_btn.setFixedSize(30, 25)
                delete_btn.clicked.connect(lambda checked, login=user.get('Логин'): self.delete_user(login))

                actions_layout.addWidget(edit_btn)
                actions_layout.addWidget(delete_btn)
                actions_layout.addStretch()

                self.table_users.setCellWidget(row, 4, actions_widget)

        except Exception as e:
            print(f"DEBUG: Error loading users: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить пользователей: {e}")

    def load_orders(self):
        """Загрузка заказов из базы данных"""
        try:
            orders = self.get_all_orders()
            print(f"DEBUG: Loaded {len(orders)} orders")

            self.table_orders.setRowCount(len(orders))

            for row, order in enumerate(orders):
                self.table_orders.setItem(row, 0, QTableWidgetItem(str(order.get('Номер заказа', ''))))
                self.table_orders.setItem(row, 1, QTableWidgetItem(str(order.get('Артикул заказа', ''))))
                self.table_orders.setItem(row, 2, QTableWidgetItem(str(order.get('Дата заказа', ''))))
                self.table_orders.setItem(row, 3, QTableWidgetItem(str(order.get('Дата доставки', ''))))
                self.table_orders.setItem(row, 4, QTableWidgetItem(order.get('Адрес пункта выдачи', '')))
                self.table_orders.setItem(row, 5, QTableWidgetItem(order.get('ФИО авторизированного клиента', '')))
                self.table_orders.setItem(row, 6, QTableWidgetItem(str(order.get('Код для получения', ''))))

                # Статус с цветом
                status_item = QTableWidgetItem(order.get('Статус заказа', ''))
                status = order.get('Статус заказа', '')
                if status == 'Доставлен':
                    status_item.setBackground(Qt.green)
                elif status == 'В обработке':
                    status_item.setBackground(Qt.yellow)
                elif status == 'Отменен':
                    status_item.setBackground(Qt.red)
                self.table_orders.setItem(row, 7, status_item)

        except Exception as e:
            print(f"DEBUG: Error loading orders: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить заказы: {e}")

    def get_all_users(self):
        """Получение всех пользователей из БД"""
        try:
            query = "SELECT `Роль сотрудника`, `ФИО`, `Логин`, `Пароль` FROM `user_import`"
            result = self.db.execute_query(query)
            if result:
                columns = ['Роль сотрудника', 'ФИО', 'Логин', 'Пароль']
                users = []
                for row in result:
                    user = dict(zip(columns, row))
                    user['Статус'] = 'Активен'  # Добавляем статус по умолчанию
                    users.append(user)
                return users
            return []
        except Exception as e:
            print(f"Ошибка при получении пользователей: {e}")
            return []

    def get_all_orders(self):
        """Получение всех заказов из БД"""
        try:
            query = """
                SELECT `Номер заказа`, `Артикул заказа`, `Дата заказа`, `Дата доставки`,
                       `Адрес пункта выдачи`, `ФИО авторизированного клиента`, 
                       `Код для получения`, `Статус заказа`
                FROM `заказ_import`
                WHERE `MyUnknownColumn` IS NULL OR `MyUnknownColumn` = ''
            """
            result = self.db.execute_query(query)
            if result:
                columns = [
                    'Номер заказа', 'Артикул заказа', 'Дата заказа', 'Дата доставки',
                    'Адрес пункта выдачи', 'ФИО авторизированного клиента',
                    'Код для получения', 'Статус заказа'
                ]
                orders = []
                for row in result:
                    order = dict(zip(columns, row))
                    orders.append(order)
                return orders
            return []
        except Exception as e:
            print(f"Ошибка при получении заказов: {e}")
            return []

    def delete_user(self, login):
        """Удаление пользователя"""
        reply = QMessageBox.question(self, "Удаление",
                                     f"Вы уверены, что хотите удалить пользователя {login}?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            QMessageBox.information(self, "Успех", "Пользователь удален (заглушка)")
            # Здесь будет реальное удаление пользователя
            self.load_users()

    def delete_product(self, article):
        """Удаление товара"""
        reply = QMessageBox.question(self, "Удаление",
                                     f"Вы уверены, что хотите удалить товар {article}?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            if self.tovar_manager.delete_tovar(article):
                QMessageBox.information(self, "Успех", "Товар удален")
                self.load_products()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось удалить товар")

    def edit_product(self, article):
        """Редактирование товара"""
        QMessageBox.information(self, "Редактирование", f"Редактирование товара {article}")



    def edit_user(self, login):
        """Редактирование пользователя"""
        QMessageBox.information(self, "Редактирование", f"Редактирование пользователя {login}")

    def handle_add_product(self):
        """Добавление нового товара"""
        try:
            dialog = AddProductDialog(self)
            if dialog.exec_() == QDialog.Accepted:
                product_data = dialog.get_product_data()

                # Валидация данных
                if not all([product_data['article'], product_data['name'], product_data['unit'],
                            product_data['price'], product_data['category']]):
                    QMessageBox.warning(self, "Ошибка", "Заполните все обязательные поля")
                    return

                # Создание товара
                success = self.tovar_manager.create_tovar(
                    article=product_data['article'],
                    name=product_data['name'],
                    unit=product_data['unit'],
                    price=float(product_data['price']),
                    supplier=product_data['supplier'],
                    manufacturer=product_data['manufacturer'],
                    category=product_data['category'],
                    discount=float(product_data['discount'] or 0),
                    quantity=int(product_data['quantity'] or 0),
                    description=product_data['description']
                )

                if success:
                    QMessageBox.information(self, "Успех", "Товар успешно добавлен")
                    self.load_products()
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось добавить товар")

        except ValueError as e:
            QMessageBox.warning(self, "Ошибка", f"Некорректные данные: {str(e)}")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при добавлении товара: {str(e)}")

    def handle_add_user(self):
        """Добавление нового пользователя"""
        try:
            dialog = AddUserDialog(self)
            if dialog.exec_() == QDialog.Accepted:
                user_data = dialog.get_user_data()

                # Валидация данных
                if not all([user_data['role'], user_data['full_name'],
                            user_data['login'], user_data['password']]):
                    QMessageBox.warning(self, "Ошибка", "Заполните все поля")
                    return

                if len(user_data['login']) < 4:
                    QMessageBox.warning(self, "Ошибка", "Логин должен содержать минимум 4 символа")
                    return

                if len(user_data['password']) < 6:
                    QMessageBox.warning(self, "Ошибка", "Пароль должен содержать минимум 6 символов")
                    return

                # Создание пользователя
                success = self.user_manager.create_user(
                    role=user_data['role'],
                    full_name=user_data['full_name'],
                    login=user_data['login'],
                    password=user_data['password']
                )

                if success:
                    QMessageBox.information(self, "Успех", "Пользователь успешно добавлен")
                    self.load_users()
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось добавить пользователя")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при добавлении пользователя: {str(e)}")

    def handle_export(self):
        """Экспорт данных"""
        try:
            current_tab = self.tabWidget.currentIndex()

            if current_tab == 0:  # Товары
                filename, _ = QFileDialog.getSaveFileName(
                    self, "Экспорт товаров", "tovars_export.xlsx", "Excel Files (*.xlsx)"
                )
                if filename:
                    success = self.tovar_manager.export_to_excel(filename)
                    if success:
                        QMessageBox.information(self, "Успех", f"Товары экспортированы в {filename}")
                        os.startfile(os.path.dirname(filename))
                    else:
                        QMessageBox.warning(self, "Ошибка", "Не удалось экспортировать товары")

            elif current_tab == 1:  # Пользователи
                filename, _ = QFileDialog.getSaveFileName(
                    self, "Экспорт пользователей", "users_export.xlsx", "Excel Files (*.xlsx)"
                )
                if filename:
                    success = self.user_manager.export_users_to_excel(filename)
                    if success:
                        QMessageBox.information(self, "Успех", f"Пользователи экспортированы в {filename}")
                        os.startfile(os.path.dirname(filename))
                    else:
                        QMessageBox.warning(self, "Ошибка", "Не удалось экспортировать пользователей")

            elif current_tab == 2:  # Заказы
                QMessageBox.information(self, "Экспорт",
                                        "Экспорт заказов будет реализован в будущей версии")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при экспорте: {str(e)}")

    def handle_import(self):
        """Импорт данных"""
        try:
            current_tab = self.tabWidget.currentIndex()

            if current_tab == 0:  # Товары
                filename, _ = QFileDialog.getOpenFileName(
                    self, "Импорт товаров", "", "Excel Files (*.xlsx *.xls)"
                )
                if filename:
                    reply = QMessageBox.question(
                        self, "Подтверждение",
                        "Вы уверены, что хотите импортировать товары? Существующие данные будут дополнены.",
                        QMessageBox.Yes | QMessageBox.No
                    )
                    if reply == QMessageBox.Yes:
                        success_count, error_count = self.tovar_manager.import_tovars_from_excel(filename)
                        QMessageBox.information(
                            self, "Результат импорта",
                            f"Успешно импортировано: {success_count}\nОшибок: {error_count}"
                        )
                        self.load_products()

            elif current_tab == 1:  # Пользователи
                filename, _ = QFileDialog.getOpenFileName(
                    self, "Импорт пользователей", "", "Excel Files (*.xlsx *.xls)"
                )
                if filename:
                    reply = QMessageBox.question(
                        self, "Подтверждение",
                        "Вы уверены, что хотите импортировать пользователей? Существующие данные будут дополнены.",
                        QMessageBox.Yes | QMessageBox.No
                    )
                    if reply == QMessageBox.Yes:
                        success_count, error_count = self.user_manager.import_users_from_excel(filename)
                        QMessageBox.information(
                            self, "Результат импорта",
                            f"Успешно импортировано: {success_count}\nОшибок: {error_count}"
                        )
                        self.load_users()

            elif current_tab == 2:  # Заказы
                QMessageBox.information(self, "Импорт",
                                        "Импорт заказов будет реализован в будущей версии")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при импорте: {str(e)}")

    def edit_product(self, article):
        """Редактирование товара"""
        try:
            product = self.tovar_manager.get_tovar_by_article(article)
            if not product:
                QMessageBox.warning(self, "Ошибка", "Товар не найден")
                return

            dialog = EditProductDialog(product, self)
            if dialog.exec_() == QDialog.Accepted:
                product_data = dialog.get_product_data()

                # Обновление товара
                success = self.tovar_manager.update_tovar(
                    article=article,
                    name=product_data['name'],
                    unit=product_data['unit'],
                    price=float(product_data['price']),
                    supplier=product_data['supplier'],
                    manufacturer=product_data['manufacturer'],
                    category=product_data['category'],
                    discount=float(product_data['discount'] or 0),
                    quantity=int(product_data['quantity'] or 0),
                    description=product_data['description']
                )

                if success:
                    QMessageBox.information(self, "Успех", "Товар успешно обновлен")
                    self.load_products()
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось обновить товар")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при редактировании товара: {str(e)}")

    def delete_product(self, article):
        """Удаление товара"""
        reply = QMessageBox.question(self, "Удаление",
                                     f"Вы уверены, что хотите удалить товар {article}?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            if self.tovar_manager.delete_tovar(article):
                QMessageBox.information(self, "Успех", "Товар удален")
                self.load_products()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось удалить товар")

    def edit_user(self, login):
        """Редактирование пользователя"""
        try:
            user = self.user_manager.get_user_by_login(login)
            if not user:
                QMessageBox.warning(self, "Ошибка", "Пользователь не найден")
                return

            dialog = EditUserDialog(user, self)
            if dialog.exec_() == QDialog.Accepted:
                user_data = dialog.get_user_data()

                # Обновление пользователя
                success = self.user_manager.update_user(
                    login=login,
                    role=user_data['role'],
                    full_name=user_data['full_name'],
                    new_login=user_data['login'],
                    password=user_data['password']
                )

                if success:
                    QMessageBox.information(self, "Успех", "Пользователь успешно обновлен")
                    self.load_users()
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось обновить пользователя")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при редактировании пользователя: {str(e)}")

    def delete_user(self, login):
        """Удаление пользователя"""
        reply = QMessageBox.question(self, "Удаление",
                                     f"Вы уверены, что хотите удалить пользователя {login}?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            if self.user_manager.delete_user(login):
                QMessageBox.information(self, "Успех", "Пользователь удален")
                self.load_users()
            else:
                QMessageBox.warning(self, "Ошибка", "Не удалось удалить пользователя")

    def closeEvent(self, event):
        print("DEBUG: AdminWindow closing")
        super().closeEvent(event)

    def closeEvent(self, event):
        print("DEBUG: AdminWindow closing")
        super().closeEvent(event)