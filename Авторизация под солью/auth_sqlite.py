import sqlite3
import hashlib
import secrets
import os

# папка, где лежит сам этот файл
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, 'users.db')
print("файл базы данных:", DB_PATH)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL
)
''')
conn.commit()

def hash_password(password, salt):
    return hashlib.sha256((password + salt).encode()).hexdigest()

def register(username, password):
    # проверяем, существует ли пользователь
    cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
    if cursor.fetchone():
        return f"ошибка: пользователь '{username}' уже существует"
    
    # генерируем соль
    salt = secrets.token_hex(16)
    
    # хэшируем пароль с солью
    password_hash = hash_password(password, salt)
    
    # добавляем пользователя в базу данных
    cursor.execute(
        'INSERT INTO users (username, password_hash, salt) VALUES (?, ?, ?)',
        (username, password_hash, salt)
    )
    conn.commit()
    
    return f"регистрация успешна! пользователь '{username}' создан."

def login(username, password):
    # ищем пользователя по логину
    cursor.execute('SELECT password_hash, salt FROM users WHERE username = ?', (username,))
    user = cursor.fetchone()
    
    if not user:
        return "неверный логин или пароль"
    
    stored_hash, salt = user
    
    # хэшируем введённый пароль с солью пользователя
    input_hash = hash_password(password, salt)
    
    # сравниваем хэши (защита от timing attack)
    if secrets.compare_digest(input_hash, stored_hash):
        return f"вход выполнен успешно! добро пожаловать, {username}."
    return "неверный логин или пароль"

def show_db():
    # получаем всех пользователей из базы данных
    cursor.execute('SELECT username, password_hash, salt FROM users')
    users = cursor.fetchall()
    
    if not users:
        print("база данных пуста")
        return
    
    print("\n=== содержимое базы данных ===")
    for user in users:
        print("логин:", user[0])
        print("хэш пароля:", user[1])
        print("соль:", user[2])
        print("------------------------")

# меню
while True:
    print("\n=== меню ===")
    print("1. регистрация")
    print("2. вход")
    print("3. показать базу данных")
    print("4. выход")
    
    choice = input("выберите действие: ")
    
    if choice == '1':
        username = input("введите логин: ")
        password = input("введите пароль: ")
        print(register(username, password))
    
    elif choice == '2':
        username = input("введите логин: ")
        password = input("введите пароль: ")
        print(login(username, password))
    
    elif choice == '3':
        show_db()
    
    elif choice == '4':
        print("выход из программы.")
        conn.close()
        break