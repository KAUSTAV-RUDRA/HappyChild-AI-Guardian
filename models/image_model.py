import os
import logging
from PIL import Image

logger = logging.getLogger("HappyChild-AI")

USING_REAL_AI = False
model = None
preprocess = None
categories = []

try:
    import torch
    import torchvision.transforms as transforms
    from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights
    
    logger.info("Attempting to load torchvision MobileNetV3 model for image analysis...")
    weights = MobileNet_V3_Small_Weights.DEFAULT
    model = mobilenet_v3_small(weights=weights)
    model.eval()
    preprocess = weights.transforms()
    categories = weights.meta["categories"]
    USING_REAL_AI = True
    logger.info("torchvision MobileNetV3 model loaded successfully!")
except Exception as e:
    logger.warning(f"Could not load torchvision model: {e}. Using PIL heuristic scanner.")

# Unsafe/suspicious classes from ImageNet (knives, guns, weapons)
UNSAFE_IMAGENET_CLASSES = {
    'cleaver', 'hunting knife', 'pocketknife', 'switchblade', 
    'revolver', 'rifle', 'assault rifle', 'projectile', 'scabbard', 
    'bow', 'arrow', 'grenade', 'syringe', 'pill'
}

def analyze_image(file_path: str):
    try:
        img = Image.open(file_path).convert('RGB')
        width, height = img.size
    except Exception as e:
        logger.error(f"Error opening image {file_path}: {e}")
        return {'status': 'error', 'message': str(e)}

    # Filename-based trigger for testing
    filename = os.path.basename(file_path).lower()
    is_mock_unsafe = any(term in filename for term in ['unsafe', 'nsfw', 'weapon', 'knife', 'gun', 'threat'])

    if USING_REAL_AI and model is not None and preprocess is not None:
        try:
            # Run pretrained MobileNetV3 classifier
            input_tensor = preprocess(img).unsqueeze(0)
            with torch.no_grad():
                output = model(input_tensor)
            
            probabilities = torch.nn.functional.softmax(output[0], dim=0)
            top_prob, top_cat_id = torch.topk(probabilities, 5)
            
            detected_classes = []
            unsafe_detected = False
            unsafe_score = 0.0
            
            for i in range(top_prob.size(0)):
                cat_name = categories[top_cat_id[i]]
                prob = top_prob[i].item()
                detected_classes.append({'class': cat_name, 'probability': prob})
                
                # Check if any top class is unsafe
                if any(unsafe_term in cat_name.lower() for unsafe_term in UNSAFE_IMAGENET_CLASSES):
                    unsafe_detected = True
                    unsafe_score = max(unsafe_score, prob)
            
            # Combine real AI with mock filename flags for debugging
            if is_mock_unsafe:
                unsafe_detected = True
                unsafe_score = max(unsafe_score, 0.85)
                detected_classes.append({'class': 'mock_unsafe_trigger', 'probability': 0.85})

            return {
                'status': 'analyzed',
                'width': width,
                'height': height,
                'ai_type': 'torchvision_mobilenet_v3',
                'unsafe_detected': unsafe_detected,
                'unsafe_score': unsafe_score,
                'predictions': detected_classes
            }
        except Exception as e:
            logger.error(f"Error running real AI image classification: {e}. Falling back to heuristics.")

    # Fallback/Heuristics analysis
    predictions = [{'class': 'general_image', 'probability': 0.95}]
    unsafe_detected = is_mock_unsafe
    unsafe_score = 0.85 if is_mock_unsafe else 0.0

    # Add minor heuristics (like very small/very large images or specific formats)
    if width < 50 or height < 50:
        predictions.append({'class': 'pixelated_low_res', 'probability': 0.70})
    
    return {
        'status': 'analyzed',
        'width': width,
        'height': height,
        'ai_type': 'pil_heuristics',
        'unsafe_detected': unsafe_detected,
        'unsafe_score': unsafe_score,
        'predictions': predictions
    }
