"""Create a cashier account:  python create_user.py <username> "<Full Name>" """
import sys
from getpass import getpass

from mysql.connector import IntegrityError
from werkzeug.security import generate_password_hash

from database import Database


def main():
    if len(sys.argv) != 3:
        print('Usage: python create_user.py <username> "<Full Name>"')
        sys.exit(1)
    username, full_name = sys.argv[1].strip(), sys.argv[2].strip()

    password = getpass('Password (at least 8 characters): ')
    if len(password) < 8:
        print('Password is too short.')
        sys.exit(1)
    if password != getpass('Repeat password: '):
        print('Passwords do not match.')
        sys.exit(1)

    try:
        Database.execute_insert(
            "INSERT INTO users (username, full_name, password_hash) VALUES (%s, %s, %s)",
            (username, full_name, generate_password_hash(password))
        )
    except IntegrityError:
        print(f'User "{username}" already exists.')
        sys.exit(1)
    print(f'User "{username}" created.')


if __name__ == '__main__':
    main()
