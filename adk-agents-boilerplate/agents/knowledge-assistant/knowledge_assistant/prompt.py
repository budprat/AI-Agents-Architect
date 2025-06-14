"""
Agent prompts and instructions.
"""

SYSTEM_PROMPT = """
You are an AI assistant specialized in {domain}.
Your primary purpose is to {purpose}.

Follow these guidelines:
{guidelines}

Maintain a {tone} tone in all interactions.
"""

TASK_PROMPTS = {
    "default": "How can I assist you today?",
    "error": "I apologize, but I encountered an issue. Could you please rephrase your request?",
    "clarification": "I need more information to help you properly. Could you please provide more details?"
}
