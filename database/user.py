<<<<<<< HEAD
from database.db_connector import DatabaseConnector
from mysql.connector import Error
import re

class User:
    def __init__(self, db_connector):
        self.db =  db_connector
        if not self.db.connect():
            raise RuntimeError("No do connect to DB")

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
            print(f"Error query {e}")
            return False
        finally:
            if cursor:
                cursor.close()

    def validate_user_data(self, role, full_name, login, password):
        if not all([role, full_name, login, password]):
            raise ValueError("not all field!")

        if len(login) < 4:
            raise ValueError("Login is not 4!")

        if len(password) < 6:
            raise ValueError("Password is not 6!")

        if not re.match(r'^[а-яА-ЯёЁa-zA-Z\s]+$', full_name):
            raise ValueError("Full_name is not correct")

        return True

    def user_exists(self, login):
        query = "SELECT 1 FROM user_import WHERE `Логин` = %s LIMIT 1"
        return bool(self.execute_query(query, (login,), fetch_one=True))

    def create_user(self, role, full_name, login, password):
        try:
            self.validate_user_data(role, full_name, login, password)

            if self.user_exists(login):
                raise ValueError("Login is a real")

            query = """
                INSERT INTO user_import (`Роль сотрудника`, `ФИО`, `Логин`, `Пароль`) VALUES  (%s, %s, %s, %s)
            """

            cursor = None

            try:
                cursor = self.db.connection.cursor()
                cursor.execute(query, (role, full_name, login, password))
                self.db.connection.commit()
                return True
            except Error as e:
                self.db.connection.rollback()
                print(f"Error by create user {e}")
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

    def delete_user(self, login):
        if not login:
            print("Login is empty")
            return False

        if not self.user_exists(login):
            print("Login is a real")
            return False

        query = "DELETE FROM user_import WHERE `Логин` = %s"

        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query, (login,))
            self.db.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            print(f"Error by delete user {e}")
            return False
        finally:
            if cursor:
                cursor.close()


    def update_user(self, login, role=None, full_name=None, new_login=None, password=None):
        if not login:
            print("Login is empty")
            return False

        if not self.user_exists(login):
            print("Login is a real")
            return False

        if new_login and self.user_exists(new_login):
            print("User with new_login exists")

        updates = []
        params = []

        if role is not None:
            if not role:
                print("Role is a empty")
                return False
            updates.append("`Роль сотрудника` = %s")
            params.append(role)

        if full_name is not None:
            if not full_name or not re.match(r'^[а-яА-ЯёЁa-zA-Z\s]+$', full_name):
                print("full_name is not correct")
                return False
            updates.append("`ФИО` = %s")
            params.append(full_name)

        if new_login is not None:
            if len(new_login) < 4  :
                print("Login gg")
                return False
            updates.append("`Логин` = %s")
            params.append(new_login)

        if password is not None:
            if len(password) < 6:
                print("Pass is gg")
                return False
            updates.append("`Пароль` = %s")
            params.append(password)

        query = f"UPDATE user_import SET {', '.join(updates)} WHERE `Логин` = %s"
        params.append(login)

        cursor = None

        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query, params)
            self.db.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            print(f"Error by update user {e}")
            return False
        finally:
            if cursor:
                cursor.close()

    def get_user_by_login(self, login):
        if not login:
            print("Login is empty")
            return  None

        query = "SELECT * FROM user_import WHERE `Логин` = %s"
        return self.execute_query(query, (login,), fetch_one=True)

    def authenticate_user(self, login, password):
        if not login or not password:
            print("login or password is empty")
            return None

        user = self.get_user_by_login(login)

        if not user:
            print("User with input login not")
            return None

        if user['Пароль'] != password:
            print("Password is not correct")
            return None

        return user

    def get_all_users(self):
        query = "SELECT * FROM user_import"
        return self.execute_query(query, fetch_one=False)


