import os
import io
import PyPDF2
from typing import Optional
from datetime import datetime
from fastapi import UploadFile, HTTPException
from pymongo import MongoClient
from gridfs import GridFS
from app.config import settings
from app.database import get_mongodb, get_gridfs


class PDFHandler:
    def __init__(self):
        self.max_file_size = settings.MAX_FILE_SIZE_MB * 1024 * 1024
        self.allowed_extensions = settings.ALLOWED_EXTENSIONS
    
    async def validate_file(self, file: UploadFile) -> bool:
        """Validate uploaded PDF file"""
        # Check file extension
        if not any(file.filename.lower().endswith(ext) for ext in self.allowed_extensions):
            raise HTTPException(
                status_code=400,
                detail=f"File type not allowed. Allowed types: {', '.join(self.allowed_extensions)}"
            )
        
        # Check file size
        file_size = 0
        content = await file.read()
        file_size = len(content)
        
        if file_size > self.max_file_size:
            raise HTTPException(
                status_code=400,
                detail=f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE_MB}MB"
            )
        
        # Reset file pointer
        await file.seek(0)
        
        return True
    
    def extract_text_from_pdf(self, pdf_content: bytes) -> str:
        """Extract text content from PDF bytes"""
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_content))
            text = ""
            
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text += page.extract_text() + "\n"
            
            return text.strip()
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Error extracting text from PDF: {str(e)}"
            )
    
    def save_to_gridfs(self, file: UploadFile, gridfs: GridFS) -> str:
        """Save file to MongoDB GridFS and return file ID"""
        try:
            # Read file content
            content = file.file.read()
            
            # Save to GridFS
            file_id = gridfs.put(
                content,
                filename=file.filename,
                content_type=file.content_type,
                metadata={
                    "original_filename": file.filename,
                    "size": len(content),
                    "upload_date": datetime.utcnow()
                }
            )
            
            return str(file_id)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error saving file to GridFS: {str(e)}"
            )
    
    def get_from_gridfs(self, file_id: str, gridfs: GridFS) -> bytes:
        """Retrieve file content from GridFS"""
        try:
            grid_out = gridfs.get(file_id)
            return grid_out.read()
        except Exception as e:
            raise HTTPException(
                status_code=404,
                detail=f"File not found in GridFS: {str(e)}"
            )
    
    def delete_from_gridfs(self, file_id: str, gridfs: GridFS) -> bool:
        """Delete file from GridFS"""
        try:
            gridfs.delete(file_id)
            return True
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error deleting file from GridFS: {str(e)}"
            )
    
    async def process_pdf_upload(self, file: UploadFile) -> tuple[str, str, int]:
        """Process PDF upload: validate, save to GridFS, and extract text"""
        # Validate file
        await self.validate_file(file)
        
        # Get GridFS instance
        gridfs = get_gridfs()
        
        # Read file content
        content = await file.read()
        file_size = len(content)
        
        # Extract text
        text_content = self.extract_text_from_pdf(content)
        
        # Reset file pointer and save to GridFS
        await file.seek(0)
        file_id = self.save_to_gridfs(file, gridfs)
        
        return file_id, text_content, file_size


# Create global instance
pdf_handler = PDFHandler()
