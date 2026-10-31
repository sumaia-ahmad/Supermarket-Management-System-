"""Create the database and its tables, using the settings in .env.

    python setup_database.py            # empty tables
    python setup_database.py --sample   # plus sample categories and products
    python setup_database.py --reset    # delete the database first (all data is lost)
"""
import sys
from pathlib import Path

import mysql.connector

from config import Config

DATABASE_DIR = Path(__file__).parent / 'database'


def run_sql_file(cursor, path):
    """Run every statement in a .sql file (comments are skipped)."""
    for statement in path.read_text().split(';'):
        lines = [line for line in statement.splitlines() if not line.strip().startswith('--')]
        sql = '\n'.join(lines).strip()
        if sql:
            cursor.execute(sql)


def main():
    settings = dict(Config.DB_CONFIG)
    name = settings.pop('database')
    connection = mysql.connector.connect(**settings)
    cursor = connection.cursor()

    if '--reset' in sys.argv:
        cursor.execute(f'DROP DATABASE IF EXISTS `{name}`')
    cursor.execute(f'CREATE DATABASE IF NOT EXISTS `{name}` CHARACTER SET utf8mb4')
    cursor.execute(f'USE `{name}`')

    cursor.execute('SHOW TABLES')
    if cursor.fetchall():
        print(f'Database "{name}" already has tables. Use --reset to start again (deletes all data).')
        sys.exit(1)

    run_sql_file(cursor, DATABASE_DIR / 'schema.sql')
    if '--sample' in sys.argv:
        run_sql_file(cursor, DATABASE_DIR / 'sample_data.sql')
    connection.commit()
    connection.close()

    print(f'Database "{name}" is ready.')
    print('Next: python create_user.py <username> "<Full Name>"')


if __name__ == '__main__':
    main()
