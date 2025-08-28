from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.database import get_db
from app.core.security import get_password_hash
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate, UserProfile
from app.schemas.common import ResponseModel, PaginationParams
from app.api.v1.endpoints.auth import get_current_active_user
from app.services.chat_service import ChatService

router = APIRouter()


@router.get("/profile", response_model=UserResponse)
async def get_user_profile(current_user: User = Depends(get_current_active_user)):
    """获取用户资料"""
    return current_user


@router.put("/profile", response_model=ResponseModel)
async def update_user_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """更新用户资料"""
    # 检查用户名是否已被其他用户使用
    if user_update.username and user_update.username != current_user.username:
        result = await db.execute(
            select(User).where(
                User.username == user_update.username,
                User.id != current_user.id
            )
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已被使用"
            )
    
    # 检查邮箱是否已被其他用户使用
    if user_update.email and user_update.email != current_user.email:
        result = await db.execute(
            select(User).where(
                User.email == user_update.email,
                User.id != current_user.id
            )
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已被使用"
            )
    
    # 更新用户信息
    update_data = user_update.model_dump(exclude_unset=True)
    
    # 处理密码更新
    if "password" in update_data:
        update_data["hashed_password"] = get_password_hash(update_data.pop("password"))
    
    for field, value in update_data.items():
        setattr(current_user, field, value)
    
    await db.commit()
    await db.refresh(current_user)
    
    return ResponseModel(
        success=True,
        message="用户资料更新成功",
        data={"user_id": current_user.id}
    )


@router.get("/stats", response_model=ResponseModel)
async def get_user_stats(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户统计信息"""
    chat_service = ChatService(db)
    stats = await chat_service.get_conversation_stats(current_user.id)
    
    return ResponseModel(
        success=True,
        message="获取统计信息成功",
        data={
            "user_info": {
                "id": current_user.id,
                "username": current_user.username,
                "full_name": current_user.full_name,
                "created_at": current_user.created_at.isoformat()
            },
            "chat_stats": stats
        }
    )


@router.delete("/account", response_model=ResponseModel)
async def delete_user_account(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """删除用户账户"""
    # 注意：这将级联删除用户的所有对话和消息
    await db.delete(current_user)
    await db.commit()
    
    return ResponseModel(
        success=True,
        message="账户删除成功"
    )


@router.post("/deactivate", response_model=ResponseModel)
async def deactivate_user_account(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """停用用户账户"""
    current_user.is_active = False
    await db.commit()
    
    return ResponseModel(
        success=True,
        message="账户已停用"
    )


@router.post("/activate", response_model=ResponseModel)
async def activate_user_account(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """激活用户账户"""
    current_user.is_active = True
    await db.commit()
    
    return ResponseModel(
        success=True,
        message="账户已激活"
    )


# 管理员功能（可选）
@router.get("/list", response_model=ResponseModel)
async def list_users(
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户列表（管理员功能）"""
    if not current_user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    
    # 获取用户列表
    result = await db.execute(
        select(User)
        .offset(pagination.offset)
        .limit(pagination.size)
    )
    users = result.scalars().all()
    
    # 获取总数
    count_result = await db.execute(select(User))
    total = len(count_result.scalars().all())
    
    return ResponseModel(
        success=True,
        message="获取用户列表成功",
        data={
            "users": [UserProfile.model_validate(user) for user in users],
            "pagination": {
                "total": total,
                "page": pagination.page,
                "size": pagination.size,
                "pages": (total + pagination.size - 1) // pagination.size
            }
        }
    )