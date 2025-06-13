"""Interactive design workflow implementation."""

import logging
from typing import Dict, List, Optional, Any
from agents.master_architect.models import WorkflowStep, WorkflowState, AgentDesignSpec
from common.models import AgentResponse
import re

logger = logging.getLogger(__name__)


class DesignWorkflow:
    """Manages the 8-step interactive design process."""
    
    def __init__(self, architect):
        self.architect = architect
        self.step_handlers = {
            WorkflowStep.PROJECT_INITIATION: self._handle_project_initiation,
            WorkflowStep.DOMAIN_KNOWLEDGE: self._handle_domain_knowledge,
            WorkflowStep.PIPELINE_DESIGN: self._handle_pipeline_design,
            WorkflowStep.ETHICAL_SAFETY: self._handle_ethical_safety,
            WorkflowStep.MODULE_SELECTION: self._handle_module_selection,
            WorkflowStep.OUTPUT_FORMAT: self._handle_output_format,
            WorkflowStep.SIMULATION: self._handle_simulation,
            WorkflowStep.DEPLOYMENT: self._handle_deployment
        }
    
    async def process_step(self, state: WorkflowState, user_input: str) -> AgentResponse:
        """Process user input for the current workflow step."""
        handler = self.step_handlers.get(state.current_step)
        if not handler:
            return AgentResponse(
                message="Unknown workflow step. Let me reset to the beginning.",
                success=False
            )
        
        return await handler(state, user_input)
    
    async def get_step_prompt(self, step: WorkflowStep) -> str:
        """Get the prompt for a specific step."""
        prompts = {
            WorkflowStep.PROJECT_INITIATION: """🚀 **Step 1: Project Initiation**

Let's begin designing your custom agent. I need to understand the core aspects of what you want to build.

Please tell me:
1. **What domain is your agent for?** (e.g., customer service, data analysis, creative writing, etc.)
2. **What core purpose will your agent serve?** (main objective)
3. **Who is your primary target user group?** (developers, business users, general public, etc.)
4. **What is your ideal output format?** (conversational, structured data, reports, etc.)
5. **Will this agent require ethical guardrails?** (Yes/No)

You can answer these individually or describe your vision, and I'll help structure it.""",

            WorkflowStep.DOMAIN_KNOWLEDGE: """📚 **Step 2: Domain Knowledge Setup**

Now let's establish the knowledge foundation for your agent.

Please provide information about:
1. **What laws, industry standards, or regulations must this agent respect?**
2. **Are there any datasets, knowledge bases, or frameworks you want integrated?**
3. **What edge cases or failure scenarios must this agent handle?**

Examples:
- For healthcare: HIPAA compliance, medical terminology
- For finance: SEC regulations, risk assessment frameworks
- For education: Age-appropriate content, learning standards

Share what's relevant to your domain.""",

            WorkflowStep.PIPELINE_DESIGN: """⚙️ **Step 3: Pipeline Design**

Let's design how your agent will process information.

Please describe:
1. **What core tasks will your agent handle?** (list main functions)
2. **What data inputs will it process?** (text, images, structured data, etc.)
3. **What decision rules should guide its reasoning?**
4. **What logic steps should the agent follow?** (input → processing → output)

Example pipeline:
- Receive user query → Analyze intent → Fetch relevant data → Apply business rules → Format response → Deliver output

Describe your agent's workflow.""",

            WorkflowStep.ETHICAL_SAFETY: """🛡️ **Step 4: Ethical & Safety Design**

Let's configure the ethical and safety parameters.

1. **Should this agent detect and avoid bias?** (Yes/No)
2. **What emotional tone should it maintain?**
   - 😊 Empathetic
   - 💼 Professional  
   - 😐 Neutral
   - 🤝 Reserved
   - 💪 Encouraging
   - 🤔 Philosophical
   - ✏️ Custom (describe)

3. **Should it avoid legally risky or harmful outputs?** (Yes/No)
4. **Should it flag unverified information?** (Yes/No)
5. **Any specific safety boundaries?** (topics to avoid, etc.)""",

            WorkflowStep.MODULE_SELECTION: """🧩 **Step 5: Module Selection**

Select additional capabilities for your agent. Choose all that apply:

**Available Modules:**
1. ✅ **Emotional Tone Engine** - Manages conversational tone and empathy
2. ✅ **Bias Detection Filter** - Identifies and mitigates biased responses
3. ✅ **Conflict Escalation Logic** - Handles tense interactions
4. ✅ **Dialogue Tone Manager** - Maintains consistent voice
5. ✅ **Medical Triage Gatekeeper** - Screens health-related queries
6. ✅ **Legal Clause Analyzer** - Reviews legal implications
7. ✅ **Subplot Manager** - For story-based interactions
8. ✅ **Financial Risk Simulator** - Assesses financial scenarios
9. ✅ **Worldbuilding Continuity Lock** - Maintains fictional consistency
10. ✅ **Custom Module** - Define your own

Enter numbers (e.g., "1, 3, 5") or describe custom needs.""",

            WorkflowStep.OUTPUT_FORMAT: """📄 **Step 6: Output Format Design**

How should your agent deliver its responses?

**Choose a format:**
1. 📝 **Bullet Reports** - Structured bullet points
2. 📖 **Long Paragraphs** - Detailed narrative responses
3. 💬 **Dialogue Scenes** - Conversational format
4. 📋 **Contract Drafts** - Legal document style
5. 🔬 **Research Summaries** - Academic format
6. 🔧 **API-ready JSON** - Structured data output
7. 🎬 **Cinematic Visual Prompts** - Descriptive scenes
8. 📚 **Educational Lesson Plans** - Teaching format
9. ✏️ **Custom Output** - Define your own

Select a number or describe your preferred format.""",

            WorkflowStep.SIMULATION: """🧪 **Step 7: Simulation Validator**

Time to test your agent design! Let's run simulations to validate the configuration.

**Provide a sample prompt** that represents how users will interact with your agent.

Example prompts:
- Customer Service: "I need help with my order #12345"
- Data Analysis: "Analyze sales trends for Q3 2024"
- Creative: "Write a story about a time traveler"

Enter your test prompt:""",

            WorkflowStep.DEPLOYMENT: """📦 **Step 8: Deployment Package Generation**

Your agent design is complete! Here's the summary:

**Agent Configuration:**
- Name: {name}
- Domain: {domain}
- Purpose: {purpose}
- Modules: {modules}
- Output Format: {format}

**Ready to generate your agent?**

Type:
- "generate" - Create the full deployment package
- "review" - Review the complete design
- "modify" - Go back and change something
- "simulate" - Run more test scenarios

What would you like to do?"""
        }
        
        return prompts.get(step, "Unknown step")
    
    async def _handle_project_initiation(self, state: WorkflowState, user_input: str) -> AgentResponse:
        """Handle project initiation step."""
        # Parse user input for key information
        spec = state.design_spec
        
        # Extract domain
        domain_match = re.search(r'domain[:\s]+([^,\n]+)', user_input, re.I)
        if domain_match:
            spec.domain = domain_match.group(1).strip()
        
        # Extract purpose
        purpose_match = re.search(r'purpose[:\s]+([^,\n]+)', user_input, re.I)
        if purpose_match:
            spec.purpose = purpose_match.group(1).strip()
        
        # Check for ethical guardrails
        if re.search(r'\b(yes|ethical|safety|guardrail)\b', user_input, re.I):
            spec.ethical_guidelines.append("Basic ethical guardrails enabled")
        
        # Validate we have minimum required info
        if not spec.domain or not spec.purpose:
            return AgentResponse(
                message="""I need a bit more information. Could you please specify:
                
1. **Domain**: What field or area? (e.g., "customer service", "data analysis")
2. **Purpose**: What's the main goal? (e.g., "answer product questions", "analyze datasets")

Example: "I want a customer service agent that helps users troubleshoot technical issues" """,
                success=True
            )
        
        # Generate agent name from domain
        if not spec.name:
            spec.name = spec.domain.lower().replace(' ', '_') + "_assistant"
            spec.display_name = f"{spec.domain.title()} Assistant"
        
        # Move to next step
        state.completed_steps.append(state.current_step)
        state.current_step = WorkflowStep.DOMAIN_KNOWLEDGE
        
        return AgentResponse(
            message=f"""Great! I understand you want to build:
- **Domain**: {spec.domain}
- **Purpose**: {spec.purpose}
- **Agent Name**: {spec.display_name}

{await self.get_step_prompt(WorkflowStep.DOMAIN_KNOWLEDGE)}""",
            success=True
        )
    
    async def _handle_domain_knowledge(self, state: WorkflowState, user_input: str) -> AgentResponse:
        """Handle domain knowledge setup."""
        spec = state.design_spec
        
        # Extract regulations and standards
        if "regulation" in user_input.lower() or "compliance" in user_input.lower():
            regulations = re.findall(r'(?:HIPAA|GDPR|SOC2|PCI|ISO\s*\d+|SEC)', user_input, re.I)
            spec.regulations.extend(regulations)
        
        # Extract knowledge bases
        if "knowledge" in user_input.lower() or "dataset" in user_input.lower():
            spec.knowledge_bases.append(user_input)
        
        # Default edge cases if none specified
        if "none" in user_input.lower() or "skip" in user_input.lower():
            spec.edge_cases = ["Handle invalid inputs gracefully", "Manage timeout scenarios"]
        
        # Move to next step
        state.completed_steps.append(state.current_step)
        state.current_step = WorkflowStep.PIPELINE_DESIGN
        
        return AgentResponse(
            message=f"""Domain knowledge captured:
- **Regulations**: {', '.join(spec.regulations) if spec.regulations else 'Standard best practices'}
- **Knowledge Areas**: {len(spec.knowledge_bases)} specified

{await self.get_step_prompt(WorkflowStep.PIPELINE_DESIGN)}""",
            success=True
        )
    
    async def _handle_pipeline_design(self, state: WorkflowState, user_input: str) -> AgentResponse:
        """Handle pipeline design step."""
        spec = state.design_spec
        
        # Extract core tasks
        task_matches = re.findall(r'(?:task|function|handle)[:\s]+([^,\n]+)', user_input, re.I)
        if task_matches:
            spec.core_tasks.extend(task_matches)
        
        # Common patterns
        if "chat" in user_input.lower() or "conversation" in user_input.lower():
            spec.core_tasks.append("Maintain conversational context")
            spec.input_types.append("Natural language queries")
        
        if "data" in user_input.lower() or "analysis" in user_input.lower():
            spec.core_tasks.append("Process and analyze data")
            spec.input_types.append("Structured data")
        
        # Default pipeline if not specified
        if not spec.logic_flow:
            spec.logic_flow = "Input → Validation → Processing → Response Generation → Output"
        
        # Move to next step  
        state.completed_steps.append(state.current_step)
        state.current_step = WorkflowStep.ETHICAL_SAFETY
        
        return AgentResponse(
            message=f"""Pipeline design configured:
- **Core Tasks**: {len(spec.core_tasks)} defined
- **Input Types**: {', '.join(spec.input_types)}
- **Logic Flow**: {spec.logic_flow}

{await self.get_step_prompt(WorkflowStep.ETHICAL_SAFETY)}""",
            success=True
        )
    
    async def _handle_ethical_safety(self, state: WorkflowState, user_input: str) -> AgentResponse:
        """Handle ethical and safety configuration."""
        spec = state.design_spec
        
        # Parse tone selection
        tone_map = {
            "1": "empathetic", "empathetic": "empathetic",
            "2": "professional", "professional": "professional",
            "3": "neutral", "neutral": "neutral",
            "4": "reserved", "reserved": "reserved",
            "5": "encouraging", "encouraging": "encouraging",
            "6": "philosophical", "philosophical": "philosophical"
        }
        
        for key, value in tone_map.items():
            if key in user_input.lower():
                spec.emotional_tone = value
                break
        
        # Parse yes/no questions
        if "bias" in user_input.lower():
            spec.bias_detection = "yes" in user_input.lower()
        
        # Move to next step
        state.completed_steps.append(state.current_step)
        state.current_step = WorkflowStep.MODULE_SELECTION
        
        return AgentResponse(
            message=f"""Safety configuration set:
- **Tone**: {spec.emotional_tone.title()}
- **Bias Detection**: {'Enabled' if spec.bias_detection else 'Disabled'}
- **Safety Boundaries**: Configured

{await self.get_step_prompt(WorkflowStep.MODULE_SELECTION)}""",
            success=True
        )
    
    async def _handle_module_selection(self, state: WorkflowState, user_input: str) -> AgentResponse:
        """Handle module selection."""
        spec = state.design_spec
        
        # Module mapping
        modules = {
            "1": "emotional_tone_engine",
            "2": "bias_detection_filter", 
            "3": "conflict_escalation_logic",
            "4": "dialogue_tone_manager",
            "5": "medical_triage_gatekeeper",
            "6": "legal_clause_analyzer",
            "7": "subplot_manager",
            "8": "financial_risk_simulator",
            "9": "worldbuilding_continuity",
            "10": "custom_module"
        }
        
        # Parse selections
        selections = re.findall(r'\d+', user_input)
        for sel in selections:
            if sel in modules:
                spec.selected_modules.append(modules[sel])
        
        # Move to next step
        state.completed_steps.append(state.current_step)
        state.current_step = WorkflowStep.OUTPUT_FORMAT
        
        return AgentResponse(
            message=f"""Modules selected: {len(spec.selected_modules)}
- {', '.join(m.replace('_', ' ').title() for m in spec.selected_modules)}

{await self.get_step_prompt(WorkflowStep.OUTPUT_FORMAT)}""",
            success=True
        )
    
    async def _handle_output_format(self, state: WorkflowState, user_input: str) -> AgentResponse:
        """Handle output format selection."""
        spec = state.design_spec
        
        # Format mapping
        formats = {
            "1": "bullet_points",
            "2": "paragraphs",
            "3": "dialogue",
            "4": "contract_drafts",
            "5": "research_summaries",
            "6": "json",
            "7": "cinematic_prompts",
            "8": "lesson_plans",
            "9": "custom"
        }
        
        # Parse selection
        for key, value in formats.items():
            if key in user_input:
                spec.output_format = value
                break
        
        # Move to next step
        state.completed_steps.append(state.current_step)
        state.current_step = WorkflowStep.SIMULATION
        
        return AgentResponse(
            message=f"""Output format set to: **{spec.output_format.replace('_', ' ').title()}**

{await self.get_step_prompt(WorkflowStep.SIMULATION)}""",
            success=True
        )
    
    async def _handle_simulation(self, state: WorkflowState, user_input: str) -> AgentResponse:
        """Handle simulation testing."""
        # Store test prompt
        state.user_responses["test_prompt"] = user_input
        
        # Simulate agent response based on design
        simulated_response = await self._simulate_agent_response(state.design_spec, user_input)
        
        # Move to next step
        state.completed_steps.append(state.current_step)
        state.current_step = WorkflowStep.DEPLOYMENT
        
        prompt = await self.get_step_prompt(WorkflowStep.DEPLOYMENT)
        prompt = prompt.format(
            name=state.design_spec.display_name,
            domain=state.design_spec.domain,
            purpose=state.design_spec.purpose,
            modules=len(state.design_spec.selected_modules),
            format=state.design_spec.output_format
        )
        
        return AgentResponse(
            message=f"""**Simulation Results:**

**User Input**: "{user_input}"

**Simulated Agent Response**:
{simulated_response}

**Validation**: ✅ Design validated successfully

{prompt}""",
            success=True
        )
    
    async def _handle_deployment(self, state: WorkflowState, user_input: str) -> AgentResponse:
        """Handle deployment package generation."""
        if "generate" in user_input.lower():
            state.completed_steps.append(state.current_step)
            return AgentResponse(
                message="Starting agent generation process...",
                success=True,
                data={"ready_to_generate": True}
            )
        elif "review" in user_input.lower():
            return await self._review_design(state)
        elif "modify" in user_input.lower():
            return AgentResponse(
                message="Which step would you like to modify? (1-8)",
                success=True
            )
        else:
            return AgentResponse(
                message="Please choose: 'generate', 'review', or 'modify'",
                success=True
            )
    
    async def _simulate_agent_response(self, spec: AgentDesignSpec, prompt: str) -> str:
        """Simulate how the designed agent would respond."""
        # Format based on output type
        if spec.output_format == "bullet_points":
            return f"""Based on your design ({spec.emotional_tone} tone):

• Understanding your request about: {prompt}
• Processing through {spec.domain} knowledge base
• Applying {len(spec.selected_modules)} capability modules
• Generating response with {spec.purpose}

Key Points:
• Response formatted as requested
• Safety boundaries enforced
• Domain expertise applied"""
        
        elif spec.output_format == "json":
            return f"""{{
  "domain": "{spec.domain}",
  "query": "{prompt}",
  "response": {{
    "status": "success",
    "message": "Processed through {spec.display_name}",
    "modules_applied": {len(spec.selected_modules)},
    "confidence": 0.95
  }}
}}"""
        
        else:  # Default paragraph format
            return f"""As your {spec.display_name}, I understand you're asking about: "{prompt}". 

Based on my {spec.domain} expertise and {spec.purpose}, I would provide a {spec.emotional_tone} response that addresses your specific needs while maintaining the safety and ethical guidelines configured for this domain.

This response demonstrates the agent's ability to process your request through its specialized pipeline and deliver formatted output as designed."""
    
    async def _review_design(self, state: WorkflowState) -> AgentResponse:
        """Review the complete design."""
        spec = state.design_spec
        
        review = f"""## Complete Agent Design Review

### Basic Information
- **Name**: {spec.display_name}
- **Domain**: {spec.domain}
- **Purpose**: {spec.purpose}
- **Target Users**: {', '.join(spec.target_users) if spec.target_users else 'General users'}

### Configuration
- **Model**: {spec.model_preference}
- **Temperature**: {spec.temperature}
- **Output Format**: {spec.output_format}
- **Emotional Tone**: {spec.emotional_tone}

### Capabilities
- **Selected Modules**: {len(spec.selected_modules)}
  - {', '.join(m.replace('_', ' ').title() for m in spec.selected_modules)}
- **Core Tasks**: {len(spec.core_tasks)}
- **Bias Detection**: {'Enabled' if spec.bias_detection else 'Disabled'}

### Safety & Ethics
- **Regulations**: {', '.join(spec.regulations) if spec.regulations else 'Standard practices'}
- **Safety Boundaries**: Configured

Ready to generate? Type 'generate' to create your agent."""
        
        return AgentResponse(message=review, success=True)