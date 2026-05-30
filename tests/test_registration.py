import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Фикстура для настройки базы данных перед тестами и её очистки после."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Фикстура для получения соединения с базой данных и его закрытия после теста."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Тест создания базы данных и таблицы пользователей."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "Таблица 'users' должна существовать в базе данных."

def test_add_new_user(setup_database, connection):
    """Тест добавления нового пользователя."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Пользователь должен быть добавлен в базу данных."

def test_add_user_with_existing_username(setup_database, connection):
    """Тест добавления пользователя с существующим логином."""
    add_user('testuser', 'user1@example.com', 'password123')
    add_user('testuser', 'user2@example.com', 'password456')
    cursor = connection.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM users WHERE username='testuser';"
    )
    count = cursor.fetchone()[0]
    assert count == 1, (
        "Пользователь с существующим логином не должен "
        "добавляться повторно."
    )

def test_good_new_user_authentication(setup_database):
    """Тест успешной аутентификации пользователя."""
    add_user('testuser1', 'user3@example.com', 'password234')
    result = authenticate_user('testuser1', 'password234')
    assert result is True, (
        "Пользователь должен успешно аутентифицироваться."
    )

def test_bad_new_user_authentication(setup_database):
    """Тест аутентификации пользователя с неправильным паролем."""
    add_user('testuser2', 'user4@example.com', 'password987')
    result = authenticate_user('testuser2', 'password789')
    assert result is False, (
        "Пользователь не должен успешно аутентифицироваться."
    )

