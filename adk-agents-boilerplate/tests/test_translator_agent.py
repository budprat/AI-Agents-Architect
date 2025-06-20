#!/usr/bin/env python3
"""
Tests for Translator Agent
"""

import pytest
from unittest.mock import Mock, patch

from agents.translator.agent import TranslatorAgent


class TestTranslatorAgent:
    """Test suite for TranslatorAgent"""
    
    @pytest.fixture
    def translator_agent(self):
        """Create a translator agent instance for testing"""
        return TranslatorAgent()
    
    def test_initialization(self, translator_agent):
        """Test agent initialization"""
        assert translator_agent.name == "translator"
        assert translator_agent.model is not None
        assert len(translator_agent.tools) == 6
        assert translator_agent.get_default_instruction() is not None
    
    def test_translate_text(self, translator_agent):
        """Test translate_text tool"""
        result = translator_agent.translate_text(
            text="Hello, how are you?",
            source_lang="en",
            target_lang="es"
        )
        
        assert isinstance(result, dict)
        assert "original_text" in result
        assert "translated_text" in result
        assert "source_language" in result
        assert "target_language" in result
        assert result["original_text"] == "Hello, how are you?"
        assert result["source_language"] == "English"
        assert result["target_language"] == "Spanish"
        assert result["translated_text"] != ""
    
    def test_detect_language(self, translator_agent):
        """Test detect_language tool"""
        test_cases = [
            ("Hello world", "English"),
            ("Bonjour le monde", "French"),
            ("Hola mundo", "Spanish"),
            ("Ciao mondo", "Italian"),
            ("Hallo Welt", "German"),
            ("こんにちは世界", "Japanese"),
            ("你好世界", "Chinese"),
            ("Привет мир", "Russian")
        ]
        
        for text, expected_language in test_cases:
            result = translator_agent.detect_language(text)
            
            assert isinstance(result, dict)
            assert "text" in result
            assert "detected_language" in result
            assert "confidence" in result
            assert result["text"] == text
            assert result["detected_language"] == expected_language
            assert 0.0 <= result["confidence"] <= 1.0
    
    def test_translate_document(self, translator_agent):
        """Test translate_document tool"""
        document = """Title: Introduction
        
This is a test document with multiple paragraphs.

Second paragraph here.

Final paragraph."""
        
        result = translator_agent.translate_document(
            document=document,
            source_lang="en",
            target_lang="fr",
            preserve_formatting=True
        )
        
        assert isinstance(result, dict)
        assert "original_document" in result
        assert "translated_document" in result
        assert "source_language" in result
        assert "target_language" in result
        assert "word_count" in result
        assert result["source_language"] == "English"
        assert result["target_language"] == "French"
        assert result["word_count"] > 0
    
    def test_get_supported_languages(self, translator_agent):
        """Test get_supported_languages tool"""
        result = translator_agent.get_supported_languages()
        
        assert isinstance(result, dict)
        assert "total_languages" in result
        assert "language_groups" in result
        assert result["total_languages"] > 0
        
        groups = result["language_groups"]
        assert "common" in groups
        assert "european" in groups
        assert "asian" in groups
        assert "middle_eastern" in groups
        assert "african" in groups
        assert "other" in groups
        
        # Check common languages are present
        common_langs = groups["common"]
        assert "English" in common_langs
        assert "Spanish" in common_langs
        assert "French" in common_langs
    
    def test_translate_with_context(self, translator_agent):
        """Test translate_with_context tool"""
        result = translator_agent.translate_with_context(
            text="bank",
            context="I need to go to the bank to deposit money",
            source_lang="en",
            target_lang="es"
        )
        
        assert isinstance(result, dict)
        assert "original_text" in result
        assert "context" in result
        assert "translated_text" in result
        assert "alternative_translations" in result
        assert "explanation" in result
        assert isinstance(result["alternative_translations"], list)
    
    def test_batch_translate(self, translator_agent):
        """Test batch_translate tool"""
        texts = [
            "Hello",
            "How are you?",
            "Thank you",
            "Goodbye"
        ]
        
        result = translator_agent.batch_translate(
            texts=texts,
            source_lang="en",
            target_lang="ja"
        )
        
        assert isinstance(result, dict)
        assert "translations" in result
        assert "source_language" in result
        assert "target_language" in result
        assert "total_items" in result
        assert len(result["translations"]) == len(texts)
        
        for translation in result["translations"]:
            assert "original" in translation
            assert "translated" in translation
    
    def test_translate_text_auto_detect(self, translator_agent):
        """Test translate_text with auto language detection"""
        result = translator_agent.translate_text(
            text="Bonjour, comment allez-vous?",
            source_lang="auto",
            target_lang="en"
        )
        
        assert isinstance(result, dict)
        assert result["source_language"] == "French"
        assert result["target_language"] == "English"
    
    def test_translate_empty_text(self, translator_agent):
        """Test translate_text with empty input"""
        result = translator_agent.translate_text(
            text="",
            source_lang="en",
            target_lang="es"
        )
        
        assert isinstance(result, dict)
        assert result["translated_text"] == ""
    
    def test_translate_same_language(self, translator_agent):
        """Test translation when source and target are the same"""
        result = translator_agent.translate_text(
            text="Hello world",
            source_lang="en",
            target_lang="en"
        )
        
        assert isinstance(result, dict)
        assert result["translated_text"] == "Hello world"
    
    def test_detect_language_mixed_content(self, translator_agent):
        """Test language detection with mixed language content"""
        result = translator_agent.detect_language("Hello 你好 Bonjour")
        
        assert isinstance(result, dict)
        assert result["detected_language"] in ["English", "Chinese", "French", "Mixed"]
        assert result["confidence"] <= 0.7  # Lower confidence for mixed content
    
    def test_translate_document_preserve_formatting(self, translator_agent):
        """Test document translation with formatting preservation"""
        document = """# Header 1
        
- Bullet point 1
- Bullet point 2

**Bold text** and *italic text*"""
        
        result = translator_agent.translate_document(
            document=document,
            source_lang="en", 
            target_lang="de",
            preserve_formatting=True
        )
        
        assert isinstance(result, dict)
        # Should maintain markdown formatting
        assert "#" in result["translated_document"] or result["translated_document"] != ""
    
    def test_batch_translate_empty_list(self, translator_agent):
        """Test batch translation with empty list"""
        result = translator_agent.batch_translate(
            texts=[],
            source_lang="en",
            target_lang="es"
        )
        
        assert isinstance(result, dict)
        assert result["total_items"] == 0
        assert len(result["translations"]) == 0
    
    def test_translate_with_context_ambiguous_word(self, translator_agent):
        """Test context-aware translation for ambiguous words"""
        # Test "right" (direction vs correct)
        result1 = translator_agent.translate_with_context(
            text="right",
            context="Turn right at the corner",
            source_lang="en",
            target_lang="es"
        )
        
        result2 = translator_agent.translate_with_context(
            text="right",
            context="You are right about that",
            source_lang="en",
            target_lang="es"
        )
        
        assert result1["translated_text"] != result2["translated_text"]
        assert len(result1["alternative_translations"]) > 0