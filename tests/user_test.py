import unittest
from unittest.mock import Mock, patch
from database.db_connector import DatabaseConnector
from database.user import User

class TestUserCreateDelete(unittest.TestCase):

    def setUp(self):
        self.mock_db = Mock(spec=DatabaseConnector)
        self.mock_connection = Mock()
        self.mock_db.connect.return_value = True
        self.mock_db.connection = self.mock_connection

        self.user_manager = User(self.mock_db)

    def tearDown(self):
        self.mock_db.reset_mock()
        self.mock_connection.reset_mock()

    def test_create_user_success(self):
        mock_cursor = Mock()
        self.mock_connection.cursor.return_value = mock_cursor
        mock_cursor.execute.return_value = None
        mock_cursor.fetchone.return_value = None  

        result = self.user_manager.create_user(
            role="Администратор",
            full_name="Иванов Иван Иванович",
            login="ivanov",
            password="password123"
        )
        self.assertTrue(result)
        self.mock_connection.cursor.assert_called()
        mock_cursor.execute.assert_called()
        self.mock_connection.commit.assert_called_once()

if __name__ == '__main__':
    unittest.main()