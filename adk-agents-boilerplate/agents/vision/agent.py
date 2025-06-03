#!/usr/bin/env python3
"""
ADK-compatible Vision Agent

This file exposes the vision agent as 'root_agent' for Google ADK's api_server.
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

def _create_image_analysis_tool(advanced_agent):
    """Create image analysis tool from advanced agent"""
    async def analyze_image(image_data: str, analysis_type: str = "general") -> str:
        """Analyze images for objects, text, and content"""
        try:
            result = await advanced_agent._run_agent(f"Analyze image ({analysis_type}): {image_data[:100]}...", {}, "vision_session")
            return result.get("message", "Image analysis completed")
        except Exception as e:
            return f"Error during image analysis: {str(e)}"
    
    return analyze_image

def _create_ocr_tool(advanced_agent):
    """Create OCR text extraction tool"""
    async def extract_text(image_data: str, language: str = "auto") -> str:
        """Extract text from images using OCR"""
        try:
            result = await advanced_agent._run_agent(f"Extract text from image (language: {language}): {image_data[:100]}...", {}, "ocr_session")
            return result.get("message", "Text extraction completed")
        except Exception as e:
            return f"Error during text extraction: {str(e)}"
    
    return extract_text

def _create_document_processing_tool(advanced_agent):
    """Create document processing tool"""
    async def process_document(document_data: str, format_type: str = "auto") -> str:
        """Process documents and PDFs for content extraction"""
        try:
            result = await advanced_agent._run_agent(f"Process document ({format_type}): {document_data[:100]}...", {}, "doc_session")
            return result.get("message", "Document processing completed")
        except Exception as e:
            return f"Error during document processing: {str(e)}"
    
    return process_document

def create_vision_agent():
    """Create a vision agent compatible with ADK with full functionality"""
    
    # Import the full-featured vision agent
    try:
        from .vision_agent import VisionAgent
    except ImportError:
        from agents.vision.vision_agent import VisionAgent
        
        # Create instance of our advanced agent
        advanced_agent = VisionAgent()
        
        # Define a LiteLlm instance for ADK compatibility
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Create ADK Agent but with tools from our advanced agent
        vision_agent = Agent(
            name="vision",
            description="Multi-modal vision agent for image analysis and document processing",
            model=llm,
            instruction=advanced_agent.get_default_instruction(),
            tools=[
                _create_image_analysis_tool(advanced_agent),
                _create_ocr_tool(advanced_agent),
                _create_document_processing_tool(advanced_agent)
            ]
        )
        
        # Store reference to advanced agent for tool access
        vision_agent._advanced_agent = advanced_agent
        
        return vision_agent
        
    except Exception as e:
        print(f"Error creating advanced vision agent, falling back to basic: {e}")
        
        # Fallback to basic agent if advanced fails
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="vision",
            description="Basic vision agent",
            model=llm,
            instruction="You are a vision specialist. Help users analyze images, extract text, and process visual documents."
        )

# Expose root_agent for ADK
root_agent = create_vision_agent()