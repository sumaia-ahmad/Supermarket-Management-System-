from contextlib import contextmanager

import mysql.connector
from mysql.connector import pooling, Error

from config import Config


class Database:
    _pool = None

    @classmethod
    def initialize_pool(cls):
        try:
            cls._pool = pooling.MySQLConnectionPool(
                pool_name="supermarket_pool",
                pool_size=5,
                **Config.DB_CONFIG
            )
            print("✅ Database pool initialized")
            return True
        except Error as err:
            print(f"❌ Error: {err}")
            return False

    @classmethod
    def get_connection(cls):
        if cls._pool is None:
            cls.initialize_pool()
        return cls._pool.get_connection()

    @classmethod
    def execute_query(cls, query, params=None):
        connection = None
        cursor = None
        try:
            connection = cls.get_connection()
            cursor = connection.cursor(dictionary=True)
            cursor.execute(query, params or ())
            return cursor.fetchall()
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    @classmethod
    def execute_insert(cls, query, params=None):
        connection = None
        cursor = None
        try:
            connection = cls.get_connection()
            cursor = connection.cursor()
            cursor.execute(query, params or ())
            connection.commit()
            return cursor.lastrowid
        except Error:
            if connection:
                connection.rollback()
            raise
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    @classmethod
    def execute_update(cls, query, params=None):
        connection = None
        cursor = None
        try:
            connection = cls.get_connection()
            cursor = connection.cursor()
            cursor.execute(query, params or ())
            connection.commit()
            return cursor.rowcount
        except Error:
            if connection:
                connection.rollback()
            raise
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    @classmethod
    @contextmanager
    def transaction(cls):
        """Run several queries as one unit: all of them are saved, or none (rollback on any error)."""
        connection = cls.get_connection()
        cursor = connection.cursor(dictionary=True)
        try:
            connection.start_transaction()
            yield cursor
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()
            connection.close()

    @classmethod
    def test_connection(cls):
        try:
            connection = cls.get_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            connection.close()
            return True
        except Error:
            return False
