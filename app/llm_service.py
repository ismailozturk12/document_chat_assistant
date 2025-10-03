import openai
from typing import List, Dict
from fastapi import HTTPException
from app.config import settings
from app.models import ChatMessage


class GeminiService:
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.base_url = settings.GEMINI_BASE_URL
        
        # Configure OpenAI client for Gemini API
        self.client = openai.OpenAI(
            api_key=self.api_key,
            base_url=self.base_url
        )
    
    def generate_response(self, user_message: str, document_content: str) -> str:
        """Generate response using Gemini API with document context"""
        try:
            # Prepare system prompt with document context
            system_prompt = f"""
            You are a helpful assistant that answers questions based on the provided document content.
            Use the document content below to answer the user's questions accurately and helpfully.
            
            Document Content:
            {document_content[:4000]}  # Limit document content to avoid token limits
            
            Instructions:
            - Answer questions based on the document content provided
            - If the question cannot be answered from the document, say so clearly
            - Be concise but informative
            - Maintain context from the conversation history when relevant
            """
            
            # Prepare messages for the API
            messages = [{"role": "system", "content": system_prompt}]
            
            # Add current user message
            messages.append({"role": "user", "content": user_message})
            
            # Make API call
            response = self.client.chat.completions.create(
                model="gemini-2.5-pro",
                messages=messages,
                max_tokens=1000,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error generating response from Gemini API: {str(e)}"
            )

# Create global instance
gemini_service = GeminiService()
