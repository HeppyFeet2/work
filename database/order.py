<<<<<<< HEAD
from database.db_connector import DatabaseConnector
from mysql.connector import Error
from datetime import datetime


class Order:
    def __init__(self, db_connector):
        self.db = db_connector
        if not self.db.connect():
            raise RuntimeError("Не удалось подключиться к базе данных")

    def execute_query(self, query, params=None, fetch_one=False):
        cursor = None
        try:
            cursor = self.db.connection.cursor(dictionary=True, buffered=True)
            cursor.execute(query, params or ())

            result = None
            if cursor.with_rows:
                if fetch_one:
                    result = cursor.fetchone()
                else:
                    result = cursor.fetchall()

            return result
        except Error as e:
            print(f"Ошибка выполнения запроса: {e}")
            return None
        finally:
            if cursor:
                cursor.close()

    def validate_order_data(self, order_number, article, order_date, delivery_date, pickup_address, client_name,
                            pickup_code, status):
        """Проверка корректности данных заказа"""
        if not all([order_number, article, order_date, pickup_address, client_name, pickup_code, status]):
            raise ValueError("Все обязательные поля должны быть заполнены")

        try:
            # Проверка формата даты (из примера виден формат DD.MM.YYYY)
            datetime.strptime(order_date, '%d.%m.%Y')
            if delivery_date:
                datetime.strptime(delivery_date, '%d.%m.%Y')
        except ValueError:
            raise ValueError("Некорректный формат даты (ожидается DD.MM.YYYY)")

        if len(pickup_code) < 3:
            raise ValueError("Код получения должен содержать минимум 3 символа")

        return True

    def order_exists(self, order_number):
        """Проверка существования заказа по номеру"""
        query = "SELECT 1 FROM `заказ_import` WHERE `Номер заказа` = %s LIMIT 1"
        return bool(self.execute_query(query, (order_number,), fetch_one=True))

    def create_order(self, order_number, article, order_date, pickup_address, client_name, pickup_code, status,
                     delivery_date=None, unknown_col=None, unknown_col0=None, unknown_col1=None, unknown_col2=None):
        """Создание заказа с проверками"""
        try:
            self.validate_order_data(order_number, article, order_date, delivery_date, pickup_address, client_name,
                                     pickup_code, status)

            if self.order_exists(order_number):
                raise ValueError("Заказ с таким номером уже существует")

            query = """
            INSERT INTO `заказ_import` (
                `Номер заказа`, `Артикул заказа`, `Дата заказа`, `Дата доставки`,
                `Адрес пункта выдачи`, `ФИО авторизированного клиента`, `Код для получения`,
                `Статус заказа`, `MyUnknownColumn`, `MyUnknownColumn_[0]`,
                `MyUnknownColumn_[1]`, `MyUnknownColumn_[2]`
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            cursor = None
            try:
                cursor = self.db.connection.cursor()
                cursor.execute(query, (
                    order_number, article, order_date, delivery_date, pickup_address,
                    client_name, pickup_code, status, unknown_col, unknown_col0,
                    unknown_col1, unknown_col2
                ))
                self.db.connection.commit()
                return True
            except Error as e:
                self.db.connection.rollback()
                print(f"Ошибка создания заказа: {e}")
                return False
            finally:
                if cursor:
                    cursor.close()

        except ValueError as e:
            print(f"Ошибка валидации: {e}")
            return False
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")
            return False

    def delete_order(self, order_number):
        """Удаление заказа по номеру"""
        if not order_number:
            print("Номер заказа не может быть пустым")
            return False

        if not self.order_exists(order_number):
            print("Заказ с таким номером не существует")
            return False

        query = "DELETE FROM `заказ_import` WHERE `Номер заказа` = %s"

        cursor = None
        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query, (order_number,))
            self.db.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            self.db.connection.rollback()
            print(f"Ошибка удаления заказа: {e}")
            return False
        finally:
            if cursor:
                cursor.close()

    def update_order_status(self, order_number, new_status):
        """Обновление статуса заказа"""
        if not order_number or not new_status:
            print("Номер заказа и новый статус не могут быть пустыми")
            return False

        if not self.order_exists(order_number):
            print("Заказ с таким номером не существует")
            return False

        query = "UPDATE `заказ_import` SET `Статус заказа` = %s WHERE `Номер заказа` = %s"

        cursor = None
        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query, (new_status, order_number))
            self.db.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            self.db.connection.rollback()
            print(f"Ошибка обновления статуса заказа: {e}")
            return False
        finally:
            if cursor:
                cursor.close()

    def get_order_by_number(self, order_number):
        """Получение заказа по номеру"""
        if not order_number:
            print("Номер заказа не может быть пустым")
            return None

        query = "SELECT * FROM `заказ_import` WHERE `Номер заказа` = %s"
        return self.execute_query(query, (order_number,), fetch_one=True)

    def get_orders_by_client(self, client_name):
        """Получение заказов по ФИО клиента"""
        if not client_name:
            print("ФИО клиента не может быть пустым")
            return None

        query = "SELECT * FROM `заказ_import` WHERE `ФИО авторизированного клиента` LIKE %s"
        return self.execute_query(query, (f"%{client_name}%",), fetch_one=False)

    def get_orders_by_status(self, status):
        """Получение заказов по статусу"""
        if not status:
            print("Статус не может быть пустым")
            return None

        query = "SELECT * FROM `заказ_import` WHERE `Статус заказа` = %s"
        return self.execute_query(query, (status,), fetch_one=False)

    def get_all_orders(self):
        """Получение всех заказов"""
        query = "SELECT * FROM `заказ_import`"
        return self.execute_query(query, fetch_one=False)

    def get_orders_by_pickup_address(self, address_id):
        """Получение заказов по адресу пункта выдачи"""
        if not address_id:
            print("ID адреса не может быть пустым")
            return None

        query = "SELECT * FROM `заказ_import` WHERE `Адрес пункта выдачи` = %s"
        return self.execute_query(query, (address_id,), fetch_one=False)


if __name__ == "__main__":
    try:
        # Подключаемся к БД
        conn = DatabaseConnector()
        order_manager = Order(conn)

        # 1. Тест создания заказа
        print("\n=== Тест создания заказа ===")
        created = order_manager.create_order(
            order_number="11",
            article="B32053,5,G43254,1",
            order_date="05.04.2025",
            pickup_address="5",
            client_name="Иванов Иван Иванович",
            pickup_code="911",
            status="Новый",
            delivery_date="30.04.2025"
        )
        print(f"Заказ создан: {created}")

        # 2. Тест поиска заказа
        print("\n=== Тест поиска заказа ===")
        order = order_manager.get_order_by_number("11")
        print(f"Найден заказ: {order}")

        # 3. Тест обновления статуса
        print("\n=== Тест обновления статуса ===")
        updated = order_manager.update_order_status("11", "В обработке")
        print(f"Статус обновлен: {updated}")
        updated_order = order_manager.get_order_by_number("11")
        print(f"Обновленный заказ: {updated_order}")

        # 4. Тест поиска по клиенту
        print("\n=== Тест поиска по клиенту ===")
        client_orders = order_manager.get_orders_by_client("Иванов")
        if client_orders:
            print(f"Найдено заказов: {len(client_orders)}")
        else:
            print("Заказы не найдены")

        # 5. Тест поиска по адресу пункта выдачи
        print("\n=== Тест поиска по адресу пункта выдачи ===")
        address_orders = order_manager.get_orders_by_pickup_address("5")
        if address_orders:
            print(f"Найдено заказов для адреса 5: {len(address_orders)}")
        else:
            print("Заказы не найдены")

        # # 6. Тест удаления заказа
        # print("\n=== Тест удаления заказа ===")
        # deleted = order_manager.delete_order("11")
        # print(f"Заказ удален: {deleted}")

    except Exception as e:
        print(f"Произошла ошибка: {e}")
    finally:
        if 'conn' in locals():
=======
from database.db_connector import DatabaseConnector
from mysql.connector import Error
from datetime import datetime


class Order:
    def __init__(self, db_connector):
        self.db = db_connector
        if not self.db.connect():
            raise RuntimeError("Не удалось подключиться к базе данных")

    def execute_query(self, query, params=None, fetch_one=False):
        cursor = None
        try:
            cursor = self.db.connection.cursor(dictionary=True, buffered=True)
            cursor.execute(query, params or ())

            result = None
            if cursor.with_rows:
                if fetch_one:
                    result = cursor.fetchone()
                else:
                    result = cursor.fetchall()

            return result
        except Error as e:
            print(f"Ошибка выполнения запроса: {e}")
            return None
        finally:
            if cursor:
                cursor.close()

    def validate_order_data(self, order_number, article, order_date, delivery_date, pickup_address, client_name,
                            pickup_code, status):
        """Проверка корректности данных заказа"""
        if not all([order_number, article, order_date, pickup_address, client_name, pickup_code, status]):
            raise ValueError("Все обязательные поля должны быть заполнены")

        try:
            # Проверка формата даты (из примера виден формат DD.MM.YYYY)
            datetime.strptime(order_date, '%d.%m.%Y')
            if delivery_date:
                datetime.strptime(delivery_date, '%d.%m.%Y')
        except ValueError:
            raise ValueError("Некорректный формат даты (ожидается DD.MM.YYYY)")

        if len(pickup_code) < 3:
            raise ValueError("Код получения должен содержать минимум 3 символа")

        return True

    def order_exists(self, order_number):
        """Проверка существования заказа по номеру"""
        query = "SELECT 1 FROM `заказ_import` WHERE `Номер заказа` = %s LIMIT 1"
        return bool(self.execute_query(query, (order_number,), fetch_one=True))

    def create_order(self, order_number, article, order_date, pickup_address, client_name, pickup_code, status,
                     delivery_date=None, unknown_col=None, unknown_col0=None, unknown_col1=None, unknown_col2=None):
        """Создание заказа с проверками"""
        try:
            self.validate_order_data(order_number, article, order_date, delivery_date, pickup_address, client_name,
                                     pickup_code, status)

            if self.order_exists(order_number):
                raise ValueError("Заказ с таким номером уже существует")

            query = """
            INSERT INTO `заказ_import` (
                `Номер заказа`, `Артикул заказа`, `Дата заказа`, `Дата доставки`,
                `Адрес пункта выдачи`, `ФИО авторизированного клиента`, `Код для получения`,
                `Статус заказа`, `MyUnknownColumn`, `MyUnknownColumn_[0]`,
                `MyUnknownColumn_[1]`, `MyUnknownColumn_[2]`
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            cursor = None
            try:
                cursor = self.db.connection.cursor()
                cursor.execute(query, (
                    order_number, article, order_date, delivery_date, pickup_address,
                    client_name, pickup_code, status, unknown_col, unknown_col0,
                    unknown_col1, unknown_col2
                ))
                self.db.connection.commit()
                return True
            except Error as e:
                self.db.connection.rollback()
                print(f"Ошибка создания заказа: {e}")
                return False
            finally:
                if cursor:
                    cursor.close()

        except ValueError as e:
            print(f"Ошибка валидации: {e}")
            return False
        except Exception as e:
            print(f"Неожиданная ошибка: {e}")
            return False

    def delete_order(self, order_number):
        """Удаление заказа по номеру"""
        if not order_number:
            print("Номер заказа не может быть пустым")
            return False

        if not self.order_exists(order_number):
            print("Заказ с таким номером не существует")
            return False

        query = "DELETE FROM `заказ_import` WHERE `Номер заказа` = %s"

        cursor = None
        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query, (order_number,))
            self.db.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            self.db.connection.rollback()
            print(f"Ошибка удаления заказа: {e}")
            return False
        finally:
            if cursor:
                cursor.close()

    def update_order_status(self, order_number, new_status):
        """Обновление статуса заказа"""
        if not order_number or not new_status:
            print("Номер заказа и новый статус не могут быть пустыми")
            return False

        if not self.order_exists(order_number):
            print("Заказ с таким номером не существует")
            return False

        query = "UPDATE `заказ_import` SET `Статус заказа` = %s WHERE `Номер заказа` = %s"

        cursor = None
        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query, (new_status, order_number))
            self.db.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            self.db.connection.rollback()
            print(f"Ошибка обновления статуса заказа: {e}")
            return False
        finally:
            if cursor:
                cursor.close()

    def get_order_by_number(self, order_number):
        """Получение заказа по номеру"""
        if not order_number:
            print("Номер заказа не может быть пустым")
            return None

        query = "SELECT * FROM `заказ_import` WHERE `Номер заказа` = %s"
        return self.execute_query(query, (order_number,), fetch_one=True)

    def get_orders_by_client(self, client_name):
        """Получение заказов по ФИО клиента"""
        if not client_name:
            print("ФИО клиента не может быть пустым")
            return None

        query = "SELECT * FROM `заказ_import` WHERE `ФИО авторизированного клиента` LIKE %s"
        return self.execute_query(query, (f"%{client_name}%",), fetch_one=False)

    def get_orders_by_status(self, status):
        """Получение заказов по статусу"""
        if not status:
            print("Статус не может быть пустым")
            return None

        query = "SELECT * FROM `заказ_import` WHERE `Статус заказа` = %s"
        return self.execute_query(query, (status,), fetch_one=False)

    def get_all_orders(self):
        """Получение всех заказов"""
        query = "SELECT * FROM `заказ_import`"
        return self.execute_query(query, fetch_one=False)

    def get_orders_by_pickup_address(self, address_id):
        """Получение заказов по адресу пункта выдачи"""
        if not address_id:
            print("ID адреса не может быть пустым")
            return None

        query = "SELECT * FROM `заказ_import` WHERE `Адрес пункта выдачи` = %s"
        return self.execute_query(query, (address_id,), fetch_one=False)


