from fastapi import APIRouter, UploadFile, File, HTTPException
import shutil
import os
import logging
from models.image_model import analyze_image
from routes.sse_routes import push_alert

logger = logging.getLogger("HappyChild-AI")
router = APIRouter()

# Directory to temporarily save uploaded images
UPLOAD_DIR = os.path.join("static", "uploads")

@router.post('/')
async def image_analysis(file: UploadFile = File(...)):
    # Ensure upload directory exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    
    # Save the file
    save_path = os.path.join(UPLOAD_DIR, file.filename)
    try:
        with open(save_path, 'wb') as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        logger.error(f"Failed to save uploaded image: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to save upload: {e}")
        
    try:
        result = analyze_image(save_path)
        
        # Check safety analysis result
        unsafe_detected = result.get('unsafe_detected', False)
        unsafe_score = result.get('unsafe_score', 0.0)
        
        # Simple size check fallback warning if image is very large
        size_alert = False
        if result.get('width', 0) > 4000 or result.get('height', 0) > 4000:
            size_alert = True
            
        if unsafe_detected:
            push_alert(f"Suspicious image content detected: {file.filename} (Confidence: {unsafe_score:.2f})")
        elif size_alert:
            push_alert(f"Extremely high resolution image uploaded: {file.filename} ({result['width']}x{result['height']})")
            
        return {
            'status': 'success',
            'filename': file.filename,
            'unsafe_detected': unsafe_detected,
            'analysis': result
        }
    except Exception as e:
        logger.error(f"Error in image analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        # Delete temporary file
        if os.path.exists(save_path):
            try:
                os.remove(save_path)
            except Exception as e:
                logger.error(f"Failed to remove temp file {save_path}: {e}")
