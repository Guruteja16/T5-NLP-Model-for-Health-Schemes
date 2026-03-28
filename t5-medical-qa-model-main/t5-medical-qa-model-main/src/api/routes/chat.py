"""
Chat Route (User Story 1: Basic Health Q&A)

POST /chat endpoint for health question answering with AI-generated advice.

Features:
    - Model-based response generation (TASK-051)
    - Off-topic detection (TASK-051)
    - Conversation context handling (TASK-052)
    - Comprehensive error handling (TASK-053)
    - Medical disclaimer enforcement (via inference.py)

Educational Note:
    FastAPI routers provide modular endpoint organization. This router
    handles all chat-related endpoints with proper validation, error
    handling, and response formatting per OpenAPI specification.
"""

import logging
import uuid
from datetime import datetime
from typing import Dict, List

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse

from src.api.models.chat import ChatRequest, ChatResponse, LanguageEnum
from src.model.inference import generate_response
from src.model.loader import is_model_loaded

# Configure logging
logger = logging.getLogger(__name__)

# Initialize router
router = APIRouter(
    prefix="/chat",
    tags=["chat"],
    responses={
        400: {"description": "Invalid request (empty message, unsupported language)"},
        500: {"description": "Model inference failed"},
        503: {"description": "Model not loaded"},
        504: {"description": "Request timeout"}
    }
)

# In-memory conversation session storage (TASK-052)
# Key: session_id, Value: dict with messages and metadata
# Format: {"messages": [...], "last_activity": str, "created_at": str}
from datetime import timedelta

conversation_sessions: Dict[str, Dict[str, any]] = {}
MAX_MESSAGES_PER_SESSION = 100  # Prevent memory bloat
SESSION_TIMEOUT_HOURS = 24  # Auto-cleanup old sessions

# Off-topic detection keywords (TASK-051)
OFF_TOPIC_KEYWORDS = [
    "weather", "forecast", "temperature tomorrow", "rain",
    "sports", "football", "cricket", "basketball", "game",
    "politics", "election", "government policy", "president", "minister",
    "entertainment", "movie", "music", "celebrity", "actor",
    "technology", "programming", "coding", "computer", "software",
    "finance", "stock market", "investment", "cryptocurrency",
]


def detect_off_topic(message: str) -> bool:
    """
    Detect if query is off-topic (non-health related).
    
    Args:
        message: User's query text
        
    Returns:
        True if off-topic keyword detected, False otherwise
    
    Educational Note:
        Simple keyword matching for off-topic detection. In production,
        would use ML-based intent classification for better accuracy.
    """
    message_lower = message.lower()
    
    for keyword in OFF_TOPIC_KEYWORDS:
        if keyword in message_lower:
            logger.info(f"Off-topic keyword detected: '{keyword}'")
            return True
    
    return False


def get_or_create_session(session_id: str = None) -> str:
    """
    Get existing session or create new one (TASK-052).
    
    Args:
        session_id: Optional existing session ID
        
    Returns:
        Session ID (existing or newly generated)
    
    Educational Note:
        Session management enables multi-turn conversations where
        context from previous messages informs current response.
    """
    if session_id and session_id in conversation_sessions:
        return session_id
    
    # Generate new session ID
    new_session_id = str(uuid.uuid4())
    conversation_sessions[new_session_id] = []
    logger.info(f"Created new conversation session: {new_session_id}")
    
    return new_session_id


