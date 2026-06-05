import os
import uuid
import logging
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from .. import models, schemas, auth
from ..extractor.pdf_extractor import extract_and_save_pdf
from ..extractor.excel_extractor import extract_and_save_excel

router = APIRouter(prefix="/upload", tags=["Data Upload"])
logger = logging.getLogger("upload_router")

# Configurable upload directory
UPLOAD_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../uploads"))
MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024  # 10 MB limit

# Ensure upload directory exists and is restricted
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/file", response_model=schemas.UploadedFileResponse, dependencies=[Depends(auth.require_editor)])
def upload_file(
    file: UploadFile = File(...),
    month: str = Form(..., description="Target report month in YYYY-MM format"),
    plant: str = Form(..., description="Plant name (e.g., BSP, DSP, RSP, BSL, ISP, SAIL, ASP, SSP, VISL)"),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Validate month parameter
    if not isinstance(month, str) or len(month) != 7 or month[4] != '-':
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid month format. Expected YYYY-MM"
        )
    
    # Validate plant parameter
    valid_plants = ["BSP", "DSP", "RSP", "BSL", "ISP", "SAIL", "ASP", "SSP", "VISL"]
    if plant not in valid_plants:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid plant. Supported plants: {', '.join(valid_plants)}"
        )
        
    # Validate extension
    filename = file.filename
    ext = os.path.splitext(filename)[1].lower()
    if ext not in (".pdf", ".xlsx", ".xls"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported file format. Only PDF (.pdf) and Excel (.xlsx, .xls) are allowed."
        )
        
    # Read size to prevent DoS (Buffer Overflow / Disk exhaustion)
    try:
        file_content = file.file.read(MAX_FILE_SIZE_BYTES + 1)
        if len(file_content) > MAX_FILE_SIZE_BYTES:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="File size exceeds the maximum limit of 10MB."
            )
        # Reset file cursor after reading
        file.file.seek(0)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error checking file size: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error validating file size."
        )

    # Generate a unique filename using UUID to prevent directory traversal or name collision
    unique_filename = f"{uuid.uuid4()}{ext}"
    dest_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    # Verify sandbox boundary (Double check resolved path)
    resolved_dest = os.path.abspath(dest_path)
    resolved_upload_dir = os.path.abspath(UPLOAD_DIR)
    if not resolved_dest.startswith(resolved_upload_dir + os.path.sep):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Path traversal attempt detected."
        )

    # Write file securely to non-executable folder
    try:
        with open(resolved_dest, "wb") as f:
            f.write(file_content)
    except Exception as e:
        logger.error(f"Failed to write file to disk: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save uploaded file."
        )

    # Create upload audit record
    file_type = "pdf" if ext == ".pdf" else "excel"
    upload_record = models.UploadedFile(
        filename=filename,
        file_type=file_type,
        uploaded_by=current_user.username,
        status="processing"
    )
    db.add(upload_record)
    db.commit()
    db.refresh(upload_record)
    
    # Process file and extract data
    success = False
    error_message = None
    
    if file_type == "pdf":
        success = extract_and_save_pdf(db, resolved_dest, month)
        if not success:
            error_message = "Failed to extract tables from monthly PDF report."
    elif file_type == "excel":
        try:
            success = extract_and_save_excel(db, resolved_dest, month, plant)
            if not success:
                error_message = "Failed to parse required columns from Excel report."
        except ValueError as ve:
            success = False
            error_message = str(ve)
            
    # Update upload status
    upload_record.status = "success" if success else "failed"
    upload_record.error_message = error_message
    db.commit()
    db.refresh(upload_record)
    
    if not success:
        # Delete invalid file to save space
        try:
            os.remove(resolved_dest)
        except Exception:
            pass
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=error_message or "Data extraction failed."
        )
        
    return upload_record

@router.get("/history", response_model=List[schemas.UploadedFileResponse], dependencies=[Depends(auth.require_viewer)])
def get_upload_history(db: Session = Depends(get_db)):
    # Retrieve audit history sorted by most recent
    history = db.query(models.UploadedFile).order_by(models.UploadedFile.uploaded_at.desc()).all()
    return history
