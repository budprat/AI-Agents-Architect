#!/usr/bin/env python3
"""
Fix for MCP Schema Validation Issue

This script demonstrates the bug in Google ADK's schema conversion
and provides multiple solution approaches.
"""

import json
from typing import Dict, Any
from pathlib import Path

def demonstrate_bug():
    """Demonstrate the exact schema conversion bug"""
    print("=== DEMONSTRATING THE BUG ===")
    
    # This is the problematic schema pattern from Notion MCP server
    problematic_schema = {
        "$defs": {"type": "object"},  # This causes the issue
        "type": "object",
        "properties": {
            "query": {"type": "string"},
            "page_size": {"type": "integer"}
        },
        "required": ["query"]
    }
    
    print("Problematic schema:")
    print(json.dumps(problematic_schema, indent=2))
    
    try:
        # Try to import and use the buggy function
        import sys
        sys.path.append('/home/user/adk/adk-agents-boilerplate/agent_env/lib/python3.13/site-packages')
        from google.adk.tools.openapi_tool.openapi_spec_parser.rest_api_tool import to_gemini_schema
        
        result = to_gemini_schema(problematic_schema)
        print("Conversion successful:", result)
    except Exception as e:
        print(f"ERROR: {e}")
        print("This confirms the bug exists")

def fixed_to_gemini_schema(schema_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Fixed version of the to_gemini_schema function
    
    The original bug is in how it handles $defs recursively.
    """
    from google.adk.tools.openapi_tool.openapi_spec_parser.rest_api_tool import (
        _convert_to_snake_case, Schema, Type
    )
    
    if not isinstance(schema_dict, dict):
        return schema_dict
    
    pydantic_schema_data = {}
    
    for key, value in schema_dict.items():
        snake_case_key = _convert_to_snake_case(key)
        
        # FIXED: Special handling for $defs
        if snake_case_key == "defs":
            if isinstance(value, dict):
                if "type" in value and len(value) == 1:
                    # Skip simple type-only $defs that don't define reusable schemas
                    print(f"Skipping simple $defs: {value}")
                    continue
                else:
                    # Convert each definition properly
                    pydantic_schema_data[snake_case_key] = {
                        k: fixed_to_gemini_schema(v) for k, v in value.items()
                    }
            continue
            
        elif snake_case_key == "type":
            if value == "string":
                pydantic_schema_data[snake_case_key] = Type.STRING
            elif value == "integer":
                pydantic_schema_data[snake_case_key] = Type.INTEGER
            elif value == "number":
                pydantic_schema_data[snake_case_key] = Type.NUMBER
            elif value == "boolean":
                pydantic_schema_data[snake_case_key] = Type.BOOLEAN
            elif value == "array":
                pydantic_schema_data[snake_case_key] = Type.ARRAY
            elif value == "object":
                pydantic_schema_data[snake_case_key] = Type.OBJECT
            else:
                pydantic_schema_data[snake_case_key] = Type.STRING
                
        elif isinstance(value, dict) and snake_case_key not in ("properties"):
            pydantic_schema_data[snake_case_key] = fixed_to_gemini_schema(value)
        elif isinstance(value, dict) and snake_case_key == "properties":
            pydantic_schema_data[snake_case_key] = {
                k: fixed_to_gemini_schema(v) for k, v in value.items()
            }
        elif isinstance(value, list):
            pydantic_schema_data[snake_case_key] = [
                fixed_to_gemini_schema(item) if isinstance(item, dict) else item
                for item in value
            ]
        else:
            pydantic_schema_data[snake_case_key] = value
    
    try:
        return Schema(**pydantic_schema_data)
    except Exception as e:
        print(f"Schema creation failed: {e}")
        print(f"Data: {pydantic_schema_data}")
        raise

def test_fix():
    """Test the fixed schema conversion"""
    print("\n=== TESTING THE FIX ===")
    
    problematic_schema = {
        "$defs": {"type": "object"},
        "type": "object", 
        "properties": {
            "query": {"type": "string"},
            "page_size": {"type": "integer"}
        },
        "required": ["query"]
    }
    
    try:
        result = fixed_to_gemini_schema(problematic_schema)
        print("✅ Fixed conversion successful!")
        print(f"Result type: {type(result)}")
        print(f"Result: {result}")
        return True
    except Exception as e:
        print(f"❌ Fix failed: {e}")
        return False

def preprocess_notion_schema(schema_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Alternative approach: Preprocess schemas to remove problematic patterns
    """
    if isinstance(schema_dict, dict):
        cleaned = schema_dict.copy()
        
        # Remove simple $defs that only contain type info
        if "$defs" in cleaned:
            defs = cleaned["$defs"]
            if isinstance(defs, dict) and "type" in defs and len(defs) == 1:
                print(f"Removing problematic $defs: {defs}")
                del cleaned["$defs"]
        
        # Recursively clean nested objects
        for key, value in cleaned.items():
            if isinstance(value, dict):
                cleaned[key] = preprocess_notion_schema(value)
            elif isinstance(value, list):
                cleaned[key] = [preprocess_notion_schema(item) if isinstance(item, dict) else item for item in value]
        
        return cleaned
    
    return schema_dict

def test_preprocessing():
    """Test the preprocessing approach"""
    print("\n=== TESTING PREPROCESSING APPROACH ===")
    
    problematic_schema = {
        "$defs": {"type": "object"},
        "type": "object",
        "properties": {
            "query": {"type": "string"},
            "page_size": {"type": "integer"}
        },
        "required": ["query"]
    }
    
    print("Original schema:")
    print(json.dumps(problematic_schema, indent=2))
    
    cleaned_schema = preprocess_notion_schema(problematic_schema)
    print("\nCleaned schema:")
    print(json.dumps(cleaned_schema, indent=2))
    
    try:
        import sys
        sys.path.append('/home/user/adk/adk-agents-boilerplate/agent_env/lib/python3.13/site-packages')
        from google.adk.tools.openapi_tool.openapi_spec_parser.rest_api_tool import to_gemini_schema
        
        result = to_gemini_schema(cleaned_schema)
        print("✅ Preprocessing approach successful!")
        return True
    except Exception as e:
        print(f"❌ Preprocessing failed: {e}")
        return False

if __name__ == "__main__":
    print("MCP Schema Validation Issue - Fix Demonstration")
    print("=" * 60)
    
    # Demonstrate the bug
    demonstrate_bug()
    
    # Test the fix
    fix_works = test_fix()
    
    # Test preprocessing approach
    preprocessing_works = test_preprocessing()
    
    print("\n=== SUMMARY ===")
    print(f"Fixed schema conversion: {'✅ WORKS' if fix_works else '❌ FAILED'}")
    print(f"Preprocessing approach: {'✅ WORKS' if preprocessing_works else '❌ FAILED'}")
    
    if fix_works or preprocessing_works:
        print("\n✅ We have working solutions to fix the MCP schema issue!")
    else:
        print("\n❌ No solutions worked - more investigation needed.")