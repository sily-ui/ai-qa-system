from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from datetime import datetime
from typing import Optional, List
import uuid
import os
import aiofiles
from app.schemas.api_models import (
    DocumentUploadRequest, DocumentUploadResponse, DocumentSearchRequest, 
    DocumentSearchResponse, DocumentSummaryResponse, AddTextDocumentRequest
)
from app.core.database import AsyncSession, get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.core.config import settings

router = APIRouter()


@router.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    filename: Optional[str] = Form(None),
    category: Optional[str] = Form("其他"),
    title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """文档上传接口
    
    上传文档文件到知识库，支持PDF、Word、TXT等格式
    """
    try:
        # 验证文件类型
        allowed_types = [
            "application/pdf",
            "application/msword",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "text/plain",
            "text/markdown"
        ]
        
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=400,
                detail=f"不支持的文件类型: {file.content_type}"
            )
        
        # 生成文档ID和文件名
        document_id = str(uuid.uuid4())
        original_filename = filename or file.filename
        file_extension = os.path.splitext(original_filename)[1]
        saved_filename = f"{document_id}{file_extension}"
        
        # 确保上传目录存在
        upload_dir = "uploads/documents"
        os.makedirs(upload_dir, exist_ok=True)
        
        # 保存文件
        file_path = os.path.join(upload_dir, saved_filename)
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        # TODO: 处理文档内容提取和向量化
        # 这里应该调用文档处理服务来提取文本内容并生成向量
        
        # TODO: 保存文档信息到数据库
        # 这里应该保存文档元数据到数据库
        
        return DocumentUploadResponse(
            document_id=document_id,
            filename=original_filename,
            title=title or original_filename,
            category=category,
            size=len(content),
            upload_time=datetime.utcnow(),
            status="processed"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"文档上传失败: {str(e)}"
        )


@router.post("/documents/add-text", response_model=DocumentUploadResponse)
async def add_text_document(
    request: AddTextDocumentRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """添加文本文档接口
    
    直接添加文本内容到知识库
    """
    try:
        # 生成文档ID
        document_id = str(uuid.uuid4())
        
        # TODO: 处理文本内容向量化
        # 这里应该调用文档处理服务来生成向量
        
        # TODO: 保存文档信息到数据库
        # 这里应该保存文档元数据和内容到数据库
        
        return DocumentUploadResponse(
            document_id=document_id,
            filename=f"{request.title}.txt",
            title=request.title,
            category=request.category,
            size=len(request.content.encode('utf-8')),
            upload_time=datetime.utcnow(),
            status="processed"
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"文本文档添加失败: {str(e)}"
        )


@router.post("/documents/search", response_model=DocumentSearchResponse)
async def search_documents(
    request: DocumentSearchRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """文档搜索接口
    
    根据查询内容搜索相关文档
    """
    try:
        # TODO: 实现实际的文档搜索逻辑
        # 这里应该调用向量搜索服务来查找相关文档
        
        # 模拟搜索结果
        mock_results = [
            {
                "title": "新生入学手册",
                "content": f"关于 '{request.query}' 的相关信息...",
                "category": "入学指南",
                "score": 0.95,
                "metadata": {"page": 1, "section": "课程安排"}
            },
            {
                "title": "课程安排表",
                "content": f"详细的 '{request.query}' 安排如下...",
                "category": "学术信息",
                "score": 0.88,
                "metadata": {"page": 3, "section": "时间表"}
            }
        ]
        
        # 根据类别过滤
        if request.category:
            mock_results = [r for r in mock_results if r["category"] == request.category]
        
        # 限制结果数量
        mock_results = mock_results[:request.top_k]
        
        return DocumentSearchResponse(
            results=mock_results,
            total=len(mock_results),
            query=request.query,
            timestamp=datetime.utcnow()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"文档搜索失败: {str(e)}"
        )


@router.get("/documents/summary", response_model=DocumentSummaryResponse)
async def get_documents_summary(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """文档摘要接口
    
    获取文档库的摘要信息
    """
    try:
        # TODO: 实现实际的文档统计逻辑
        # 这里应该从数据库查询实际的文档统计信息
        
        # 模拟摘要数据
        return DocumentSummaryResponse(
            total_documents=25,
            categories={
                "入学指南": 8,
                "学术信息": 10,
                "生活服务": 5,
                "其他": 2
            },
            total_size=15728640,  # 15MB
            last_updated=datetime.utcnow()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"获取文档摘要失败: {str(e)}"
        )


# 兼容旧的上传接口
@router.post("/documents/upload-text", response_model=DocumentUploadResponse)
async def upload_text_document(
    request: AddTextDocumentRequest,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """文本上传接口（兼容性接口）
    
    与 /documents/add-text 功能相同，为了兼容API文档中的路径
    """
    return await add_text_document(request, current_user, db)