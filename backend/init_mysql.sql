-- MySQL数据库初始化脚本
-- 请在MySQL服务器上以管理员身份执行此脚本

-- 创建数据库
CREATE DATABASE IF NOT EXISTS qa_system 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;

-- 创建用户（如果不存在）
CREATE USER IF NOT EXISTS 'qa_user'@'localhost' IDENTIFIED BY 'qa_password';

-- 授予权限
GRANT ALL PRIVILEGES ON qa_system.* TO 'qa_user'@'localhost';

-- 刷新权限
FLUSH PRIVILEGES;

-- 使用数据库
USE qa_system;

-- 显示创建结果
SELECT 'MySQL数据库初始化完成' AS status;
SHOW DATABASES LIKE 'qa_system';
SELECT User, Host FROM mysql.user WHERE User = 'qa_user';