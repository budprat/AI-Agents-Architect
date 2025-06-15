"""Architecture Diagram Generator for Master Architect V2.0"""

from typing import Dict, List, Any, Optional, Tuple
import logging
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class DiagramGenerator:
    """
    Generates visual architecture diagrams for agent designs.
    Supports multiple output formats and diagram types.
    """
    
    def __init__(self):
        self.diagram_types = ["workflow", "architecture", "module", "deployment"]
        self.output_formats = ["mermaid", "ascii", "plantuml", "graphviz"]
    
    def generate_diagram(self, 
                        design_spec: Dict[str, Any],
                        diagram_type: str = "architecture",
                        output_format: str = "mermaid") -> str:
        """
        Generate a diagram based on the agent design specification.
        
        Args:
            design_spec: Agent design specification
            diagram_type: Type of diagram to generate
            output_format: Output format for the diagram
            
        Returns:
            Diagram string in the requested format
        """
        if diagram_type not in self.diagram_types:
            raise ValueError(f"Unknown diagram type: {diagram_type}")
        
        if output_format not in self.output_formats:
            raise ValueError(f"Unknown output format: {output_format}")
        
        # Route to appropriate generator
        if diagram_type == "workflow":
            return self._generate_workflow_diagram(design_spec, output_format)
        elif diagram_type == "architecture":
            return self._generate_architecture_diagram(design_spec, output_format)
        elif diagram_type == "module":
            return self._generate_module_diagram(design_spec, output_format)
        elif diagram_type == "deployment":
            return self._generate_deployment_diagram(design_spec, output_format)
    
    def _generate_workflow_diagram(self, 
                                 design_spec: Dict[str, Any],
                                 output_format: str) -> str:
        """Generate workflow diagram showing the 8-phase process."""
        if output_format == "mermaid":
            return self._workflow_mermaid(design_spec)
        elif output_format == "ascii":
            return self._workflow_ascii(design_spec)
        else:
            return f"// {output_format} workflow diagram not implemented yet"
    
    def _workflow_mermaid(self, design_spec: Dict[str, Any]) -> str:
        """Generate Mermaid workflow diagram."""
        completed_phases = design_spec.get("phase_status", {})
        current_phase = design_spec.get("current_phase", "initiation")
        
        mermaid = """graph TD
    Start([Start]) --> Init[1. Project Initiation]
    Init --> Domain[2. Domain Knowledge Setup]
    Domain --> Pipeline[3. Pipeline Design]
    Pipeline --> Ethics[4. Ethical & Safety]
    Ethics --> Modules[5. Module Selection]
    Modules --> Output[6. Output Design]
    Output --> Sim[7. Simulation]
    Sim --> Deploy[8. Deployment]
    Deploy --> End([End])
    
    %% Add review checkpoints
    Init -.->|Review| RC1{User Approval}
    Domain -.->|Review| RC2{User Approval}
    Pipeline -.->|Review| RC3{User Approval}
    Ethics -.->|Review| RC4{User Approval}
    Modules -.->|Review| RC5{User Approval}
    Output -.->|Review| RC6{User Approval}
    Sim -.->|Review| RC7{User Approval}
    
    %% Style completed phases
"""
        
        # Add styling for completed phases
        phase_map = {
            "initiation": "Init",
            "domain_setup": "Domain",
            "pipeline_design": "Pipeline",
            "ethics_safety": "Ethics",
            "module_selection": "Modules",
            "output_design": "Output",
            "simulation": "Sim",
            "deployment": "Deploy"
        }
        
        for phase, status in completed_phases.items():
            if status == "complete" and phase in phase_map:
                mermaid += f"    class {phase_map[phase]} completed\n"
        
        # Highlight current phase
        if current_phase in phase_map:
            mermaid += f"    class {phase_map[current_phase]} current\n"
        
        # Add CSS classes
        mermaid += """
    classDef completed fill:#90EE90,stroke:#228B22,stroke-width:3px
    classDef current fill:#FFD700,stroke:#FF8C00,stroke-width:4px
    classDef review fill:#E6E6FA,stroke:#9370DB,stroke-width:2px
    
    class RC1,RC2,RC3,RC4,RC5,RC6,RC7 review"""
        
        return mermaid
    
    def _workflow_ascii(self, design_spec: Dict[str, Any]) -> str:
        """Generate ASCII workflow diagram."""
        phases = [
            "1. Initiation",
            "2. Domain Setup",
            "3. Pipeline Design",
            "4. Ethics & Safety",
            "5. Module Selection",
            "6. Output Design",
            "7. Simulation",
            "8. Deployment"
        ]
        
        completed = design_spec.get("phase_status", {})
        current = design_spec.get("current_phase", "")
        
        ascii_art = "Master Architect V2.0 Workflow\n"
        ascii_art += "=" * 50 + "\n\n"
        
        for i, phase in enumerate(phases):
            phase_key = phase.split(". ")[1].lower().replace(" ", "_").replace("&", "")
            
            # Determine status symbol
            if completed.get(phase_key) == "complete":
                symbol = "✅"
            elif phase_key == current:
                symbol = "🔄"
            else:
                symbol = "⭕"
            
            # Draw the phase
            ascii_art += f"{symbol} {phase}\n"
            
            # Add connector
            if i < len(phases) - 1:
                ascii_art += "    |\n"
                ascii_art += "    v\n"
        
        ascii_art += "\n✅ = Complete  🔄 = In Progress  ⭕ = Pending"
        
        return ascii_art
    
    def _generate_architecture_diagram(self,
                                     design_spec: Dict[str, Any],
                                     output_format: str) -> str:
        """Generate system architecture diagram."""
        if output_format == "mermaid":
            return self._architecture_mermaid(design_spec)
        elif output_format == "ascii":
            return self._architecture_ascii(design_spec)
        else:
            return f"// {output_format} architecture diagram not implemented yet"
    
    def _architecture_mermaid(self, design_spec: Dict[str, Any]) -> str:
        """Generate Mermaid architecture diagram."""
        domain = design_spec.get("domain", "Agent")
        modules = design_spec.get("selected_modules", [])
        
        mermaid = f"""graph TB
    subgraph "User Interface"
        UI[User Input/Output]
    end
    
    subgraph "{domain} Agent Core"
        Core[Agent Engine]
        State[State Manager]
        Pipeline[Pipeline Controller]
    end
    
    subgraph "Safety & Ethics Layer"
        Ethics[Ethical Scaffolding]
        Safety[Safety Filters]
        Audit[Audit Logger]
    end
    
    subgraph "Specialized Modules"
"""
        
        # Add selected modules
        for module in modules:
            module_name = module.replace("_", " ").title()
            mermaid += f"        {module}[{module_name}]\n"
        
        mermaid += """    end
    
    subgraph "Data Layer"
        DB[(Domain Data)]
        Vector[(Vector Store)]
        Cache[(Cache)]
    end
    
    %% Connections
    UI --> Core
    Core --> State
    Core --> Pipeline
    Core --> Ethics
    Ethics --> Safety
    Safety --> Audit
    Pipeline --> |orchestrates| Modules
"""
        
        # Connect modules to data layer based on type
        for module in modules:
            if "rag" in module:
                mermaid += f"    {module} --> Vector\n"
            elif "continuous" in module:
                mermaid += f"    {module} --> DB\n"
            else:
                mermaid += f"    {module} --> Cache\n"
        
        # Add styling
        mermaid += """
    %% Styling
    classDef core fill:#4169E1,stroke:#191970,stroke-width:3px,color:#fff
    classDef safety fill:#DC143C,stroke:#8B0000,stroke-width:3px,color:#fff
    classDef module fill:#32CD32,stroke:#228B22,stroke-width:2px
    classDef data fill:#FFD700,stroke:#FF8C00,stroke-width:2px
    
    class Core,State,Pipeline core
    class Ethics,Safety,Audit safety
    class DB,Vector,Cache data"""
        
        for module in modules:
            mermaid += f"\n    class {module} module"
        
        return mermaid
    
    def _architecture_ascii(self, design_spec: Dict[str, Any]) -> str:
        """Generate ASCII architecture diagram."""
        domain = design_spec.get("domain", "Agent")
        modules = design_spec.get("selected_modules", [])
        
        ascii_art = f"""
{domain} Agent Architecture
{'=' * (len(domain) + 20)}

┌─────────────────────────────────────────────────┐
│                 User Interface                  │
│                    ┌─────┐                      │
│                    │ I/O │                      │
│                    └──┬──┘                      │
└───────────────────────┼─────────────────────────┘
                        │
┌───────────────────────▼─────────────────────────┐
│              Agent Core Engine                  │
│  ┌─────────┐  ┌──────────┐  ┌──────────────┐  │
│  │  State  │──│ Pipeline │──│ Orchestrator │  │
│  └─────────┘  └──────────┘  └──────────────┘  │
└─────────────────────┬───────────────────────────┘
                      │
        ┌─────────────┴─────────────┐
        │                           │
┌───────▼────────┐        ┌─────────▼────────┐
│  Safety Layer  │        │ Module Layer     │
│ ┌────────────┐ │        │"""
        
        # Add modules
        module_count = len(modules)
        if module_count > 0:
            for i, module in enumerate(modules[:3]):  # Show first 3
                module_display = module.replace("_", " ").title()[:12]
                ascii_art += f"\n│ │   Ethics   │ │        │ [{module_display}]"
                
            if module_count > 3:
                ascii_art += f"\n│ └────────────┘ │        │ + {module_count - 3} more..."
            else:
                ascii_art += "\n│ └────────────┘ │        │"
        
        ascii_art += """                │
└────────────────┘        └──────────────────┘
                                   │
                          ┌────────┴────────┐
                          │                 │
                    ┌─────▼───┐      ┌──────▼────┐
                    │ Storage │      │ External  │
                    │   DB    │      │ Services  │
                    └─────────┘      └───────────┘
"""
        
        return ascii_art
    
    def _generate_module_diagram(self,
                               design_spec: Dict[str, Any],
                               output_format: str) -> str:
        """Generate module interaction diagram."""
        modules = design_spec.get("selected_modules", [])
        
        if output_format == "mermaid":
            return self._module_mermaid(modules)
        else:
            return self._module_ascii(modules)
    
    def _module_mermaid(self, modules: List[str]) -> str:
        """Generate Mermaid module interaction diagram."""
        if not modules:
            return "graph LR\n    NoModules[No modules selected]"
        
        mermaid = """graph LR
    subgraph "Core Processing"
        Input[Input] --> Process[Process]
        Process --> Output[Output]
    end
    
"""
        
        # Module interactions based on known relationships
        interactions = {
            "ethical_scaffolding": ["emotional_intelligence", "medical_triage"],
            "emotional_intelligence": ["continuous_learning"],
            "rag": ["continuous_learning", "multimodal"],
            "streaming": ["multimodal", "code_execution"],
            "mcp": ["code_execution", "rag"],
            "multi_agent_orchestration": ["sacred_space_controller"]
        }
        
        # Add modules
        mermaid += "    subgraph \"Selected Modules\"\n"
        for module in modules:
            module_name = module.replace("_", " ").title()
            mermaid += f"        {module}[{module_name}]\n"
        mermaid += "    end\n\n"
        
        # Add connections
        mermaid += "    %% Module connections\n"
        mermaid += "    Process --> |feeds| Modules\n"
        
        # Add inter-module connections
        for module in modules:
            if module in interactions:
                for target in interactions[module]:
                    if target in modules:
                        mermaid += f"    {module} -.-> {target}\n"
        
        # Style modules by type
        mermaid += """
    %% Styling
    classDef ethical fill:#FF6B6B,stroke:#C92A2A,stroke-width:2px
    classDef learning fill:#4ECDC4,stroke:#087F5B,stroke-width:2px
    classDef processing fill:#FFD93D,stroke:#F59F00,stroke-width:2px
    classDef integration fill:#95E1D3,stroke:#38D9A9,stroke-width:2px
"""
        
        # Apply styles
        ethical_modules = ["ethical_scaffolding", "emotional_intelligence", "medical_triage"]
        learning_modules = ["continuous_learning", "rag"]
        processing_modules = ["streaming", "multimodal", "code_execution"]
        integration_modules = ["mcp", "sacred_space_controller", "multi_agent_orchestration"]
        
        for module in modules:
            if module in ethical_modules:
                mermaid += f"    class {module} ethical\n"
            elif module in learning_modules:
                mermaid += f"    class {module} learning\n"
            elif module in processing_modules:
                mermaid += f"    class {module} processing\n"
            elif module in integration_modules:
                mermaid += f"    class {module} integration\n"
        
        return mermaid
    
    def _module_ascii(self, modules: List[str]) -> str:
        """Generate ASCII module diagram."""
        if not modules:
            return "No modules selected"
        
        ascii_art = "Module Interaction Diagram\n"
        ascii_art += "=" * 30 + "\n\n"
        
        # Show modules in a simple list with connections
        ascii_art += "Selected Modules:\n\n"
        
        for i, module in enumerate(modules):
            module_name = module.replace("_", " ").title()
            ascii_art += f"[{i+1}] {module_name}\n"
            
            # Show known enhancements
            enhancements = {
                "ethical_scaffolding": ["→ Enhances: Emotional Intelligence"],
                "emotional_intelligence": ["→ Enhances: Continuous Learning"],
                "rag": ["→ Enhances: Multimodal Processing"],
                "streaming": ["→ Enables: Real-time Processing"]
            }
            
            if module in enhancements:
                for enhancement in enhancements[module]:
                    ascii_art += f"    {enhancement}\n"
            
            if i < len(modules) - 1:
                ascii_art += "    |\n"
        
        return ascii_art
    
    def _generate_deployment_diagram(self,
                                   design_spec: Dict[str, Any],
                                   output_format: str) -> str:
        """Generate deployment architecture diagram."""
        if output_format == "mermaid":
            return self._deployment_mermaid(design_spec)
        else:
            return self._deployment_ascii(design_spec)
    
    def _deployment_mermaid(self, design_spec: Dict[str, Any]) -> str:
        """Generate Mermaid deployment diagram."""
        agent_name = design_spec.get("name", "custom_agent")
        scale = design_spec.get("requirements", {}).get("scale", "medium")
        
        mermaid = f"""graph TB
    subgraph "Client Layer"
        Web[Web Client]
        API[API Client]
        CLI[CLI Client]
    end
    
    subgraph "Load Balancer"
        LB[Load Balancer]
    end
    
    subgraph "Application Layer"
"""
        
        # Add instances based on scale
        instance_count = {"small": 1, "medium": 2, "large": 4, "enterprise": 8}.get(scale, 2)
        
        for i in range(instance_count):
            mermaid += f"        Agent{i+1}[{agent_name} Instance {i+1}]\n"
        
        mermaid += """    end
    
    subgraph "Service Layer"
        Auth[Auth Service]
        Monitor[Monitoring]
        Logger[Logging]
    end
    
    subgraph "Data Layer"
        DB[(Primary DB)]
        Cache[(Redis Cache)]
        Storage[(Object Storage)]
    end
    
    %% Connections
    Web --> LB
    API --> LB
    CLI --> LB
    LB --> Application
"""
        
        # Connect instances to services
        for i in range(instance_count):
            mermaid += f"    Agent{i+1} --> Auth\n"
            mermaid += f"    Agent{i+1} --> Monitor\n"
            mermaid += f"    Agent{i+1} --> Logger\n"
            mermaid += f"    Agent{i+1} --> DB\n"
            mermaid += f"    Agent{i+1} --> Cache\n"
        
        # Add monitoring connections
        mermaid += """
    Monitor --> |metrics| Storage
    Logger --> |logs| Storage
    
    %% Styling
    classDef client fill:#87CEEB,stroke:#4682B4,stroke-width:2px
    classDef app fill:#98FB98,stroke:#228B22,stroke-width:3px
    classDef service fill:#DDA0DD,stroke:#8B008B,stroke-width:2px
    classDef data fill:#F0E68C,stroke:#BDB76B,stroke-width:2px
    
    class Web,API,CLI client
    class Auth,Monitor,Logger service
    class DB,Cache,Storage data"""
        
        for i in range(instance_count):
            mermaid += f"\n    class Agent{i+1} app"
        
        return mermaid
    
    def _deployment_ascii(self, design_spec: Dict[str, Any]) -> str:
        """Generate ASCII deployment diagram."""
        agent_name = design_spec.get("name", "agent")
        scale = design_spec.get("requirements", {}).get("scale", "medium")
        
        ascii_art = f"""
Deployment Architecture - {agent_name}
Scale: {scale.upper()}
{'=' * 40}

         ┌─────────┐ ┌─────────┐ ┌─────────┐
         │   Web   │ │   API   │ │   CLI   │
         └────┬────┘ └────┬────┘ └────┬────┘
              └───────────┼───────────┘
                          │
                   ┌──────▼──────┐
                   │Load Balancer│
                   └──────┬──────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
  ┌─────▼────┐     ┌──────▼─────┐    ┌─────▼────┐
  │ Instance1│     │ Instance 2 │    │    ...   │
  └─────┬────┘     └──────┬─────┘    └─────┬────┘
        └─────────────────┼─────────────────┘
                          │
              ┌───────────┼───────────┐
              │           │           │
        ┌─────▼───┐ ┌─────▼───┐ ┌────▼────┐
        │   Auth  │ │ Monitor │ │ Logger  │
        └─────────┘ └─────────┘ └─────────┘
                          │
              ┌───────────┼───────────┐
              │           │           │
        ┌─────▼───┐ ┌─────▼───┐ ┌────▼────┐
        │   DB    │ │  Cache  │ │ Storage │
        └─────────┘ └─────────┘ └─────────┘
"""
        
        return ascii_art
    
    def generate_all_diagrams(self, design_spec: Dict[str, Any]) -> Dict[str, str]:
        """Generate all diagram types for a design specification."""
        diagrams = {}
        
        for diagram_type in self.diagram_types:
            try:
                diagrams[diagram_type] = {
                    "mermaid": self.generate_diagram(design_spec, diagram_type, "mermaid"),
                    "ascii": self.generate_diagram(design_spec, diagram_type, "ascii")
                }
            except Exception as e:
                logger.error(f"Error generating {diagram_type} diagram: {str(e)}")
                diagrams[diagram_type] = {"error": str(e)}
        
        return diagrams