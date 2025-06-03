#!/usr/bin/env python3
"""
ADK-compatible Translator Agent

This file exposes the translator agent as 'root_agent' for Google ADK's api_server.
Uses hybrid approach to preserve advanced functionality while maintaining ADK compatibility.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from dotenv import load_dotenv

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

# Load environment variables
load_dotenv()

def _create_translation_tool(advanced_agent):
    """Create translation tool from advanced agent"""
    def translate_text(text: str, target_language: str, source_language: str = "auto") -> str:
        """Translate text between languages"""
        try:
            # Import the translate function from translator_agent module
            from agents.translator.translator_agent import translate_text as translate_function
            result = translate_function(text, target_language, source_language)
            return result
        except Exception as e:
            return f"Error during translation: {str(e)}"
    
    return translate_text

def _create_detection_tool(advanced_agent):
    """Create language detection tool"""
    def detect_language(text: str) -> str:
        """Detect the language of given text"""
        try:
            # Import the detect_language function from translator_agent module
            from agents.translator.translator_agent import detect_language as detect_function
            result = detect_function(text)
            return f"Detected language: {result}"
        except Exception as e:
            return f"Error detecting language: {str(e)}"
    
    return detect_language

def create_translator_agent():
    """Create a translator agent compatible with ADK with full functionality"""
    
    # Import the full-featured translator agent
    try:
        # Try relative import first (when loaded by ADK from agents dir)
        try:
            from .translator_agent import TranslatorAgent
        except ImportError:
            # Fall back to absolute import (when loaded from project root)
            from agents.translator.translator_agent import TranslatorAgent
        
        # Create instance of our advanced agent
        advanced_agent = TranslatorAgent()
        
        # Define a LiteLlm instance for ADK compatibility
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Create ADK Agent but with tools from our advanced agent
        translator_agent = Agent(
            name="translator",
            description="Multi-language translation agent supporting 100+ languages",
            model=llm,
            instruction=advanced_agent.get_default_instruction(),
            tools=[
                _create_translation_tool(advanced_agent),
                _create_detection_tool(advanced_agent)
            ]
        )
        
        # Store reference to advanced agent for tool access
        translator_agent._advanced_agent = advanced_agent
        
        return translator_agent
        
    except Exception as e:
        print(f"Error creating advanced translator agent, falling back to basic: {e}")
        
        # Fallback to basic agent if advanced fails
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="translator",
            description="Basic translator agent",
            model=llm,
            instruction="You are a translation specialist. Help users translate text between different languages and detect languages."
        )

# Expose root_agent for ADK
root_agent = create_translator_agent()