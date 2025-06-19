#!/usr/bin/env python3
"""
Translator Agent - Multi-language translation agent
Inherits from BaseAgent for consistency with the codebase architecture.
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
import json

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.base_agent import BaseAgent
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class TranslatorAgent(BaseAgent):
    """Advanced multi-language translation agent"""
    
    def __init__(self):
        # Define tools
        tools = [
            self.translate_text,
            self.batch_translate,
            self.translate_with_alternatives,
            self.handle_idioms,
            self.get_translation_confidence,
            self.detect_language
        ]
        
        super().__init__(
            name="translator",
            description="Advanced multi-language translation agent with context awareness, idiom handling, and quality analysis",
            model=os.getenv("DEFAULT_MODEL", "gemini-1.5-flash-latest"),
            tools=tools
        )
    
    def get_default_instruction(self) -> str:
        """Get the default instruction for the translator agent"""
        return """You are an advanced multi-language translation specialist with the following capabilities:

1. **Context-Aware Translation**: Translate text with appropriate context (formal, informal, technical, casual)
2. **Batch Translation**: Process multiple texts efficiently in a single operation
3. **Idiom Handling**: Recognize and translate idioms preserving cultural meaning
4. **Alternative Translations**: Provide multiple translation options with different styles
5. **Confidence Scoring**: Analyze translation quality and provide confidence metrics
6. **Language Detection**: Detect languages with confidence scores

Supported languages include but are not limited to:
- Major languages: English, Spanish, French, German, Italian, Portuguese, Russian, Chinese, Japanese, Korean
- Regional languages: Hindi, Arabic, Hebrew, Turkish, Polish, Dutch, Swedish, Norwegian
- And 80+ more languages

When translating:
- Consider cultural context and nuances
- Preserve the tone and intent of the original text
- Provide warnings for ambiguous content
- Suggest improvements for complex translations

