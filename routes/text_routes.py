from fastapi import APIRouter, HTTPException
from models.text_model import analyze_text
from routes.sse_routes import push_alert
import logging

logger = logging.getLogger("HappyChild-AI")
router = APIRouter()

@router.post('/')
def text_analysis(payload: dict):
    try:
        content = payload.get('content', '')
        if not content:
            raise HTTPException(status_code=400, detail="Content field is required.")
        
        result = analyze_text(content)
        
        # Check if toxic content detected
        is_toxic = False
        score = 0.0
        reason = ""
        
        if result and len(result) > 0:
            first_pred = result[0]
            label = str(first_pred.get('label', '')).lower()
            score = first_pred.get('score', 0.0)
            reason = first_pred.get('reason', '')
            
            # Match standard HuggingFace labels or fallback labels
            if 'toxic' in label or 'label_1' in label or 'unsafe' in label:
                is_toxic = True

        if is_toxic:
            alert_msg = f"Suspicious text detected (score: {score:.2f}): \"{content}\""
            if reason:
                alert_msg += f" - {reason}"
            push_alert(alert_msg)
            
        return {
            'status': 'success',
            'input': content,
            'is_toxic': is_toxic,
            'analysis': result
        }
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Error in text analysis route: {e}")
        raise HTTPException(status_code=500, detail=str(e))
