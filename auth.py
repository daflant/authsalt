import hashlib
import secrets

users = {}

def hash_password(password, salt):
    return hashlib.sha256((password + salt).encode()).hexdigest()

def register(username, password):
    if username in users:
        return f"ошибка: пользователь '{username}' уже существует"
    salt = secrets.token_hex(16)
    users[username] = {'hash': hash_password(password, salt), 'salt': salt}
    return f"регистрация успешна! пользователь '{username}' создан."

def login(username, password):
    user = users.get(username)
    if not user:
        return "неверный логин или пароль"
    if secrets.compare_digest(hash_password(password, user['salt']), user['hash']):
        return f"вход выполнен успешно! добро пожаловать, {username}."
    return "неверный логин или пароль"

def show_db():
    if not users:
        print("база данных пуста")
        return
    for u, d in users.items():
        print(f"логин: {u}\nсоль: {d['salt']}\nхэш: {d['hash']}\n----------")

while True:
    print("\n=== меню ===\n1. регистрация\n2. вход\n3. база данных\n4. выход")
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
        break