<<<<<<< HEAD
from database.db_connector import DatabaseConnector
from mysql.connector import Error


class Points:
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

    def get_all_points(self):
        """Получение всех пунктов выдачи"""
        query = "SELECT * FROM `пункты выдачи_import`"
        return self.execute_query(query, fetch_one=False)

    def get_point_by_id(self, point_id):
        """Получение пункта выдачи по ID"""
        if not point_id:
            print("ID пункта выдачи не может быть пустым")
            return None

        query = "SELECT * FROM `пункты выдачи_import` WHERE `420151` = %s"
        return self.execute_query(query, (point_id,), fetch_one=True)

    def search_points_by_street(self, street):
        """Поиск пунктов выдачи по улице"""
        if not street:
            print("Название улицы не может быть пустым")
            return None

        query = "SELECT * FROM `пункты выдачи_import` WHERE `ул. Вишневая` LIKE %s"
        return self.execute_query(query, (f"%{street}%",), fetch_one=False)

    def get_points_by_house_number(self, house_number):
        """Получение пунктов выдачи по номеру дома"""
        if not house_number:
            print("Номер дома не может быть пустым")
            return None

        query = "SELECT * FROM `пункты выдачи_import` WHERE `32` = %s"
        return self.execute_query(query, (house_number,), fetch_one=False)

    def get_full_address(self, point_id):
        """Получение полного адреса пункта выдачи"""
        point = self.get_point_by_id(point_id)
        if not point:
            return None

        # Формируем адрес из всех компонентов
        city = point.get('г. Лесной', '')
        street = point.get('ул. Вишневая', '')
        house = point.get('32', '')

        return f"{city}, {street}, {house}".strip(", ")

    def add_point(self, point_id, city, street, house_number):
        """Добавление нового пункта выдачи"""
        try:
            if not all([point_id, city, street, house_number]):
                raise ValueError("Все поля должны быть заполнены")

            if self.get_point_by_id(point_id):
                raise ValueError("Пункт выдачи с таким ID уже существует")

            query = """
            INSERT INTO `пункты выдачи_import` (
                `420151`, `г. Лесной`, `ул. Вишневая`, `32`
            ) VALUES (%s, %s, %s, %s)
            """

            cursor = None
            try:
                cursor = self.db.connection.cursor()
                cursor.execute(query, (point_id, city, street, house_number))
                self.db.connection.commit()
                return True
            except Error as e:
                self.db.connection.rollback()
                print(f"Ошибка добавления пункта выдачи: {e}")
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

    def delete_point(self, point_id):
        """Удаление пункта выдачи по ID"""
        if not point_id:
            print("ID пункта выдачи не может быть пустым")
            return False

        if not self.get_point_by_id(point_id):
            print("Пункт выдачи с таким ID не существует")
            return False

        query = "DELETE FROM `пункты выдачи_import` WHERE `420151` = %s"

        cursor = None
        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query, (point_id,))
            self.db.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            self.db.connection.rollback()
            print(f"Ошибка удаления пункта выдачи: {e}")
            return False
        finally:
            if cursor:
                cursor.close()


if __name__ == "__main__":
    try:
        # Подключаемся к БД
        conn = DatabaseConnector()
        points_manager = Points(conn)

        # 1. Тест получения всех пунктов выдачи
        print("\n=== Тест получения всех пунктов выдачи ===")
        all_points = points_manager.get_all_points()
        if all_points:
            print(f"Найдено пунктов выдачи: {len(all_points)}")
            for point in all_points[:3]:  # Выводим первые 3 для примера
                print(f"ID: {point['420151']}, Адрес: {points_manager.get_full_address(point['420151'])}")
        else:
            print("Пункты выдачи не найдены")

        # 2. Тест поиска по ID
        print("\n=== Тест поиска по ID ===")
        test_id = "420151"  # Используем существующий ID из таблицы
        point = points_manager.get_point_by_id(test_id)
        if point:
            print(f"Найден пункт выдачи: {point}")
            print(f"Полный адрес: {points_manager.get_full_address(test_id)}")
        else:
            print("Пункт выдачи не найден")

        # 3. Тест поиска по улице
        print("\n=== Тест поиска по улице ===")
        street_points = points_manager.search_points_by_street("Вишневая")
        if street_points:
            print(f"Найдено пунктов на улице: {len(street_points)}")
        else:
            print("Пункты выдачи не найдены")

        # 4. Тест поиска по номеру дома
        print("\n=== Тест поиска по номеру дома ===")
        house_points = points_manager.get_points_by_house_number("32")
        if house_points:
            print(f"Найдено пунктов с номером дома 32: {len(house_points)}")
        else:
            print("Пункты выдачи не найдены")

        # 5. Тест добавления нового пункта
        print("\n=== Тест добавления нового пункта ===")
        added = points_manager.add_point(
            point_id="999999",
            city="г. Лесной",
            street="ул. Новая Тестовая",
            house_number="99"
        )
        print(f"Пункт выдачи добавлен: {added}")

        # # 6. Тест удаления пункта
        # print("\n=== Тест удаления пункта ===")
        # deleted = points_manager.delete_point("999999")
        # print(f"Пункт выдачи удален: {deleted}")

    except Exception as e:
        print(f"Произошла ошибка: {e}")
    finally:
        if 'conn' in locals():
=======
from database.db_connector import DatabaseConnector
from mysql.connector import Error


