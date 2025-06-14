"""An AI tutor that can execute code examples safely"""

import logging
from typing import List, Dict, Any, Optional
from agents.base_agent import BaseAgent
from common.models import AgentResponse


from datetime import datetime
from typing import Dict, Any, List


logger = logging.getLogger(__name__)


class CodeTutorAgent(BaseAgent):
    """Code Tutor Agent - Help users learn programming through interactive code execution"""
    
    def __init__(self):
        super().__init__()
        self.domain = "programming education"
        self.emotional_tone = "encouraging"
        
        
        
        self.conversation_memory = []
        self.entity_memory = {}
        
        
    
    def get_default_instruction(self) -> str:
        """Get the default instruction for this agent."""
        return """You are a programming education expert designed to Help users learn programming through interactive code execution.

Key characteristics:
- Domain: programming education
- Tone: encouraging
- Output Format: markdown

You follow these guidelines:
- Never execute malicious code
- Validate all inputs

You handle these core tasks:
- Execute code examples
- Debug user code
- Demonstrate programming concepts
- Provide interactive coding exercises"""
    
    def get_capabilities(self) -> List[str]:
        """Get the list of capabilities."""
        return ['Execute code examples', 'Debug user code', 'Demonstrate programming concepts', 'Provide interactive coding exercises', 'programming education domain expertise', 'Encouraging communication style', 'Markdown output formatting']
    
    async def process_request(self, request: str, session_id: str) -> AgentResponse:
        """Process user request."""
        try:
            
            
            # Input validation
            
            
            # Process request through pipeline
            response = await self._process_pipeline(request, session_id)
            
            
            # Store in memory
            self.remember_conversation(request, "user")
            self.remember_conversation(response.message, "assistant")
            
            
            
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing request: {str(e)}")
            
            return AgentResponse(
                message=f"I encountered an error: {str(e)}",
                success=False
            )
    
    async def _process_pipeline(self, request: str, session_id: str) -> AgentResponse:
        """Main processing pipeline."""
        # Pipeline: 
        
        
        # Retrieve relevant context
        context = self.recall_context(request, limit=3)
        
        
        # Core processing logic
        response_text = await self._generate_response(request, context)
        
        
        # Check for bias
        bias_check = self.check_bias(response_text)
        if bias_check["has_bias"]:
            logger.warning(f"Bias detected: {bias_check['bias_types']}")
            # Apply bias mitigation
            response_text = self._mitigate_bias(response_text, bias_check)
        
        
        
        # Apply emotional tone
        response_text = self.apply_emotional_tone(response_text, self.emotional_tone)
        
        
        # Format output
        formatted_response = self._format_output(response_text)
        
        return AgentResponse(
            message=formatted_response,
            success=True,
            data={
                "domain": self.domain,
                "tone": self.emotional_tone,
                
                "context_used": len(context),
                
                
            }
        )
    
    async def _generate_response(self, request: str, context: List[Dict[str, Any]]) -> str:
        """Generate response based on request and context."""
        # Domain-specific response generation
        prompt = f"""Domain: {self.domain}
Purpose: Help users learn programming through interactive code execution

User Request: {request}

Relevant Context: {context}


Generate a {self.emotional_tone} response that addresses the user's needs."""
        
        # In production, this would call the LLM
        # For now, return a placeholder that demonstrates the agent's configuration
        return f"As a programming education agent with encouraging tone, I'm here to help with Help users learn programming through interactive code execution. [Response would be generated here based on the request]"
    
    def _format_output(self, response: str) -> str:
        """Format output according to configured format."""
        
        # Default format
        return response
        
    
    
    # Module implementations
    
        def __init__(self):
            super().__init__()
            self.conversation_memory = []
            self.entity_memory = {}
            self.task_memory = {}
        
        def remember_conversation(self, message: str, role: str = "user"):
            """Store conversation in memory."""
            self.conversation_memory.append({
                "timestamp": datetime.now().isoformat(),
                "role": role,
                "message": message
            })
            
            # Keep only last 100 messages
            if len(self.conversation_memory) > 100:
                self.conversation_memory = self.conversation_memory[-100:]
        
        def recall_context(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
            """Recall relevant context from memory."""
            # Simple keyword matching - can be enhanced with embeddings
            relevant = []
            keywords = query.lower().split()
            
            for memory in reversed(self.conversation_memory):
                if any(kw in memory["message"].lower() for kw in keywords):
                    relevant.append(memory)
                    if len(relevant) >= limit:
                        break
            
            return relevant
    
    
    