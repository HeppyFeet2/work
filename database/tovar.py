<<<<<<< HEAD
from database.db_connector import DatabaseConnector
from mysql.connector import Error
import re

class Tovar:
    def __init__(self, db_connector):
        self.db = db_connector
        if not self.db.connect():
            raise RuntimeError("Error 1")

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
            print(f"Error 2 {e}")
            return None
        finally:
            if cursor:
                cursor.close()

    def validate_tovar_data(self, article, name, unit, price, supplier, manufacturer, category, discount, quantity, description):

        if not all([article, name, unit, price, supplier, manufacturer, category]):
            raise ValueError("Error 3")

        if not re.match(r'^[0-9]+$', article):
            raise ValueError("Error 4")

        if not isinstance(price, (int, float)) or price <= 0:
            raise ValueError("Error 5")

        if discount < 0 or discount > 100:
            raise ValueError("Error 6")

        if quantity < 0:
            raise ValueError("Error 7")

        return True

    def tovar_exists(self, article):
        query = "SELECT 1 FROM tovar WHERE `Артикул` = %s LIMIT 1"
        return bool(self.execute_query(query, (article,), fetch_one=True))

    def create_tovar(self, article, name, unit, price, supplier, manufacturer, category,
                     discount=0, quantity=0, description=None, photo=None):
        try:
            # Проверяем, что товара еще нет в базе
            if self.tovar_exists(article):
                print(f"Товар с артикулом {article} уже существует")
                return False
            self.validate_tovar_data(article,name, unit, price, supplier, manufacturer, category, discount, quantity, description)

            if self.tovar_exists(article):
                raise ValueError("Error 8")

            query = """
                INSERT INTO tovar (
                `Артикул`, `Наименование товара`, `Единица измерения`, `Цена`, 
                `Поставщик`, `Производитель`, `Категория товара`, `Действующая скидка`,
                `Кол-во на складе`, `Описание товара`,`Фото`
                ) VALUES  (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            cursor = None
            try:
                cursor = self.db.connection.cursor()
                cursor.execute(query, (article, name, unit, price, supplier,manufacturer,category,discount,quantity,description, photo))
                self.db.connection.commit()
                return True

            except Error as e:
                self.db.connection.rollback()
                print(f"Error 9 {e}")
                return False
            finally:
                if cursor:
                    cursor.close()

        except ValueError as e:
            print(f"Error falidacii {e}")
            return False
        except Exception as e:
            print(f"Not now Error {e}")
            return False

    def delete_tovar(self, article):
        if not article:
            print("Error 10")
            return False

        if not self.tovar_exists(article):
            print("Error 11")
            return False


        query = "DELETE FROM tovar WHERE `Артикул` = %s"

        cursor = None

        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query,(article,))
            self.db.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            self.db.connection.rollback()
            print(f"Error 12 {e}")
            return False
        finally:
            if cursor:
                cursor.close()

    def update_tovar(self, article, name=None, unit=None, price=None, supplier=None,
                     manufacturer=None, category=None, discount=None, quantity=None,
                     description=None, photo=None):
        if not article:
            print("Error 10")
            return False

        if not self.tovar_exists(article):
            print("Error 11")
            return False

        updates = []
        params = []

        if name is not None:
            if not name:
                print('empty 1')
                return False
            updates.append("`Наименование товара` = %s")
            params.append(name)
        if unit is not None:
            if not unit:
                print('empty 2')
                return False
            updates.append("`Единица измерения` = %s")
            params.append(unit)
        if price is not None:
            if not isinstance(price, (int, float)) or price <= 0:
                print('empty 3')
                return False
            updates.append("`Цена` = %s")
            params.append(price)
        if supplier is not None:
            if not supplier:
                print('empty 4')
                return False
            updates.append("`Поставщик` = %s")
            params.append(supplier)
        if manufacturer is not None:
            if not manufacturer:
                print('empty 5')
                return False
            updates.append("`Производитель` = %s")
            params.append(manufacturer)
        if category is not None:
            if not category:
                print('empty 6')
                return False
            updates.append("`Категория товара` = %s")
            params.append(category)
        if discount is not None:
            if discount < 0 or discount > 100:
                print('empty 7')
                return False
            updates.append("`Действующая скидка` = %s")
            params.append(discount)
        if quantity is not None:
            if quantity < 0:
                print('empty 8')
                return False
            updates.append("`Кол-во на складе` = %s")
            params.append(quantity)
        if description is not None:
            updates.append("`Описание товара` = %s")
            params.append(description)
        if photo is not None:
            updates.append("`Фото` = %s")
            params.append(photo)

        query = f"UPDATE tovar SET {', '.join(updates)} WHERE `Артикул` = %s"
        params.append(article)

        cursor = None
        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query, params)
            self.db.connection.commit()
            return cursor.rowcount
        except Error as e:
            self.db.connection.rollback()
            print(f"Error 13 {e}")
            return False
        finally:
            if cursor:
                cursor.close()


    def get_tovar_by_article(self, article):
        if not article:
            print("Error 14")
            return None

        query = "SELECT * FROM tovar WHERE `Артикул` = %s"
        return self.execute_query(query, (article,), fetch_one=True)

    def get_tovar_by_category(self, category):
        if not category:
            print("Error 15")
            return None

        query = "SELECT * FROM tovar WHERE `Категория товара` = %s"
        return  self.execute_query(query, (category,), fetch_one=False)

    def get_all_tovars(self):
        query = "SELECT * FROM tovar"
        return self.execute_query(query, fetch_one=False)

    def search_tovars(self, search_term):
        if not search_term:
            print("Error 16")
            return None

        query = "SELECT * FROM tovar WHERE `Наименование товара` LIKE %s"
        return self.execute_query(query, (f"%{search_term}%",), fetch_one=False)

    def get_tovars_with_discount(self):
        query = "SELECT * FROM tovar WHERE `Действующая скидка` > 0"
        return self.execute_query(query, fetch_one=False)

    def update_quantity(self, article, quantity_change):
        if not article:
            print("Артикул не может быть пустым")
            return False

        current_tovar = self.get_tovar_by_article(article)
        if not current_tovar:
            print(f"Товар с артикулом {article} не найден")
            return False

        new_quantity = current_tovar['Кол-во на складе'] + quantity_change
        if new_quantity < 0:
            print("Недостаточно товара на складе для такого уменьшения")
            return False

        return self.update_tovar(article, quantity=new_quantity)

if __name__ == "__main__":
    try:
        # Подключаемся к БД
        conn = DatabaseConnector()
        tovar_manager = Tovar(conn)

        # # 1. Тест создания товара (с ошибками)
        # print("\n=== Тест создания товара ===")
        # # Попытка создать товар с пустыми данными
        # print("Попытка создать товар с пустыми данными:")
        # print(tovar_manager.create_tovar("", "", "", 0, "", "", ""))  # False
        #
        # # Попытка создать товар с некорректным артикулом
        # print("\nПопытка создать товар с некорректным артикулом:")
        # print(tovar_manager.create_tovar(
        #     article="123abc",
        #     name="Кроссовки",
        #     unit="пара",
        #     price=5000,
        #     supplier="Nike",
        #     manufacturer="Nike",
        #     category="Обувь"
        # ))  # False

        # Создание корректного товара
        print("\nСоздание корректного товара:")
        created = tovar_manager.create_tovar(
            article="11223344",
            name="Кроссовки Nike Air Max",
            unit="пара",
            price=12000,
            supplier="Nike",
            manufacturer="Nike",
            category="Обувь",
            discount=15,
            quantity=10,
            description="Удобные кроссовки для бега"
        )
        print(f"Товар создан: {created}")  # True

        # # Попытка создать товар с существующим артикулом
        # print("\nПопытка создать товар с существующим артикулом:")
        # print(tovar_manager.create_tovar(
        #     article="11223344",
        #     name="Кроссовки Adidas",
        #     unit="пара",
        #     price=8000,
        #     supplier="Adidas",
        #     manufacturer="Adidas",
        #     category="Обувь"
        # ))  # False

        # 2. Тест поиска товара
        print("\n=== Тест поиска товара ===")
        # Поиск существующего товара
        print("Поиск существующего товара:")
        tovar = tovar_manager.get_tovar_by_article("11223344")
        print(f"Найден товар: {tovar}")

        # # Поиск несуществующего товара
        # print("\nПоиск несуществующего товара:")
        # print(tovar_manager.get_tovar_by_article("999999"))  # None

        # 3. Тест обновления товара
        print("\n=== Тест обновления товара ===")
        # Обновление с некорректными данными
        # print("Попытка обновления с отрицательной ценой:")
        # print(tovar_manager.update_tovar(
        #     article="123456",
        #     price=-100
        # ))  # False

        # Корректное обновление
        print("\nКорректное обновление:")
        updated = tovar_manager.update_tovar(
            article="11223344",
            price=133333,
            discount=80,
            quantity=666
        )
        print(f"Обновление успешно: {updated}")  # True

        # Проверка обновленных данных
        updated_tovar = tovar_manager.get_tovar_by_article("11223344")
        print(f"Обновленные данные: {updated_tovar}")

        # 4. Тест поиска по категории
        print("\n=== Тест поиска по категории ===")
        category_tovars = tovar_manager.get_tovar_by_category("Обувь")
        if category_tovars:
            print(f"Найдено товаров в категории: {len(category_tovars)}")
        else:
            print("Товары в категории не найдены")

        # 5. Тест поиска по наименованию
        print("\n=== Тест поиска по наименованию ===")
        search_results = tovar_manager.search_tovars("Nike")
        if search_results:
            print(f"Найдено товаров: {len(search_results)}")
        else:
            print("Товары не найдены")

        # 6. Тест получения товаров со скидкой
        print("\n=== Тест получения товаров со скидкой ===")
        discount_tovars = tovar_manager.get_tovars_with_discount()
        if discount_tovars:
            print(f"Найдено товаров со скидкой: {len(discount_tovars)}")
        else:
            print("Товары со скидкой не найдены")

        # 7. Тест обновления количества
        print("\n=== Тест обновления количества ===")
        # Уменьшение количества
        print("Уменьшение количества на 5:")
        print(tovar_manager.update_quantity("11223344", -5))  # True

        # Проверка нового количества
        tovar = tovar_manager.get_tovar_by_article("123456")
        print(f"Новое количество: {tovar['Кол-во на складе']}")

        # Попытка уменьшить больше чем есть
        print("\nПопытка уменьшить больше чем есть:")
        print(tovar_manager.update_quantity("123456", -20))  # False

        # 8. Тест удаления товара
        print("\n=== Тест удаления товара ===")
        # Попытка удалить несуществующий товар
        print("Попытка удалить несуществующий товар:")
        print(tovar_manager.delete_tovar("999999"))  # False

        # # Удаление существующего товара
        # print("\nУдаление существующего товара:")
        # deleted = tovar_manager.delete_tovar("123456")
        # print(f"Товар удален: {deleted}")  # True

    except Exception as e:
        print(f"Произошла ошибка: {e}")
    finally:
        if 'conn' in locals():
=======
from database.db_connector import DatabaseConnector
from mysql.connector import Error
import re

class Tovar:
    def __init__(self, db_connector):
        self.db = db_connector
        if not self.db.connect():
            raise RuntimeError("Error 1")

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
            print(f"Error 2 {e}")
            return None
        finally:
            if cursor:
                cursor.close()

    def validate_tovar_data(self, article, name, unit, price, supplier, manufacturer, category, discount, quantity, description):

        if not all([article, name, unit, price, supplier, manufacturer, category]):
            raise ValueError("Error 3")

        if not re.match(r'^[0-9]+$', article):
            raise ValueError("Error 4")

        if not isinstance(price, (int, float)) or price <= 0:
            raise ValueError("Error 5")

        if discount < 0 or discount > 100:
            raise ValueError("Error 6")

        if quantity < 0:
            raise ValueError("Error 7")

        return True

    def tovar_exists(self, article):
        query = "SELECT 1 FROM tovar WHERE `Артикул` = %s LIMIT 1"
        return bool(self.execute_query(query, (article,), fetch_one=True))

    def create_tovar(self, article, name, unit, price, supplier, manufacturer, category,
                     discount=0, quantity=0, description=None, photo=None):
        try:
            # Проверяем, что товара еще нет в базе
            if self.tovar_exists(article):
                print(f"Товар с артикулом {article} уже существует")
                return False
            self.validate_tovar_data(article,name, unit, price, supplier, manufacturer, category, discount, quantity, description)

            if self.tovar_exists(article):
                raise ValueError("Error 8")

            query = """
                INSERT INTO tovar (
                `Артикул`, `Наименование товара`, `Единица измерения`, `Цена`, 
                `Поставщик`, `Производитель`, `Категория товара`, `Действующая скидка`,
                `Кол-во на складе`, `Описание товара`,`Фото`
                ) VALUES  (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            cursor = None
            try:
                cursor = self.db.connection.cursor()
                cursor.execute(query, (article, name, unit, price, supplier,manufacturer,category,discount,quantity,description, photo))
                self.db.connection.commit()
                return True

            except Error as e:
                self.db.connection.rollback()
                print(f"Error 9 {e}")
                return False
            finally:
                if cursor:
                    cursor.close()

        except ValueError as e:
            print(f"Error falidacii {e}")
            return False
        except Exception as e:
            print(f"Not now Error {e}")
            return False

    def delete_tovar(self, article):
        if not article:
            print("Error 10")
            return False

        if not self.tovar_exists(article):
            print("Error 11")
            return False


        query = "DELETE FROM tovar WHERE `Артикул` = %s"

        cursor = None

        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query,(article,))
            self.db.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            self.db.connection.rollback()
            print(f"Error 12 {e}")
            return False
        finally:
            if cursor:
                cursor.close()

    def update_tovar(self, article, name=None, unit=None, price=None, supplier=None,
                     manufacturer=None, category=None, discount=None, quantity=None,
                     description=None, photo=None):
        if not article:
            print("Error 10")
            return False

        if not self.tovar_exists(article):
            print("Error 11")
            return False

        updates = []
        params = []

        if name is not None:
            if not name:
                print('empty 1')
                return False
            updates.append("`Наименование товара` = %s")
            params.append(name)
        if unit is not None:
            if not unit:
                print('empty 2')
                return False
            updates.append("`Единица измерения` = %s")
            params.append(unit)
        if price is not None:
            if not isinstance(price, (int, float)) or price <= 0:
                print('empty 3')
                return False
            updates.append("`Цена` = %s")
            params.append(price)
        if supplier is not None:
            if not supplier:
                print('empty 4')
                return False
            updates.append("`Поставщик` = %s")
            params.append(supplier)
        if manufacturer is not None:
            if not manufacturer:
                print('empty 5')
                return False
            updates.append("`Производитель` = %s")
            params.append(manufacturer)
        if category is not None:
            if not category:
                print('empty 6')
                return False
            updates.append("`Категория товара` = %s")
            params.append(category)
        if discount is not None:
            if discount < 0 or discount > 100:
                print('empty 7')
                return False
            updates.append("`Действующая скидка` = %s")
            params.append(discount)
        if quantity is not None:
            if quantity < 0:
                print('empty 8')
                return False
            updates.append("`Кол-во на складе` = %s")
            params.append(quantity)
        if description is not None:
            updates.append("`Описание товара` = %s")
            params.append(description)
        if photo is not None:
            updates.append("`Фото` = %s")
            params.append(photo)

        query = f"UPDATE tovar SET {', '.join(updates)} WHERE `Артикул` = %s"
        params.append(article)

        cursor = None
        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query, params)
            self.db.connection.commit()
            return cursor.rowcount
        except Error as e:
            self.db.connection.rollback()
            print(f"Error 13 {e}")
            return False
        finally:
            if cursor:
                cursor.close()


    def get_tovar_by_article(self, article):
        if not article:
            print("Error 14")
            return None

        query = "SELECT * FROM tovar WHERE `Артикул` = %s"
        return self.execute_query(query, (article,), fetch_one=True)

    def get_tovar_by_category(self, category):
        if not category:
            print("Error 15")
            return None

        query = "SELECT * FROM tovar WHERE `Категория товара` = %s"
        return  self.execute_query(query, (category,), fetch_one=False)

    def get_all_tovars(self):
        query = "SELECT * FROM tovar"
        return self.execute_query(query, fetch_one=False)

    def search_tovars(self, search_term):
        if not search_term:
            print("Error 16")
            return None

        query = "SELECT * FROM tovar WHERE `Наименование товара` LIKE %s"
        return self.execute_query(query, (f"%{search_term}%",), fetch_one=False)

    def get_tovars_with_discount(self):
        query = "SELECT * FROM tovar WHERE `Действующая скидка` > 0"
        return self.execute_query(query, fetch_one=False)

    def update_quantity(self, article, quantity_change):
        if not article:
            print("Артикул не может быть пустым")
            return False

        current_tovar = self.get_tovar_by_article(article)
        if not current_tovar:
            print(f"Товар с артикулом {article} не найден")
            return False

        new_quantity = current_tovar['Кол-во на складе'] + quantity_change
        if new_quantity < 0:
            print("Недостаточно товара на складе для такого уменьшения")
            return False

        return self.update_tovar(article, quantity=new_quantity)

