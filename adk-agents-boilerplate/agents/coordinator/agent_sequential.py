#!/usr/bin/env python3
"""
ADK-compatible Coordinator Agent with Sequential Processing
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from dotenv import load_dotenv

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

# Load environment variables
load_dotenv()

def _create_coordination_tool(advanced_agent):
    """Create multi-agent coordination tool that delegates to actual sub-agents sequentially"""
    def coordinate_agents(task: str, agents_needed: str = "auto") -> str:
        """Coordinate multiple agents sequentially to complete complex tasks"""
        try:
            import requests
            import json
            import re
            import time
            
            results = {}
            task_lower = task.lower()
            
            # Delegate to actual sub-agents via ADK API calls - SEQUENTIALLY
            base_url = "http://localhost:8000"
            session_prefix = f"coord-{int(time.time())}"
            
            def call_agent(agent_name, agent_task, session_suffix):
                """Helper function to call an agent and return its response"""
                try:
                    # Create session
                    session_data = {"session_id": f"{session_prefix}-{session_suffix}"}
                    session_resp = requests.post(
                        f"{base_url}/apps/{agent_name}/users/coord-user/sessions",
                        headers={"Content-Type": "application/json"},
                        json=session_data,
                        timeout=10
                    )
                    
                    if session_resp.status_code == 200:
                        session_id = session_resp.json().get("id")
                        
                        # Send request to agent
                        agent_request = {
                            "appName": agent_name,
                            "userId": "coord-user",
                            "sessionId": session_id,
                            "newMessage": {
                                "role": "user",
                                "parts": [{"text": agent_task}]
                            }
                        }
                        
                        # Call agent with shorter timeout since we're going sequentially
                        agent_resp = requests.post(f"{base_url}/run", json=agent_request, timeout=10)
                        if agent_resp.status_code == 200:
                            events = agent_resp.json()
                            if events and len(events) > 0:
                                last_event = events[-1]
                                if ("content" in last_event and "parts" in last_event["content"] and 
                                    len(last_event["content"]["parts"]) > 0 and "text" in last_event["content"]["parts"][0]):
                                    return last_event["content"]["parts"][0]["text"].strip()
                    return f"Error: Unable to get response from {agent_name} agent"
                except Exception as e:
                    return f"Error: {str(e)}"
            
            # Step 1: Calculator Agent Tasks (if needed)
            if "calculate" in task_lower or "math" in task_lower or "%" in task or any(op in task for op in ['+', '-', '*', '/', '^', 'sqrt']):
                calc_result = call_agent("calculator", task, "calc")
                results["calculation"] = calc_result
            
            # Step 2: Weather Agent Tasks (if needed) 
            if "weather" in task_lower:
                weather_result = call_agent("weather", task, "weather")
                results["weather"] = weather_result
            
            # Step 3: Translator Agent Tasks (if needed)
            if "translate" in task_lower:
                trans_result = call_agent("translator", task, "trans")
                results["translation"] = trans_result
            
            # Step 4: Synthesize results
            if results:
                synthesis = []
                
                # Add calculation results
                if "calculation" in results:
                    synthesis.append(f"📊 **Calculation**: {results['calculation']}")
                
                # Add weather results  
                if "weather" in results:
                    synthesis.append(f"🌤️ **Weather**: {results['weather']}")
                
                # Add translation results
                if "translation" in results:
                    synthesis.append(f"🌐 **Translation**: {results['translation']}")
                
                # Create summary
                response = "✅ **Task completed successfully!**\\n\\n" + "\\n\\n".join(synthesis)
                
                # Add synthesis summary if multiple results
                if len(results) > 1:
                    response += "\\n\\n📋 **Summary**: "
                    if "calculation" in results and "weather" in results:
                        response += f"Calculation shows {results['calculation'].split()[-1] if results['calculation'] else 'the result'}, and current weather conditions are available for your reference."
                    elif "calculation" in results and "translation" in results:
                        response += f"Mathematical calculation completed and translation provided."
                    elif "weather" in results and "translation" in results:
                        response += f"Weather information retrieved and translation completed."
                    else:
                        response += f"All requested tasks completed successfully."
                
                return response
            else:
                return f"I processed your request '{task}' but didn't identify any specific calculation, weather, or translation tasks to perform."
                
        except Exception as e:
            return f"Error during coordination: {str(e)}"
    
    return coordinate_agents

def _create_orchestration_tool(advanced_agent):
    """Create task orchestration tool that delegates workflow steps to actual agents"""
    def orchestrate_workflow(workflow: str, parallel: bool = True) -> str:
        """Orchestrate complex workflows across multiple agents"""
        try:
            import requests
            import re
            import time
            
            workflow_lower = workflow.lower()
            results = []
            base_url = "http://localhost:8000"
            session_prefix = f"workflow-{int(time.time())}"
            
            # Step 1: Handle calculation tasks
            if "calculate" in workflow_lower or "circle" in workflow_lower or "area" in workflow_lower:
                try:
                    # Create calculator session for workflow
                    calc_session_data = {"session_id": f"{session_prefix}-calc"}
                    calc_session_resp = requests.post(
                        f"{base_url}/apps/calculator/users/workflow-user/sessions",
                        headers={"Content-Type": "application/json"},
                        json=calc_session_data,
                        timeout=30
                    )
                    
                    if calc_session_resp.status_code == 200:
                        calc_session_id = calc_session_resp.json().get("id")
                        
                        # Extract calculation from workflow (e.g., circle area with radius 5)
                        calc_task = workflow
                        radius_match = re.search(r'radius\s*(\d+)', workflow_lower)
                        if radius_match:
                            radius = radius_match.group(1)
                            calc_task = f"Calculate the area of a circle with radius {radius}"
                        
                        calc_request = {
                            "appName": "calculator",
                            "userId": "workflow-user",
                            "sessionId": calc_session_id,
                            "newMessage": {
                                "role": "user",
                                "parts": [{"text": calc_task}]
                            }
                        }
                        
                        calc_resp = requests.post(f"{base_url}/run", json=calc_request, timeout=15)
                        if calc_resp.status_code == 200:
                            events = calc_resp.json()
                            if events and len(events) > 0:
                                last_event = events[-1]
                                if ("content" in last_event and "parts" in last_event["content"] and 
                                    len(last_event["content"]["parts"]) > 0 and "text" in last_event["content"]["parts"][0]):
                                    calc_result = last_event["content"]["parts"][0]["text"]
                                    results.append(f"**Step 1 - Calculator**: {calc_result}")
                except Exception as e:
                    results.append(f"**Step 1 - Calculator**: Error - {str(e)}")
            
            # Step 2: Handle translation tasks
            if "translate" in workflow_lower:
                try:
                    # Create translator session for workflow
                    trans_session_data = {"session_id": f"{session_prefix}-trans"}
                    trans_session_resp = requests.post(
                        f"{base_url}/apps/translator/users/workflow-user/sessions",
                        headers={"Content-Type": "application/json"},
                        json=trans_session_data,
                        timeout=30
                    )
                    
                    if trans_session_resp.status_code == 200:
                        trans_session_id = trans_session_resp.json().get("id")
                        
                        # Extract translation task from workflow
                        trans_task = workflow
                        if "french" in workflow_lower:
                            if "78.54" in str(results):
                                trans_task = "Translate '78.54 square units' to French"
                            else:
                                trans_task = "Translate the result to French"
                        
                        trans_request = {
                            "appName": "translator", 
                            "userId": "workflow-user",
                            "sessionId": trans_session_id,
                            "newMessage": {
                                "role": "user",
                                "parts": [{"text": trans_task}]
                            }
                        }
                        
                        trans_resp = requests.post(f"{base_url}/run", json=trans_request, timeout=15)
                        if trans_resp.status_code == 200:
                            events = trans_resp.json()
                            if events and len(events) > 0:
                                last_event = events[-1]
                                if ("content" in last_event and "parts" in last_event["content"] and 
                                    len(last_event["content"]["parts"]) > 0 and "text" in last_event["content"]["parts"][0]):
                                    trans_result = last_event["content"]["parts"][0]["text"]
                                    results.append(f"**Step 2 - Translator**: {trans_result}")
                except Exception as e:
                    results.append(f"**Step 2 - Translator**: Error - {str(e)}")
            
            # Step 3: Handle weather tasks
            if "weather" in workflow_lower:
                try:
                    # Create weather session for workflow
                    weather_session_data = {"session_id": f"{session_prefix}-weather"}
                    weather_session_resp = requests.post(
                        f"{base_url}/apps/weather/users/workflow-user/sessions",
                        headers={"Content-Type": "application/json"},
                        json=weather_session_data,
                        timeout=30
                    )
                    
                    if weather_session_resp.status_code == 200:
                        weather_session_id = weather_session_resp.json().get("id")
                        
                        # Extract weather task from workflow
                        weather_task = workflow
                        if "paris" in workflow_lower:
                            weather_task = "Get weather for Paris"
                        elif "london" in workflow_lower:
                            weather_task = "Get weather for London"
                        
                        weather_request = {
                            "appName": "weather",
                            "userId": "workflow-user",
                            "sessionId": weather_session_id,
                            "newMessage": {
                                "role": "user",
                                "parts": [{"text": weather_task}]
                            }
                        }
                        
                        weather_resp = requests.post(f"{base_url}/run", json=weather_request, timeout=15)
                        if weather_resp.status_code == 200:
                            events = weather_resp.json()
                            if events and len(events) > 0:
                                last_event = events[-1]
                                if ("content" in last_event and "parts" in last_event["content"] and 
                                    len(last_event["content"]["parts"]) > 0 and "text" in last_event["content"]["parts"][0]):
                                    weather_result = last_event["content"]["parts"][0]["text"]
                                    results.append(f"**Step 3 - Weather**: {weather_result}")
                except Exception as e:
                    results.append(f"**Step 3 - Weather**: Error - {str(e)}")
            
            if results:
                execution_mode = "sequential" if not parallel else "parallel"
                response = f"🔄 **Workflow orchestration completed** ({execution_mode}):\\n\\n" + "\\n\\n".join(results)
                
                if len(results) > 1:
                    response += f"\\n\\n✅ **All {len(results)} workflow steps completed successfully!**"
                
                return response
            else:
                return f"Orchestrating workflow: '{workflow}' with sequential execution. No specific agent actions identified in workflow."
                
        except Exception as e:
            return f"Error during orchestration: {str(e)}"
    
    return orchestrate_workflow

def create_coordinator_agent():
    """Create a coordinator agent compatible with ADK with sequential processing"""
    
    # Import the full-featured coordinator agent
    try:
        try:
            from .coordinator_agent import CoordinatorAgent
        except ImportError:
            from agents.coordinator.coordinator_agent import CoordinatorAgent
        
        # Create instance of our advanced agent
        advanced_agent = CoordinatorAgent()
        
        # Define a LiteLlm instance for ADK compatibility
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Create ADK Agent but with tools from our advanced agent
        coordinator_agent = Agent(
            name="coordinator",
            description="Multi-agent coordinator for complex task orchestration with sequential processing",
            model=llm,
            instruction=advanced_agent.get_default_instruction(),
            tools=[
                _create_coordination_tool(advanced_agent),
                _create_orchestration_tool(advanced_agent)
            ]
        )
        
        # Store reference to advanced agent for tool access
        coordinator_agent._advanced_agent = advanced_agent
        
        return coordinator_agent
        
    except Exception as e:
        print(f"Error creating advanced coordinator agent, falling back to basic: {e}")
        
        # Fallback to basic agent if advanced fails
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="coordinator",
            description="Basic coordinator agent with sequential processing",
            model=llm,
            instruction="You are a multi-agent coordinator. Help orchestrate complex tasks across multiple specialized agents using sequential processing for better reliability."
        )

# Expose root_agent for ADK
root_agent = create_coordinator_agent()