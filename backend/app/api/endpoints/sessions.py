from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from app.schemas.api_models import SessionInfo
from app.core.database import AsyncSession, get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.services.chat import ChatService

router = APIRouter()


@router.get("/sessions/{session_id}", response_model=SessionInfo)
async def get_session_info(
    session_id: str,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """获取会话信息接口
    
    获取指定会话的详细信息，包括创建时间、最后活动时间、消息数量等
    """
    try:
        chat_service = ChatService(db)
        
        # TODO: 实现实际的会话查询逻辑
        # 这里应该从数据库或缓存中查询会话信息
        
        # 尝试通过session_id查找对应的conversation
        # 由于当前系统使用conversation_id，这里需要适配
        
        # 模拟会话信息（实际应该从数据库查询）
        session_info = SessionInfo(
            session_id=session_id,
            created_at=datetime.utcnow(),
            last_activity=datetime.utcnow(),
            message_count=5,
            context_length=1024,
            metadata={
                "user_id": current_user.id,
                "conversation_title": "新生咨询对话",
                "last_message_preview": "请问课程安排是怎样的？"
            }
        )
        
        return session_info
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"获取会话信息失败: {str(e)}"
        )