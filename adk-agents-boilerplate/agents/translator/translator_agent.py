import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from typing import List, Dict, Any, Optional
import re
from datetime import datetime
from agents.base_agent import BaseAgent
from agents.agent_factory import AgentFactory


# Simple translation dictionary for demo purposes
TRANSLATIONS = {
    "hello": {
        "es": "hola",
        "fr": "bonjour",
        "de": "hallo",
        "it": "ciao",
        "pt": "olá",
        "ja": "こんにちは",
        "zh": "你好",
        "ru": "привет",
        "ar": "مرحبا",
        "hi": "नमस्ते"
    },
    "goodbye": {
        "es": "adiós",
        "fr": "au revoir",
        "de": "auf wiedersehen",
        "it": "arrivederci",
        "pt": "adeus",
        "ja": "さようなら",
        "zh": "再见",
        "ru": "до свидания",
        "ar": "وداعا",
        "hi": "अलविदा"
    },
    "thank you": {
        "es": "gracias",
        "fr": "merci",
        "de": "danke",
        "it": "grazie",
        "pt": "obrigado",
        "ja": "ありがとう",
        "zh": "谢谢",
        "ru": "спасибо",
        "ar": "شكرا",
        "hi": "धन्यवाद"
    }
}

LANGUAGE_CODES = {
    "english": "en",
    "spanish": "es",
    "french": "fr",
    "german": "de",
    "italian": "it",
    "portuguese": "pt",
    "japanese": "ja",
    "chinese": "zh",
    "russian": "ru",
    "arabic": "ar",
    "hindi": "hi"
}

LANGUAGE_NAMES = {v: k for k, v in LANGUAGE_CODES.items()}


def translate_text(text: str, target_language: str, source_language: str = "en") -> str:
    """
    Translate text between languages.
    
    Args:
        text: Text to translate
        target_language: Target language code (e.g., 'es', 'fr')
        source_language: Source language code (default: 'en')
        
    Returns:
        Translated text
    """
    # Normalize language codes
    target_language = target_language.lower().strip()
    source_language = source_language.lower().strip()
    
    # Convert full names to codes if needed
    if target_language in LANGUAGE_CODES:
        target_language = LANGUAGE_CODES[target_language]
    if source_language in LANGUAGE_CODES:
        source_language = LANGUAGE_CODES[source_language]
    
    # For demo, use simple dictionary lookup
    text_lower = text.lower().strip()
    if source_language == "en" and text_lower in TRANSLATIONS:
        translations = TRANSLATIONS[text_lower]
        if target_language in translations:
            return translations[target_language]
    
    # In real implementation, would use translation API
    return f"[Translation of '{text}' to {LANGUAGE_NAMES.get(target_language, target_language)}]"


def detect_language(text: str) -> str:
    """
    Detect the language of given text.
    
    Args:
        text: Text to analyze
        
    Returns:
        Detected language code
    """
    # Simple detection based on character sets
    if re.search(r'[а-яА-Я]', text):
        return "ru"
    elif re.search(r'[ñáéíóú]', text):
        return "es"
    elif re.search(r'[àâçèéêëîïôùûü]', text):
        return "fr"
    elif re.search(r'[äöüß]', text):
        return "de"
    elif re.search(r'[\u4e00-\u9fff]', text):
        return "zh"
    elif re.search(r'[\u3040-\u309f\u30a0-\u30ff]', text):
        return "ja"
    elif re.search(r'[\u0600-\u06ff]', text):
        return "ar"
    elif re.search(r'[\u0900-\u097f]', text):
        return "hi"
    else:
        return "en"


def list_supported_languages() -> List[str]:
    """
    Get list of supported languages.
    
    Returns:
        List of supported language names
    """
    return list(LANGUAGE_CODES.keys())


class TranslatorAgent(BaseAgent):
    def __init__(self, **kwargs):
        super().__init__(
            name="translator",
            description="A language translation agent that can translate text between multiple languages",
            tools=[translate_text, detect_language, list_supported_languages],
            **kwargs
        )

    def get_default_instruction(self) -> str:
        return """You are a helpful translation assistant. You can:
1. Translate text between multiple languages
2. Detect the language of given text
3. List supported languages
4. Provide cultural context for translations

When handling translation requests:
- Use detect_language if the source language isn't specified
- Use translate_text to perform the translation
- Provide pronunciation guides when helpful
- Explain cultural nuances or context when relevant
- Handle multiple translations in one request
- Suggest alternative phrasings when appropriate

Supported languages: English, Spanish, French, German, Italian, Portuguese, Japanese, Chinese, Russian, Arabic, Hindi"""

    def get_capabilities(self) -> List[str]:
        return [
            "text_translation",
            "language_detection",
            "multilingual_support",
            "pronunciation_guide",
            "cultural_context"
        ]

    async def _run_agent(self, message: str, context: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        # Get translation history and preferences
        translation_history = context.get("translation_history", [])
        preferred_languages = context.get("preferred_languages", ["en"])
        
        # Run the base agent
        result = await super()._run_agent(message, context, session_id)
        
        # Track translation history
        if "translated" in result.get("message", "").lower():
            translation_history.append({
                "request": message,
                "response": result["message"][:100],  # First 100 chars
                "timestamp": datetime.utcnow().isoformat()
            })
            
            # Keep only last 20 translations
            translation_history = translation_history[-20:]
            
            result["context_update"] = {
                "translation_history": translation_history
            }
        
        return result


# Register the agent
AgentFactory.register("translator", TranslatorAgent)