from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.auth import get_current_active_user
from app.models import User, PDFDocument, ChatMessage
from app.llm_service import gemini_service
import logging

logger = logging.getLogger(__name__)

router = APIRouter(tags=["chat"])


class ChatRequest(BaseModel):
    message: str


class ChatResponse(BaseModel):
    user_message: str
    assistant_response: str
    message_id: int


class ChatHistoryResponse(BaseModel):
    id: int
    document_id: int
    user_message: str
    assistant_response: str
    created_at: str


@router.post("/pdf-chat/{document_id}", response_model=ChatResponse)
async def pdf_chat(
    chat_request: ChatRequest,
    document_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Send a message to LLM about a specific PDF document"""
    logger.info(f"Chat request for document {document_id} by user {current_user.username}")
    
    # Verify document belongs to user and is parsed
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
    
    if not document.content_text:
        logger.warning(f"Document {document_id} not parsed yet")
        raise HTTPException(
            status_code=400,
            detail="Document must be parsed before chat. Please use /pdf-parse endpoint first."
        )
    
    try:
        
        # Generate AI response
        ai_response = gemini_service.generate_response(
            user_message=chat_request.message,
            document_content=document.content_text
        )
        
        # Save chat message
        chat_message = ChatMessage(
            document_id=document_id,
            user_id=current_user.id,
            user_message=chat_request.message,
            assistant_response=ai_response
        )
        
        db.add(chat_message)
        db.commit()
        db.refresh(chat_message)
        
        logger.info(f"Chat completed for document {document_id}, message ID: {chat_message.id}")
        
        return ChatResponse(
            user_message=chat_request.message,
            assistant_response=ai_response,
            message_id=chat_message.id
        )
        
    except Exception as e:
        logger.error(f"Chat failed for document {document_id}: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error processing chat request: {str(e)}"
        )


@router.get("/chat-history", response_model=List[ChatHistoryResponse])
async def get_chat_history(
    document_id: int = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get chat history for a specific document or all documents"""
    logger.info(f"Chat history requested by user {current_user.username} for document {document_id}")
    
    query = db.query(ChatMessage).filter(ChatMessage.user_id == current_user.id)
    
    if document_id:
        # Verify document belongs to user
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
        
        query = query.filter(ChatMessage.document_id == document_id)
    
    chat_messages = query.order_by(ChatMessage.created_at.desc()).limit(100).all()
    
    logger.info(f"Found {len(chat_messages)} chat messages for user {current_user.username}")
    
    return [
        ChatHistoryResponse(
            id=msg.id,
            document_id=msg.document_id,
            user_message=msg.user_message,
            assistant_response=msg.assistant_response,
            created_at=msg.created_at.isoformat()
        )
        for msg in chat_messages
    ]


@router.get("/chat-history/{document_id}", response_model=List[ChatHistoryResponse])
async def get_document_chat_history(
    document_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get chat history for a specific document"""
    logger.info(f"Document chat history requested for document {document_id} by user {current_user.username}")
    
    # Verify document belongs to user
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
    
    chat_messages = db.query(ChatMessage).filter(
        ChatMessage.document_id == document_id,
        ChatMessage.user_id == current_user.id
    ).order_by(ChatMessage.created_at.desc()).limit(100).all()
    
    logger.info(f"Found {len(chat_messages)} chat messages for document {document_id}")
    
    return [
        ChatHistoryResponse(
            id=msg.id,
            document_id=msg.document_id,
            user_message=msg.user_message,
            assistant_response=msg.assistant_response,
            created_at=msg.created_at.isoformat()
        )
        for msg in chat_messages
    ]


@router.delete("/chat-history/{message_id}")
async def delete_chat_message(
    message_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a specific chat message"""
    logger.info(f"Chat message deletion requested for message {message_id} by user {current_user.username}")
    
    chat_message = db.query(ChatMessage).filter(
        ChatMessage.id == message_id,
        ChatMessage.user_id == current_user.id
    ).first()
    
    if not chat_message:
        logger.warning(f"Chat message {message_id} not found for user {current_user.username}")
        raise HTTPException(
            status_code=404,
            detail="Chat message not found"
        )
    
    db.delete(chat_message)
    db.commit()
    
    logger.info(f"Chat message {message_id} deleted successfully by user {current_user.username}")
    return {"message": "Chat message deleted successfully"}