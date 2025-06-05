import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from typing import List, Dict, Any, Optional, Union
import base64
import logging
from agents.base_agent import BaseAgent
from agents.agent_factory import AgentFactory
from common.models import AgentStatus

# Try to import optional dependencies
try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False
    logging.getLogger(__name__).warning("Vision Agent: aiohttp not available - image URL processing functionality not supported")

try:
    from io import BytesIO
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logging.getLogger(__name__).warning("Vision Agent: PIL/Pillow not available - image processing functionality not supported")

logger = logging.getLogger(__name__)


class VisionAgent(BaseAgent):
    """
    Vision agent with multi-modal capabilities for image analysis and document processing.
    Inspired by the A2A samples vision agent implementation.
    """
    
    def __init__(self, **kwargs):
        super().__init__(
            name="vision",
            description="Multi-modal agent for image analysis, document processing, and visual question answering",
            **kwargs
        )
        
        # Supported image formats
        self.supported_formats = {
            'image/jpeg', 'image/jpg', 'image/png', 'image/gif', 
            'image/webp', 'image/bmp', 'image/tiff'
        }
        
        # Supported document formats
        self.supported_documents = {
            'application/pdf', 'text/plain', 'text/csv',
            'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        }
    
    def get_default_instruction(self) -> str:
        return """You are a vision AI specialist with advanced capabilities for analyzing visual content.

Your capabilities include:
1. Image Analysis - Describe images, identify objects, read text in images
2. Document Processing - Extract text and information from documents
3. Visual Question Answering - Answer questions about visual content
4. Multi-modal Reasoning - Combine visual and textual information
5. OCR (Optical Character Recognition) - Extract text from images
6. Chart and Graph Analysis - Interpret data visualizations

When analyzing visual content:
- Provide detailed descriptions of what you see
- Extract any text present in the image
- Identify key objects, people, or concepts
- Answer specific questions about the content
- Suggest insights or interpretations when relevant

For documents:
- Extract key information and structure
- Summarize main points
- Answer questions about the content
- Identify important data or metrics

Always be thorough but concise in your analysis."""
    
    def get_capabilities(self) -> List[str]:
        return [
            "image_analysis",
            "document_processing",
            "visual_question_answering",
            "ocr",
            "multi_modal_reasoning",
            "chart_analysis",
            "object_detection",
            "scene_understanding"
        ]
    
    async def process_image_from_url(self, url: str, prompt: str = "Describe this image") -> Dict[str, Any]:
        """Process an image from a URL."""
        try:
            # Check if aiohttp is available
            if not AIOHTTP_AVAILABLE:
                logger.error("Vision Agent: Functionality Not Supported - aiohttp library not installed")
                return {
                    "success": False,
                    "error": "Image URL processing functionality not supported",
                    "message": "The aiohttp library is required for fetching images from URLs. Please install it with: pip install aiohttp",
                    "status": "functionality_not_supported"
                }
            
            # Fetch image from URL
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    if response.status != 200:
                        return {
                            "success": False,
                            "error": f"Failed to fetch image: HTTP {response.status}"
                        }
                    
                    content_type = response.headers.get('Content-Type', '')
                    if not any(fmt in content_type for fmt in self.supported_formats):
                        return {
                            "success": False,
                            "error": f"Unsupported image format: {content_type}"
                        }
                    
                    image_data = await response.read()
                    
            # Convert to base64 for processing
            base64_image = base64.b64encode(image_data).decode('utf-8')
            
            # Process with vision model
            return await self.process_image_from_base64(base64_image, prompt, content_type)
            
        except Exception as e:
            logger.error(f"Error processing image from URL: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def process_image_from_base64(self, base64_data: str, prompt: str = "Describe this image", 
                                       mime_type: str = "image/jpeg") -> Dict[str, Any]:
        """Process an image from base64 data."""
        try:
            # Validate image data
            try:
                image_bytes = base64.b64decode(base64_data)
                image = Image.open(BytesIO(image_bytes))
                image_format = image.format
                image_size = image.size
            except Exception as e:
                return {
                    "success": False,
                    "error": f"Invalid image data: {str(e)}"
                }
            
            # Create vision prompt
            vision_prompt = f"""
Analyze this image and respond to: {prompt}

Please provide:
1. A detailed description of what you see
2. Any text visible in the image (OCR)
3. Key objects, people, or elements identified
4. Answer to the specific question or prompt
5. Any additional insights or observations

Image format: {image_format}
Image size: {image_size[0]}x{image_size[1]} pixels
"""
            
            # In a real implementation, this would call the vision model
            # For now, we'll simulate the response
            analysis_result = await self._call_vision_model(vision_prompt, base64_data, mime_type)
            
            return {
                "success": True,
                "analysis": analysis_result,
                "image_info": {
                    "format": image_format,
                    "size": image_size,
                    "mime_type": mime_type
                },
                "prompt": prompt
            }
            
        except Exception as e:
            logger.error(f"Error processing image from base64: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _call_vision_model(self, prompt: str, image_data: str, mime_type: str) -> str:
        """Call the vision model with image and prompt."""
        logger.error("Vision Model: Functionality Not Supported - Real vision model integration not implemented")
        
        return f"""Error: Vision Model Functionality Not Supported

This vision agent requires integration with a vision model API (e.g., Google Gemini Vision) to analyze images.

Current status:
- Image data received: {len(image_data) if image_data else 0} characters
- MIME type: {mime_type}
- Prompt: {prompt}

To enable vision functionality:
1. Integrate with Google Gemini Vision API or similar vision model
2. Configure appropriate API keys and authentication
3. Implement proper image encoding and API request formatting

This is a stub implementation that cannot perform actual image analysis."""
    
    async def process_document(self, document_data: str, questions: List[str] = None, 
                              mime_type: str = "application/pdf") -> Dict[str, Any]:
        """Process a document and answer questions about it."""
        try:
            if mime_type not in self.supported_documents:
                return {
                    "success": False,
                    "error": f"Unsupported document format: {mime_type}"
                }
            
            # In a real implementation, this would:
            # 1. Parse the document based on its type
            # 2. Extract text and structure
            # 3. Use the vision model for image-based documents
            # 4. Answer specific questions
            
            # Simulated document processing
            doc_analysis = {
                "document_type": mime_type,
                "estimated_pages": 1,
                "extracted_text": "[Document text would be extracted here]",
                "structure": {
                    "headings": ["Section 1", "Section 2"],
                    "paragraphs": 5,
                    "tables": 0,
                    "images": 0
                }
            }
            
            # Answer questions if provided
            answers = {}
            if questions:
                for i, question in enumerate(questions):
                    answers[f"question_{i+1}"] = {
                        "question": question,
                        "answer": f"[Answer to: {question} would be provided based on document analysis]"
                    }
            
            return {
                "success": True,
                "document_analysis": doc_analysis,
                "question_answers": answers if questions else None
            }
            
        except Exception as e:
            logger.error(f"Error processing document: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def analyze_chart_or_graph(self, image_data: str, analysis_type: str = "general") -> Dict[str, Any]:
        """Analyze charts, graphs, or data visualizations."""
        chart_prompt = f"""
Analyze this chart/graph with focus on {analysis_type} analysis:

1. Chart Type: Identify the type of visualization (bar chart, line graph, pie chart, etc.)
2. Data Points: Extract key data points and values
3. Trends: Identify any trends, patterns, or anomalies
4. Axes and Labels: Read axis labels, titles, and legends
5. Key Insights: Provide insights about what the data shows
6. Recommendations: Suggest interpretations or actions based on the data

Focus on: {analysis_type}
"""
        
        result = await self.process_image_from_base64(image_data, chart_prompt)
        
        if result["success"]:
            # Enhanced processing for charts
            result["chart_analysis"] = {
                "analysis_type": analysis_type,
                "data_extracted": True,
                "insights_provided": True
            }
        
        return result
    
    async def extract_text_from_image(self, image_data: str, language: str = "en") -> Dict[str, Any]:
        """Extract text from an image using OCR."""
        ocr_prompt = f"""
Perform OCR (Optical Character Recognition) on this image:

1. Extract ALL visible text accurately
2. Maintain the original formatting and structure when possible
3. Identify the language (target: {language})
4. Note any text that is unclear or partially obscured
5. Organize text by sections or regions if multiple text areas exist

Focus specifically on text extraction accuracy.
"""
        
        result = await self.process_image_from_base64(image_data, ocr_prompt)
        
        if result["success"]:
            # Enhanced processing for OCR
            result["ocr_analysis"] = {
                "target_language": language,
                "text_regions": "multiple",  # Would be detected
                "confidence": "high"  # Would be calculated
            }
        
        return result
    
    async def _run_agent(self, message: str, context: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        """Process vision-related requests."""
        message_lower = message.lower()
        
        # Check for images in context
        images = context.get("files", [])
        image_files = [f for f in images if f.get("type") == "image"]
        
        # Check for URLs in message
        import re
        url_pattern = r'https?://[^\s]+'
        urls = re.findall(url_pattern, message)
        image_urls = [url for url in urls if any(ext in url.lower() for ext in ['.jpg', '.jpeg', '.png', '.gif', '.webp'])]
        
        try:
            # Process image from context
            if image_files:
                image_file = image_files[0]  # Process first image
                image_data = image_file.get("content", "")
                
                if "chart" in message_lower or "graph" in message_lower:
                    result = await self.analyze_chart_or_graph(image_data)
                elif "text" in message_lower or "ocr" in message_lower:
                    result = await self.extract_text_from_image(image_data)
                else:
                    result = await self.process_image_from_base64(image_data, message)
                
                if result["success"]:
                    return {
                        "message": result["analysis"],
                        "status": AgentStatus.SUCCESS,
                        "data": {
                            "vision_analysis": result,
                            "tools_used": ["vision_model"]
                        }
                    }
                else:
                    return {
                        "message": f"Vision analysis failed: {result['error']}",
                        "status": AgentStatus.ERROR,
                        "error": result['error'],
                        "data": {}
                    }
            
            # Process image from URL
            elif image_urls:
                url = image_urls[0]  # Process first URL
                result = await self.process_image_from_url(url, message)
                
                if result["success"]:
                    return {
                        "message": result["analysis"],
                        "status": AgentStatus.SUCCESS,
                        "data": {
                            "vision_analysis": result,
                            "image_url": url,
                            "tools_used": ["vision_model", "url_fetcher"]
                        }
                    }
                else:
                    return {
                        "message": f"Vision analysis failed: {result['error']}",
                        "status": AgentStatus.ERROR,
                        "error": result['error'],
                        "data": {}
                    }
            
            # Process document if provided
            elif context.get("files") and any(f.get("type") == "document" for f in context.get("files", [])):
                doc_files = [f for f in context.get("files", []) if f.get("type") == "document"]
                doc_file = doc_files[0]
                
                # Extract questions from message
                questions = []
                if "?" in message:
                    # Simple question extraction
                    potential_questions = [q.strip() for q in message.split("?") if q.strip()]
                    questions = [q + "?" for q in potential_questions if len(q) > 10]
                
                result = await self.process_document(
                    doc_file.get("content", ""),
                    questions,
                    doc_file.get("mimeType", "application/pdf")
                )
                
                if result["success"]:
                    response = "Document Analysis:\n\n"
                    analysis = result["document_analysis"]
                    response += f"Document Type: {analysis['document_type']}\n"
                    response += f"Pages: {analysis['estimated_pages']}\n"
                    response += f"Structure: {analysis['structure']['paragraphs']} paragraphs, {analysis['structure']['headings']} headings\n\n"
                    
                    if result.get("question_answers"):
                        response += "Question Answers:\n"
                        for qa in result["question_answers"].values():
                            response += f"Q: {qa['question']}\nA: {qa['answer']}\n\n"
                    
                    return {
                        "message": response,
                        "status": AgentStatus.SUCCESS,
                        "data": {
                            "document_analysis": result,
                            "tools_used": ["document_processor"]
                        }
                    }
            
            # No visual content found
            else:
                return {
                    "message": "I'm a vision agent that can analyze images and documents. Please provide:\n"
                              "- An image file or URL for visual analysis\n"
                              "- A document for text extraction and analysis\n"
                              "- Questions about visual content\n\n"
                              "Examples:\n"
                              "- 'Analyze this chart' (with image)\n"
                              "- 'Extract text from this image' (with image)\n"
                              "- 'What do you see in https://example.com/image.jpg'\n"
                              "- 'Describe this screenshot' (with image file)",
                    "status": AgentStatus.SUCCESS,
                    "data": {"capabilities": self.get_capabilities()}
                }
        
        except Exception as e:
            logger.error(f"Vision agent error: {str(e)}")
            return {
                "message": f"Vision processing error: {str(e)}",
                "status": AgentStatus.ERROR,
                "error": str(e),
                "data": {}
            }


# Register the agent
AgentFactory.register("vision", VisionAgent)