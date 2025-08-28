#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API依赖项
提供认证、权限等依赖注入
"""

from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.models.user import User

# HTTP Bearer token scheme
security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> Optional[User]:
    """获取当前用户（可选）"""
    if not credentials:
        return None
    
    # 这里应该验证token并返回用户信息
    # 目前返回模拟用户
    return User(
        id=1,
        username="testuser",
        email="test@example.com",
        full_name="Test User",
        is_active=True
    )


async def get_current_active_user(
    current_user: Optional[User] = Depends(get_current_user)
) -> Optional[User]:
    """获取当前活跃用户（可选）"""
    if current_user and not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user


async def get_required_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> User:
    """获取当前用户（必需）"""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 这里应该验证token并返回用户信息
    # 目前返回模拟用户
    return User(
        id=1,
        username="testuser",
        email="test@example.com",
        full_name="Test User",
        is_active=True
    )