-- Создание баз данных и пользователя приложения.
-- Выполните от имени администратора MySQL:
--   mysql -u root -p < scripts/init_mysql.sql
-- Перед запуском замените change_me на свой пароль.

CREATE DATABASE IF NOT EXISTS student_performance
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE IF NOT EXISTS student_performance_test
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS 'student_app'@'localhost'
    IDENTIFIED BY 'change_me';
ALTER USER 'student_app'@'localhost'
    IDENTIFIED BY 'change_me';

GRANT ALL PRIVILEGES ON student_performance.* TO 'student_app'@'localhost';
GRANT ALL PRIVILEGES ON student_performance_test.* TO 'student_app'@'localhost';
FLUSH PRIVILEGES;
