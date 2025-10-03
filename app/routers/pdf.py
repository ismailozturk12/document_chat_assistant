from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db, get_gridfs
from app.auth import get_current_active_user
from app.models import User, PDFDocument, PDFDocumentResponse
from app.pdf_handler import pdf_handler
import logging

logger = logging.getLogger(__name__)

router = APIRouter(tags=["pdf-management"])


@router.post("/pdf-upload", response_model=PDFDocumentResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Upload a PDF document"""
    logger.info(f"PDF upload started by user {current_user.username}")
    
    try:
        # Process PDF upload
        file_id, content_text, file_size = await pdf_handler.process_pdf_upload(file)
        
        # Save document info to PostgreSQL
        db_document = PDFDocument(
            filename=file.filename,
            original_filename=file.filename,
            file_size=file_size,
            gridfs_file_id=file_id,
            content_text=content_text,
            owner_id=current_user.id
        )
        
        db.add(db_document)
        db.commit()
        db.refresh(db_document)
        
        logger.info(f"PDF uploaded successfully: {file.filename} (ID: {db_document.id})")
        return db_document
        
    except Exception as e:
        logger.error(f"PDF upload failed for user {current_user.username}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error uploading document: {str(e)}"
        )


@router.get("/pdf-list", response_model=List[PDFDocumentResponse])
async def get_pdf_list(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get all PDFs uploaded by the current user"""
    logger.info(f"PDF list requested by user {current_user.username}")
    
    documents = db.query(PDFDocument).filter(PDFDocument.owner_id == current_user.id).all()
    
    logger.info(f"Found {len(documents)} PDFs for user {current_user.username}")
    return documents


@router.get("/pdf-content/{document_id}")
async def get_pdf_content(
    document_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get PDF content text"""
    logger.info(f"PDF content requested for document {document_id} by user {current_user.username}")
    
    document = db.query(PDFDocument).filter(
        PDFDocument.id == document_id,
        PDFDocument.owner_id == current_user.id
    ).first()
    
    if not document:
        logger.warning(f"Document {document_id} not found for user {current_user.username}")
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )
    
    return {"content": document.content_text}


@router.delete("/pdf-delete/{document_id}")
async def delete_pdf(
    document_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a PDF document"""
    logger.info(f"PDF deletion requested for document {document_id} by user {current_user.username}")
    
    document = db.query(PDFDocument).filter(
        PDFDocument.id == document_id,
        PDFDocument.owner_id == current_user.id
    ).first()
    
    if not document:
        logger.warning(f"Document {document_id} not found for user {current_user.username}")
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )
    
    try:
        # Delete from GridFS
        gridfs = get_gridfs()
        pdf_handler.delete_from_gridfs(document.gridfs_file_id, gridfs)
        
        # Delete from PostgreSQL
        db.delete(document)
        db.commit()
        
        logger.info(f"Document {document_id} deleted successfully by user {current_user.username}")
        return {"message": "Document deleted successfully"}
        
    except Exception as e:
        logger.error(f"PDF deletion failed for document {document_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting document: {str(e)}"
        )
