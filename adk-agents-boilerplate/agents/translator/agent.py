#!/usr/bin/env python3
"""
ADK-compatible Translator Agent

This file exposes the translator agent as 'root_agent' for Google ADK's api_server.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.adk_adapter import ADKAdapter
from agents.translator.translator_agent import TranslatorAgent

# Create the ADK-compatible root_agent
root_agent = ADKAdapter.create_hybrid_agent(
    TranslatorAgent,
    model=os.getenv("GOOGLE_MODEL", "gemini-1.5-flash"),
    api_key=os.getenv("GOOGLE_API_KEY"),
    enable_session=True,
    enable_artifacts=True
)

# Optional: Add metadata for better discovery
__agent_metadata__ = {
    "name": "translator",
    "description": "Multi-language translation agent supporting 100+ languages",
    "version": "1.0.0",
    "capabilities": [
        "text_translation",
        "language_detection",
        "multi_language_support",
        "context_aware_translation",
        "technical_translation"
    ],
    "supported_languages": [
        "en", "es", "fr", "de", "it", "pt", "ru", "zh", "ja", "ko", 
        "ar", "hi", "tr", "pl", "nl", "sv", "da", "no", "fi", "he"
    ],
    "examples": [
        "Translate 'Hello world' to Spanish",
        "How do you say 'thank you' in Japanese?",
        "Translate this to French: The quick brown fox"
    ]
}