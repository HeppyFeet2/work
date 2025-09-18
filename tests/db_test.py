import unittest
from unittest.mock import Mock, patch
import sys
import os

# Добавляем путь к модулю
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Импортируем ваш класс
from database.db_connector import DatabaseConnector


class TestDatabaseConnector(unittest.TestCase):


    def setUp(self):
        self.db_connector = DatabaseConnector()

    @patch('mysql.connector.connect')
    def test_connect_success(self, mock_connect):
        """Тест успешного подключения к базе данных"""
        # Настраиваем мок для успешного подключения
        mock_connection = Mock()
        mock_connection.is_connected.return_value = True
        mock_connect.return_value = mock_connection

        result = self.db_connector.connect()

        self.assertTrue(result)
        self.assertEqual(self.db_connector.connection, mock_connection)
        mock_connect.assert_called_once_with(
            host="localhost",
            user="root",
            password="rootrootrootroot",
            database="ekz",
            autocommit=True
        )

if __name__ == '__main__':
    unittest.main(verbosity=2)