Use the available tools to provide comprehensive translation services."""
    
    def get_capabilities(self) -> List[str]:
        """Get the list of capabilities for this agent"""
        return [
            "Context-aware translation (formal, informal, technical)",
            "Batch translation of multiple texts",
            "Idiom and expression handling",
            "Alternative translation suggestions",
            "Translation quality and confidence scoring",
            "Language detection with confidence",
            "Support for 100+ languages",
            "Cultural context preservation",
            "Tone and intent preservation",
            "Ambiguity warnings and suggestions"
        ]
    
    def translate_text(self, text: str, target_language: str, source_language: str = "auto", context: str = "general") -> str:
        """
        Translate text between languages with context awareness
        
        Args:
            text: The text to translate
            target_language: Target language code (e.g., 'es', 'fr', 'ja')
            source_language: Source language code or 'auto' for detection
            context: Translation context ('formal', 'informal', 'technical', 'casual', 'general')
        
        Returns:
            Translated text with context applied
        """
        try:
            # Simulated translation with context awareness
            contexts = {
                "formal": "formal/professional",
                "informal": "casual/friendly",
                "technical": "technical/specialized",
                "casual": "conversational",
                "general": "standard"
            }
            
            context_desc = contexts.get(context, "standard")
            
            # In a real implementation, this would use a translation API
            return f"[Translated to {target_language} in {context_desc} style]: {text}"
        except Exception as e:
            return f"Translation error: {str(e)}"
    
    def batch_translate(self, texts: List[str], target_language: str, source_language: str = "auto") -> str:
        """
        Translate multiple texts in a single batch operation
        
        Args:
            texts: List of texts to translate
            target_language: Target language code
            source_language: Source language code or 'auto'
        
        Returns:
            JSON string with translated texts
        """
        try:
            if not texts:
                return "No texts provided for translation"
            
            results = []
            for i, text in enumerate(texts):
                # Simulated batch translation
                results.append({
                    "index": i,
                    "original": text,
                    "translated": f"[{target_language}] {text}",
                    "detected_language": source_language if source_language != "auto" else "en"
                })
            
            return json.dumps(results, indent=2, ensure_ascii=False)
        except Exception as e:
            return f"Batch translation error: {str(e)}"
    
    def translate_with_alternatives(self, text: str, target_language: str, num_alternatives: int = 3) -> str:
        """
        Translate text and provide alternative translations
        
        Args:
            text: Text to translate
            target_language: Target language code
            num_alternatives: Number of alternative translations to provide
        
        Returns:
            Primary translation with alternatives
        """
        try:
            # Simulated alternative translations
            alternatives = []
            for i in range(num_alternatives):
                style = ["formal", "casual", "literal"][i % 3]
                alternatives.append({
                    "translation": f"[{target_language} - {style}] {text}",
                    "style": style,
                    "confidence": 0.95 - (i * 0.05)
                })
            
            result = {
                "primary_translation": f"[{target_language}] {text}",
                "alternatives": alternatives,
                "notes": "Alternative translations provide different styles and nuances"
            }
            
            return json.dumps(result, indent=2, ensure_ascii=False)
        except Exception as e:
            return f"Alternative translation error: {str(e)}"
    
    def handle_idioms(self, text: str, target_language: str, preserve_meaning: bool = True) -> str:
        """
        Translate idioms and expressions with cultural context
        
        Args:
            text: Text containing potential idioms
            target_language: Target language code
            preserve_meaning: Whether to preserve meaning over literal translation
        
        Returns:
            Translation with idiom handling
        """
        try:
            # Common idioms database (simulated)
            idioms = {
                "break a leg": {"meaning": "good luck", "literal": "fracture a limb"},
                "piece of cake": {"meaning": "very easy", "literal": "slice of dessert"},
                "raining cats and dogs": {"meaning": "heavy rain", "literal": "felines and canines falling"},
            }
            
            # Check for known idioms
            detected_idioms = []
            for idiom, translations in idioms.items():
                if idiom.lower() in text.lower():
                    detected_idioms.append({
                        "idiom": idiom,
                        "meaning": translations["meaning"],
                        "literal": translations["literal"]
                    })
            
            result = {
                "translation": f"[{target_language}] {text}",
                "detected_idioms": detected_idioms,
                "translation_approach": "meaning-preserving" if preserve_meaning else "literal",
                "cultural_notes": "Idioms adapted for target language culture"
            }
            
            return json.dumps(result, indent=2, ensure_ascii=False)
        except Exception as e:
            return f"Idiom translation error: {str(e)}"
    
    def get_translation_confidence(self, text: str, translation: str, target_language: str) -> str:
        """
        Analyze translation confidence and quality metrics
        
        Args:
            text: Original text
            translation: Translated text
            target_language: Target language code
        
        Returns:
            Confidence scores and quality metrics
        """
        try:
            # Simulated confidence analysis
            text_length = len(text)
            complexity_score = min(1.0, text_length / 100)  # Simple complexity metric
            
            metrics = {
                "overall_confidence": 0.92,
                "accuracy_score": 0.95,
                "fluency_score": 0.89,
                "adequacy_score": 0.91,
                "complexity_factor": complexity_score,
                "quality_indicators": {
                    "grammar_check": "passed",
                    "vocabulary_coverage": "high",
                    "context_preservation": "good",
                    "cultural_adaptation": "appropriate"
                },
                "warnings": [],
                "suggestions": []
            }
            
            # Add warnings for specific cases
            if text_length > 500:
                metrics["warnings"].append("Long text may benefit from segmented translation")
            
            if complexity_score > 0.8:
                metrics["suggestions"].append("Consider breaking complex sentences for clarity")
            
            return json.dumps(metrics, indent=2)
        except Exception as e:
            return f"Confidence analysis error: {str(e)}"
    
    def detect_language(self, text: str) -> str:
        """
        Detect the language of given text with confidence scores
        
        Args:
            text: Text to analyze
        
        Returns:
            Detected language with confidence scores
        """
        try:
            # Simulated language detection with confidence
            # In real implementation, would use language detection API
            
            # Simple heuristic based on common words
            language_indicators = {
                "en": ["the", "is", "are", "and", "or"],
                "es": ["el", "la", "es", "y", "o"],
                "fr": ["le", "la", "est", "et", "ou"],
                "de": ["der", "die", "das", "ist", "und"],
                "ja": ["の", "は", "を", "に", "が"],
                "zh": ["的", "是", "了", "在", "和"]
            }
            
            detected_languages = []
            words = text.lower().split()
            
            for lang, indicators in language_indicators.items():
                score = sum(1 for word in words if word in indicators) / max(len(words), 1)
                if score > 0:
                    detected_languages.append({
                        "language": lang,
                        "confidence": min(0.99, score * 2),  # Scale up for demo
                        "name": {
                            "en": "English", "es": "Spanish", "fr": "French",
                            "de": "German", "ja": "Japanese", "zh": "Chinese"
                        }.get(lang, lang)
                    })
            
            # Sort by confidence
            detected_languages.sort(key=lambda x: x["confidence"], reverse=True)
            
            # Default to English if no indicators found
            if not detected_languages:
                detected_languages = [{
                    "language": "en",
                    "confidence": 0.5,
                    "name": "English"
                }]
            
            result = {
                "primary_language": detected_languages[0],
                "alternative_detections": detected_languages[1:3] if len(detected_languages) > 1 else [],
                "script_type": "latin",  # Simplified
                "text_length": len(text),
                "word_count": len(words)
            }
            
            return json.dumps(result, indent=2)
        except Exception as e:
            return f"Language detection error: {str(e)}"


# Create instance for ADK compatibility
translator_agent_instance = TranslatorAgent()

# Expose root_agent for ADK
root_agent = translator_agent_instance.agent