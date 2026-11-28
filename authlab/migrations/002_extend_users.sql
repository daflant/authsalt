-- миграция 002: доработка таблицы users
-- ALTER TABLE ... ADD COLUMN добавляет столбец в уже существующую таблицу,
-- старые записи при этом не теряются

-- email для восстановления пароля
ALTER TABLE users ADD COLUMN email           TEXT;

-- is_active: 1 - активна, 0 - заблокирована.
-- в SQLite нет типа true/false, поэтому используют числа
ALTER TABLE users ADD COLUMN is_active       INTEGER NOT NULL DEFAULT 1;

-- created_at: дата регистрации. DEFAULT '' обязателен, потому что
-- NOT NULL нельзя добавить в таблицу с существующими строками без значения по умолчанию
ALTER TABLE users ADD COLUMN created_at      TEXT    NOT NULL DEFAULT '';

-- last_login: когда входил последний раз. NULL - ещё ни разу
ALTER TABLE users ADD COLUMN last_login      TEXT;

-- failed_attempts: счётчик неудачных попыток входа
ALTER TABLE users ADD COLUMN failed_attempts INTEGER NOT NULL DEFAULT 0;

-- старым записям проставляем дату, иначе у них останется пустая строка
UPDATE users SET created_at = datetime('now') WHERE created_at = '';

-- UNIQUE INDEX запрещает одинаковые email, но разрешает много пустых (NULL)
CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email ON users(email);