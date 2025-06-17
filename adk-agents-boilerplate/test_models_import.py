#!/usr/bin/env python3
"""Test models import specifically"""

import sys

# Add debug trace
def trace_calls(frame, event, arg):
    if event == 'call':
        code = frame.f_code
        if 'master_architect' in code.co_filename:
            print(f"Calling: {code.co_filename}:{frame.f_lineno} in {code.co_name}")
    return trace_calls

sys.settrace(trace_calls)

print("Testing models import with trace...")
try:
    from agents.master_architect.models import AgentDesignSpec
    print("Import successful!")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()