from PyQt5.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QGridLayout, \
    QMessageBox, QScrollArea
from PyQt5 import QtCore
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from new_ui_compiled.guest_ui import Ui_GuestWindow
from database.db_connector import DatabaseConnector
from database.tovar import Tovar
import os


class GuestWindow(QMainWindow, Ui_GuestWindow):
    def __init__(self, db, application):
        super().__init__()
        self.setupUi(self)
        self.db = db
        self.application = application
        self.tovar_manager = Tovar(self.db)

        print("DEBUG: GuestWindow initialized")

        # Подключение сигналов
        self.btn_logout.clicked.connect(self.handle_logout)
        self.btn_search.clicked.connect(self.handle_search)
        self.edit_search.returnPressed.connect(self.handle_search)
        self.btn_prev.clicked.connect(self.handle_prev_page)
        self.btn_next.clicked.connect(self.handle_next_page)
        self.combo_category.currentIndexChanged.connect(self.handle_filter_change)
        self.combo_sort.currentIndexChanged.connect(self.handle_filter_change)

        # Инициализация
        self.current_page = 1
        self.products_per_page = 8
        self.all_products = []

        # Загрузка реальных данных из БД
        self.load_categories()
        self.load_products()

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
        print("DEBUG: Guest logout")
        self.application.show_auth_window()

    def handle_search(self):
        self.current_page = 1
        self.load_products()

    def handle_prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.display_products()

    def handle_next_page(self):
        total_pages = max(1, (len(self.all_products) + self.products_per_page - 1) // self.products_per_page)
        if self.current_page < total_pages:
            self.current_page += 1
            self.display_products()

    def handle_filter_change(self):
        self.current_page = 1
        self.load_products()

    def load_products(self):
        """Загрузка товаров из базы данных с учетом фильтров"""
        try:
            search_term = self.edit_search.text().strip()
            category = self.combo_category.currentText()
            sort_by = self.combo_sort.currentText()

            print(f"DEBUG: Loading products - search: {search_term}, category: {category}, sort: {sort_by}")

            if search_term:
                self.all_products = self.tovar_manager.search_tovars(search_term) or []
            elif category != "Все категории":
                self.all_products = self.tovar_manager.get_tovar_by_category(category) or []
            else:
                self.all_products = self.tovar_manager.get_all_tovars() or []

            print(f"DEBUG: Found {len(self.all_products)} products")

            # Сортировка
            if sort_by == "По цене (возр.)":
                self.all_products.sort(key=lambda x: x.get('Цена', 0))
            elif sort_by == "По цене (убыв.)":
                self.all_products.sort(key=lambda x: x.get('Цена', 0), reverse=True)
            elif sort_by == "По названию":
                self.all_products.sort(key=lambda x: x.get('Наименование товара', ''))

            self.display_products()

        except Exception as e:
            print(f"DEBUG: Error loading products: {e}")
            QMessageBox.critical(self, "Ошибка", f"Не удалось загрузить товары: {e}")

    def clear_layout(self, layout):
        """Безопасная очистка layout"""
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()
            else:
                if item.layout():
                    self.clear_layout(item.layout())

    def display_products(self):
        """Отображение товаров на текущей странице"""
        # Безопасная очистка предыдущих товаров
        self.clear_layout(self.gridLayout_products)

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

        layout.addWidget(image_label)
        layout.addWidget(name_label)
        layout.addLayout(price_layout)

        widget.setFixedSize(180, 250)
        widget.setStyleSheet("""
            QWidget {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
            }
            QWidget:hover {
                border-color: #007bff;
            }
        """)

        return widget

    def closeEvent(self, event):
        """Очистка при закрытии окна"""
        self.clear_layout(self.gridLayout_products)
        super().closeEvent(event)