if __name__ == "__main__":
    try:
        # Подключаемся к БД
        conn = DatabaseConnector()
        user_manager = User(conn)

        # 1. Тест создания пользователя (с ошибками)
        print("\n=== Тест создания пользователя ===")
        # Попытка создать пользователя с пустыми данными
        print("Попытка создать пользователя с пустыми данными:")
        print(user_manager.create_user("", "", "", ""))  # False

        # Попытка создать пользователя с некорректным ФИО
        print("\nПопытка создать пользователя с некорректным ФИО:")
        print(user_manager.create_user(
            role="Менеджер",
            full_name="Иванов Иван 123",
            login="ivanov",
            password="qwerty"
        ))  # False

        # Создание корректного пользователя
        print("\nСоздание корректного пользователя:")
        created = user_manager.create_user(
            role="Менеджер",
            full_name="Петров Петр Петрович",
            login="petrov",
            password="qwerty123"
        )
        print(f"Пользователь создан: {created}")  # True

        # Попытка создать пользователя с существующим логином
        print("\nПопытка создать пользователя с существующим логином:")
        print(user_manager.create_user(
            role="Менеджер",
            full_name="Иванов Иван Иванович",
            login="petrov",
            password="password123"
        ))  # False

        # 2. Тест поиска пользователя
        print("\n=== Тест поиска по логину ===")
        # Поиск существующего пользователя
        print("Поиск существующего пользователя:")
        user = user_manager.get_user_by_login("petrov")
        print(f"Найден пользователь: {user}")

        # Поиск несуществующего пользователя
        print("\nПоиск несуществующего пользователя:")
        print(user_manager.get_user_by_login("nonexistent"))  # None

        # 3. Тест обновления пользователя
        print("\n=== Тест обновления пользователя ===")
        # Обновление с некорректными данными
        print("Попытка обновления с некорректным ФИО:")
        print(user_manager.update_user(
            login="petrov",
            full_name="Петров123"
        ))  # False

        # Корректное обновление
        print("\nКорректное обновление:")
        updated = user_manager.update_user(
            login="petrov",
            full_name="Петров Петр Сергеевич",
            password="newpassword456"
        )
        print(f"Обновление успешно: {updated}")  # True

        # Проверка обновленных данных
        updated_user = user_manager.get_user_by_login("petrov")
        print(f"Обновленные данные: {updated_user}")

        # 4. Тест аутентификации
        print("\n=== Тест аутентификации ===")
        # Неправильный пароль
        print("Аутентификация с неправильным паролем:")
        print(user_manager.authenticate_user("petrov", "wrongpass"))  # None

        # Правильные данные
        print("\nАутентификация с правильными данными:")
        auth_user = user_manager.authenticate_user("petrov", "newpassword456")
        print(f"Аутентификация успешна: {auth_user is not None}")  # True

        # 5. Тест получения всех пользователей
        print("\n=== Тест получения всех пользователей ===")
        all_users = user_manager.get_all_users()
        if all_users is not None:
            print(f"Всего пользователей: {len(all_users)}")
            for u in all_users:
                print(f"Логин: {u['Логин']}, ФИО: {u['ФИО']}, Роль: {u['Роль сотрудника']}")
        else:
            print("Не удалось получить список пользователей")

        # 6. Тест удаления пользователя
        print("\n=== Тест удаления пользователя ===")
        # Попытка удалить несуществующего пользователя
        print("Попытка удалить несуществующего пользователя:")
        print(user_manager.delete_user("nonexistent"))  # False

        # Удаление существующего пользователя
        print("\nУдаление существующего пользователя:")
        deleted = user_manager.delete_user("petrov")
        print(f"Пользователь удален: {deleted}")  # True

    except Exception as e:
        print(f"Произошла ошибка: {e}")
    finally:
        if 'conn' in locals():
            conn.disconnect()


=======
from database.db_connector import DatabaseConnector
from mysql.connector import Error
import re

