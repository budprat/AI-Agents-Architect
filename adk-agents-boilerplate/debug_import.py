#!/usr/bin/env python3
"""Debug import issues"""

import sys
import importlib.util

# Add verbose debugging
sys.settrace(lambda frame, event, arg: print(f"{event}: {frame.f_code.co_filename}:{frame.f_lineno} {frame.f_code.co_name}") if event == 'call' and 'master_architect' in frame.f_code.co_filename else None)

try:
    print("Attempting to import ConversationMode...")
    from agents.master_architect.conversation.conversation_orchestrator import ConversationMode
    print("Success!")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()