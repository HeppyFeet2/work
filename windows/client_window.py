from PyQt5.QtWidgets import QMainWindow, QMessageBox, QTableWidgetItem, QHeaderView, QPushButton, QWidget, QVBoxLayout, \
    QHBoxLayout, QLabel, QGridLayout
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from new_ui_compiled.client_ui import Ui_ClientWindow
from database.db_connector import DatabaseConnector
from database.tovar import Tovar
import os


class ClientWindow(QMainWindow, Ui_ClientWindow):
    def __init__(self, db, application, user_data):
        super().__init__()
        self.setupUi(self)
        self.db = db
        self.application = application
        self.user_data = user_data
        self.tovar_manager = Tovar(self.db)

        print("DEBUG: ClientWindow initialized")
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
        self.btn_prev.clicked.connect(self.handle_prev_page)
        self.btn_next.clicked.connect(self.handle_next_page)

        # Инициализация
        self.current_page = 1
        self.products_per_page = 8
        self.all_products = []

        # Загрузка данных
        self.load_categories()
        self.load_products()
        self.load_orders()

    def setup_ui(self):
        """Настройка интерфейса"""
        # Устанавливаем информацию о пользователе
        user_name = self.user_data.get('ФИО сотрудника', 'Клиент') if self.user_data else 'Клиент'
        self.label_user.setText(user_name)

        # Настройка таблицы заказов
        self.table_orders.setColumnCount(5)
        self.table_orders.setHorizontalHeaderLabels([
            'Номер заказа', 'Дата заказа', 'Статус', 'Сумма', 'Действия'
        ])
        self.table_orders.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        # Скрываем таблицу заказов по умолчанию
        self.table_orders.setVisible(False)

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

    def handle_logout(self):
        print("DEBUG: Client logout")
        self.application.show_auth_window()

    def handle_tab_changed(self, index):
        """Обработка смены вкладки"""
        tab_name = self.tabWidget.tabText(index)
        print(f"DEBUG: Tab changed to: {tab_name}")

        # Показываем/скрываем элементы в зависимости от вкладки
        products_visible = tab_name == "Товары"
        orders_visible = tab_name == "Мои заказы"

        self.scrollArea_products.setVisible(products_visible)
        self.horizontalLayout_pagination.setVisible(products_visible)
        self.table_orders.setVisible(orders_visible)

        if tab_name == "Товары":
            self.load_products()
        elif tab_name == "Мои заказы":
            self.load_orders()

    def handle_search(self):
        """Обработка поиска"""
        self.current_page = 1
        self.load_products()

    def handle_reset_filters(self):
        """Сброс фильтров"""
        self.edit_search.clear()
        self.combo_category.setCurrentIndex(0)
        self.combo_sort.setCurrentIndex(0)
        self.edit_price_min.clear()
        self.edit_price_max.clear()
        self.checkbox_discount.setChecked(False)
        self.current_page = 1
        self.load_products()

    def handle_filter_change(self):
        """Обработка изменения фильтров"""
        self.current_page = 1
        self.load_products()

    def handle_prev_page(self):
        """Переход на предыдущую страницу"""
        if self.current_page > 1:
            self.current_page -= 1
            self.display_products()

    def handle_next_page(self):
        """Переход на следующую страницу"""
        total_pages = max(1, (len(self.all_products) + self.products_per_page - 1) // self.products_per_page)
        if self.current_page < total_pages:
            self.current_page += 1
            self.display_products()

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
                       `Категория товара`, `Кол-во на складе`, `Фото`, `Описание товара`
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

            # Преобразуем результат в список словарей
            columns = ['Артикул', 'Наименование товара', 'Цена', 'Действующая скидка',
                       'Категория товара', 'Кол-во на складе', 'Фото', 'Описание товара']
            self.all_products = []
            for row in result:
                product = dict(zip(columns, row))
                self.all_products.append(product)

            self.display_products()

        except Exception as e:
            print(f"DEBUG: Error loading products: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить товары: {e}")

    def display_products(self):
        """Отображение товаров на текущей странице"""
        # Очистка предыдущих товаров
        for i in reversed(range(self.gridLayout_products.count())):
            widget = self.gridLayout_products.itemAt(i).widget()
            if widget:
                widget.deleteLater()

        # Расчет индексов для текущей страницы
        start_idx = (self.current_page - 1) * self.products_per_page
        end_idx = min(start_idx + self.products_per_page, len(self.all_products))

        print(f"DEBUG: Displaying products {start_idx}-{end_idx} of {len(self.all_products)}")

        # Отображение товаров
        row, col = 0, 0
        for i in range(start_idx, end_idx):
            product = self.all_products[i]
            product_widget = self.create_product_widget(product)
            self.gridLayout_products.addWidget(product_widget, row, col)

            col += 1
            if col >= 4:  # 4 товара в ряд
                col = 0
                row += 1

        # Обновление пагинации
        total_pages = max(1, (len(self.all_products) + self.products_per_page - 1) // self.products_per_page)
        self.label_page.setText(f"{self.current_page} / {total_pages}")
        self.btn_prev.setEnabled(self.current_page > 1)
        self.btn_next.setEnabled(self.current_page < total_pages)

        # Сообщение если товаров нет
        if not self.all_products:
            no_products_label = QLabel("Товары не найдены")
            no_products_label.setAlignment(Qt.AlignCenter)
            self.gridLayout_products.addWidget(no_products_label, 0, 0, 1, 4)

    def create_product_widget(self, product):
        """Создание виджета для отображения товара"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(5)

        # Изображение товара
        image_label = QLabel()
        image_label.setFixedSize(150, 150)
        image_label.setAlignment(Qt.AlignCenter)
        image_label.setStyleSheet("""
            background-color: #f8f9fa;
            border: 2px solid #dee2e6;
            border-radius: 8px;
        """)

        # Загрузка изображения
        photo_path = product.get('Фото', '')
        if photo_path and os.path.exists(f"resources/{photo_path}"):
            try:
                pixmap = QPixmap(f"resources/{photo_path}")
                if not pixmap.isNull():
                    pixmap = pixmap.scaled(140, 140, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                    image_label.setPixmap(pixmap)
                else:
                    image_label.setText("Нет изображения")
            except:
                image_label.setText("Ошибка\nзагрузки")
        else:
            image_label.setText("Нет изображения")

        # Название товара
        name_label = QLabel(product.get('Наименование товара', 'Без названия'))
        name_label.setWordWrap(True)
        name_label.setAlignment(Qt.AlignCenter)
        name_label.setStyleSheet("font-weight: bold; font-size: 11px;")
        name_label.setMaximumHeight(40)

        # Цена
        price = float(product.get('Цена', 0))
        discount = float(product.get('Действующая скидка', 0))

        price_layout = QHBoxLayout()
        price_layout.setContentsMargins(0, 0, 0, 0)

        if discount > 0:
            # Цена со скидкой
            discounted_price = price * (1 - discount / 100)

            price_widget = QWidget()
            price_inner_layout = QVBoxLayout(price_widget)
            price_inner_layout.setContentsMargins(0, 0, 0, 0)

            # Оригинальная цена
            original_label = QLabel(f"{price:.2f} руб.")
            original_label.setStyleSheet("text-decoration: line-through; color: #6c757d; font-size: 10px;")

            # Цена со скидкой
            discounted_label = QLabel(f"{discounted_price:.2f} руб.")
            discounted_label.setStyleSheet("color: #dc3545; font-weight: bold; font-size: 12px;")

            # Скидка
            discount_label = QLabel(f"-{discount}%")
            discount_label.setStyleSheet("""
                background-color: #dc3545;
                color: white;
                padding: 1px 4px;
                border-radius: 3px;
                font-size: 9px;
            """)

            price_inner_layout.addWidget(original_label)
            price_inner_layout.addWidget(discounted_label)
            price_inner_layout.addWidget(discount_label)

            price_layout.addWidget(price_widget)

        else:
            # Обычная цена
            price_label = QLabel(f"{price:.2f} руб.")
            price_label.setStyleSheet("font-weight: bold; font-size: 12px;")
            price_layout.addWidget(price_label)

        price_layout.addStretch()

        # Кнопка добавления в корзину
        add_to_cart_btn = QPushButton("🛒 В корзину")
        add_to_cart_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border: none;
                padding: 5px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #218838;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
        """)

        # Проверяем наличие товара
        quantity = product.get('Кол-во на складе', 0)
        if quantity == 0:
            add_to_cart_btn.setText("Нет в наличии")
            add_to_cart_btn.setEnabled(False)
            add_to_cart_btn.setStyleSheet("""
                QPushButton {
                    background-color: #dc3545;
                    color: white;
                    border: none;
                    padding: 5px;
                    border-radius: 4px;
                }
            """)
        else:
            add_to_cart_btn.clicked.connect(lambda: self.add_to_cart(product))

        layout.addWidget(image_label)
        layout.addWidget(name_label)
        layout.addLayout(price_layout)
        layout.addWidget(add_to_cart_btn)

        widget.setFixedSize(180, 280)
        widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
            }
            QWidget:hover {
                border-color: #007bff;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
        """)

        return widget

    def load_orders(self):
        """Загрузка заказов текущего пользователя"""
        try:
            user_login = self.user_data.get('Логин', '') if self.user_data else ''
            orders = self.get_user_orders(user_login)
            print(f"DEBUG: Loaded {len(orders)} orders for user {user_login}")

            self.table_orders.setRowCount(len(orders))

            for row, order in enumerate(orders):
                self.table_orders.setItem(row, 0, QTableWidgetItem(str(order.get('Номер заказа', ''))))
                self.table_orders.setItem(row, 1, QTableWidgetItem(str(order.get('Дата заказа', ''))))

                # Статус
                status = order.get('Статус заказа', '')
                status_item = QTableWidgetItem(status)
                if status == 'Доставлен':
                    status_item.setBackground(Qt.green)
                elif status == 'В обработке':
                    status_item.setBackground(Qt.yellow)
                elif status == 'Отменен':
                    status_item.setBackground(Qt.red)
                self.table_orders.setItem(row, 2, status_item)

                # Сумма (заглушка)
                self.table_orders.setItem(row, 3, QTableWidgetItem("0.00 руб."))

                # Кнопка просмотра
                view_btn = QPushButton("👁️ Просмотреть")
                view_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #17a2b8;
                        color: white;
                        border: none;
                        padding: 5px;
                        border-radius: 4px;
                        font-size: 10px;
                    }
                    QPushButton:hover {
                        background-color: #138496;
                    }
                """)
                view_btn.clicked.connect(lambda checked, order_id=order.get('Номер заказа'): self.view_order(order_id))

                self.table_orders.setCellWidget(row, 4, view_btn)

        except Exception as e:
            print(f"DEBUG: Error loading orders: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить заказы: {e}")

    # def get_user_orders(self, user_login):
    #     """Получение заказов пользователя из БД"""
    #     try:
    #         query = """
    #             SELECT `Номер заказа`, `Дата заказа`, `Статус заказа`
    #             FROM `заказ_import`
    #             WHERE `ФИО авторизированного клиента` LIKE %s
    #             ORDER BY `Дата заказа` DESC
    #         """
    #         result = self.db.execute_query(query, (f"%{user