from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from datetime import datetime
from typing import AsyncGenerator
import json
import uuid
from app.schemas.api_models import ChatRequest, ChatResponse, ErrorResponse
from app.core.database import AsyncSession, get_db
from app.services.chat import ChatService
from app.api.deps import get_current_active_user
from app.models.user import User

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """对话接口
    
    发送消息进行对话，支持单条消息和多轮对话模式
    """
    # 验证请求参数
    if not request.message and not request.messages:
        raise HTTPException(
            status_code=400,
            detail="message和messages参数必须提供其中一个"
        )
    
    if request.message and request.messages:
        raise HTTPException(
            status_code=400,
            detail="message和messages参数不能同时提供"
        )
    
    # 生成会话ID（如果没有提供）
    session_id = request.session_id or str(uuid.uuid4())
    
    try:
        chat_service = ChatService(db)
        
        # 处理单条消息模式
        if request.message:
            # 创建或获取对话
            conversation = await chat_service.get_or_create_conversation(
                user_id=current_user.id,
                title=request.message[:50] + "..." if len(request.message) > 50 else request.message
            )
            
            # 保存用户消息
            user_message = await chat_service.save_message(
                conversation_id=conversation.id,
                user_id=current_user.id,
                content=request.message,
                role="user"
            )
            
            # 生成AI回复（这里需要集成实际的AI服务）
            ai_response = await generate_ai_response(request.message, session_id)
            
            # 保存AI回复
            await chat_service.save_message(
                conversation_id=conversation.id,
                user_id=current_user.id,
                content=ai_response["response"],
                role="assistant"
            )
            
            return ChatResponse(
                response=ai_response["response"],
                session_id=session_id,
                timestamp=datetime.utcnow(),
                sources=ai_response.get("sources"),
                context_used=ai_response.get("context_used", False)
            )
        
        # 处理多轮对话模式
        elif request.messages:
            # 获取最后一条用户消息
            last_user_message = None
            for msg in reversed(request.messages):
                if msg.role == "user":
                    last_user_message = msg.content
                    break
            
            if not last_user_message:
                raise HTTPException(
                    status_code=400,
                    detail="消息列表中必须包含至少一条用户消息"
                )
            
            # 生成AI回复
            ai_response = await generate_ai_response_with_context(request.messages, session_id)
            
            return ChatResponse(
                response=ai_response["response"],
                session_id=session_id,
                timestamp=datetime.utcnow(),
                sources=ai_response.get("sources"),
                context_used=ai_response.get("context_used", True)
            )
            
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"对话处理失败: {str(e)}"
        )


@router.post("/chat/stream")
async def chat_stream(
    request: ChatRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """流式对话接口
    
    发送消息进行流式对话，实时返回AI回复
    """
    # 验证请求参数
    if not request.message and not request.messages:
        raise HTTPException(
            status_code=400,
            detail="message和messages参数必须提供其中一个"
        )
    
    if request.message and request.messages:
        raise HTTPException(
            status_code=400,
            detail="message和messages参数不能同时提供"
        )
    
    # 生成会话ID（如果没有提供）
    session_id = request.session_id or str(uuid.uuid4())
    
    async def generate_stream() -> AsyncGenerator[str, None]:
        try:
            chat_service = ChatService(db)
            
            # 处理消息并生成流式回复
            if request.message:
                async for chunk in generate_ai_stream_response(request.message, session_id):
                    yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
            elif request.messages:
                async for chunk in generate_ai_stream_response_with_context(request.messages, session_id):
                    yield f"data: {json.dumps(chunk, ensure_ascii=False)}\n\n"
                    
        except Exception as e:
            error_chunk = {
                "error": "stream_error",
                "message": f"流式对话处理失败: {str(e)}",
                "timestamp": datetime.utcnow().isoformat()
            }
            yield f"data: {json.dumps(error_chunk, ensure_ascii=False)}\n\n"
        finally:
            yield "data: [DONE]\n\n"
    
    return StreamingResponse(
        generate_stream(),
        media_type="text/plain",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Content-Type": "text/event-stream"
        }
    )


async def generate_ai_response(message: str, session_id: str) -> dict:
    """生成AI回复（单条消息）
    
    TODO: 集成实际的AI服务（如DeepSeek API）
    """
    # 模拟AI回复
    response = f"这是对消息 '{message}' 的AI回复。会话ID: {session_id}"
    
    return {
        "response": response,
        "sources": [
            {"title": "新生手册", "page": 1, "relevance": 0.95}
        ],
        "context_used": False
    }


async def generate_ai_response_with_context(messages: list, session_id: str) -> dict:
    """生成AI回复（多轮对话）
    
    TODO: 集成实际的AI服务（如DeepSeek API）
    """
    last_message = messages[-1].content if messages else ""
    response = f"基于上下文对话，这是对消息 '{last_message}' 的AI回复。会话ID: {session_id}"
    
    return {
        "response": response,
        "sources": [
            {"title": "课程安排", "page": 3, "relevance": 0.88}
        ],
        "context_used": True
    }


async def generate_ai_stream_response(message: str, session_id: str) -> AsyncGenerator[dict, None]:
    """生成流式AI回复（单条消息）
    
    TODO: 集成实际的AI流式服务
    """
    response_text = f"这是对消息 '{message}' 的流式AI回复。会话ID: {session_id}"
    
    # 模拟流式输出
    words = response_text.split()
    for i, word in enumerate(words):
        chunk = {
            "type": "message",
            "content": word + " ",
            "session_id": session_id,
            "timestamp": datetime.utcnow().isoformat(),
            "is_final": i == len(words) - 1
        }
        yield chunk
        
        # 模拟延迟
        import asyncio
        await asyncio.sleep(0.1)


async def generate_ai_stream_response_with_context(messages: list, session_id: str) -> AsyncGenerator[dict, None]:
    """生成流式AI回复（多轮对话）
    
    TODO: 集成实际的AI流式服务
    """
    last_message = messages[-1].content if messages else ""
    response_text = f"基于上下文，这是对消息 '{last_message}' 的流式AI回复。会话ID: {session_id}"
    
    # 模拟流式输出
    words = response_text.split()
    for i, word in enumerate(words):
        chunk = {
            "type": "message",
            "content": word + " ",
            "session_id": session_id,
            "timestamp": datetime.utcnow().isoformat(),
            "is_final": i == len(words) - 1,
            "context_used": True
        }
        yield chunk
        
        # 模拟延迟
        import asyncio
        await asyncio.sleep(0.1)