if __name__ == "__main__":
    try:
        # Подключаемся к БД
        conn = DatabaseConnector()
        order_manager = Order(conn)

        # 1. Тест создания заказа
        print("\n=== Тест создания заказа ===")
        created = order_manager.create_order(
            order_number="11",
            article="B32053,5,G43254,1",
            order_date="05.04.2025",
            pickup_address="5",
            client_name="Иванов Иван Иванович",
            pickup_code="911",
            status="Новый",
            delivery_date="30.04.2025"
        )
        print(f"Заказ создан: {created}")

        # 2. Тест поиска заказа
        print("\n=== Тест поиска заказа ===")
        order = order_manager.get_order_by_number("11")
        print(f"Найден заказ: {order}")

        # 3. Тест обновления статуса
        print("\n=== Тест обновления статуса ===")
        updated = order_manager.update_order_status("11", "В обработке")
        print(f"Статус обновлен: {updated}")
        updated_order = order_manager.get_order_by_number("11")
        print(f"Обновленный заказ: {updated_order}")

        # 4. Тест поиска по клиенту
        print("\n=== Тест поиска по клиенту ===")
        client_orders = order_manager.get_orders_by_client("Иванов")
        if client_orders:
            print(f"Найдено заказов: {len(client_orders)}")
        else:
            print("Заказы не найдены")

        # 5. Тест поиска по адресу пункта выдачи
        print("\n=== Тест поиска по адресу пункта выдачи ===")
        address_orders = order_manager.get_orders_by_pickup_address("5")
        if address_orders:
            print(f"Найдено заказов для адреса 5: {len(address_orders)}")
        else:
            print("Заказы не найдены")

        # # 6. Тест удаления заказа
        # print("\n=== Тест удаления заказа ===")
        # deleted = order_manager.delete_order("11")
        # print(f"Заказ удален: {deleted}")

    except Exception as e:
        print(f"Произошла ошибка: {e}")
    finally:
        if 'conn' in locals():
>>>>>>> 86ec8be2851bc71465700d839221d630a2f0cd9f
            conn.disconnect()