class User:
    def __init__(self, db_connector):
        self.db =  db_connector
        if not self.db.connect():
            raise RuntimeError("No do connect to DB")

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
            print(f"Error query {e}")
            return False
        finally:
            if cursor:
                cursor.close()

    def validate_user_data(self, role, full_name, login, password):
        if not all([role, full_name, login, password]):
            raise ValueError("not all field!")

        if len(login) < 4:
            raise ValueError("Login is not 4!")

        if len(password) < 6:
            raise ValueError("Password is not 6!")

        if not re.match(r'^[а-яА-ЯёЁa-zA-Z\s]+$', full_name):
            raise ValueError("Full_name is not correct")

        return True

    def user_exists(self, login):
        query = "SELECT 1 FROM user_import WHERE `Логин` = %s LIMIT 1"
        return bool(self.execute_query(query, (login,), fetch_one=True))

    def create_user(self, role, full_name, login, password):
        try:
            self.validate_user_data(role, full_name, login, password)

            if self.user_exists(login):
                raise ValueError("Login is a real")

            query = """
                INSERT INTO user_import (`Роль сотрудника`, `ФИО`, `Логин`, `Пароль`) VALUES  (%s, %s, %s, %s)
            """

            cursor = None

            try:
                cursor = self.db.connection.cursor()
                cursor.execute(query, (role, full_name, login, password))
                self.db.connection.commit()
                return True
            except Error as e:
                self.db.connection.rollback()
                print(f"Error by create user {e}")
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

    def delete_user(self, login):
        if not login:
            print("Login is empty")
            return False

        if not self.user_exists(login):
            print("Login is a real")
            return False

        query = "DELETE FROM user_import WHERE `Логин` = %s"

        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query, (login,))
            self.db.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            print(f"Error by delete user {e}")
            return False
        finally:
            if cursor:
                cursor.close()


    def update_user(self, login, role=None, full_name=None, new_login=None, password=None):
        if not login:
            print("Login is empty")
            return False

        if not self.user_exists(login):
            print("Login is a real")
            return False

        if new_login and self.user_exists(new_login):
            print("User with new_login exists")

        updates = []
        params = []

        if role is not None:
            if not role:
                print("Role is a empty")
                return False
            updates.append("`Роль сотрудника` = %s")
            params.append(role)

        if full_name is not None:
            if not full_name or not re.match(r'^[а-яА-ЯёЁa-zA-Z\s]+$', full_name):
                print("full_name is not correct")
                return False
            updates.append("`ФИО` = %s")
            params.append(full_name)

        if new_login is not None:
            if len(new_login) < 4  :
                print("Login gg")
                return False
            updates.append("`Логин` = %s")
            params.append(new_login)

        if password is not None:
            if len(password) < 6:
                print("Pass is gg")
                return False
            updates.append("`Пароль` = %s")
            params.append(password)

        query = f"UPDATE user_import SET {', '.join(updates)} WHERE `Логин` = %s"
        params.append(login)

        cursor = None

        try:
            cursor = self.db.connection.cursor()
            cursor.execute(query, params)
            self.db.connection.commit()
            return cursor.rowcount > 0
        except Error as e:
            print(f"Error by update user {e}")
            return False
        finally:
            if cursor:
                cursor.close()

    def get_user_by_login(self, login):
        if not login:
            print("Login is empty")
            return  None

        query = "SELECT * FROM user_import WHERE `Логин` = %s"
        return self.execute_query(query, (login,), fetch_one=True)

    def authenticate_user(self, login, password):
        if not login or not password:
            print("login or password is empty")
            return None

        user = self.get_user_by_login(login)

        if not user:
            print("User with input login not")
            return None

        if user['Пароль'] != password:
            print("Password is not correct")
            return None

        return user

    def get_all_users(self):
        query = "SELECT * FROM user_import"
        return self.execute_query(query, fetch_one=False)


