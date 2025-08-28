from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.core.database import get_db
from app.models.user import User
from app.schemas.message import MessageSend, MessageResponse, MessageUpdate
from app.schemas.common import ResponseModel
from app.api.v1.endpoints.auth import get_current_active_user
from app.services.chat_service import ChatService

router = APIRouter()


@router.post("/send", response_model=ResponseModel)
async def send_message(
    message_data: MessageSend,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """发送消息（HTTP接口，主要用于测试）"""
    chat_service = ChatService(db)
    
    try:
        # 保存用户消息
        user_message = await chat_service.save_user_message(
            user_id=current_user.id,
            content=message_data.content,
            conversation_id=message_data.conversation_id,
            message_type=message_data.message_type.value
        )
        
        # 生成AI响应（简化版本）
        ai_response_content = f"收到您的消息：{message_data.content}。这是AI的回复。"
        
        ai_message = await chat_service.save_ai_message(
            user_id=current_user.id,
            content=ai_response_content,
            conversation_id=user_message.conversation_id
        )
        
        return ResponseModel(
            success=True,
            message="消息发送成功",
            data={
                "user_message": {
                    "id": user_message.id,
                    "content": user_message.content,
                    "conversation_id": user_message.conversation_id,
                    "created_at": user_message.created_at.isoformat()
                },
                "ai_message": {
                    "id": ai_message.id,
                    "content": ai_message.content,
                    "conversation_id": ai_message.conversation_id,
                    "created_at": ai_message.created_at.isoformat()
                }
            }
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"发送消息失败: {str(e)}"
        )


@router.get("/{message_id}", response_model=ResponseModel)
async def get_message(
    message_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """获取单个消息详情"""
    from sqlalchemy import select
    from app.models.message import Message
    
    result = await db.execute(
        select(Message).where(
            Message.id == message_id,
            Message.user_id == current_user.id
        )
    )
    message = result.scalar_one_or_none()
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="消息不存在"
        )
    
    return ResponseModel(
        success=True,
        message="获取消息成功",
        data={
            "id": message.id,
            "content": message.content,
            "message_type": message.message_type.value,
            "role": message.role.value,
            "conversation_id": message.conversation_id,
            "file_url": message.file_url,
            "file_name": message.file_name,
            "file_size": message.file_size,
            "metadata": message.metadata,
            "created_at": message.created_at.isoformat(),
            "updated_at": message.updated_at.isoformat()
        }
    )


@router.put("/{message_id}", response_model=ResponseModel)
async def update_message(
    message_id: int,
    message_update: MessageUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """更新消息内容"""
    from sqlalchemy import select
    from app.models.message import Message, MessageRole
    
    result = await db.execute(
        select(Message).where(
            Message.id == message_id,
            Message.user_id == current_user.id,
            Message.role == MessageRole.USER  # 只允许更新用户消息
        )
    )
    message = result.scalar_one_or_none()
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="消息不存在或无权限修改"
        )
    
    # 更新消息内容
    update_data = message_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(message, field, value)
    
    await db.commit()
    await db.refresh(message)
    
    return ResponseModel(
        success=True,
        message="消息更新成功",
        data={
            "id": message.id,
            "content": message.content,
            "updated_at": message.updated_at.isoformat()
        }
    )


@router.delete("/{message_id}", response_model=ResponseModel)
async def delete_message(
    message_id: int,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """删除消息"""
    from sqlalchemy import select
    from app.models.message import Message, MessageRole
    
    result = await db.execute(
        select(Message).where(
            Message.id == message_id,
            Message.user_id == current_user.id,
            Message.role == MessageRole.USER  # 只允许删除用户消息
        )
    )
    message = result.scalar_one_or_none()
    
    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="消息不存在或无权限删除"
        )
    
    await db.delete(message)
    await db.commit()
    
    return ResponseModel(
        success=True,
        message="消息删除成功"
    )


@router.get("/conversation/{conversation_id}/search", response_model=ResponseModel)
async def search_messages(
    conversation_id: int,
    q: str = Query(..., description="搜索关键词"),
    limit: int = Query(20, ge=1, le=100, description="结果数量限制"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """在对话中搜索消息"""
    from sqlalchemy import select, and_
    from app.models.message import Message
    
    result = await db.execute(
        select(Message).where(
            and_(
                Message.conversation_id == conversation_id,
                Message.user_id == current_user.id,
                Message.content.contains(q)
            )
        ).order_by(Message.created_at.desc()).limit(limit)
    )
    messages = result.scalars().all()
    
    return ResponseModel(
        success=True,
        message=f"搜索到 {len(messages)} 条消息",
        data={
            "messages": [
                {
                    "id": msg.id,
                    "content": msg.content,
                    "message_type": msg.message_type.value,
                    "role": msg.role.value,
                    "created_at": msg.created_at.isoformat()
                }
                for msg in messages
            ],
            "total": len(messages),
            "query": q
        }
    )


@router.get("/recent", response_model=ResponseModel)
async def get_recent_messages(
    limit: int = Query(20, ge=1, le=100, description="消息数量限制"),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户最近的消息"""
    from sqlalchemy import select
    from app.models.message import Message
    
    result = await db.execute(
        select(Message)
        .where(Message.user_id == current_user.id)
        .order_by(Message.created_at.desc())
        .limit(limit)
    )
    messages = result.scalars().all()
    
    return ResponseModel(
        success=True,
        message="获取最近消息成功",
        data={
            "messages": [
                {
                    "id": msg.id,
                    "content": msg.content,
                    "message_type": msg.message_type.value,
                    "role": msg.role.value,
                    "conversation_id": msg.conversation_id,
                    "created_at": msg.created_at.isoformat()
                }
                for msg in messages
            ],
            "total": len(messages)
        }
    )