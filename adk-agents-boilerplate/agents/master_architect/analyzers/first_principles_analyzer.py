"""First Principles Analyzer for Deep Use-Case Understanding"""

from typing import Dict, List, Any, Optional, Tuple
import logging
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class AnalysisPhase(Enum):
    """Phases of first-principles analysis"""
    PROBLEM_UNDERSTANDING = "problem_understanding"
    DECOMPOSITION = "decomposition"
    CONSTRAINT_ANALYSIS = "constraint_analysis"
    SOLUTION_MAPPING = "solution_mapping"
    VALIDATION = "validation"


@dataclass
class UseCaseAnalysis:
    """Container for comprehensive use-case analysis"""
    # Problem Understanding
    problem_statement: str
    problem_context: str
    why_important: str
    current_solutions: List[str]
    limitations: List[str]
    
    # Users & Context
    primary_users: List[str]
    user_contexts: Dict[str, str]  # user_type -> context
    user_expertise_levels: Dict[str, str]  # user_type -> expertise
    
    # Success Criteria
    success_metrics: Dict[str, Any]
    failure_scenarios: List[str]
    critical_requirements: List[str]
    
    # Decomposition
    inputs: Dict[str, Any]  # input_type -> details
    transformations: List[Dict[str, Any]]  # step-by-step transformations
    decisions: List[Dict[str, Any]]  # decision points
    outputs: Dict[str, Any]  # output_type -> details
    
    # Constraints
    hard_constraints: List[str]  # Cannot be violated
    soft_constraints: List[str]  # Preferred but flexible
    trade_offs: Dict[str, str]  # constraint -> impact
    
    # Derived Requirements
    functional_requirements: List[str]
    non_functional_requirements: Dict[str, Any]
    integration_points: List[Dict[str, Any]]
    data_flow: Dict[str, Any]


