from fastapi import APIRouter, UploadFile, File, HTTPException
import uuid
from app.models.schemas import AudioUploadResponse, AudioAnalysisResult
from app.services.audio_analyzer import AudioAnalyzer

router = APIRouter()

# In-memory storage (replace with database in production)
uploaded_audios = {}
audio_analyzer = AudioAnalyzer()

@router.post("/upload")
async def upload_audio(file: UploadFile = File(...)):
    """
    Upload an audio file for analysis.
    Supported formats: MP3, WAV, FLAC, OGG
    """
    try:
        # Validate file type
        allowed_types = ["audio/mpeg", "audio/wav", "audio/flac", "audio/ogg"]
        if file.content_type not in allowed_types:
            raise HTTPException(status_code=400, detail="Unsupported audio format")
        
        # Generate unique ID
        audio_id = str(uuid.uuid4())
        
        # Read file content
        content = await file.read()
        
        # Validate file size (max 25MB)
        if len(content) > 25 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="File size exceeds 25MB limit")
        
        # Store audio
        uploaded_audios[audio_id] = {
            "filename": file.filename,
            "content_type": file.content_type,
            "size": len(content),
            "data": content
        }
        
        return AudioUploadResponse(
            audio_id=audio_id,
            status="success",
            message=f"Audio file uploaded successfully. ID: {audio_id}"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analyze/{audio_id}")
async def analyze_audio(audio_id: str):
    """
    Analyze uploaded audio using Google Cloud Speech-to-Text and ML models.
    Returns transcription, detected sounds, and confidence score.
    """
    if audio_id not in uploaded_audios:
        raise HTTPException(status_code=404, detail="Audio not found")
    
    try:
        audio_file = uploaded_audios[audio_id]
        
        # Analyze audio
        analysis_result = audio_analyzer.analyze_audio(
            audio_file["data"],
            audio_file["content_type"]
        )
        
        return AudioAnalysisResult(
            audio_id=audio_id,
            transcript=analysis_result["transcript"],
            detected_sounds=analysis_result["detected_sounds"],
            confidence=analysis_result["confidence"]
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Audio analysis failed: {str(e)}")

@router.get("/list")
async def list_audios():
    """
    List all uploaded audios (for development only)
    """
    return {
        "total": len(uploaded_audios),
        "audios": [
            {
                "audio_id": aid,
                "filename": uploaded_audios[aid]["filename"],
                "size_bytes": uploaded_audios[aid]["size"]
            }
            for aid in uploaded_audios.keys()
        ]
    }

@router.delete("/{audio_id}")
async def delete_audio(audio_id: str):
    """
    Delete an uploaded audio file
    """
    if audio_id not in uploaded_audios:
        raise HTTPException(status_code=404, detail="Audio not found")
    
    del uploaded_audios[audio_id]
    return {"status": "success", "message": f"Audio {audio_id} deleted"}
