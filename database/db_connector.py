
import mysql.connector
from mysql.connector import Error

class DatabaseConnector:
    def __init__(self):
        self.connection = None

    def connect(self):
        try:
            self.connection = mysql.connector.connect(
                host="localhost",
                user="root",
                password="rootrootrootroot",
                database="ekz",
                autocommit=True
            )
            print('Connected')
            return True
        except Error as e:
            print(f"Error connect {e}")
            return False

    def disconnect(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()

    # В класс DatabaseConnector добавьте:
    def execute_query(self, query, params=None):
        """Выполняет SQL запрос и возвращает результат"""
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())

            if query.strip().upper().startswith('SELECT'):
                result = cursor.fetchall()
                return result
            else:
                self.connection.commit()
                return cursor.rowcount

        except Error as e:
            print(f"Ошибка выполнения запроса: {e}")
            return None
        finally:
            if cursor:
                cursor.close()

if __name__ == "__main__":

    a = DatabaseConnector()
    a.connect()
    a.disconnect()