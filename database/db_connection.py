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
              results = cursor.fetchall()
              return results
          except Error as err:
              print(f"❌ Query error: {err}")
              raise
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
          except Error as err:
              if connection:
                  connection.rollback()
              print(f"❌ Insert error: {err}")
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
          except Error as err:
              if connection:
                  connection.rollback()
              print(f"❌ Update error: {err}")
              raise
          finally:
              if cursor:
                  cursor.close()
              if connection:
                  connection.close()

      @classmethod
      def test_connection(cls):
          try:
              connection = cls.get_connection()
              cursor = connection.cursor()
              cursor.execute("SELECT VERSION()")
              version = cursor.fetchone()
              cursor.execute("SELECT DATABASE()")
              database = cursor.fetchone()
              cursor.close()
              connection.close()
              print(f"✅ MySQL {version[0]}")
              print(f"✅ Database: {database[0]}")
              return True
          except Error as err:
              print(f"❌ Connection failed: {err}")
              return False