class FirstPrinciplesAnalyzer:
    """
    Analyzes use cases from first principles by asking fundamental questions
    and building understanding from the ground up.
    """
    
    def __init__(self):
        self.current_analysis = None
        self.analysis_history = []
        
        # Question frameworks for different phases
        self.question_frameworks = {
            AnalysisPhase.PROBLEM_UNDERSTANDING: self._get_problem_questions(),
            AnalysisPhase.DECOMPOSITION: self._get_decomposition_questions(),
            AnalysisPhase.CONSTRAINT_ANALYSIS: self._get_constraint_questions(),
            AnalysisPhase.SOLUTION_MAPPING: self._get_solution_questions(),
            AnalysisPhase.VALIDATION: self._get_validation_questions()
        }
    
    async def analyze_use_case(self, 
                              initial_input: str,
                              user_responses: Optional[Dict[str, str]] = None) -> UseCaseAnalysis:
        """
        Perform comprehensive first-principles analysis of use case.
        
        Args:
            initial_input: User's initial description
            user_responses: Optional pre-filled responses to questions
            
        Returns:
            Complete use-case analysis
        """
        logger.info("Starting first-principles analysis")
        
        # Initialize analysis
        self.current_analysis = {
            "initial_input": initial_input,
            "phases_completed": [],
            "insights": []
        }
        
        # Phase 1: Problem Understanding
        problem_data = await self._analyze_problem(initial_input, user_responses)
        
        # Phase 2: Decomposition
        decomposition = await self._decompose_problem(problem_data, user_responses)
        
        # Phase 3: Constraint Analysis
        constraints = await self._analyze_constraints(problem_data, decomposition, user_responses)
        
        # Phase 4: Solution Mapping
        solution_map = await self._map_solution_space(decomposition, constraints, user_responses)
        
        # Phase 5: Validation
        validated = await self._validate_analysis(solution_map, user_responses)
        
        # Construct final analysis
        analysis = self._construct_analysis(
            problem_data, decomposition, constraints, solution_map, validated
        )
        
        # Save to history
        self.analysis_history.append(analysis)
        
        return analysis
    
    def _get_problem_questions(self) -> Dict[str, Dict[str, Any]]:
        """Get questions for understanding the core problem"""
        return {
            "problem_statement": {
                "question": "What specific problem are you trying to solve?",
                "follow_up": "Can you describe a concrete example of this problem occurring?",
                "validation": lambda x: len(x) > 20,
                "extract_insights": self._extract_problem_insights
            },
            "why_important": {
                "question": "Why is solving this problem important? What happens if it's not solved?",
                "follow_up": "What is the business/personal impact?",
                "validation": lambda x: len(x) > 10,
                "extract_insights": self._extract_importance_insights
            },
            "current_approach": {
                "question": "How is this problem currently being handled (if at all)?",
                "follow_up": "What tools, processes, or people are involved?",
                "validation": lambda x: True,
                "extract_insights": self._extract_current_state_insights
            },
            "limitations": {
                "question": "What are the main limitations or pain points with the current approach?",
                "follow_up": "Which limitation causes the most problems?",
                "validation": lambda x: True,
                "extract_insights": self._extract_limitation_insights
            },
            "users": {
                "question": "Who exactly will use this solution? Describe all user types.",
                "follow_up": "What is their technical expertise level?",
                "validation": lambda x: len(x) > 5,
                "extract_insights": self._extract_user_insights
            },
            "success_criteria": {
                "question": "What would success look like? How will you measure it?",
                "follow_up": "What specific metrics or outcomes indicate success?",
                "validation": lambda x: len(x) > 10,
                "extract_insights": self._extract_success_insights
            }
        }
    
    def _get_decomposition_questions(self) -> Dict[str, Dict[str, Any]]:
        """Get questions for decomposing the problem"""
        return {
            "all_inputs": {
                "question": "List ALL possible inputs your solution will receive (data, requests, events, triggers)",
                "follow_up": "Are there any edge case inputs? What format are these inputs?",
                "validation": lambda x: len(x.split(',')) > 0 or len(x.split('\n')) > 0,
                "extract_insights": self._extract_input_insights
            },
            "transformations": {
                "question": "What needs to happen to these inputs? Describe each transformation step.",
                "follow_up": "What calculations, validations, or processing is required?",
                "validation": lambda x: len(x) > 20,
                "extract_insights": self._extract_transformation_insights
            },
            "decisions": {
                "question": "What decisions must the system make? List all decision points.",
                "follow_up": "What information is needed for each decision?",
                "validation": lambda x: True,
                "extract_insights": self._extract_decision_insights
            },
            "outputs": {
                "question": "What are ALL the outputs/results/actions your solution must produce?",
                "follow_up": "In what format? Who receives each output?",
                "validation": lambda x: len(x) > 10,
                "extract_insights": self._extract_output_insights
            },
            "data_flow": {
                "question": "Trace the data flow: How does input become output? Step by step.",
                "follow_up": "Where might data be stored, cached, or transformed?",
                "validation": lambda x: len(x) > 20,
                "extract_insights": self._extract_dataflow_insights
            }
        }
    
    def _get_constraint_questions(self) -> Dict[str, Dict[str, Any]]:
        """Get questions for understanding constraints"""
        return {
            "hard_constraints": {
                "question": "What are the absolute requirements that CANNOT be compromised?",
                "follow_up": "What regulations, security requirements, or business rules apply?",
                "validation": lambda x: True,
                "extract_insights": self._extract_hard_constraint_insights
            },
            "performance_needs": {
                "question": "What are your performance requirements? (speed, scale, reliability)",
                "follow_up": "What is the expected load? Response time requirements?",
                "validation": lambda x: True,
                "extract_insights": self._extract_performance_insights
            },
            "integration_constraints": {
                "question": "What existing systems must this integrate with?",
                "follow_up": "What are their APIs, data formats, limitations?",
                "validation": lambda x: True,
                "extract_insights": self._extract_integration_insights
            },
            "resource_constraints": {
                "question": "What are your resource constraints? (budget, time, infrastructure)",
                "follow_up": "What trade-offs are acceptable?",
                "validation": lambda x: True,
                "extract_insights": self._extract_resource_insights
            },
            "security_privacy": {
                "question": "What security and privacy requirements must be met?",
                "follow_up": "What data is sensitive? Who has access to what?",
                "validation": lambda x: True,
                "extract_insights": self._extract_security_insights
            }
        }
    
    def _get_solution_questions(self) -> Dict[str, Dict[str, Any]]:
        """Get questions for mapping solution space"""
        return {
            "interaction_model": {
                "question": "How will users interact with your solution? Describe the interface.",
                "follow_up": "What feedback do users need? How often do they interact?",
                "validation": lambda x: len(x) > 10,
                "extract_insights": self._extract_interaction_insights
            },
            "error_scenarios": {
                "question": "What errors or failures could occur? How should they be handled?",
                "follow_up": "What is the recovery strategy for each type of failure?",
                "validation": lambda x: True,
                "extract_insights": self._extract_error_insights
            },
            "edge_cases": {
                "question": "What edge cases or unusual scenarios must be handled?",
                "follow_up": "What happens in each edge case?",
                "validation": lambda x: True,
                "extract_insights": self._extract_edge_case_insights
            },
            "scalability": {
                "question": "How should the solution scale? What growth is expected?",
                "follow_up": "What happens at 10x or 100x current load?",
                "validation": lambda x: True,
                "extract_insights": self._extract_scalability_insights
            }
        }
    
    def _get_validation_questions(self) -> Dict[str, Dict[str, Any]]:
        """Get questions for validating the analysis"""
        return {
            "completeness_check": {
                "question": "Have we missed any important aspects of your use case?",
                "follow_up": "What else should we consider?",
                "validation": lambda x: True,
                "extract_insights": self._extract_completeness_insights
            },
            "priority_validation": {
                "question": "Of everything discussed, what are the TOP 3 most critical requirements?",
                "follow_up": "Why are these the most important?",
                "validation": lambda x: len(x) > 10,
                "extract_insights": self._extract_priority_insights
            }
        }
    
    async def _analyze_problem(self, initial_input: str, user_responses: Optional[Dict[str, str]]) -> Dict[str, Any]:
        """Analyze the core problem"""
        problem_data = {
            "initial_description": initial_input,
            "refined_statement": "",
            "context": "",
            "importance": "",
            "current_solutions": [],
            "limitations": [],
            "users": {},
            "success_criteria": {}
        }
        
        questions = self.question_frameworks[AnalysisPhase.PROBLEM_UNDERSTANDING]
        
        # Process each question
        for key, q_data in questions.items():
            if user_responses and key in user_responses:
                response = user_responses[key]
            else:
                # In real implementation, this would interact with user
                response = f"[User response to: {q_data['question']}]"
            
            # Extract insights from response
            insights = q_data["extract_insights"](response)
            problem_data[key] = insights
        
        return problem_data
    
    async def _decompose_problem(self, problem_data: Dict[str, Any], user_responses: Optional[Dict[str, str]]) -> Dict[str, Any]:
        """Decompose the problem into components"""
        decomposition = {
            "inputs": {},
            "transformations": [],
            "decisions": [],
            "outputs": {},
            "data_flow": {}
        }
        
        questions = self.question_frameworks[AnalysisPhase.DECOMPOSITION]
        
        for key, q_data in questions.items():
            if user_responses and key in user_responses:
                response = user_responses[key]
            else:
                response = f"[User response to: {q_data['question']}]"
            
            insights = q_data["extract_insights"](response)
            decomposition[key] = insights
        
        return decomposition
    
    async def _analyze_constraints(self, problem_data: Dict[str, Any], decomposition: Dict[str, Any], 
                                 user_responses: Optional[Dict[str, str]]) -> Dict[str, Any]:
        """Analyze constraints and requirements"""
        constraints = {
            "hard": [],
            "soft": [],
            "performance": {},
            "integration": [],
            "resources": {},
            "security": {}
        }
        
        questions = self.question_frameworks[AnalysisPhase.CONSTRAINT_ANALYSIS]
        
        for key, q_data in questions.items():
            if user_responses and key in user_responses:
                response = user_responses[key]
            else:
                response = f"[User response to: {q_data['question']}]"
            
            insights = q_data["extract_insights"](response)
            constraints[key] = insights
        
        return constraints
    
    async def _map_solution_space(self, decomposition: Dict[str, Any], constraints: Dict[str, Any],
                                user_responses: Optional[Dict[str, str]]) -> Dict[str, Any]:
        """Map the solution space"""
        solution_map = {
            "interaction_model": {},
            "error_handling": {},
            "edge_cases": [],
            "scalability_plan": {}
        }
        
        questions = self.question_frameworks[AnalysisPhase.SOLUTION_MAPPING]
        
        for key, q_data in questions.items():
            if user_responses and key in user_responses:
                response = user_responses[key]
            else:
                response = f"[User response to: {q_data['question']}]"
            
            insights = q_data["extract_insights"](response)
            solution_map[key] = insights
        
        return solution_map
    
    async def _validate_analysis(self, solution_map: Dict[str, Any], user_responses: Optional[Dict[str, str]]) -> Dict[str, Any]:
        """Validate the complete analysis"""
        validation = {
            "completeness": True,
            "priorities": [],
            "gaps": []
        }
        
        questions = self.question_frameworks[AnalysisPhase.VALIDATION]
        
        for key, q_data in questions.items():
            if user_responses and key in user_responses:
                response = user_responses[key]
            else:
                response = f"[User response to: {q_data['question']}]"
            
            insights = q_data["extract_insights"](response)
            validation[key] = insights
        
        return validation
    
    def _construct_analysis(self, problem_data: Dict[str, Any], decomposition: Dict[str, Any],
                          constraints: Dict[str, Any], solution_map: Dict[str, Any],
                          validation: Dict[str, Any]) -> UseCaseAnalysis:
        """Construct final analysis object"""
        return UseCaseAnalysis(
            # Problem Understanding
            problem_statement=problem_data.get("refined_statement", ""),
            problem_context=problem_data.get("context", ""),
            why_important=problem_data.get("importance", ""),
            current_solutions=problem_data.get("current_solutions", []),
            limitations=problem_data.get("limitations", []),
            
            # Users & Context
            primary_users=list(problem_data.get("users", {}).keys()),
            user_contexts=problem_data.get("users", {}),
            user_expertise_levels=self._derive_expertise_levels(problem_data),
            
            # Success Criteria
            success_metrics=problem_data.get("success_criteria", {}),
            failure_scenarios=solution_map.get("error_scenarios", []),
            critical_requirements=validation.get("priorities", []),
            
            # Decomposition
            inputs=decomposition.get("inputs", {}),
            transformations=decomposition.get("transformations", []),
            decisions=decomposition.get("decisions", []),
            outputs=decomposition.get("outputs", {}),
            
            # Constraints
            hard_constraints=constraints.get("hard", []),
            soft_constraints=constraints.get("soft", []),
            trade_offs=self._derive_tradeoffs(constraints),
            
            # Derived Requirements
            functional_requirements=self._derive_functional_requirements(decomposition),
            non_functional_requirements=self._derive_nonfunctional_requirements(constraints),
            integration_points=constraints.get("integration", []),
            data_flow=decomposition.get("data_flow", {})
        )
    
    # Insight extraction methods (simplified for now)
    def _extract_problem_insights(self, response: str) -> str:
        """Extract refined problem statement"""
        return response.strip()
    
    def _extract_importance_insights(self, response: str) -> str:
        """Extract why the problem is important"""
        return response.strip()
    
    def _extract_current_state_insights(self, response: str) -> List[str]:
        """Extract current solutions"""
        # Parse response for current approaches
        return [s.strip() for s in response.split(',') if s.strip()]
    
    def _extract_limitation_insights(self, response: str) -> List[str]:
        """Extract limitations"""
        return [l.strip() for l in response.split(',') if l.strip()]
    
    def _extract_user_insights(self, response: str) -> Dict[str, str]:
        """Extract user information"""
        # Parse user types and contexts
        users = {}
        for line in response.split('\n'):
            if ':' in line:
                user_type, context = line.split(':', 1)
                users[user_type.strip()] = context.strip()
        return users
    
    def _extract_success_insights(self, response: str) -> Dict[str, Any]:
        """Extract success criteria"""
        # Parse metrics and criteria
        criteria = {}
        for line in response.split('\n'):
            if ':' in line:
                metric, value = line.split(':', 1)
                criteria[metric.strip()] = value.strip()
        return criteria
    
    def _extract_input_insights(self, response: str) -> Dict[str, Any]:
        """Extract input information"""
        inputs = {}
        for item in response.replace('\n', ',').split(','):
            if item.strip():
                inputs[item.strip()] = {"type": "unknown", "format": "unknown"}
        return inputs
    
    def _extract_transformation_insights(self, response: str) -> List[Dict[str, Any]]:
        """Extract transformation steps"""
        steps = []
        for i, step in enumerate(response.split('\n')):
            if step.strip():
                steps.append({
                    "step": i + 1,
                    "description": step.strip(),
                    "type": "transformation"
                })
        return steps
    
    def _extract_decision_insights(self, response: str) -> List[Dict[str, Any]]:
        """Extract decision points"""
        decisions = []
        for decision in response.split('\n'):
            if decision.strip():
                decisions.append({
                    "decision": decision.strip(),
                    "criteria": "unknown",
                    "options": []
                })
        return decisions
    
    def _extract_output_insights(self, response: str) -> Dict[str, Any]:
        """Extract output information"""
        outputs = {}
        for item in response.replace('\n', ',').split(','):
            if item.strip():
                outputs[item.strip()] = {"type": "unknown", "format": "unknown"}
        return outputs
    
    def _extract_dataflow_insights(self, response: str) -> Dict[str, Any]:
        """Extract data flow information"""
        return {
            "description": response.strip(),
            "steps": [s.strip() for s in response.split('\n') if s.strip()]
        }
    
    def _extract_hard_constraint_insights(self, response: str) -> List[str]:
        """Extract hard constraints"""
        return [c.strip() for c in response.replace('\n', ',').split(',') if c.strip()]
    
    def _extract_performance_insights(self, response: str) -> Dict[str, Any]:
        """Extract performance requirements"""
        perf = {}
        for line in response.split('\n'):
            if ':' in line:
                metric, value = line.split(':', 1)
                perf[metric.strip()] = value.strip()
        return perf
    
    def _extract_integration_insights(self, response: str) -> List[Dict[str, Any]]:
        """Extract integration requirements"""
        integrations = []
        for system in response.split('\n'):
            if system.strip():
                integrations.append({
                    "system": system.strip(),
                    "type": "unknown",
                    "requirements": []
                })
        return integrations
    
    def _extract_resource_insights(self, response: str) -> Dict[str, Any]:
        """Extract resource constraints"""
        return {"description": response.strip()}
    
    def _extract_security_insights(self, response: str) -> Dict[str, Any]:
        """Extract security requirements"""
        return {"requirements": [r.strip() for r in response.split('\n') if r.strip()]}
    
    def _extract_interaction_insights(self, response: str) -> Dict[str, Any]:
        """Extract interaction model"""
        return {"description": response.strip()}
    
    def _extract_error_insights(self, response: str) -> List[Dict[str, Any]]:
        """Extract error scenarios"""
        errors = []
        for error in response.split('\n'):
            if error.strip():
                errors.append({
                    "scenario": error.strip(),
                    "handling": "unknown"
                })
        return errors
    
    def _extract_edge_case_insights(self, response: str) -> List[str]:
        """Extract edge cases"""
        return [e.strip() for e in response.split('\n') if e.strip()]
    
    def _extract_scalability_insights(self, response: str) -> Dict[str, Any]:
        """Extract scalability requirements"""
        return {"plan": response.strip()}
    
    def _extract_completeness_insights(self, response: str) -> List[str]:
        """Extract gaps in analysis"""
        return [g.strip() for g in response.split('\n') if g.strip()]
    
    def _extract_priority_insights(self, response: str) -> List[str]:
        """Extract top priorities"""
        return [p.strip() for p in response.split('\n') if p.strip()][:3]
    
    # Helper methods
    def _derive_expertise_levels(self, problem_data: Dict[str, Any]) -> Dict[str, str]:
        """Derive user expertise levels"""
        levels = {}
        for user in problem_data.get("users", {}):
            # Simple heuristic - would be more sophisticated in production
            if "technical" in problem_data["users"][user].lower():
                levels[user] = "technical"
            elif "business" in problem_data["users"][user].lower():
                levels[user] = "business"
            else:
                levels[user] = "general"
        return levels
    
    def _derive_tradeoffs(self, constraints: Dict[str, Any]) -> Dict[str, str]:
        """Derive trade-offs from constraints"""
        tradeoffs = {}
        if "performance" in constraints and "resources" in constraints:
            tradeoffs["performance_vs_cost"] = "Higher performance requires more resources"
        if "security" in constraints and "performance" in constraints:
            tradeoffs["security_vs_speed"] = "Security measures may impact performance"
        return tradeoffs
    
    def _derive_functional_requirements(self, decomposition: Dict[str, Any]) -> List[str]:
        """Derive functional requirements from decomposition"""
        requirements = []
        for transformation in decomposition.get("transformations", []):
            requirements.append(f"System must {transformation.get('description', '')}")
        for decision in decomposition.get("decisions", []):
            requirements.append(f"System must make decision: {decision.get('decision', '')}")
        return requirements
    
    def _derive_nonfunctional_requirements(self, constraints: Dict[str, Any]) -> Dict[str, Any]:
        """Derive non-functional requirements from constraints"""
        nfr = {}
        if "performance" in constraints:
            nfr["performance"] = constraints["performance"]
        if "security" in constraints:
            nfr["security"] = constraints["security"].get("requirements", [])
        if "resources" in constraints:
            nfr["resource_limits"] = constraints["resources"]
        return nfr
    
    def generate_analysis_summary(self, analysis: UseCaseAnalysis) -> str:
        """Generate a human-readable summary of the analysis"""
        summary = f"""
## Use Case Analysis Summary

### Problem Statement
{analysis.problem_statement}

### Why It's Important
{analysis.why_important}

### Primary Users
{', '.join(analysis.primary_users)}

### Critical Requirements
{chr(10).join(f"- {req}" for req in analysis.critical_requirements[:5])}

### Key Constraints
**Hard Constraints:**
{chr(10).join(f"- {c}" for c in analysis.hard_constraints[:3])}

**Performance Requirements:**
{chr(10).join(f"- {k}: {v}" for k, v in list(analysis.non_functional_requirements.get('performance', {}).items())[:3])}

### Solution Approach
**Inputs:** {', '.join(list(analysis.inputs.keys())[:5])}
**Core Transformations:** {len(analysis.transformations)} steps
**Key Decisions:** {len(analysis.decisions)} decision points
**Outputs:** {', '.join(list(analysis.outputs.keys())[:5])}

### Success Metrics
{chr(10).join(f"- {k}: {v}" for k, v in list(analysis.success_metrics.items())[:3])}
"""
        return summary