class Points:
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

    def get_all_points(self):
        """Получение всех пунктов выдачи"""
        query = "SELECT * FROM `пункты выдачи_import`"
        return self.execute_query(query, fetch_one=False)

    def get_point_by_id(self, point_id):
        """Получение пункта выдачи по ID"""
        if not point_id:
            print("ID пункта выдачи не может быть пустым")
            return None

        query = "SELECT * FROM `пункты выдачи_import` WHERE `420151` = %s"
        return self.execute_query(query, (point_id,), fetch_one=True)

    def search_points_by_street(self, street):
        """Поиск пунктов выдачи по улице"""
        if not street:
            print("Название улицы не может быть пустым")
            return None

        query = "SELECT * FROM `пункты выдачи_import` WHERE `ул. Вишневая` LIKE %s"
        return self.execute_query(query, (f"%{street}%",), fetch_one=False)

    def get_points_by_house_number(self, house_number):
        """Получение пунктов выдачи по номеру дома"""
        if not house_number:
            print("Номер дома не может быть пустым")
            return None

        query = "SELECT * FROM `пункты выдачи_import` WHERE `32` = %s"
        return self.execute_query(query, (house_number,), fetch_one=False)

    def get_full_address(self, point_id):
        """Получение полного адреса пункта выдачи"""
        point = self.get_point_by_id(point_id)
        if not point:
            return None

        # Формируем адрес из всех компонентов
        city = point.get('г. Лесной', '')
        street = point.get('ул. Вишневая', '')
        house = point.get('32', '')

        return f"{city}, {street}, {house}".strip(", ")

    def add_point(self, point_id, city, street, house_number):
        """Добавление нового пункта выдачи"""
        try:
            if not all([point_id, city, street, house_number]):
                raise ValueError("Все поля должны быть заполнены")

            if self.get_point_by_id(point_id):
                raise ValueError("Пункт выдачи с таким ID уже существует")

            query = """
            INSERT INTO `пункты выдачи_import` (
                `420151`, `г. Лесной`, `ул. Вишневая`, `32`
            ) VALUES (%s, %s, %s, %s)
            """

            cursor = None
            try:
                cursor = self.db.connection.cursor()
                cursor.execute(query, (point_id, city, street, house_number))
                self.db.connection.commit()
                return True
            except Error as e:
                self.db.connection.rollback()
                print(f"Ошибка добавления пункта выдачи: {e}")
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

    def delete_point(self, point_id):
        """Удаление пункта выдачи по ID"""
        if not point_id:
            print("ID пункта выдачи не может быть пустым")
            return False

        if not self.get_point_by_id(point_id):
            print("Пункт выдачи с таким ID не существует")
            return False

        query = "DELETE FROM `пункты выдачи_import` WHERE `420151` = %s"

        cursor = None
        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query, (point_id,))
            self.db.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            self.db.connection.rollback()
            print(f"Ошибка удаления пункта выдачи: {e}")
            return False
        finally:
            if cursor:
                cursor.close()


if __name__ == "__main__":
    try:
        # Подключаемся к БД
        conn = DatabaseConnector()
        points_manager = Points(conn)

        # 1. Тест получения всех пунктов выдачи
        print("\n=== Тест получения всех пунктов выдачи ===")
        all_points = points_manager.get_all_points()
        if all_points:
            print(f"Найдено пунктов выдачи: {len(all_points)}")
            for point in all_points[:3]:  # Выводим первые 3 для примера
                print(f"ID: {point['420151']}, Адрес: {points_manager.get_full_address(point['420151'])}")
        else:
            print("Пункты выдачи не найдены")

        # 2. Тест поиска по ID
        print("\n=== Тест поиска по ID ===")
        test_id = "420151"  # Используем существующий ID из таблицы
        point = points_manager.get_point_by_id(test_id)
        if point:
            print(f"Найден пункт выдачи: {point}")
            print(f"Полный адрес: {points_manager.get_full_address(test_id)}")
        else:
            print("Пункт выдачи не найден")

        # 3. Тест поиска по улице
        print("\n=== Тест поиска по улице ===")
        street_points = points_manager.search_points_by_street("Вишневая")
        if street_points:
            print(f"Найдено пунктов на улице: {len(street_points)}")
        else:
            print("Пункты выдачи не найдены")

        # 4. Тест поиска по номеру дома
        print("\n=== Тест поиска по номеру дома ===")
        house_points = points_manager.get_points_by_house_number("32")
        if house_points:
            print(f"Найдено пунктов с номером дома 32: {len(house_points)}")
        else:
            print("Пункты выдачи не найдены")

        # 5. Тест добавления нового пункта
        print("\n=== Тест добавления нового пункта ===")
        added = points_manager.add_point(
            point_id="999999",
            city="г. Лесной",
            street="ул. Новая Тестовая",
            house_number="99"
        )
        print(f"Пункт выдачи добавлен: {added}")

        # # 6. Тест удаления пункта
        # print("\n=== Тест удаления пункта ===")
        # deleted = points_manager.delete_point("999999")
        # print(f"Пункт выдачи удален: {deleted}")

    except Exception as e:
        print(f"Произошла ошибка: {e}")
    finally:
        if 'conn' in locals():
>>>>>>> 86ec8be2851bc71465700d839221d630a2f0cd9f
            conn.disconnect()