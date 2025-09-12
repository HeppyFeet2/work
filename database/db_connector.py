<<<<<<< HEAD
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

if __name__ == "__main__":

    a = DatabaseConnector()
    a.connect()
=======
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
                password="admin",
                database="ekz",
                autocommit=True,

            )
            print('Connected')
            return True
        except Error as e:
            print(f"Error connect {e}")
            return False

    def disconnect(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()

if __name__ == "__main__":
    a = DatabaseConnector()
    a.connect()
>>>>>>> 86ec8be2851bc71465700d839221d630a2f0cd9f
    a.disconnect()