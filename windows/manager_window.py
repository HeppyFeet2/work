from PyQt5.QtWidgets import (QMainWindow, QMessageBox, QTableWidgetItem, QHeaderView,
                             QPushButton, QWidget, QHBoxLayout, QDialog, QVBoxLayout,
                             QLabel, QComboBox, QDialogButtonBox, QTextEdit, QScrollArea, QFileDialog)
from PyQt5.QtCore import Qt
from new_ui_compiled.manager_ui import Ui_ManagerWindow
from database.db_connector import DatabaseConnector
from database.tovar import Tovar
from database.order import Order
import mysql.connector
from mysql.connector import Error

import os


class ProductViewDialog(QDialog):
    """Диалог для просмотра товара"""

    def __init__(self, product_data, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Просмотр товара")
        self.setModal(True)
        self.setFixedSize(500, 400)

        layout = QVBoxLayout()

        # Поля для отображения информации
        scroll_area = QScrollArea()
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)

        fields = [
            ("Артикул", product_data.get('Артикул', '')),
            ("Наименование", product_data.get('Наименование товара', '')),
            ("Цена", f"{product_data.get('Цена', 0):.2f} руб."),
            ("Скидка", f"{product_data.get('Действующая скидка', 0)}%"),
            ("Категория", product_data.get('Категория товара', '')),
            ("Количество", str(product_data.get('Кол-во на складе', 0))),
            ("Производитель", product_data.get('Производитель', '')),
            ("Поставщик", product_data.get('Поставщик', '')),
            ("Единица измерения", product_data.get('Единица измерения', ''))
        ]

        for field_name, field_value in fields:
            field_layout = QHBoxLayout()
            field_layout.addWidget(QLabel(f"<b>{field_name}:</b>"))
            field_layout.addWidget(QLabel(str(field_value)))
            scroll_layout.addLayout(field_layout)

        # Описание
        description_label = QLabel("<b>Описание:</b>")
        scroll_layout.addWidget(description_label)

        description_text = QTextEdit()
        description_text.setPlainText(product_data.get('Описание товара', 'Нет описания'))
        description_text.setReadOnly(True)
        description_text.setMaximumHeight(100)
        scroll_layout.addWidget(description_text)

        scroll_area.setWidget(scroll_widget)
        layout.addWidget(scroll_area)

        # Кнопки
        button_box = QDialogButtonBox(QDialogButtonBox.Close)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

        self.setLayout(layout)


class OrderViewDialog(QDialog):
    """Диалог для просмотра заказа"""

    def __init__(self, order_data, order_details, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Просмотр заказа")
        self.setModal(True)
        self.setFixedSize(600, 500)

        layout = QVBoxLayout()
        scroll_area = QScrollArea()
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)

        # Основная информация о заказе
        order_info = [
            ("Номер заказа", order_data.get('Номер заказа', '')),
            ("Клиент", order_data.get('ФИО авторизированного клиента', '')),
            ("Дата заказа", order_data.get('Дата заказа', '')),
            ("Дата доставки", order_data.get('Дата доставки', 'Не указана')),
            ("Адрес выдачи", order_data.get('Адрес пункта выдачи', '')),
            ("Статус", order_data.get('Статус заказа', '')),
            ("Код получения", order_data.get('Код для получения', ''))
        ]

        for field_name, field_value in order_info:
            field_layout = QHBoxLayout()
            field_layout.addWidget(QLabel(f"<b>{field_name}:</b>"))
            field_layout.addWidget(QLabel(str(field_value)))
            scroll_layout.addLayout(field_layout)

        # Товары в заказе
        scroll_layout.addWidget(QLabel("<b>Товары в заказе:</b>"))

        if order_details:
            for detail in order_details:
                product_info = QLabel(
                    f"{detail.get('Наименование товара', 'Неизвестный товар')} - "
                    f"{detail.get('Цена', 0):.2f} руб. (скидка: {detail.get('Действующая скидка', 0)}%)"
                )
                scroll_layout.addWidget(product_info)
        else:
            scroll_layout.addWidget(QLabel("Информация о товарах не найдена"))

        scroll_area.setWidget(scroll_widget)
        layout.addWidget(scroll_area)

        button_box = QDialogButtonBox(QDialogButtonBox.Close)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

        self.setLayout(layout)


