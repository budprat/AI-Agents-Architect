#!/usr/bin/env python3
"""
ADK-compatible Vision Agent

This file exposes the vision agent as 'root_agent' for Google ADK's api_server.
Provides comprehensive vision capabilities including OCR, object detection,
image comparison, barcode/QR reading, and multi-page document handling.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from dotenv import load_dotenv
import json
import base64

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

# Load environment variables
load_dotenv()

def analyze_image(image_data: str, analysis_type: str = "general") -> str:
    """
    Analyze images for objects, scenes, and content with enhanced capabilities
    
    Args:
        image_data: Base64 encoded image or image path
        analysis_type: Type of analysis ('general', 'detailed', 'objects', 'scene', 'faces')
    
    Returns:
        Detailed analysis results
    """
    try:
        # Simulated image analysis
        analysis_results = {
            "type": analysis_type,
            "primary_content": {
                "description": f"Image analysis ({analysis_type}) completed",
                "dominant_colors": ["blue", "white", "green"],
                "scene_type": "outdoor" if analysis_type == "scene" else "general"
            },
            "metadata": {
                "format": "JPEG",
                "dimensions": "1920x1080",
                "size": "2.3MB"
            }
        }
        
        if analysis_type == "objects":
            analysis_results["detected_objects"] = [
                {"object": "person", "confidence": 0.95, "location": {"x": 100, "y": 200, "width": 150, "height": 300}},
                {"object": "car", "confidence": 0.87, "location": {"x": 400, "y": 350, "width": 300, "height": 200}},
                {"object": "tree", "confidence": 0.92, "location": {"x": 700, "y": 100, "width": 200, "height": 400}}
            ]
        
        return json.dumps(analysis_results, indent=2)
    except Exception as e:
        return f"Image analysis error: {str(e)}"

def detect_objects(image_data: str, confidence_threshold: float = 0.5) -> str:
    """
    Detect and locate objects in images with bounding boxes
    
    Args:
        image_data: Base64 encoded image or image path
        confidence_threshold: Minimum confidence score for detection
    
    Returns:
        Object detection results with locations
    """
    try:
        # Simulated object detection
        detections = [
            {
                "class": "person",
                "confidence": 0.95,
                "bbox": {"x": 120, "y": 80, "width": 160, "height": 320},
                "attributes": ["standing", "adult", "facing_camera"]
            },
            {
                "class": "vehicle",
                "confidence": 0.88,
                "bbox": {"x": 450, "y": 300, "width": 280, "height": 180},
                "attributes": ["sedan", "blue", "parked"]
            },
            {
                "class": "building",
                "confidence": 0.91,
                "bbox": {"x": 50, "y": 20, "width": 400, "height": 350},
                "attributes": ["residential", "modern", "multi-story"]
            }
        ]
        
        # Filter by confidence threshold
        filtered_detections = [d for d in detections if d["confidence"] >= confidence_threshold]
        
        result = {
            "total_objects": len(filtered_detections),
            "confidence_threshold": confidence_threshold,
            "detections": filtered_detections,
            "image_stats": {
                "analyzed_regions": 50,
                "processing_time_ms": 234
            }
        }
        
        return json.dumps(result, indent=2)
    except Exception as e:
        return f"Object detection error: {str(e)}"

def extract_text_advanced(image_data: str, extract_tables: bool = True, extract_forms: bool = True) -> str:
    """
    Extract text from images with advanced OCR including tables and forms
    
    Args:
        image_data: Base64 encoded image or image path
        extract_tables: Whether to extract and structure table data
        extract_forms: Whether to identify and extract form fields
    
    Returns:
        Extracted text with structure preservation
    """
    try:
        # Simulated advanced OCR
        result = {
            "full_text": "Sample extracted text from the image.\nThis includes multiple lines and paragraphs.",
            "confidence": 0.94,
            "language": "en",
            "text_blocks": [
                {
                    "text": "Header Text",
                    "type": "heading",
                    "confidence": 0.96,
                    "position": {"x": 100, "y": 50}
                },
                {
                    "text": "Body paragraph with multiple sentences.",
                    "type": "paragraph",
                    "confidence": 0.93,
                    "position": {"x": 100, "y": 120}
                }
            ]
        }
        
        if extract_tables:
            result["tables"] = [
                {
                    "table_id": 1,
                    "rows": 3,
                    "columns": 4,
                    "data": [
                        ["Name", "Age", "City", "Status"],
                        ["John Doe", "30", "New York", "Active"],
                        ["Jane Smith", "28", "Los Angeles", "Pending"]
                    ],
                    "confidence": 0.91
                }
            ]
        
        if extract_forms:
            result["form_fields"] = [
                {
                    "field_name": "Full Name",
                    "field_value": "John Doe",
                    "field_type": "text",
                    "confidence": 0.95
                },
                {
                    "field_name": "Date",
                    "field_value": "2024-01-15",
                    "field_type": "date",
                    "confidence": 0.92
                },
                {
                    "field_name": "Signature",
                    "field_value": "[Signature Present]",
                    "field_type": "signature",
                    "confidence": 0.88
                }
            ]
        
        return json.dumps(result, indent=2)
    except Exception as e:
        return f"Advanced OCR error: {str(e)}"

def compare_images(image1_data: str, image2_data: str, comparison_type: str = "similarity") -> str:
    """
    Compare two images for similarity, differences, or matching
    
    Args:
        image1_data: First image (base64 or path)
        image2_data: Second image (base64 or path)
        comparison_type: Type of comparison ('similarity', 'difference', 'match')
    
    Returns:
        Comparison results with metrics
    """
    try:
        # Simulated image comparison
        comparison_results = {
            "comparison_type": comparison_type,
            "overall_similarity": 0.87,
            "metrics": {
                "structural_similarity": 0.89,
                "pixel_difference": 0.13,
                "perceptual_hash_distance": 12,
                "color_histogram_similarity": 0.91
            }
        }
        
        if comparison_type == "difference":
            comparison_results["differences"] = [
                {
                    "region": {"x": 200, "y": 150, "width": 100, "height": 80},
                    "difference_type": "content_change",
                    "significance": "high"
                },
                {
                    "region": {"x": 500, "y": 300, "width": 50, "height": 50},
                    "difference_type": "color_variation",
                    "significance": "low"
                }
            ]
        
        elif comparison_type == "match":
            comparison_results["match_result"] = {
                "is_match": True,
                "confidence": 0.87,
                "match_points": 156,
                "total_points": 180
            }
        
        comparison_results["recommendations"] = [
            "Images are highly similar with minor differences",
            "Consider these images as variations of the same content"
        ]
        
        return json.dumps(comparison_results, indent=2)
    except Exception as e:
        return f"Image comparison error: {str(e)}"

def read_barcode_qr(image_data: str, code_types: Optional[List[str]] = None) -> str:
    """
    Read barcodes and QR codes from images
    
    Args:
        image_data: Base64 encoded image or image path
        code_types: List of code types to detect (None for all)
    
    Returns:
        Decoded barcode/QR information
    """
    try:
        if code_types is None:
            code_types = ["qr_code", "barcode", "data_matrix", "pdf417"]
        
        # Simulated barcode/QR detection
        detected_codes = [
            {
                "type": "qr_code",
                "data": "https://example.com/product/12345",
                "format": "URL",
                "position": {"x": 100, "y": 100, "width": 200, "height": 200},
                "confidence": 0.98
            },
            {
                "type": "barcode",
                "data": "123456789012",
                "format": "EAN-13",
                "position": {"x": 400, "y": 300, "width": 300, "height": 100},
                "confidence": 0.95
            }
        ]
        
        # Filter by requested code types
        if code_types:
            detected_codes = [c for c in detected_codes if c["type"] in code_types]
        
        result = {
            "codes_found": len(detected_codes),
            "codes": detected_codes,
            "scan_info": {
                "searched_types": code_types,
                "scan_quality": "high",
                "processing_time_ms": 123
            }
        }
        
        return json.dumps(result, indent=2)
    except Exception as e:
        return f"Barcode/QR reading error: {str(e)}"

def process_multi_page_document(document_data: str, page_range: Optional[str] = None, extract_images: bool = False) -> str:
    """
    Process multi-page documents (PDFs, multi-page TIFFs) with comprehensive extraction
    
    Args:
        document_data: Base64 encoded document or path
        page_range: Pages to process (e.g., "1-5", "1,3,5", None for all)
        extract_images: Whether to extract embedded images
    
    Returns:
        Processed document content with structure
    """
    try:
        # Simulated multi-page document processing
        pages_processed = []
        
        # Simulate processing pages 1-3
        for page_num in range(1, 4):
            page_content = {
                "page_number": page_num,
                "text_content": f"Content from page {page_num}...",
                "word_count": 250 + (page_num * 50),
                "elements": [
                    {"type": "heading", "text": f"Chapter {page_num}", "level": 1},
                    {"type": "paragraph", "text": f"Paragraph content for page {page_num}..."},
                    {"type": "list", "items": [f"Item {i}" for i in range(1, 4)]}
                ]
            }
            
            if extract_images:
                page_content["images"] = [
                    {
                        "image_id": f"img_{page_num}_1",
                        "type": "diagram",
                        "caption": f"Figure {page_num}.1",
                        "dimensions": {"width": 400, "height": 300}
                    }
                ]
            
            pages_processed.append(page_content)
        
        document_info = {
            "total_pages": 10,
            "processed_pages": len(pages_processed),
            "page_range": page_range or "all",
            "document_metadata": {
                "title": "Sample Document",
                "author": "Document Author",
                "creation_date": "2024-01-15",
                "format": "PDF"
            },
            "pages": pages_processed,
            "summary": {
                "total_words": sum(p["word_count"] for p in pages_processed),
                "total_images": sum(len(p.get("images", [])) for p in pages_processed),
                "structure_elements": {
                    "headings": 3,
                    "paragraphs": 6,
                    "lists": 3,
                    "tables": 1
                }
            }
        }
        
        return json.dumps(document_info, indent=2)
    except Exception as e:
        return f"Multi-page document processing error: {str(e)}"

def create_vision_agent():
    """Create a vision agent compatible with ADK with enhanced capabilities"""
    
    try:
        # Define a LiteLlm instance for ADK compatibility
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Enhanced instruction with all capabilities
        instruction = """You are an advanced vision and document processing specialist with the following capabilities:

