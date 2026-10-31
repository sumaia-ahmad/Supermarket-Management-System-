"""Tests run against a separate MySQL database (supermarket_test), created fresh from schema.sql.

Connection settings come from TEST_DB_HOST, TEST_DB_PORT, TEST_DB_USER and TEST_DB_PASSWORD.
"""
import os
from pathlib import Path

import mysql.connector
import pytest

TEST_DB = 'supermarket_test'
SERVER = {
    'host': os.getenv('TEST_DB_HOST', '127.0.0.1'),
    'port': int(os.getenv('TEST_DB_PORT', 3306)),
    'user': os.getenv('TEST_DB_USER', 'root'),
    'password': os.getenv('TEST_DB_PASSWORD', ''),
}

# Point the app at the test database before it is imported.
os.environ.update({
    'DB_HOST': SERVER['host'], 'DB_PORT': str(SERVER['port']), 'DB_USER': SERVER['user'],
    'DB_PASSWORD': SERVER['password'], 'DB_NAME': TEST_DB, 'TAX_PERCENTAGE': '10',
})

from werkzeug.security import generate_password_hash  # noqa: E402

from app import app as flask_app  # noqa: E402

SCHEMA = (Path(__file__).parent.parent / 'database' / 'schema.sql').read_text()
TABLES = ('invoice_items', 'invoices', 'products', 'categories', 'users')


def run_statements(cursor, sql):
    for statement in sql.split(';'):
        lines = [line for line in statement.splitlines() if not line.strip().startswith('--')]
        if '\n'.join(lines).strip():
            cursor.execute('\n'.join(lines))


@pytest.fixture(scope='session', autouse=True)
def test_database():
    try:
        connection = mysql.connector.connect(**SERVER)
    except mysql.connector.Error:
        pytest.skip('MySQL is not available for tests', allow_module_level=True)
    cursor = connection.cursor()
    cursor.execute(f'DROP DATABASE IF EXISTS {TEST_DB}')
    cursor.execute(f'CREATE DATABASE {TEST_DB}')
    cursor.execute(f'USE {TEST_DB}')
    run_statements(cursor, SCHEMA)
    connection.commit()
    yield
    cursor.execute(f'DROP DATABASE IF EXISTS {TEST_DB}')
    connection.close()


@pytest.fixture
def db():
    """A cursor on the test database; every table is emptied before each test."""
    connection = mysql.connector.connect(**SERVER, database=TEST_DB, autocommit=True)
    cursor = connection.cursor(dictionary=True)
    cursor.execute('SET FOREIGN_KEY_CHECKS = 0')
    for table in TABLES:
        cursor.execute(f'TRUNCATE TABLE {table}')
    cursor.execute('SET FOREIGN_KEY_CHECKS = 1')
    cursor.execute(
        "INSERT INTO users (username, full_name, password_hash) VALUES (%s, %s, %s)",
        ('cashier', 'Test Cashier', generate_password_hash('password123'))
    )
    yield cursor
    connection.close()


@pytest.fixture
def client(db):
    return flask_app.test_client()


@pytest.fixture
def cashier(client):
    response = client.post('/api/auth/login', json={'username': 'cashier', 'password': 'password123'})
    assert response.status_code == 200
    return client


@pytest.fixture
def make_product(db):
    def make(name='Milk', price='2.00', quantity=10, min_stock=0):
        db.execute(
            "INSERT INTO products (name, price, quantity, min_stock) VALUES (%s, %s, %s, %s)",
            (name, price, quantity, min_stock)
        )
        return db.lastrowid
    return make