if __name__ == "__main__":
    try:
        # Подключаемся к БД
        conn = DatabaseConnector()
        user_manager = User(conn)

        # 1. Тест создания пользователя (с ошибками)
        print("\n=== Тест создания пользователя ===")
        # Попытка создать пользователя с пустыми данными
        print("Попытка создать пользователя с пустыми данными:")
        print(user_manager.create_user("", "", "", ""))  # False

        # Попытка создать пользователя с некорректным ФИО
        print("\nПопытка создать пользователя с некорректным ФИО:")
        print(user_manager.create_user(
            role="Менеджер",
            full_name="Иванов Иван 123",
            login="ivanov",
            password="qwerty"
        ))  # False

        # Создание корректного пользователя
        print("\nСоздание корректного пользователя:")
        created = user_manager.create_user(
            role="Менеджер",
            full_name="Петров Петр Петрович",
            login="petrov",
            password="qwerty123"
        )
        print(f"Пользователь создан: {created}")  # True

        # Попытка создать пользователя с существующим логином
        print("\nПопытка создать пользователя с существующим логином:")
        print(user_manager.create_user(
            role="Менеджер",
            full_name="Иванов Иван Иванович",
            login="petrov",
            password="password123"
        ))  # False

        # 2. Тест поиска пользователя
        print("\n=== Тест поиска по логину ===")
        # Поиск существующего пользователя
        print("Поиск существующего пользователя:")
        user = user_manager.get_user_by_login("petrov")
        print(f"Найден пользователь: {user}")

        # Поиск несуществующего пользователя
        print("\nПоиск несуществующего пользователя:")
        print(user_manager.get_user_by_login("nonexistent"))  # None

        # 3. Тест обновления пользователя
        print("\n=== Тест обновления пользователя ===")
        # Обновление с некорректными данными
        print("Попытка обновления с некорректным ФИО:")
        print(user_manager.update_user(
            login="petrov",
            full_name="Петров123"
        ))  # False

        # Корректное обновление
        print("\nКорректное обновление:")
        updated = user_manager.update_user(
            login="petrov",
            full_name="Петров Петр Сергеевич",
            password="newpassword456"
        )
        print(f"Обновление успешно: {updated}")  # True

        # Проверка обновленных данных
        updated_user = user_manager.get_user_by_login("petrov")
        print(f"Обновленные данные: {updated_user}")

        # 4. Тест аутентификации
        print("\n=== Тест аутентификации ===")
        # Неправильный пароль
        print("Аутентификация с неправильным паролем:")
        print(user_manager.authenticate_user("petrov", "wrongpass"))  # None

        # Правильные данные
        print("\nАутентификация с правильными данными:")
        auth_user = user_manager.authenticate_user("petrov", "newpassword456")
        print(f"Аутентификация успешна: {auth_user is not None}")  # True

        # 5. Тест получения всех пользователей
        print("\n=== Тест получения всех пользователей ===")
        all_users = user_manager.get_all_users()
        if all_users is not None:
            print(f"Всего пользователей: {len(all_users)}")
            for u in all_users:
                print(f"Логин: {u['Логин']}, ФИО: {u['ФИО']}, Роль: {u['Роль сотрудника']}")
        else:
            print("Не удалось получить список пользователей")

        # 6. Тест удаления пользователя
        print("\n=== Тест удаления пользователя ===")
        # Попытка удалить несуществующего пользователя
        print("Попытка удалить несуществующего пользователя:")
        print(user_manager.delete_user("nonexistent"))  # False

        # # Удаление существующего пользователя
        # print("\nУдаление существующего пользователя:")
        # deleted = user_manager.delete_user("petrov")
        # print(f"Пользователь удален: {deleted}")  # True

    except Exception as e:
        print(f"Произошла ошибка: {e}")
    finally:
        if 'conn' in locals():
            conn.disconnect()


>>>>>>> 86ec8be2851bc71465700d839221d630a2f0cd9f
