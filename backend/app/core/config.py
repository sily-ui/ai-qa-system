from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """应用配置类"""
    
    # 基本配置
    PROJECT_NAME: str = "AI Q&A System"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    
    # CORS配置
    ALLOWED_HOSTS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8080",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:8080"
    ]
    
    # 数据库配置
    DB_TYPE: str = "mysql"  # 数据库类型: sqlite, mysql
    
    # SQLite配置（开发环境）
    SQLITE_DATABASE_URL: str = "sqlite+aiosqlite:///./qa_system.db"
    
    # MySQL配置（生产环境）
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "qa_user"
    DB_PASSWORD: str = "qa_password"
    DB_NAME: str = "qa_system"
    
    @property
    def DATABASE_URL(self) -> str:
        """根据配置类型返回相应的数据库URL"""
        if self.DB_TYPE.lower() == "mysql":
            return f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"
        else:
            return self.SQLITE_DATABASE_URL
    
    # JWT配置
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # 文件上传配置
    UPLOAD_DIR: str = "./static/uploads"
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_IMAGE_TYPES: List[str] = [
        "image/jpeg",
        "image/png",
        "image/gif",
        "image/webp"
    ]
    ALLOWED_DOCUMENT_TYPES: List[str] = [
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/vnd.ms-excel",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/vnd.ms-powerpoint",
        "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        "text/plain",
        "text/csv",
        "application/json"
    ]
    # 所有允许的文件类型
    ALLOWED_FILE_TYPES: List[str] = ALLOWED_IMAGE_TYPES + ALLOWED_DOCUMENT_TYPES
    
    # LangChain配置预留
    LANGCHAIN_MODEL_PATH: str = "./models"
    LANGCHAIN_KNOWLEDGE_BASE: str = "./knowledge_base"
    LANGCHAIN_EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Redis配置（可选，用于缓存和会话管理）
    REDIS_URL: str = "redis://localhost:6379/0"
    USE_REDIS: bool = False
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/app.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# 创建配置实例
settings = Settings()