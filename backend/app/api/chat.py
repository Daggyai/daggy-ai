from fastapi import APIRouter, HTTPException
from app.models.schemas import ChatRequest, ChatResponse
from app.services.llm_engine import LLMEngine

router = APIRouter()

# In-memory storage for chat sessions
chat_sessions = {}
llm_engine = LLMEngine()

@router.post("/ask")
async def ask_question(request: ChatRequest):
    """
    Conversational Q&A endpoint for follow-up questions about diagnosis.
    Powered by LLM (OpenAI GPT-4).
    """
    try:
        if not request.question:
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        # Build diagnostic context (would come from previous diagnosis in production)
        diagnostic_context = {
            "conditions": ["Example condition"],
            "explanation": "Example diagnostic explanation"
        }
        
        # Generate LLM response
        llm_response = llm_engine.generate_chat_response(
            diagnostic_context=diagnostic_context,
            message_history=request.messages,
            user_question=request.question
        )
        
        # Generate follow-up suggestions
        follow_up_suggestions = llm_engine.generate_follow_up_questions(
            diagnostic_context=diagnostic_context
        )
        
        response = ChatResponse(
            response=llm_response,
            follow_up_suggestions=follow_up_suggestions
        )
        
        # Store in chat session
        if request.diagnostic_id not in chat_sessions:
            chat_sessions[request.diagnostic_id] = []
        
        chat_sessions[request.diagnostic_id].append({
            "user_question": request.question,
            "assistant_response": llm_response
        })
        
        return response
    
    except ValueError as e:
        raise HTTPException(
            status_code=503, 
            detail=f"LLM service error: {str(e)}"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Chat response generation failed: {str(e)}"
        )

@router.get("/history/{diagnostic_id}")
async def get_chat_history(diagnostic_id: str):
    """
    Retrieve conversation history for a diagnostic session.
    """
    if diagnostic_id not in chat_sessions:
        return {
            "diagnostic_id": diagnostic_id,
            "messages": []
        }
    
    return {
        "diagnostic_id": diagnostic_id,
        "messages": chat_sessions[diagnostic_id]
    }

@router.delete("/history/{diagnostic_id}")
async def clear_chat_history(diagnostic_id: str):
    """
    Clear conversation history for a diagnostic session.
    """
    if diagnostic_id in chat_sessions:
        del chat_sessions[diagnostic_id]
    
    return {
        "status": "success",
        "message": f"Chat history for {diagnostic_id} cleared"
    }