class StatusChangeDialog(QDialog):
    """Диалог для изменения статуса заказа"""

    def __init__(self, current_status, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Изменение статуса заказа")
        self.setModal(True)
        self.setFixedSize(300, 150)

        layout = QVBoxLayout()

        layout.addWidget(QLabel("Выберите новый статус:"))

        self.status_combo = QComboBox()
        self.status_combo.addItems(["Новый", "В обработке", "Доставлен", "Отменен"])

        # Устанавливаем текущий статус
        index = self.status_combo.findText(current_status)
        if index >= 0:
            self.status_combo.setCurrentIndex(index)

        layout.addWidget(self.status_combo)

        button_box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)

        self.setLayout(layout)

    def get_selected_status(self):
        return self.status_combo.currentText()


class ManagerWindow(QMainWindow, Ui_ManagerWindow):
    def __init__(self, db, application, user_data):
        super().__init__()
        self.setupUi(self)
        self.db = db
        self.application = application
        self.user_data = user_data
        self.tovar_manager = Tovar(self.db)
        self.order_manager = Order(self.db)

        print("DEBUG: ManagerWindow initialized")
        print(f"DEBUG: User data: {user_data}")

        # Настройка интерфейса
        self.setup_ui()

        # Подключение сигналов
        self.btn_logout.clicked.connect(self.handle_logout)
        self.tabWidget.currentChanged.connect(self.handle_tab_changed)
        self.btn_search.clicked.connect(self.handle_search)
        self.edit_search.returnPressed.connect(self.handle_search)
        self.btn_reset.clicked.connect(self.handle_reset_filters)
        self.combo_category.currentIndexChanged.connect(self.handle_filter_change)
        self.combo_sort.currentIndexChanged.connect(self.handle_filter_change)
        self.edit_price_min.textChanged.connect(self.handle_filter_change)
        self.edit_price_max.textChanged.connect(self.handle_filter_change)
        self.checkbox_discount.stateChanged.connect(self.handle_filter_change)
        self.btn_export.clicked.connect(self.handle_export)
        self.btn_refresh.clicked.connect(self.handle_refresh)

        # Загрузка данных
        self.load_categories()
        self.load_products()
        self.load_orders()

    def setup_ui(self):
        """Настройка интерфейса"""
        # Устанавливаем информацию о пользователе
        user_name = self.user_data.get('ФИО сотрудника', 'Менеджер') if self.user_data else 'Менеджер'
        self.label_user.setText(user_name)

        # Настройка таблицы товаров
        self.table_products.setColumnCount(8)
        self.table_products.setHorizontalHeaderLabels([
            'Артикул', 'Наименование', 'Цена', 'Скидка', 'Цена со скидкой',
            'Категория', 'Количество', 'Действия'
        ])
        self.table_products.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table_products.setColumnWidth(0, 80)
        self.table_products.setColumnWidth(1, 250)
        self.table_products.setColumnWidth(2, 80)
        self.table_products.setColumnWidth(3, 60)
        self.table_products.setColumnWidth(4, 100)
        self.table_products.setColumnWidth(5, 120)
        self.table_products.setColumnWidth(6, 80)
        self.table_products.setColumnWidth(7, 120)

        # Настройка таблицы заказов
        self.table_orders.setColumnCount(6)
        self.table_orders.setHorizontalHeaderLabels([
            'Номер заказа', 'Клиент', 'Дата заказа', 'Статус', 'Сумма', 'Действия'
        ])
        self.table_orders.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Скрываем таблицу заказов по умолчанию
        self.table_orders.setVisible(False)

    def handle_logout(self):
        print("DEBUG: Manager logout")
        self.application.show_auth_window()

    def handle_tab_changed(self, index):
        """Обработка смены вкладки"""
        tab_name = self.tabWidget.tabText(index)
        print(f"DEBUG: Tab changed to: {tab_name}")

        # Показываем/скрываем таблицы в зависимости от вкладки
        self.table_products.setVisible(tab_name == "Товары")
        self.table_orders.setVisible(tab_name == "Заказы")

        if tab_name == "Товары":
            self.load_products()
        elif tab_name == "Заказы":
            self.load_orders()

    def load_categories(self):
        """Загрузка категорий из базы данных"""
        try:
            # Временно блокируем сигналы чтобы избежать рекурсии
            self.combo_category.blockSignals(True)

            categories = set()
            products = self.tovar_manager.get_all_tovars()
            if products:
                for product in products:
                    category = product.get('Категория товара', '')
                    if category:
                        categories.add(category)

            self.combo_category.clear()
            self.combo_category.addItem("Все категории")
            for category in sorted(categories):
                self.combo_category.addItem(category)

            self.combo_category.blockSignals(False)

        except Exception as e:
            print(f"Ошибка загрузки категорий: {e}")
            self.combo_category.blockSignals(False)

    def load_products(self):
        """Загрузка товаров из базы данных с учетом фильтров"""
        try:
            # Получаем параметры фильтрации
            search_term = self.edit_search.text().strip()
            category = self.combo_category.currentText()
            sort_by = self.combo_sort.currentText()
            price_min = self.edit_price_min.text().strip()
            price_max = self.edit_price_max.text().strip()
            only_discount = self.checkbox_discount.isChecked()

            # Формируем запрос с фильтрами
            query = """
                SELECT `Артикул`, `Наименование товара`, `Цена`, `Действующая скидка`,
                       `Категория товара`, `Кол-во на складе`
                FROM `tovar`
                WHERE 1=1
            """
            params = []

            if search_term:
                query += " AND `Наименование товара` LIKE %s"
                params.append(f"%{search_term}%")

            if category != "Все категории":
                query += " AND `Категория товара` = %s"
                params.append(category)

            if price_min:
                try:
                    query += " AND `Цена` >= %s"
                    params.append(float(price_min))
                except ValueError:
                    pass

            if price_max:
                try:
                    query += " AND `Цена` <= %s"
                    params.append(float(price_max))
                except ValueError:
                    pass

            if only_discount:
                query += " AND `Действующая скидка` > 0"

            # Сортировка
            if sort_by == "По цене (возр.)":
                query += " ORDER BY `Цена` ASC"
            elif sort_by == "По цене (убыв.)":
                query += " ORDER BY `Цена` DESC"

            # Выполняем запрос
            result = self.db.execute_query(query, params)
            print(f"DEBUG: Loaded {len(result)} filtered products")

            self.table_products.setRowCount(len(result))

            for row, product_data in enumerate(result):
                product = {
                    'Артикул': product_data[0],
                    'Наименование товара': product_data[1],
                    'Цена': product_data[2],
                    'Действующая скидка': product_data[3],
                    'Категория товара': product_data[4],
                    'Кол-во на складе': product_data[5]
                }

                # Артикул
                self.table_products.setItem(row, 0, QTableWidgetItem(str(product.get('Артикул', ''))))

                # Наименование
                self.table_products.setItem(row, 1, QTableWidgetItem(product.get('Наименование товара', '')))

                # Цена
                price = product.get('Цена', 0)
                self.table_products.setItem(row, 2, QTableWidgetItem(f"{price:.2f} руб."))

                # Скидка
                discount = product.get('Действующая скидка', 0)
                discount_item = QTableWidgetItem(f"{discount}%")
                if discount > 0:
                    discount_item.setBackground(Qt.yellow)
                self.table_products.setItem(row, 3, discount_item)

                # Цена со скидкой
                discounted_price = price * (1 - discount / 100)
                discounted_item = QTableWidgetItem(f"{discounted_price:.2f} руб.")
                if discount > 0:
                    discounted_item.setForeground(Qt.red)
                self.table_products.setItem(row, 4, discounted_item)

                # Категория
                self.table_products.setItem(row, 5, QTableWidgetItem(product.get('Категория товара', '')))

                # Количество
                quantity = product.get('Кол-во на складе', 0)
                quantity_item = QTableWidgetItem(str(quantity))
                if quantity == 0:
                    quantity_item.setForeground(Qt.red)
                elif quantity < 10:
                    quantity_item.setForeground(Qt.darkYellow)
                self.table_products.setItem(row, 6, quantity_item)

                # Кнопки действий
                actions_widget = QWidget()
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(5, 2, 5, 2)

                edit_btn = QPushButton("✏️")
                edit_btn.setFixedSize(30, 25)
                edit_btn.setToolTip("Редактировать")
                edit_btn.clicked.connect(lambda checked, art=product.get('Артикул'): self.edit_product(art))

                view_btn = QPushButton("👁️")
                view_btn.setFixedSize(30, 25)
                view_btn.setToolTip("Просмотреть")
                view_btn.clicked.connect(lambda checked, art=product.get('Артикул'): self.view_product(art))

                actions_layout.addWidget(edit_btn)
                actions_layout.addWidget(view_btn)
                actions_layout.addStretch()

                self.table_products.setCellWidget(row, 7, actions_widget)

        except Exception as e:
            print(f"DEBUG: Error loading products: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить товары: {e}")

    def load_orders(self):
        """Загрузка заказов из базы данных"""
        try:
            orders = self.get_all_orders()
            print(f"DEBUG: Loaded {len(orders)} orders")

            self.table_orders.setRowCount(len(orders))

            for row, order in enumerate(orders):
                self.table_orders.setItem(row, 0, QTableWidgetItem(str(order.get('Номер заказа', ''))))
                self.table_orders.setItem(row, 1, QTableWidgetItem(order.get('ФИО авторизированного клиента', '')))
                self.table_orders.setItem(row, 2, QTableWidgetItem(str(order.get('Дата заказа', ''))))

                # Статус
                status = order.get('Статус заказа', '')
                status_item = QTableWidgetItem(status)
                if status == 'Доставлен':
                    status_item.setBackground(Qt.green)
                elif status == 'В обработке':
                    status_item.setBackground(Qt.yellow)
                elif status == 'Отменен':
                    status_item.setBackground(Qt.red)
                self.table_orders.setItem(row, 3, status_item)

                # Сумма (заглушка)
                self.table_orders.setItem(row, 4, QTableWidgetItem("0.00 руб."))

                # Кнопки действий
                actions_widget = QWidget()
                actions_layout = QHBoxLayout(actions_widget)
                actions_layout.setContentsMargins(5, 2, 5, 2)

                view_btn = QPushButton("👁️")
                view_btn.setFixedSize(30, 25)
                view_btn.setToolTip("Просмотреть заказ")
                view_btn.clicked.connect(lambda checked, order_id=order.get('Номер заказа'): self.view_order(order_id))

                status_btn = QPushButton("🔄")
                status_btn.setFixedSize(30, 25)
                status_btn.setToolTip("Изменить статус")
                status_btn.clicked.connect(
                    lambda checked, order_id=order.get('Номер заказа'): self.change_order_status(order_id))

                actions_layout.addWidget(view_btn)
                actions_layout.addWidget(status_btn)
                actions_layout.addStretch()

                self.table_orders.setCellWidget(row, 5, actions_widget)

        except Exception as e:
            print(f"DEBUG: Error loading orders: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить заказы: {e}")

    def get_all_orders(self):
        """Получение всех заказов из БД"""
        try:
            query = """
                SELECT `Номер заказа`, `ФИО авторизированного клиента`, 
                       `Дата заказа`, `Статус заказа`
                FROM `заказ_import`
                WHERE `MyUnknownColumn` IS NULL OR `MyUnknownColumn` = ''
                ORDER BY `Дата заказа` DESC
                LIMIT 100
            """
            result = self.db.execute_query(query)
            if result:
                columns = [
                    'Номер заказа', 'ФИО авторизированного клиента',
                    'Дата заказа', 'Статус заказа'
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

    def handle_search(self):
        """Обработка поиска"""
        self.load_products()

    def handle_reset_filters(self):
        """Сброс фильтров"""
        self.edit_search.clear()
        self.combo_category.setCurrentIndex(0)
        self.combo_sort.setCurrentIndex(0)
        self.edit_price_min.clear()
        self.edit_price_max.clear()
        self.checkbox_discount.setChecked(False)
        self.load_products()

    def handle_filter_change(self):
        """Обработка изменения фильтров"""
        self.load_products()

    def handle_export(self):
        """Экспорт данных в Excel"""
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
                        # Открываем папку с файлом
                        os.start
                        os.path.dirname(filename)
                    else:
                        QMessageBox.warning(self, "Ошибка", "Не удалось экспортировать товары")

            elif current_tab == 1:  # Заказы
                filename, _ = QFileDialog.getSaveFileName(
                    self, "Экспорт заказов", "orders_export.xlsx", "Excel Files (*.xlsx)"
                )
                if filename:
                    success = self.order_manager.export_orders_to_excel(filename)
                    if success:
                        QMessageBox.information(self, "Успех", f"Заказы экспортированы в {filename}")
                        os.start
                        os.path.dirname(filename)
                    else:
                        QMessageBox.warning(self, "Ошибка", "Не удалось экспортировать заказы")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при экспорте: {str(e)}")

    def handle_refresh(self):
        """Обновление данных"""
        current_tab = self.tabWidget.currentIndex()
        if current_tab == 0:  # Товары
            self.load_products()
        elif current_tab == 1:  # Заказы
            self.load_orders()
        QMessageBox.information(self, "Обновление", "Данные обновлены")

    def edit_product(self, article):
        """Редактирование товара"""
        try:
            # Получаем данные товара
            product = self.tovar_manager.get_tovar_by_article(article)
            if not product:
                QMessageBox.warning(self, "Ошибка", "Товар не найден")
                return

            # Здесь можно реализовать диалог редактирования
            # Для простоты покажем сообщение с информацией
            QMessageBox.information(
                self,
                "Редактирование товара",
                f"Редактирование товара: {product.get('Наименование товара', '')}\n"
                f"Артикул: {article}\n\n"
                "Функция полного редактирования будет реализована в следующей версии."
            )

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при редактировании: {str(e)}")

    def view_product(self, article):
        """Просмотр товара"""
        try:
            product = self.tovar_manager.get_tovar_by_article(article)
            if product:
                dialog = ProductViewDialog(product, self)
                dialog.exec_()
            else:
                QMessageBox.warning(self, "Ошибка", "Товар не найден")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при просмотре товара: {str(e)}")

    def view_order(self, order_id):
        """Просмотр заказа"""
        try:
            order = self.order_manager.get_order_by_number(order_id)
            if order:
                # Получаем детали заказа
                order_details = self.order_manager.get_order_details(order_id)

                dialog = OrderViewDialog(order, order_details, self)
                dialog.exec_()
            else:
                QMessageBox.warning(self, "Ошибка", "Заказ не найден")
        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при просмотре заказа: {str(e)}")

    def change_order_status(self, order_id):
        """Изменение статуса заказа"""
        try:
            order = self.order_manager.get_order_by_number(order_id)
            if not order:
                QMessageBox.warning(self, "Ошибка", "Заказ не найден")
                return

            current_status = order.get('Статус заказа', '')

            dialog = StatusChangeDialog(current_status, self)
            if dialog.exec_() == QDialog.Accepted:
                new_status = dialog.get_selected_status()

                # Обновляем статус
                success = self.order_manager.update_order_status(order_id, new_status)
                if success:
                    QMessageBox.information(self, "Успех", "Статус заказа обновлен")
                    self.load_orders()  # Обновляем таблицу
                else:
                    QMessageBox.warning(self, "Ошибка", "Не удалось обновить статус")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", f"Ошибка при изменении статуса: {str(e)}")

    def closeEvent(self, event):
        print("DEBUG: ManagerWindow closing")
        super().closeEvent(event)