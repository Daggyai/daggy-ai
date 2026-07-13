from fastapi import APIRouter, HTTPException
from app.models.schemas import DiagnosticRequest, DiagnosticResponse
from app.services.llm_engine import LLMEngine
import uuid

router = APIRouter()

# In-memory storage (replace with database in production)
diagnostics = {}
llm_engine = LLMEngine()

@router.post("/analyze")
async def analyze_symptoms(request: DiagnosticRequest):
    """
    Analyze symptoms and audio data to provide diagnostic insights.
    Uses LLM-based analysis with OpenAI GPT-4.
    """
    try:
        diagnostic_id = str(uuid.uuid4())
        
        # Get audio transcript and symptoms
        audio_transcript = request.audio_id  # In production, would fetch actual transcript
        symptoms = request.symptoms or []
        patient_info = request.patient_info or {}
        
        # Generate diagnosis using LLM service
        llm_response = llm_engine.generate_diagnosis(
            audio_transcript=audio_transcript,
            symptoms=symptoms,
            patient_info=patient_info
        )
        
        # Extract conditions and format response
        conditions = llm_response.get("conditions", [])
        recommendations = llm_response.get("recommendations", [])
        explanation = llm_response.get("explanation", "")
        
        # Calculate confidence scores
        confidence_scores = []
        formatted_conditions = []
        
        for condition in conditions:
            if isinstance(condition, dict):
                formatted_conditions.append(condition)
                confidence_scores.append(condition.get("confidence", 0.5))
            else:
                formatted_conditions.append({"condition": str(condition)})
                confidence_scores.append(0.5)
        
        response = DiagnosticResponse(
            diagnostic_id=diagnostic_id,
            potential_conditions=formatted_conditions,
            confidence_scores=confidence_scores,
            recommendations=recommendations,
            explanation=explanation
        )
        
        # Store diagnostic result
        diagnostics[diagnostic_id] = {
            "audio_id": request.audio_id,
            "symptoms": symptoms,
            "patient_info": patient_info,
            "result": response.dict()
        }
        
        return response
    
    except ValueError as e:
        raise HTTPException(
            status_code=503, 
            detail=f"LLM service error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"Diagnostic analysis failed: {str(e)}"
        )

@router.get("/{diagnostic_id}")
async def get_diagnostic(diagnostic_id: str):
    """
    Retrieve a previous diagnostic result.
    """
    if diagnostic_id not in diagnostics:
        raise HTTPException(status_code=404, detail="Diagnostic not found")
    
    return diagnostics[diagnostic_id]

@router.get("/list")
async def list_diagnostics():
    """
    List all diagnostics (for development only)
    """
    return {
        "total": len(diagnostics),
        "diagnostics": list(diagnostics.keys())
    }
