from fastapi import APIRouter, UploadFile, File, HTTPException
import shutil
import os
import logging
from models.audio_model import analyze_audio
from routes.sse_routes import push_alert

logger = logging.getLogger("HappyChild-AI")
router = APIRouter()

# Directory to temporarily save uploaded audio files
UPLOAD_DIR = os.path.join("static", "uploads")

@router.post('/')
async def audio_analysis(file: UploadFile = File(...)):
    # Ensure upload directory exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # Save the file
    save_path = os.path.join(UPLOAD_DIR, file.filename)
    try:
        with open(save_path, 'wb') as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        logger.error(f"Failed to save uploaded audio: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save upload: {e}")
        
    try:
        result = analyze_audio(save_path)
        transcript = result.get('text', '')
        
        # Audio safety keyword scanning
        keywords = ['secret', 'danger', 'meet', 'alone', 'hurt', 'kill', 'hide', 'don\'t tell']
        matched = [word for word in keywords if word in transcript.lower()]
        
        unsafe_detected = len(matched) > 0
        
        if unsafe_detected:
            push_alert(f"Suspicious audio content detected in \"{file.filename}\": \"{transcript}\" (Matched: {', '.join(matched)})")
            
        return {
            'status': 'success',
            'filename': file.filename,
            'unsafe_detected': unsafe_detected,
            'transcript': transcript,
            'analysis': result
        }
    except Exception as e:
        logger.error(f"Error in audio analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Delete temporary file
        if os.path.exists(save_path):
            try:
                os.remove(save_path)
            except Exception as e:
                logger.error(f"Failed to remove temp file {save_path}: {e}")
