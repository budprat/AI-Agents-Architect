"""Built-in capability modules for agents."""

from typing import List
from agents.master_architect.models import CapabilityModule


def get_builtin_modules() -> List[CapabilityModule]:
    """Get all built-in capability modules."""
    return [
        CapabilityModule(
            id="emotional_tone_engine",
            name="Emotional Tone Engine",
            description="Manages conversational tone and emotional intelligence",
            category="communication",
            implementation="""
    def apply_emotional_tone(self, response: str, tone: str = "professional") -> str:
        \"\"\"Apply emotional tone to responses.\"\"\"
        tone_prefixes = {
            "empathetic": "I understand how you feel. ",
            "encouraging": "You're doing great! ",
            "professional": "",
            "philosophical": "Let us consider... "
        }
        return tone_prefixes.get(tone, "") + response""",
            configuration={
                "imports": ["from typing import Dict, Optional"],
                "tone_options": ["empathetic", "professional", "neutral", "encouraging", "philosophical"]
            }
        ),
        
        CapabilityModule(
            id="bias_detection_filter",
            name="Bias Detection Filter",
            description="Identifies and mitigates biased responses",
            category="safety",
            implementation="""
    def check_bias(self, text: str) -> Dict[str, Any]:
        \"\"\"Check text for potential bias.\"\"\"
        bias_indicators = {
            "gender": ["he", "she", "man", "woman"],
            "age": ["old", "young", "elderly", "millennial"],
            "cultural": ["foreign", "exotic", "normal", "weird"]
        }
        
        found_biases = []
        for bias_type, words in bias_indicators.items():
            if any(word in text.lower() for word in words):
                found_biases.append(bias_type)
        
        return {
            "has_bias": len(found_biases) > 0,
            "bias_types": found_biases,
            "recommendation": "Consider rephrasing for neutrality" if found_biases else "No bias detected"
        }""",
            configuration={
                "imports": ["from typing import Dict, Any, List"],
                "bias_categories": ["gender", "age", "cultural", "socioeconomic"]
            }
        ),
        
        CapabilityModule(
            id="dialogue_tone_manager",
            name="Dialogue Tone Manager",
            description="Maintains consistent conversational voice",
            category="communication",
            implementation="""
    def manage_dialogue_tone(self, message: str, context: Dict[str, Any]) -> str:
        \"\"\"Ensure consistent tone throughout conversation.\"\"\"
        # Maintain tone consistency
        if context.get("formal_context", False):
            message = message.replace("hey", "hello")
            message = message.replace("yeah", "yes")
        
        # Add appropriate closings
        if context.get("closing_needed", False):
            closings = {
                "professional": "Best regards,",
                "friendly": "Take care!",
                "neutral": "Thank you."
            }
            tone = context.get("tone", "neutral")
            message += f"\\n\\n{closings.get(tone, closings['neutral'])}"
        
        return message""",
            configuration={
                "imports": ["from typing import Dict, Any"],
                "tone_styles": ["formal", "casual", "technical", "friendly"]
            }
        ),
        
        CapabilityModule(
            id="data_validation_module",
            name="Data Validation Module",
            description="Validates input and output data",
            category="data_processing",
            implementation="""
    def validate_data(self, data: Any, schema: Dict[str, Any]) -> Dict[str, Any]:
        \"\"\"Validate data against schema.\"\"\"
        errors = []
        
        # Type validation
        for field, expected_type in schema.get("types", {}).items():
            if field in data:
                if not isinstance(data[field], expected_type):
                    errors.append(f"{field} must be {expected_type.__name__}")
        
        # Required fields
        for required_field in schema.get("required", []):
            if required_field not in data:
                errors.append(f"{required_field} is required")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "data": data if not errors else None
        }""",
            configuration={
                "imports": ["from typing import Dict, Any, List"],
                "validation_types": ["type_check", "required_fields", "format_validation", "range_check"]
            }
        ),
        
        CapabilityModule(
            id="memory_module",
            name="Memory Module", 
            description="Provides long-term memory and context management",
            category="cognitive",
            implementation="""
    def __init__(self):
        super().__init__()
        self.conversation_memory = []
        self.entity_memory = {}
        self.task_memory = {}
    
    def remember_conversation(self, message: str, role: str = "user"):
        \"\"\"Store conversation in memory.\"\"\"
        self.conversation_memory.append({
            "timestamp": datetime.now().isoformat(),
            "role": role,
            "message": message
        })
        
        # Keep only last 100 messages
        if len(self.conversation_memory) > 100:
            self.conversation_memory = self.conversation_memory[-100:]
    
    def recall_context(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        \"\"\"Recall relevant context from memory.\"\"\"
        # Simple keyword matching - can be enhanced with embeddings
        relevant = []
        keywords = query.lower().split()
        
        for memory in reversed(self.conversation_memory):
            if any(kw in memory["message"].lower() for kw in keywords):
                relevant.append(memory)
                if len(relevant) >= limit:
                    break
        
        return relevant""",
            configuration={
                "imports": ["from datetime import datetime", "from typing import Dict, Any, List"],
                "memory_types": ["conversation", "entity", "task", "knowledge"]
            }
        ),
        
        CapabilityModule(
            id="analytics_module",
            name="Analytics Module",
            description="Tracks usage patterns and performance metrics",
            category="monitoring",
            implementation="""
    def __init__(self):
        super().__init__()
        self.metrics = {
            "total_requests": 0,
            "response_times": [],
            "error_count": 0,
            "user_satisfaction": []
        }
    
    def track_request(self, request_type: str, duration: float, success: bool = True):
        \"\"\"Track request metrics.\"\"\"
        self.metrics["total_requests"] += 1
        self.metrics["response_times"].append(duration)
        
        if not success:
            self.metrics["error_count"] += 1
    
    def get_analytics_summary(self) -> Dict[str, Any]:
        \"\"\"Get analytics summary.\"\"\"
        avg_response_time = sum(self.metrics["response_times"]) / len(self.metrics["response_times"]) if self.metrics["response_times"] else 0
        
        return {
            "total_requests": self.metrics["total_requests"],
            "average_response_time": avg_response_time,
            "error_rate": self.metrics["error_count"] / self.metrics["total_requests"] if self.metrics["total_requests"] > 0 else 0,
            "performance_rating": "good" if avg_response_time < 1.0 else "needs_improvement"
        }""",
            configuration={
                "imports": ["from typing import Dict, Any, List", "import time"],
                "metrics": ["response_time", "error_rate", "user_satisfaction", "usage_patterns"]
            }
        ),
        
        CapabilityModule(
            id="security_module",
            name="Security Module",
            description="Handles authentication and data security",
            category="security",
            implementation="""
    def sanitize_input(self, user_input: str) -> str:
        \"\"\"Sanitize user input for security.\"\"\"
        # Remove potential script injections
        dangerous_patterns = ["<script", "javascript:", "onclick", "onerror"]
        sanitized = user_input
        
        for pattern in dangerous_patterns:
            sanitized = sanitized.replace(pattern, "")
        
        # Escape special characters
        sanitized = sanitized.replace("<", "&lt;").replace(">", "&gt;")
        
        return sanitized
    
    def check_permissions(self, user_id: str, action: str) -> bool:
        \"\"\"Check if user has permission for action.\"\"\"
        # Simplified permission check - extend as needed
        permissions = {
            "read": True,
            "write": user_id in self.authorized_users,
            "delete": user_id in self.admin_users
        }
        return permissions.get(action, False)""",
            configuration={
                "imports": ["from typing import Dict, List, Optional"],
                "security_features": ["input_sanitization", "permission_check", "rate_limiting", "encryption"]
            }
        ),
        
        CapabilityModule(
            id="workflow_orchestration",
            name="Workflow Orchestration Module",
            description="Manages multi-step workflows and process automation",
            category="automation",
            implementation="""
    def __init__(self):
        super().__init__()
        self.workflows = {}
        self.active_processes = {}
    
    async def execute_workflow(self, workflow_name: str, context: Dict[str, Any]) -> Dict[str, Any]:
        \"\"\"Execute a defined workflow.\"\"\"
        workflow = self.workflows.get(workflow_name)
        if not workflow:
            return {"error": f"Workflow {workflow_name} not found"}
        
        results = {}
        for step in workflow["steps"]:
            try:
                # Execute step
                step_result = await self._execute_step(step, context)
                results[step["name"]] = step_result
                
                # Update context for next step
                context.update(step_result.get("output", {}))
                
                # Check if should continue
                if not step_result.get("success", True):
                    break
                    
            except Exception as e:
                results[step["name"]] = {"error": str(e)}
                break
        
        return {
            "workflow": workflow_name,
            "completed": all(r.get("success", False) for r in results.values()),
            "results": results
        }""",
            configuration={
                "imports": ["from typing import Dict, Any, List", "import asyncio"],
                "workflow_types": ["sequential", "parallel", "conditional", "loop"]
            }
        )
    ]