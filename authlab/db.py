import os
import sqlite3

# __file__ - путь к этому самому файлу (db.py).
# abspath делает путь полным, dirname отбрасывает имя файла и оставляет папку.
# это нужно, чтобы база лежала рядом с кодом, а не там, где открылся терминал
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(BASE_DIR, 'users.db')
MIGRATIONS_DIR = os.path.join(BASE_DIR, 'migrations')

# открываем файл базы. если файла нет - SQLite создаст его сам
conn = sqlite3.connect(DB_PATH)

# обычно строки приходят кортежами: ('ivan', 'abc'), и надо помнить номера полей.
# Row позволяет обращаться по имени: row['username'] - понятнее и не сломается,
# если порядок столбцов изменится
conn.row_factory = sqlite3.Row

# cursor - объект, через который отправляют SQL-запросы
cursor = conn.cursor()

# белый список таблиц. имя таблицы нельзя передать через ?,
# его подставляют в текст запроса. чтобы туда не попал посторонний текст,
# сверяем имя со списком разрешённых
ALLOWED_TABLES = ('users',)


def table_columns(table):
    """возвращает список имён столбцов таблицы"""
    if table not in ALLOWED_TABLES:
        raise ValueError('недопустимая таблица: ' + str(table))

    # PRAGMA table_info - служебная команда SQLite, описывает структуру таблицы.
    # в каждой строке ответа поле name - это имя столбца
    return [row['name'] for row in cursor.execute(f'PRAGMA table_info({table})')]


def apply_migrations():
    """применяет .sql файлы из папки migrations, каждый ровно один раз"""

    # служебная таблица-журнал: какие миграции уже выполнены
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS schema_migrations (
            version    TEXT PRIMARY KEY,
            applied_at TEXT NOT NULL
        )
    """)
    conn.commit()

    # sorted обязателен: миграции должны идти по порядку 001, 002, 003...
    for name in sorted(os.listdir(MIGRATIONS_DIR)):
        if not name.endswith('.sql'):
            continue

        # имя файла без .sql считаем номером версии
        version = name[:-4]

        # если версия уже в журнале - пропускаем файл.
        # именно поэтому ALTER TABLE не выполнится второй раз и не выдаст ошибку
        if cursor.execute('SELECT 1 FROM schema_migrations WHERE version = ?', (version,)).fetchone():
            continue

        with open(os.path.join(MIGRATIONS_DIR, name), encoding='utf-8') as f:
            # executescript выполняет сразу несколько SQL-команд из файла
            cursor.executescript(f.read())

        cursor.execute("INSERT INTO schema_migrations (version, applied_at) VALUES (?, datetime('now'))", (version,))
        # commit записывает изменения в файл на диске. без него они пропадут
        conn.commit()
        print('применена миграция:', name)


def create_row(table, data):
    """стандартный метод создания строки: принимает таблицу и словарь полей,
    сам собирает INSERT и возвращает id новой записи"""

    columns = table_columns(table)

    # проверяем, что все переданные поля реально есть в таблице.
    # это защита от подстановки лишнего текста в запрос
    for key in data:
        if key not in columns:
            raise ValueError('недопустимое поле: ' + str(key))

    # собираем "username, salt, password_hash"
    names = ', '.join(data.keys())
    # и столько же вопросительных знаков: "?, ?, ?"
    marks = ', '.join('?' for _ in data)

    # получается: INSERT INTO users (username, salt) VALUES (?, ?)
    # сами значения в текст запроса не попадают - они идут отдельно, через ?.
    # это защита от SQL-инъекций
    cursor.execute(f'INSERT INTO {table} ({names}) VALUES ({marks})', tuple(data.values()))
    conn.commit()

    # lastrowid - id, который база присвоила только что созданной записи
    return cursor.lastrowid


def find_one(table, **filters):
    """ищет одну запись по условию, например find_one('users', username='ivan')"""
    table_columns(table)

    # если передали username='ivan', получится "username = ?"
    where = ' AND '.join(f'{key} = ?' for key in filters)
    return cursor.execute(f'SELECT * FROM {table} WHERE {where} LIMIT 1', tuple(filters.values())).fetchone()


def update_row(table, row_id, data):
    """меняет поля записи с указанным id"""
    columns = table_columns(table)
    for key in data:
        if key not in columns:
            raise ValueError('недопустимое поле: ' + str(key))

    # собираем "last_login = ?, failed_attempts = ?"
    sets = ', '.join(f'{key} = ?' for key in data)
    # id добавляем в конец значений, потому что его ? стоит последним
    cursor.execute(f'UPDATE {table} SET {sets} WHERE id = ?', tuple(data.values()) + (row_id,))
    conn.commit()


def all_rows(table):
    """все записи таблицы, для показа базы в меню"""
    table_columns(table)
    return cursor.execute(f'SELECT * FROM {table} ORDER BY id').fetchall()


def close():
    """закрывает файл базы. вызываем при выходе, чтобы всё дописалось на диск"""
    conn.close()