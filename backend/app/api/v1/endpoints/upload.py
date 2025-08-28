from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
import os
import uuid
from datetime import datetime
from typing import List

from app.core.database import get_db
from app.core.config import settings
from app.models.user import User
from app.schemas.common import ResponseModel, FileUploadResponse
from app.api.v1.endpoints.auth import get_current_active_user

router = APIRouter()


def validate_file_type(file: UploadFile) -> bool:
    """验证文件类型"""
    return file.content_type in settings.ALLOWED_IMAGE_TYPES


def validate_all_file_types(file: UploadFile) -> bool:
    """验证所有支持的文件类型"""
    return file.content_type in settings.ALLOWED_FILE_TYPES


def validate_file_size(file: UploadFile) -> bool:
    """验证文件大小"""
    # 注意：这里只是检查声明的大小，实际大小需要在读取时检查
    return True  # 在实际读取时检查


@router.post("/image", response_model=FileUploadResponse)
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """上传图片文件"""
    # 验证文件类型
    if not validate_file_type(file):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的文件类型。支持的类型: {', '.join(settings.ALLOWED_IMAGE_TYPES)}"
        )
    
    try:
        # 读取文件内容
        file_content = await file.read()
        file_size = len(file_content)
        
        # 验证文件大小
        if file_size > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"文件大小超过限制。最大允许: {settings.MAX_FILE_SIZE / 1024 / 1024:.1f}MB"
            )
        
        # 生成唯一文件名
        file_extension = os.path.splitext(file.filename)[1] if file.filename else ".jpg"
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        
        # 创建上传目录
        upload_dir = os.path.join(settings.UPLOAD_DIR, "images")
        os.makedirs(upload_dir, exist_ok=True)
        
        # 保存文件
        file_path = os.path.join(upload_dir, unique_filename)
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # 生成访问URL
        file_url = f"/static/uploads/images/{unique_filename}"
        
        return FileUploadResponse(
            filename=unique_filename,
            file_url=file_url,
            file_size=file_size,
            content_type=file.content_type,
            upload_time=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"文件上传失败: {str(e)}"
        )
    finally:
        await file.close()


@router.post("/images", response_model=ResponseModel)
async def upload_multiple_images(
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """批量上传图片文件"""
    if len(files) > 10:  # 限制批量上传数量
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="批量上传文件数量不能超过10个"
        )
    
    uploaded_files = []
    failed_files = []
    
    for file in files:
        try:
            # 验证文件类型
            if not validate_file_type(file):
                failed_files.append({
                    "filename": file.filename,
                    "error": "不支持的文件类型"
                })
                continue
            
            # 读取文件内容
            file_content = await file.read()
            file_size = len(file_content)
            
            # 验证文件大小
            if file_size > settings.MAX_FILE_SIZE:
                failed_files.append({
                    "filename": file.filename,
                    "error": "文件大小超过限制"
                })
                continue
            
            # 生成唯一文件名
            file_extension = os.path.splitext(file.filename)[1] if file.filename else ".jpg"
            unique_filename = f"{uuid.uuid4()}{file_extension}"
            
            # 创建上传目录
            upload_dir = os.path.join(settings.UPLOAD_DIR, "images")
            os.makedirs(upload_dir, exist_ok=True)
            
            # 保存文件
            file_path = os.path.join(upload_dir, unique_filename)
            with open(file_path, "wb") as f:
                f.write(file_content)
            
            # 生成访问URL
            file_url = f"/static/uploads/images/{unique_filename}"
            
            uploaded_files.append({
                "original_filename": file.filename,
                "filename": unique_filename,
                "file_url": file_url,
                "file_size": file_size,
                "content_type": file.content_type
            })
            
        except Exception as e:
            failed_files.append({
                "filename": file.filename,
                "error": str(e)
            })
        finally:
            await file.close()
    
    return ResponseModel(
        success=len(uploaded_files) > 0,
        message=f"成功上传 {len(uploaded_files)} 个文件，失败 {len(failed_files)} 个文件",
        data={
            "uploaded_files": uploaded_files,
            "failed_files": failed_files,
            "summary": {
                "total": len(files),
                "success": len(uploaded_files),
                "failed": len(failed_files)
            }
        }
    )


@router.delete("/file", response_model=ResponseModel)
async def delete_file(
    file_url: str,
    current_user: User = Depends(get_current_active_user)
):
    """删除上传的文件"""
    try:
        # 从URL中提取文件路径
        if not file_url.startswith("/static/uploads/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="无效的文件URL"
            )
        
        # 构建实际文件路径
        relative_path = file_url.replace("/static/uploads/", "")
        file_path = os.path.join(settings.UPLOAD_DIR, relative_path)
        
        # 检查文件是否存在
        if not os.path.exists(file_path):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="文件不存在"
            )
        
        # 删除文件
        os.remove(file_path)
        
        return ResponseModel(
            success=True,
            message="文件删除成功"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"文件删除失败: {str(e)}"
        )


@router.post("/file", response_model=FileUploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """上传任意类型文件"""
    # 验证文件类型
    if not validate_all_file_types(file):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的文件类型。支持的类型: {', '.join(settings.ALLOWED_FILE_TYPES)}"
        )
    
    try:
        # 读取文件内容
        file_content = await file.read()
        file_size = len(file_content)
        
        # 验证文件大小
        if file_size > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"文件大小超过限制。最大允许: {settings.MAX_FILE_SIZE / 1024 / 1024:.1f}MB"
            )
        
        # 生成唯一文件名
        file_extension = os.path.splitext(file.filename)[1] if file.filename else ".txt"
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        
        # 根据文件类型确定保存目录
        if file.content_type in settings.ALLOWED_IMAGE_TYPES:
            upload_subdir = "images"
        else:
            upload_subdir = "documents"
        
        upload_dir = os.path.join(settings.UPLOAD_DIR, upload_subdir)
        os.makedirs(upload_dir, exist_ok=True)
        
        # 保存文件
        file_path = os.path.join(upload_dir, unique_filename)
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # 生成访问URL
        file_url = f"/static/uploads/{upload_subdir}/{unique_filename}"
        
        return FileUploadResponse(
            filename=unique_filename,
            file_url=file_url,
            file_size=file_size,
            content_type=file.content_type,
            upload_time=datetime.utcnow().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"文件上传失败: {str(e)}"
        )
    finally:
        await file.close()


@router.get("/info", response_model=ResponseModel)
async def get_upload_info(
    current_user: User = Depends(get_current_active_user)
):
    """获取上传配置信息"""
    return ResponseModel(
        success=True,
        message="获取上传配置成功",
        data={
            "max_file_size": settings.MAX_FILE_SIZE,
            "max_file_size_mb": settings.MAX_FILE_SIZE / 1024 / 1024,
            "allowed_image_types": settings.ALLOWED_IMAGE_TYPES,
            "allowed_document_types": settings.ALLOWED_DOCUMENT_TYPES,
            "allowed_file_types": settings.ALLOWED_FILE_TYPES,
            "upload_dir": settings.UPLOAD_DIR
        }
    )