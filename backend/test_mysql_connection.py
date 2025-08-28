#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MySQL数据库连接测试脚本
用于验证MySQL配置是否正确
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.append(str(Path(__file__).parent))

from app.core.config import settings
from app.core.database import engine, Base
from app.models import User, Conversation, Message
import aiomysql


async def test_mysql_connection():
    """测试MySQL数据库连接"""
    print("=" * 50)
    print("MySQL数据库连接测试")
    print("=" * 50)
    
    # 显示配置信息
    print(f"数据库类型: {settings.DB_TYPE}")
    print(f"数据库URL: {settings.DATABASE_URL}")
    print(f"主机: {settings.DB_HOST}")
    print(f"端口: {settings.DB_PORT}")
    print(f"用户: {settings.DB_USER}")
    print(f"数据库: {settings.DB_NAME}")
    print("-" * 50)
    
    try:
        # 测试基本连接
        print("1. 测试基本MySQL连接...")
        conn = await aiomysql.connect(
            host=settings.DB_HOST,
            port=settings.DB_PORT,
            user=settings.DB_USER,
            password=settings.DB_PASSWORD,
            db=settings.DB_NAME,
            charset='utf8mb4'
        )
        print("✓ 基本连接成功")
        
        # 测试查询
        cursor = await conn.cursor()
        await cursor.execute("SELECT VERSION()")
        version = await cursor.fetchone()
        print(f"✓ MySQL版本: {version[0]}")
        
        await cursor.execute("SELECT DATABASE()")
        database = await cursor.fetchone()
        print(f"✓ 当前数据库: {database[0]}")
        
        await cursor.close()
        conn.close()
        
    except Exception as e:
        print(f"✗ 基本连接失败: {e}")
        print("\n请检查:")
        print("1. MySQL服务是否启动")
        print("2. 数据库和用户是否已创建")
        print("3. 用户权限是否正确")
        print("4. 网络连接是否正常")
        return False
    
    try:
        # 测试SQLAlchemy引擎连接
        print("\n2. 测试SQLAlchemy引擎连接...")
        async with engine.begin() as conn:
            from sqlalchemy import text
            result = await conn.execute(text("SELECT 1"))
            test_result = result.scalar()
            print(f"✓ SQLAlchemy连接成功，测试查询结果: {test_result}")
            
    except Exception as e:
        print(f"✗ SQLAlchemy连接失败: {e}")
        return False
    
    try:
        # 测试创建表结构
        print("\n3. 测试创建数据库表结构...")
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("✓ 数据库表结构创建成功")
        
        # 检查表是否存在
        async with engine.begin() as conn:
            if settings.DB_TYPE.lower() == "mysql":
                from sqlalchemy import text
                result = await conn.execute(
                    text("SELECT table_name FROM information_schema.tables WHERE table_schema = :schema"),
                    {"schema": settings.DB_NAME}
                )
                tables = [row[0] for row in result.fetchall()]
            else:
                from sqlalchemy import text
                result = await conn.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table'")
                )
                tables = [row[0] for row in result.fetchall()]
            print(f"✓ 已创建的表: {', '.join(tables)}")
            
    except Exception as e:
        print(f"✗ 创建表结构失败: {e}")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 所有测试通过！MySQL数据库配置正确")
    print("=" * 50)
    return True


async def test_sqlite_fallback():
    """测试SQLite回退功能"""
    print("\n" + "=" * 50)
    print("SQLite回退测试")
    print("=" * 50)
    
    # 临时修改配置为SQLite
    original_db_type = settings.DB_TYPE
    settings.DB_TYPE = "sqlite"
    
    try:
        print(f"SQLite数据库URL: {settings.DATABASE_URL}")
        
        # 重新创建引擎（实际项目中不需要这样做）
        from sqlalchemy.ext.asyncio import create_async_engine
        sqlite_engine = create_async_engine(
            settings.DATABASE_URL,
            echo=False,
            future=True
        )
        
        async with sqlite_engine.begin() as conn:
            from sqlalchemy import text
            result = await conn.execute(text("SELECT 1"))
            test_result = result.scalar()
            print(f"✓ SQLite连接成功，测试查询结果: {test_result}")
            
        await sqlite_engine.dispose()
        print("✓ SQLite回退功能正常")
        
    except Exception as e:
        print(f"✗ SQLite回退测试失败: {e}")
    finally:
        # 恢复原始配置
        settings.DB_TYPE = original_db_type


if __name__ == "__main__":
    print("开始数据库连接测试...\n")
    
    # 运行MySQL测试
    success = asyncio.run(test_mysql_connection())
    
    if not success:
        print("\nMySQL测试失败，测试SQLite回退功能...")
        asyncio.run(test_sqlite_fallback())
        print("\n建议: 如果MySQL配置有问题，可以临时使用SQLite进行开发")
        print("在.env文件中设置 DB_TYPE=sqlite 即可切换到SQLite")
    
    print("\n测试完成！")