if __name__ == "__main__":
    try:
        # Подключаемся к БД
        conn = DatabaseConnector()
        tovar_manager = Tovar(conn)

        # # 1. Тест создания товара (с ошибками)
        # print("\n=== Тест создания товара ===")
        # # Попытка создать товар с пустыми данными
        # print("Попытка создать товар с пустыми данными:")
        # print(tovar_manager.create_tovar("", "", "", 0, "", "", ""))  # False
        #
        # # Попытка создать товар с некорректным артикулом
        # print("\nПопытка создать товар с некорректным артикулом:")
        # print(tovar_manager.create_tovar(
        #     article="123abc",
        #     name="Кроссовки",
        #     unit="пара",
        #     price=5000,
        #     supplier="Nike",
        #     manufacturer="Nike",
        #     category="Обувь"
        # ))  # False

        # Создание корректного товара
        print("\nСоздание корректного товара:")
        created = tovar_manager.create_tovar(
            article="11223344",
            name="Кроссовки Nike Air Max",
            unit="пара",
            price=12000,
            supplier="Nike",
            manufacturer="Nike",
            category="Обувь",
            discount=15,
            quantity=10,
            description="Удобные кроссовки для бега"
        )
        print(f"Товар создан: {created}")  # True

        # # Попытка создать товар с существующим артикулом
        # print("\nПопытка создать товар с существующим артикулом:")
        # print(tovar_manager.create_tovar(
        #     article="11223344",
        #     name="Кроссовки Adidas",
        #     unit="пара",
        #     price=8000,
        #     supplier="Adidas",
        #     manufacturer="Adidas",
        #     category="Обувь"
        # ))  # False

        # 2. Тест поиска товара
        print("\n=== Тест поиска товара ===")
        # Поиск существующего товара
        print("Поиск существующего товара:")
        tovar = tovar_manager.get_tovar_by_article("11223344")
        print(f"Найден товар: {tovar}")

        # # Поиск несуществующего товара
        # print("\nПоиск несуществующего товара:")
        # print(tovar_manager.get_tovar_by_article("999999"))  # None

        # 3. Тест обновления товара
        print("\n=== Тест обновления товара ===")
        # Обновление с некорректными данными
        # print("Попытка обновления с отрицательной ценой:")
        # print(tovar_manager.update_tovar(
        #     article="123456",
        #     price=-100
        # ))  # False

        # Корректное обновление
        print("\nКорректное обновление:")
        updated = tovar_manager.update_tovar(
            article="11223344",
            price=133333,
            discount=80,
            quantity=666
        )
        print(f"Обновление успешно: {updated}")  # True

        # Проверка обновленных данных
        updated_tovar = tovar_manager.get_tovar_by_article("11223344")
        print(f"Обновленные данные: {updated_tovar}")

        # 4. Тест поиска по категории
        print("\n=== Тест поиска по категории ===")
        category_tovars = tovar_manager.get_tovar_by_category("Обувь")
        if category_tovars:
            print(f"Найдено товаров в категории: {len(category_tovars)}")
        else:
            print("Товары в категории не найдены")

        # 5. Тест поиска по наименованию
        print("\n=== Тест поиска по наименованию ===")
        search_results = tovar_manager.search_tovars("Nike")
        if search_results:
            print(f"Найдено товаров: {len(search_results)}")
        else:
            print("Товары не найдены")

        # 6. Тест получения товаров со скидкой
        print("\n=== Тест получения товаров со скидкой ===")
        discount_tovars = tovar_manager.get_tovars_with_discount()
        if discount_tovars:
            print(f"Найдено товаров со скидкой: {len(discount_tovars)}")
        else:
            print("Товары со скидкой не найдены")

        # 7. Тест обновления количества
        print("\n=== Тест обновления количества ===")
        # Уменьшение количества
        print("Уменьшение количества на 5:")
        print(tovar_manager.update_quantity("11223344", -5))  # True

        # Проверка нового количества
        tovar = tovar_manager.get_tovar_by_article("123456")
        print(f"Новое количество: {tovar['Кол-во на складе']}")

        # Попытка уменьшить больше чем есть
        print("\nПопытка уменьшить больше чем есть:")
        print(tovar_manager.update_quantity("123456", -20))  # False

        # 8. Тест удаления товара
        print("\n=== Тест удаления товара ===")
        # Попытка удалить несуществующий товар
        print("Попытка удалить несуществующий товар:")
        print(tovar_manager.delete_tovar("999999"))  # False

        # # Удаление существующего товара
        # print("\nУдаление существующего товара:")
        # deleted = tovar_manager.delete_tovar("123456")
        # print(f"Товар удален: {deleted}")  # True

    except Exception as e:
        print(f"Произошла ошибка: {e}")
    finally:
        if 'conn' in locals():
>>>>>>> 86ec8be2851bc71465700d839221d630a2f0cd9f
            conn.disconnect()