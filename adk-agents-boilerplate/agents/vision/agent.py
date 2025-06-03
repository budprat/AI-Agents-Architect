#!/usr/bin/env python3
"""
ADK-compatible Vision Agent

This file exposes the vision agent as 'root_agent' for Google ADK's api_server.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from agents.adk_adapter import ADKAdapter
from agents.vision.vision_agent import VisionAgent

# Create the ADK-compatible root_agent
root_agent = ADKAdapter.create_hybrid_agent(
    VisionAgent,
    model=os.getenv("GOOGLE_MODEL", "gemini-1.5-flash"),
    api_key=os.getenv("GOOGLE_API_KEY"),
    enable_session=True,
    enable_artifacts=True
)

# Optional: Add metadata for better discovery
__agent_metadata__ = {
    "name": "vision",
    "description": "Multi-modal vision agent for image analysis and document processing",
    "version": "1.0.0",
    "capabilities": [
        "image_analysis",
        "object_detection",
        "scene_understanding",
        "document_processing",
        "ocr_text_extraction",
        "chart_analysis",
        "visual_question_answering",
        "pdf_processing"
    ],
    "supported_formats": [
        "JPEG", "PNG", "WebP", "GIF", "BMP", "PDF", "TIFF"
    ],
    "tools": [
        "image_analyzer",
        "document_processor",
        "ocr_tool",
        "chart_analyzer"
    ],
    "examples": [
        "Analyze this image and describe what you see",
        "Extract text from this document image",
        "What objects are in this photo?",
        "Analyze the data in this chart image",
        "Process this PDF and summarize its contents"
    ],
    "features": [
        "Multi-language OCR",
        "Advanced object recognition",
        "Chart and graph interpretation",
        "Document structure analysis",
        "Visual reasoning capabilities"
    ]
}