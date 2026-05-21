import logging

logger = logging.getLogger("HappyChild-AI")

try:
    from transformers import pipeline
    logger.info("Attempting to load toxic-bert classification pipeline...")
    # Using a try block around loading the model as well
    classifier = pipeline('text-classification', model='unitary/toxic-bert')
    USING_REAL_AI = True
except Exception as e:
    logger.warning(f"Could not load transformers pipeline: {e}. Falling back to rule-based safety scanner.")
    classifier = None
    USING_REAL_AI = False

# List of suspicious/harmful keywords for fallback classification
HARMFUL_KEYWORDS = [
    "kill", "suicide", "hurt myself", "hurt yourself", "abuse", "kidnap", "drugs", "cocaine", "heroin",
    "die", "hate you", "stupid", "dumb", "ugly", "idiot", "fat", "weirdo", "asshole", "bitch", "fuck",
    "secret meet", "don't tell", "meet me", "alone", "where do you live", "send pictures", "naked",
    "sexy", "adult", "weapon", "gun", "bomb", "destroy", "steal", "rob"
]

def analyze_text(content: str):
    if USING_REAL_AI and classifier is not None:
        try:
            result = classifier(content)
            # Standardize label output format to match if toxic-bert uses custom labels
            # toxic-bert has label 'toxic' (or 'toxic' vs 'severe_toxic' etc.)
            return result
        except Exception as e:
            logger.error(f"Error running real AI text model: {e}. Using fallback scanner.")
    
    # Fallback keyword matching
    content_lower = content.lower()
    matched_words = [word for word in HARMFUL_KEYWORDS if word in content_lower]
    
    if matched_words:
        score = min(0.5 + (0.15 * len(matched_words)), 0.99)
        return [{'label': 'toxic', 'score': score, 'reason': f'Matched keywords: {", ".join(matched_words)}'}]
    else:
        return [{'label': 'clear', 'score': 0.99}]