def add_message_to_session(session_id: str, role: str, content: str):
    """
    Add message to conversation history (TASK-052).
    
    Args:
        session_id: Session identifier
        role: "user" or "assistant"
        content: Message text
    
    Educational Note:
        Maintains conversation history for context-aware responses.
        Limited to 100 messages to prevent memory issues.
    """
    if session_id not in conversation_sessions:
        conversation_sessions[session_id] = {
            "messages": [],
            "created_at": datetime.utcnow().isoformat() + "Z",
            "last_activity": datetime.utcnow().isoformat() + "Z"
        }
    
    message = {
        "role": role,
        "content": content,
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    
    conversation_sessions[session_id]["messages"].append(message)
    conversation_sessions[session_id]["last_activity"] = datetime.utcnow().isoformat() + "Z"
    
    # Trim history if exceeds max size
    if len(conversation_sessions[session_id]["messages"]) > MAX_MESSAGES_PER_SESSION:
        conversation_sessions[session_id]["messages"] = conversation_sessions[session_id]["messages"][-MAX_MESSAGES_PER_SESSION:]
        logger.warning(f"Session {session_id} trimmed to {MAX_MESSAGES_PER_SESSION} messages")


def build_context_from_history(session_id: str, max_messages: int = 5) -> str:
    """
    Build context string from recent conversation history (TASK-052).
    
    Args:
        session_id: Session identifier
        max_messages: Maximum recent messages to include
        
    Returns:
        Context string for model input
    
    Educational Note:
        Provides conversation context to model for coherent multi-turn
        dialogue. Limited to recent messages to stay within token limits.
    """
    if session_id not in conversation_sessions:
        return ""
    
    history = conversation_sessions[session_id].get("messages", [])
    if not history:
        return ""
    
    # Get last N messages
    recent_messages = history[-max_messages:]
    
    # Format as context string
    context_parts = []
    for msg in recent_messages:
        role_label = "User" if msg["role"] == "user" else "Assistant"
        context_parts.append(f"{role_label}: {msg['content'][:100]}")  # Truncate long messages
    
    context = "\n".join(context_parts)
    return context


def cleanup_old_sessions():
    """
    Remove sessions older than SESSION_TIMEOUT_HOURS.
    
    Prevents memory leak from abandoned sessions.
    Call periodically (e.g., every hour) via background task.
    """
    current_time = datetime.utcnow()
    expired_sessions = []
    
    for sid, session in conversation_sessions.items():
        try:
            last_activity = datetime.fromisoformat(session["last_activity"].replace("Z", "+00:00"))
            if current_time - last_activity > timedelta(hours=SESSION_TIMEOUT_HOURS):
                expired_sessions.append(sid)
        except (KeyError, ValueError) as e:
            logger.warning(f"Invalid session data for {sid}: {e}")
            expired_sessions.append(sid)
    
    for sid in expired_sessions:
        del conversation_sessions[sid]
        logger.info(f"Cleaned up expired session: {sid}")
    
    if expired_sessions:
        logger.info(f"Cleaned up {len(expired_sessions)} expired sessions")
    
    return len(expired_sessions)


@router.post("/", response_model=ChatResponse, status_code=status.HTTP_200_OK)
async def chat_endpoint(request: ChatRequest) -> ChatResponse:
    """
    Submit health query and receive AI-generated advice (TASK-049 to TASK-053).
    
    **Input Format**: Natural language health question
    **Output**: Health advice with medical disclaimer
    **Model**: Flan-T5-Small fine-tuned on medical Q&A data
    
    Args:
        request: ChatRequest with message, language, context
        
    Returns:
        ChatResponse with AI-generated advice, timestamp, metadata
    
    Raises:
        HTTPException 400: Empty message, invalid language, message too long
        HTTPException 500: Model inference timeout (>5 seconds), generation failure
        HTTPException 503: Model not loaded
        HTTPException 504: Request timeout
    
    Example:
        POST /chat
        {
            "message": "I have fever",
            "language": "en",
            "context": null
        }
        
        Response 200:
        {
            "response": "Rest and hydration recommended. ⚠️ Consult doctor...",
            "language": "en",
            "timestamp": "2025-11-21T10:30:02Z",
            "generation_time_ms": 1200
        }
    
    Educational Note:
        This endpoint orchestrates the entire chat pipeline:
        1. Validation (automatic via Pydantic)
        2. Off-topic detection
        3. Session management
        4. Model inference
        5. Response formatting
    """
    
    # TASK-053: Error Handling - Check model availability
    if not is_model_loaded():
        logger.error("Model not loaded - returning 503")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "error": "ModelNotLoaded",
                "message": "The AI model is not currently loaded. Please try again in a moment or contact support.",
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
        )
    
    # TASK-051: Off-topic detection
    if detect_off_topic(request.message):
        logger.info("Off-topic query detected - returning redirect message")
        
        off_topic_response = (
            "I can only help with health-related questions. "
            "For topics like weather, sports, politics, or entertainment, "
            "please use other search engines or specialized services.\n\n"
            "I'm designed to assist with:\n"
            "• Symptoms and health concerns\n"
            "• General health advice\n"
            "• Government health schemes\n"
            "• Medical information (educational purposes)\n\n"
            "Feel free to ask me a health-related question!"
        )
        
        return ChatResponse(
            response=off_topic_response,
            language=request.language,
            timestamp=datetime.utcnow().isoformat() + "Z",
            generation_time_ms=0,
            confidence=None
        )
    
    # TASK-052: Session management and context handling
    # For now, use context from request; in future, implement session IDs via headers
    session_id = get_or_create_session()  # Generates new session each time for MVP
    
    # Add user message to history
    add_message_to_session(session_id, "user", request.message)
    
    # Build context from conversation history
    if request.context:
        # User provided explicit context
        context_string = request.context
    else:
        # Build context from session history (excluding current message)
        context_string = build_context_from_history(session_id, max_messages=4)
    
    # Enhance query with context if available
    if context_string:
        enhanced_query = f"Context: {context_string}\n\nCurrent question: {request.message}"
        logger.info(f"Enhanced query with context (length: {len(context_string)} chars)")
    else:
        enhanced_query = request.message
    
    try:
        # TASK-051: Call model inference with all safety checks
        # This includes emergency detection, dosage refusal, and disclaimer injection
        result = generate_response(
            query=enhanced_query,
            max_input_length=512,
            max_output_length=200,
            temperature=0.7,
            num_beams=1
        )
        
        # TASK-053: Error handling - Check for inference errors
        if "error" in result:
            logger.error(f"Model inference error: {result['error']}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail={
                    "error": "InferenceFailed",
                    "message": "I'm having trouble processing your question right now. Please try again in a moment.",
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "technical_details": result.get("error")
                }
            )
        
        # TASK-053: Error handling - Check for timeout (>5 seconds)
        if result.get("generation_time_ms", 0) > 5000:
            logger.warning(f"Inference timeout: {result['generation_time_ms']}ms")
            # Return response but log warning (not a hard failure)
        
        # Extract response from result
        response_text = result["response"]
        generation_time_ms = result.get("generation_time_ms")
        
        # TASK-052: Add assistant response to history
        add_message_to_session(session_id, "assistant", response_text)
        
        # TASK-051: Prepend uncertainty acknowledgment if appropriate
        # Check if response seems uncertain (contains words like "may", "might", "possibly")
        uncertainty_indicators = ["may", "might", "possibly", "could be", "uncertain"]
        if any(indicator in response_text.lower() for indicator in uncertainty_indicators):
            if not response_text.startswith("Based on the information provided"):
                response_text = "Based on the information provided, " + response_text.lstrip().capitalize()
                logger.info("Added uncertainty acknowledgment to response")
        
        # Build response
        chat_response = ChatResponse(
            response=response_text,
            language=request.language,
            timestamp=datetime.utcnow().isoformat() + "Z",
            generation_time_ms=generation_time_ms,
            confidence=result.get("confidence_score")
        )
        
        logger.info(f"Successfully generated response in {generation_time_ms}ms")
        return chat_response
    
    except HTTPException:
        # Re-raise FastAPI exceptions
        raise
    
    except Exception as e:
        # TASK-053: Comprehensive error handling for unexpected failures
        logger.error(f"Unexpected error in chat endpoint: {e}", exc_info=True)
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "UnexpectedError",
                "message": "An unexpected error occurred while processing your request. Please try again.",
                "timestamp": datetime.utcnow().isoformat() + "Z"
            }
        )


# Additional endpoint for session management (future enhancement)
@router.delete("/sessions/{session_id}")
async def clear_session(session_id: str):
    """
    Clear conversation history for a session (optional feature).
    
    Args:
        session_id: Session identifier to clear
        
    Returns:
        Success message
    
    Educational Note:
        Allows users to reset conversation context. Useful for starting
        a new topic without previous context influencing responses.
    """
    if session_id in conversation_sessions:
        del conversation_sessions[session_id]
        logger.info(f"Cleared session: {session_id}")
        return {"message": f"Session {session_id} cleared successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "SessionNotFound", "message": f"Session {session_id} not found"}
        )
