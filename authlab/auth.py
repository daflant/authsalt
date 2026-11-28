import hashlib
import secrets
import sqlite3
from datetime import datetime

# подключаем наш модуль работы с базой.
# это и есть связь двух файлов: вся работа с SQL живёт в db.py,
# а здесь только логика авторизации
import db


def now():
    """текущая дата и время в формате, который понимает SQLite"""
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def hash_password(password, salt):
    """превращает пароль в необратимый хэш"""
    # склеиваем пароль и соль, например 'qwerty123' + 'a3f7...'
    # encode переводит строку в байты - хэшировать можно только байты
    # hexdigest возвращает результат как строку из 64 символов
    return hashlib.sha256((password + salt).encode()).hexdigest()


def register(username, password, email=''):
    if not username or not password:
        return 'ошибка: логин и пароль не могут быть пустыми'

    # соль: 16 случайных байт -> строка из 32 символов.
    # secrets, а не random, потому что random предсказуем
    salt = secrets.token_hex(16)

    try:
        # передаём в базу только хэш и соль. самого пароля здесь нет
        user_id = db.create_row('users', {
            'username': username,
            'password_hash': hash_password(password, salt),
            'salt': salt,
            'email': email or None,   # пустую строку превращаем в NULL
            'created_at': now(),
        })
    except sqlite3.IntegrityError:
        # база сама отказала из-за UNIQUE по логину или email.
        # отдельная проверка "есть ли такой логин" не нужна
        return 'ошибка: такой логин или email уже заняты'

    return f"регистрация успешна! id={user_id}, пользователь '{username}' создан."


def login(username, password):
    # достаём запись целиком: понадобятся и соль, и хэш, и флаги
    user = db.find_one('users', username=username)

    if user is None:
        # не уточняем, что именно неверно, чтобы не подсказывать,
        # существует ли такой логин в системе
        return 'неверный логин или пароль'

    if not user['is_active']:
        return 'вход запрещён: учётная запись неактивна'

    # ключевой момент: хэшируем введённый пароль с ТОЙ ЖЕ солью,
    # что использовали при регистрации. иначе хэши не совпадут никогда
    if secrets.compare_digest(hash_password(password, user['salt']), user['password_hash']):
        # compare_digest сравнивает за одинаковое время независимо от того,
        # где расхождение. обычное == позволяет угадывать хэш по времени ответа
        db.update_row('users', user['id'], {'last_login': now(), 'failed_attempts': 0})
        return f"вход выполнен успешно! добро пожаловать, {username}."

    # пароль неверный - увеличиваем счётчик попыток
    db.update_row('users', user['id'], {'failed_attempts': user['failed_attempts'] + 1})
    return 'неверный логин или пароль'


def show_db():
    rows = db.all_rows('users')
    print('\nвсего записей в базе:', len(rows))
    for row in rows:
        print('id:', row['id'], '| логин:', row['username'], '| email:', row['email'])
        print('активен:', row['is_active'], '| создан:', row['created_at'])
        print('последний вход:', row['last_login'], '| неудачных попыток:', row['failed_attempts'])
        print('соль:', row['salt'])
        print('хэш пароля:', row['password_hash'])
        print('------------------------')


# перед показом меню приводим базу к актуальной структуре.
# если миграции уже применялись, ничего не произойдёт
db.apply_migrations()
print('файл базы данных:', db.DB_PATH)

while True:
    print('\n=== меню ===')
    print('1. регистрация')
    print('2. вход')
    print('3. показать базу данных')
    print('4. выход')

    # strip убирает случайные пробелы по краям ввода
    choice = input('выберите действие: ').strip()

    if choice == '1':
        username = input('введите логин: ').strip()
        password = input('введите пароль: ')
        email = input('введите email (можно пусто): ').strip()
        print(register(username, password, email))

    elif choice == '2':
        username = input('введите логин: ').strip()
        password = input('введите пароль: ')
        print(login(username, password))

    elif choice == '3':
        show_db()

    elif choice == '4':
        db.close()
        print('выход из программы.')
        break

    else:
        print('неверный выбор. попробуйте снова.')