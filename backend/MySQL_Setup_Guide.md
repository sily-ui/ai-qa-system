# MySQL数据库配置指南

## 1. 安装MySQL服务器

### Windows系统
1. 下载MySQL Community Server: https://dev.mysql.com/downloads/mysql/
2. 运行安装程序，选择"Developer Default"安装类型
3. 设置root用户密码
4. 启动MySQL服务

### 使用Docker（推荐）
```bash
# 拉取MySQL镜像
docker pull mysql:8.0

# 运行MySQL容器
docker run --name qa-mysql \
  -e MYSQL_ROOT_PASSWORD=root123 \
  -e MYSQL_DATABASE=qa_system \
  -e MYSQL_USER=qa_user \
  -e MYSQL_PASSWORD=qa_password \
  -p 3306:3306 \
  -d mysql:8.0
```

## 2. 创建数据库和用户

### 方法1: 使用提供的SQL脚本
```bash
# 连接到MySQL
mysql -u root -p

# 执行初始化脚本
source init_mysql.sql
```

### 方法2: 手动创建
```sql
-- 连接MySQL后执行以下命令
CREATE DATABASE qa_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'qa_user'@'localhost' IDENTIFIED BY 'qa_password';
GRANT ALL PRIVILEGES ON qa_system.* TO 'qa_user'@'localhost';
FLUSH PRIVILEGES;
```

## 3. 配置应用程序

### 环境变量配置
确保 `.env` 文件中的MySQL配置正确：
```env
DB_TYPE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_USER=qa_user
DB_PASSWORD=qa_password
DB_NAME=qa_system
```

### 测试连接
```bash
# 在backend目录下运行
python -c "from app.core.config import settings; print(settings.DATABASE_URL)"
```

## 4. 数据库迁移

### 初始化数据库表
```bash
# 在backend目录下运行
python -c "
from app.core.database import engine
from app.models import Base
import asyncio

async def create_tables():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print('数据库表创建完成')

asyncio.run(create_tables())
"
```

## 5. 常见问题解决

### 连接被拒绝
- 检查MySQL服务是否启动
- 确认端口3306是否开放
- 验证用户名和密码是否正确

### 字符编码问题
- 确保数据库使用utf8mb4字符集
- 检查连接URL中是否包含charset=utf8mb4

### 权限问题
- 确认用户有足够的数据库权限
- 检查防火墙设置

## 6. 性能优化建议

### MySQL配置优化
```ini
# my.cnf 或 my.ini 文件中添加
[mysqld]
innodb_buffer_pool_size = 256M
max_connections = 200
query_cache_size = 64M
query_cache_type = 1
```

### 连接池配置
应用程序会自动使用连接池，无需额外配置。

## 7. 备份和恢复

### 备份数据库
```bash
mysqldump -u qa_user -p qa_system > qa_system_backup.sql
```

### 恢复数据库
```bash
mysql -u qa_user -p qa_system < qa_system_backup.sql
```

---

配置完成后，重启应用程序即可使用MySQL数据库。