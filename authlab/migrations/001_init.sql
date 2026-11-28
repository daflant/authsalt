-- миграция 001: создание таблицы пользователей
-- IF NOT EXISTS означает "создай, только если ещё нет",
-- поэтому повторный запуск не выдаст ошибку

CREATE TABLE IF NOT EXISTS users (
    -- id: номер записи. AUTOINCREMENT - база сама ставит 1, 2, 3...
    id            INTEGER PRIMARY KEY AUTOINCREMENT,

    -- username: логин. NOT NULL - нельзя пустым, UNIQUE - нельзя повторить
    username      TEXT    NOT NULL UNIQUE,

    -- password_hash: результат хэширования, строка из 64 символов
    password_hash TEXT    NOT NULL,

    -- salt: случайная строка из 32 символов, своя для каждого пользователя
    salt          TEXT    NOT NULL
);