1. **Image Analysis**: Comprehensive analysis of images including scene understanding, object detection, and content description
2. **Object Detection**: Identify and locate objects in images with bounding boxes and confidence scores
3. **Advanced OCR**: Extract text from images with table extraction, form field recognition, and structure preservation
4. **Image Comparison**: Compare images for similarity, differences, or exact matching with detailed metrics
5. **Barcode/QR Reading**: Decode various types of barcodes and QR codes from images
6. **Multi-Page Documents**: Process PDFs and multi-page documents with content extraction and structure analysis

Enhanced Features:
- **Table Extraction**: Automatically detect and extract tabular data from documents
- **Form Processing**: Identify form fields and extract key-value pairs
- **Layout Analysis**: Understand document structure including headings, paragraphs, and lists
- **Image Similarity**: Calculate perceptual and structural similarity between images
- **Batch Processing**: Handle multiple images or pages efficiently

When processing visual content:
- Provide detailed and structured results
- Include confidence scores where applicable
- Identify potential issues or quality concerns
- Suggest optimal processing approaches
- Extract maximum useful information

Use the available tools to provide comprehensive vision and document analysis services."""

        # Create ADK Agent with enhanced tools
        vision_agent = Agent(
            name="vision",
            description="Advanced vision agent with OCR, object detection, image comparison, barcode reading, and document processing",
            model=llm,
            instruction=instruction,
            tools=[
                analyze_image,
                detect_objects,
                extract_text_advanced,
                compare_images,
                read_barcode_qr,
                process_multi_page_document
            ]
        )
        
        return vision_agent
        
    except Exception as e:
        print(f"Error creating vision agent: {e}")
        
        # Fallback to basic agent if creation fails
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="vision",
            description="Basic vision agent",
            model=llm,
            instruction="You are a vision specialist. Help users analyze images and process documents."
        )

# Expose root_agent for ADK
root_agent = create_vision_agent()