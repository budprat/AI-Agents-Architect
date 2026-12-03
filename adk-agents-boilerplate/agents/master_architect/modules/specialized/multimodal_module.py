"""Multi-Modal Module for processing images, audio, and video."""

import logging
from typing import Dict, Any, List
from agents.master_architect.modules.base_module import BaseModule

logger = logging.getLogger(__name__)


class MultiModalModule(BaseModule):
    """Process images, audio, and video inputs."""
    
    def __init__(self):
        super().__init__()
        self.name = "multimodal_module"
        self.description = "Process and analyze images, audio, and video content"
        self.dependencies = [
            "pillow>=13.0.0",
            "opencv-python>=4.8.0",
            "librosa>=0.10.0",
            "soundfile>=0.12.0",
            "imageio>=2.31.0",
            "numpy>=1.24.0"
        ]
        self.imports = ["base64", "io", "numpy", "PIL", "cv2", "logging"]
    
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate multi-modal processing code."""
        supported_formats = config.get('supported_formats', ['image', 'audio'])
        vision_model = config.get('vision_model', 'gemini-2.0-flash')
        audio_model = config.get('audio_model', 'gemini-2.0-flash')
        enable_video = 'video' in supported_formats
        max_image_size = config.get('max_image_size', (1920, 1080))
        
        return f'''
    # Multi-Modal Module
    
    def _init_multimodal(self):
        """Initialize multi-modal processing capabilities."""
        self.supported_formats = {supported_formats}
        self.vision_model = "{vision_model}"
        self.audio_model = "{audio_model}"
        self.max_image_size = {max_image_size}
        
        # Supported file extensions
        self.image_extensions = {{'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}}
        self.audio_extensions = {{'.mp3', '.wav', '.m4a', '.flac', '.ogg'}}
        self.video_extensions = {{'.mp4', '.avi', '.mov', '.mkv', '.webm'}}
        
        logger.info(f"Multi-modal module initialized with formats: {{self.supported_formats}}")
    
    async def process_image(self, image_data: Any, prompt: str = None) -> Dict[str, Any]:
        """Process an image with optional prompt.
        
        Args:
            image_data: Image as bytes, file path, or PIL Image
            prompt: Optional prompt for image analysis
            
        Returns:
            Analysis results including description, objects, text
        """
        try:
            from PIL import Image
            import io
            
            # Convert to PIL Image
            if isinstance(image_data, bytes):
                image = Image.open(io.BytesIO(image_data))
            elif isinstance(image_data, str):
                # File path
                image = Image.open(image_data)
            elif isinstance(image_data, Image.Image):
                image = image_data
            else:
                raise ValueError("Unsupported image data type")
            
            # Resize if needed
            image = self._resize_image(image)
            
            # Convert to base64 for API
            buffered = io.BytesIO()
            image.save(buffered, format=image.format or 'PNG')
            image_base64 = base64.b64encode(buffered.getvalue()).decode()
            
            # Analyze with vision model
            analysis_prompt = prompt or "Describe this image in detail. What objects, people, or text do you see?"
            
            # Here you would call the actual vision API
            # For now, return a structured response
            result = {{
                "description": f"Image analysis using {{self.vision_model}}",
                "size": image.size,
                "format": image.format,
                "mode": image.mode,
                "prompt": analysis_prompt,
                "analysis": {{
                    "objects": [],
                    "text": [],
                    "people": [],
                    "scene": "",
                    "colors": []
                }}
            }}
            
            # If using Gemini 2.0 Flash, we can get detailed analysis
            if "gemini" in self.vision_model.lower():
                # Integration with Gemini vision API would go here
                pass
            
            return result
            
        except Exception as e:
            logger.error(f"Image processing error: {{str(e)}}")
            return {{"error": str(e)}}
    
    def _resize_image(self, image: 'Image.Image') -> 'Image.Image':
        """Resize image if it exceeds maximum size."""
        max_width, max_height = self.max_image_size
        
        if image.width > max_width or image.height > max_height:
            # Calculate new size maintaining aspect ratio
            ratio = min(max_width / image.width, max_height / image.height)
            new_size = (int(image.width * ratio), int(image.height * ratio))
            
            return image.resize(new_size, Image.Resampling.LANCZOS)
        
        return image
    
    async def process_audio(self, audio_data: Any, prompt: str = None) -> Dict[str, Any]:
        """Process audio with optional prompt.
        
        Args:
            audio_data: Audio as bytes, file path, or numpy array
            prompt: Optional prompt for audio analysis
            
        Returns:
            Analysis results including transcription, speaker info
        """
        try:
            import librosa
            import soundfile as sf
            import numpy as np
            import io
            
            # Load audio
            if isinstance(audio_data, bytes):
                # From bytes
                audio_array, sample_rate = sf.read(io.BytesIO(audio_data))
            elif isinstance(audio_data, str):
                # From file path
                audio_array, sample_rate = librosa.load(audio_data, sr=None)
            elif isinstance(audio_data, np.ndarray):
                audio_array = audio_data
                sample_rate = 22050  # Default sample rate
            else:
                raise ValueError("Unsupported audio data type")
            
            # Calculate audio features
            duration = len(audio_array) / sample_rate
            
            # Extract basic features
            features = {{
                "duration_seconds": duration,
                "sample_rate": sample_rate,
                "channels": audio_array.shape[1] if audio_array.ndim > 1 else 1
            }}
            
            # Here you would call the actual audio API for transcription
            result = {{
                "features": features,
                "prompt": prompt or "Transcribe this audio and identify speakers",
                "analysis": {{
                    "transcription": "",
                    "speakers": [],
                    "language": "",
                    "confidence": 0.0
                }}
            }}
            
            # If using Gemini 2.0 Flash with audio support
            if "gemini" in self.audio_model.lower():
                # Integration with Gemini audio API would go here
                pass
            
            return result
            
        except Exception as e:
            logger.error(f"Audio processing error: {{str(e)}}")
            return {{"error": str(e)}}
    
    async def process_video(self, video_data: Any, prompt: str = None, sample_frames: int = 10) -> Dict[str, Any]:
        """Process video with optional prompt.
        
        Args:
            video_data: Video as bytes or file path
            prompt: Optional prompt for video analysis
            sample_frames: Number of frames to sample for analysis
            
        Returns:
            Analysis results including scene descriptions, objects over time
        """
        if 'video' not in self.supported_formats:
            return {{"error": "Video processing not enabled"}}
        
        try:
            import cv2
            import numpy as np
            import tempfile
            import os
            
            # Handle video input
            if isinstance(video_data, bytes):
                # Save bytes to temp file
                with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as tmp:
                    tmp.write(video_data)
                    video_path = tmp.name
                temp_file = True
            else:
                video_path = video_data
                temp_file = False
            
            # Open video
            cap = cv2.VideoCapture(video_path)
            
            # Get video properties
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = frame_count / fps if fps > 0 else 0
            
            # Sample frames evenly
            frame_indices = np.linspace(0, frame_count - 1, sample_frames, dtype=int)
            sampled_frames = []
            
            for idx in frame_indices:
                cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
                ret, frame = cap.read()
                if ret:
                    # Convert BGR to RGB
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    sampled_frames.append({{
                        "index": int(idx),
                        "timestamp": idx / fps,
                        "image": frame_rgb
                    }})
            
            cap.release()
            
            # Clean up temp file
            if temp_file:
                os.unlink(video_path)
            
            # Analyze sampled frames
            frame_analyses = []
            for frame_data in sampled_frames:
                # Convert frame to PIL Image for analysis
                from PIL import Image
                pil_image = Image.fromarray(frame_data["image"])
                
                # Analyze frame
                frame_analysis = await self.process_image(
                    pil_image,
                    f"Frame at {{frame_data['timestamp']:.1f}}s: {{prompt or 'Describe what you see'}}"
                )
                frame_analysis["timestamp"] = frame_data["timestamp"]
                frame_analyses.append(frame_analysis)
            
            result = {{
                "duration_seconds": duration,
                "fps": fps,
                "frame_count": frame_count,
                "sampled_frames": len(sampled_frames),
                "prompt": prompt or "Analyze this video content",
                "frame_analyses": frame_analyses,
                "summary": self._generate_video_summary(frame_analyses)
            }}
            
            return result
            
        except Exception as e:
            logger.error(f"Video processing error: {{str(e)}}")
            return {{"error": str(e)}}
    
    def _generate_video_summary(self, frame_analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary from frame analyses."""
        # This would aggregate frame analyses into a coherent video summary
        return {{
            "scene_changes": [],
            "consistent_objects": [],
            "activities": [],
            "overall_description": "Video analysis summary"
        }}
    
    async def process_multimodal_input(self, inputs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Process multiple multi-modal inputs.
        
        Args:
            inputs: List of inputs with 'type' and 'data' fields
            
        Returns:
            List of analysis results
        """
        results = []
        
        for input_item in inputs:
            input_type = input_item.get("type")
            input_data = input_item.get("data")
            prompt = input_item.get("prompt")
            
            if input_type == "image":
                result = await self.process_image(input_data, prompt)
            elif input_type == "audio":
                result = await self.process_audio(input_data, prompt)
            elif input_type == "video":
                result = await self.process_video(input_data, prompt)
            else:
                result = {{"error": f"Unsupported input type: {{input_type}}"}}
            
            result["input_type"] = input_type
            results.append(result)
        
        return results
    
    def is_supported_file(self, file_path: str) -> str:
        """Check if file is supported and return its type."""
        import os
        
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext in self.image_extensions:
            return "image"
        elif ext in self.audio_extensions:
            return "audio"
        elif ext in self.video_extensions and 'video' in self.supported_formats:
            return "video"
        else:
            return None
'''
    
    def generate_imports(self) -> List[str]:
        """Generate import statements."""
        return [
            "import base64",
            "import io",
            "import numpy as np",
            "from PIL import Image",
            "import logging",
            "from typing import Dict, Any, List, Union"
        ]
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code."""
        return """
        # Initialize multi-modal processing
        self._init_multimodal()"""
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate multi-modal configuration."""
        supported_formats = config.get('supported_formats', ['image', 'audio'])
        valid_formats = {'image', 'audio', 'video'}
        
        if not isinstance(supported_formats, list):
            logger.error("Supported formats must be a list")
            return False
        
        for fmt in supported_formats:
            if fmt not in valid_formats:
                logger.error(f"Invalid format: {fmt}. Must be one of {valid_formats}")
                return False
        
        # Validate max image size
        max_image_size = config.get('max_image_size', (1920, 1080))
        if not isinstance(max_image_size, (list, tuple)) or len(max_image_size) != 2:
            logger.error("Max image size must be a tuple of (width, height)")
            return False
        
        return True