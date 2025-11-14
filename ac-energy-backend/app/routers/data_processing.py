from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from typing import Optional
import os
import uuid
from app.services.nameplate_ocr import NameplateOCRService
from app.services.ledger_extraction import LedgerExtractionService
from app.services.parameter_structuring import ParameterStructuringService
from app.models.schemas import (
    NameplateOCRResponse, 
    LedgerExtractionResponse, 
    ParameterStructuringResponse,
    ErrorResponse
)

router = APIRouter(prefix="/api/v1/data-processing", tags=["data-processing"])

nameplate_service = NameplateOCRService()
ledger_service = LedgerExtractionService()
parameter_service = ParameterStructuringService()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

MAX_IMAGE_SIZE = 10 * 1024 * 1024
MAX_DOCUMENT_SIZE = 20 * 1024 * 1024
MAX_EXCEL_SIZE = 50 * 1024 * 1024


@router.post("/nameplate-ocr", response_model=NameplateOCRResponse)
async def nameplate_ocr(image: UploadFile = File(...)):
    if image.size > MAX_IMAGE_SIZE:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "error_code": "IMAGE_TOO_LARGE",
                "error_message": f"图片大小超过限制（{MAX_IMAGE_SIZE / 1024 / 1024}MB）",
                "suggestions": ["请压缩图片后重新上传"]
            }
        )
    
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "error_code": "INVALID_FORMAT",
                "error_message": "不支持的文件格式，仅支持JPG/PNG",
                "suggestions": ["请上传JPG或PNG格式的图片"]
            }
        )
    
    file_id = str(uuid.uuid4())
    file_extension = os.path.splitext(image.filename)[1]
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}{file_extension}")
    
    try:
        with open(file_path, "wb") as f:
            content = await image.read()
            f.write(content)
        
        result = nameplate_service.process_nameplate(file_path)
        
        return result
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "error_code": "OCR_FAILED",
                "error_message": f"OCR处理失败: {str(e)}",
                "suggestions": ["请检查图片质量", "请确保图片清晰可见"]
            }
        )
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


@router.post("/ledger-extraction", response_model=LedgerExtractionResponse)
async def ledger_extraction(file: UploadFile = File(...)):
    if file.size > MAX_DOCUMENT_SIZE:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "error_code": "FILE_TOO_LARGE",
                "error_message": f"文件大小超过限制（{MAX_DOCUMENT_SIZE / 1024 / 1024}MB）",
                "suggestions": ["请压缩文件后重新上传"]
            }
        )
    
    allowed_extensions = [".txt", ".docx", ".pdf"]
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "error_code": "INVALID_FORMAT",
                "error_message": f"不支持的文件格式，仅支持{', '.join(allowed_extensions)}",
                "suggestions": ["请上传TXT、DOCX或PDF格式的文件"]
            }
        )
    
    file_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}{file_extension}")
    
    try:
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        result = ledger_service.process_ledger(file_path)
        
        return result
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "error_code": "EXTRACTION_FAILED",
                "error_message": f"台账抽取失败: {str(e)}",
                "suggestions": ["请检查文件格式", "请确保文件内容可读"]
            }
        )
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)


@router.post("/parameter-structuring", response_model=ParameterStructuringResponse)
async def parameter_structuring(
    file: UploadFile = File(...),
    sheet_name: Optional[str] = Form(None)
):
    if file.size > MAX_EXCEL_SIZE:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "error_code": "FILE_TOO_LARGE",
                "error_message": f"文件大小超过限制（{MAX_EXCEL_SIZE / 1024 / 1024}MB）",
                "suggestions": ["请压缩文件或减少数据量后重新上传"]
            }
        )
    
    allowed_extensions = [".xlsx", ".xls", ".csv"]
    file_extension = os.path.splitext(file.filename)[1].lower()
    
    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail={
                "success": False,
                "error_code": "INVALID_FORMAT",
                "error_message": f"不支持的文件格式，仅支持{', '.join(allowed_extensions)}",
                "suggestions": ["请上传Excel或CSV格式的文件"]
            }
        )
    
    file_id = str(uuid.uuid4())
    file_path = os.path.join(UPLOAD_DIR, f"{file_id}{file_extension}")
    
    try:
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        result = parameter_service.process_parameters(file_path, sheet_name)
        
        return result
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "success": False,
                "error_code": "STRUCTURING_FAILED",
                "error_message": f"参数表结构化失败: {str(e)}",
                "suggestions": ["请检查文件格式", "请确保表格包含有效数据"]
            }
        )
    finally:
        if os.path.exists(file_path):
            os.remove(file_path)
