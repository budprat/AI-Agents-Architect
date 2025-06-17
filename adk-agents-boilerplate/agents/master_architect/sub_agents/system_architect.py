"""System Architect Sub-Agent for Master Architect v2.0

This sub-agent specializes in designing system architecture, integration patterns,
scalability solutions, and technical infrastructure for AI agents.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent
from agents.master_architect.models import AgentDesignSpec

logger = logging.getLogger(__name__)


class ArchitecturePattern(str, Enum):
    """Common architecture patterns."""
    MONOLITHIC = "monolithic"
    MICROSERVICES = "microservices"
    SERVERLESS = "serverless"
    EVENT_DRIVEN = "event_driven"
    PIPELINE = "pipeline"
    MESH = "mesh"
    LAYERED = "layered"
    HEXAGONAL = "hexagonal"


class ScalabilityStrategy(str, Enum):
    """Scalability strategies."""
    HORIZONTAL = "horizontal"
    VERTICAL = "vertical"
    ELASTIC = "elastic"
    DISTRIBUTED = "distributed"
    EDGE = "edge"


@dataclass
class SystemDesign:
    """Complete system design specification."""
    architecture_pattern: str
    components: List[Dict[str, Any]]
    integrations: List[Dict[str, Any]]
    data_flow: Dict[str, Any]
    scalability_strategy: str
    security_layers: List[str]
    monitoring_strategy: Dict[str, Any]
    deployment_model: str
    technology_stack: Dict[str, List[str]]
    performance_targets: Dict[str, Any]


class SystemArchitect(BaseSubAgent):
    """
    Designs comprehensive system architecture for AI agents including
    infrastructure, integrations, scalability, and technical patterns.
    """
    
    def __init__(self):
        super().__init__(
            name="system_architect",
            capabilities=[
                "System architecture design",
                "Integration pattern selection",
                "Scalability planning",
                "Performance optimization",
                "Security architecture",
                "Technology stack selection",
                "Infrastructure design",
                "Monitoring and observability"
            ]
        )
        
        # Architecture pattern characteristics
        self.pattern_characteristics = {
            ArchitecturePattern.MICROSERVICES: {
                "strengths": ["scalability", "flexibility", "fault isolation"],
                "complexity": "high",
                "best_for": ["large systems", "multiple teams", "varied workloads"]
            },
            ArchitecturePattern.SERVERLESS: {
                "strengths": ["cost efficiency", "auto-scaling", "low maintenance"],
                "complexity": "medium",
                "best_for": ["event processing", "APIs", "variable workloads"]
            },
            ArchitecturePattern.EVENT_DRIVEN: {
                "strengths": ["loose coupling", "real-time processing", "resilience"],
                "complexity": "high",
                "best_for": ["streaming data", "async workflows", "notifications"]
            },
            ArchitecturePattern.PIPELINE: {
                "strengths": ["clear flow", "modularity", "testability"],
                "complexity": "low",
                "best_for": ["data processing", "ML workflows", "ETL"]
            }
        }
        
        # Technology stack templates
        self.tech_stacks = {
            "google_adk": {
                "framework": ["Google ADK", "LangGraph", "LangChain"],
                "runtime": ["Python 3.11+", "AsyncIO"],
                "database": ["CloudSQL", "Firestore", "BigQuery"],
                "messaging": ["Pub/Sub", "Cloud Tasks"],
                "deployment": ["Cloud Run", "GKE", "Vertex AI"]
            },
            "aws_native": {
                "framework": ["AWS Bedrock", "Step Functions"],
                "runtime": ["Lambda", "ECS", "Fargate"],
                "database": ["DynamoDB", "RDS", "S3"],
                "messaging": ["SQS", "SNS", "EventBridge"],
                "deployment": ["CDK", "CloudFormation"]
            },
            "open_source": {
                "framework": ["LangChain", "FastAPI", "Celery"],
                "runtime": ["Docker", "Kubernetes"],
                "database": ["PostgreSQL", "Redis", "Elasticsearch"],
                "messaging": ["RabbitMQ", "Kafka"],
                "deployment": ["Helm", "ArgoCD"]
            }
        }
    
    async def process(self, context: Any, goal: str) -> Dict[str, Any]:
        """
        Design system architecture for the agent.
        
        Args:
            context: Planning context with requirements
            goal: Architecture design goal
            
        Returns:
            Complete system design specification
        """
        logger.info(f"Designing system architecture for: {goal}")
        
        # Analyze requirements
        requirements = await self._analyze_system_requirements(context, goal)
        
        # Select architecture pattern
        pattern = await self._select_architecture_pattern(requirements, context)
        
        # Design components
        components = await self._design_components(pattern, requirements, context)
        
        # Plan integrations
        integrations = await self._plan_integrations(components, context)
        
        # Design data flow
        data_flow = await self._design_data_flow(components, integrations)
        
        # Plan scalability
        scalability = await self._plan_scalability(requirements, pattern)
        
        # Design security layers
        security = await self._design_security_layers(requirements, context)
        
        # Select technology stack
        tech_stack = await self._select_technology_stack(requirements, context)
        
        # Create monitoring strategy
        monitoring = await self._create_monitoring_strategy(components, requirements)
        
        # Compile system design
        system_design = SystemDesign(
            architecture_pattern=pattern,
            components=components,
            integrations=integrations,
            data_flow=data_flow,
            scalability_strategy=scalability,
            security_layers=security,
            monitoring_strategy=monitoring,
            deployment_model=self._determine_deployment_model(requirements),
            technology_stack=tech_stack,
            performance_targets=self._define_performance_targets(requirements)
        )
        
        return {
            "system_design": system_design,
            "architecture_diagram": await self._generate_architecture_diagram(system_design),
            "deployment_requirements": await self._analyze_deployment_requirements(system_design),
            "cost_estimation": await self._estimate_infrastructure_cost(system_design),
            "recommendations": await self._generate_recommendations(system_design, context)
        }
    
    async def _analyze_system_requirements(self, context: Any, goal: str) -> Dict[str, Any]:
        """Analyze system requirements from context and goal."""
        requirements = {
            "scale": "medium",  # small, medium, large, enterprise
            "performance": "standard",  # standard, high, real-time
            "availability": "high",  # standard, high, critical
            "complexity": "moderate",  # simple, moderate, complex, expert
            "integrations": [],
            "data_volume": "moderate",  # low, moderate, high, massive
            "user_load": "moderate",  # low, moderate, high, extreme
            "special_requirements": []
        }
        
        # Analyze scale requirements
        if any(term in goal.lower() for term in ["enterprise", "large-scale", "global"]):
            requirements["scale"] = "large"
        elif any(term in goal.lower() for term in ["startup", "small", "prototype"]):
            requirements["scale"] = "small"
        
        # Analyze performance needs
        if any(term in goal.lower() for term in ["real-time", "low-latency", "streaming"]):
            requirements["performance"] = "real-time"
        elif any(term in goal.lower() for term in ["high-performance", "fast", "optimized"]):
            requirements["performance"] = "high"
        
        # Check for integration requirements
        if hasattr(context, 'discovered_requirements'):
            integrations = context.discovered_requirements.get('integrations', [])
            requirements["integrations"] = integrations
        
        # Special requirements
        if "multi-tenant" in goal.lower():
            requirements["special_requirements"].append("multi-tenancy")
        if "offline" in goal.lower() or "edge" in goal.lower():
            requirements["special_requirements"].append("offline-capable")
        if "compliance" in goal.lower():
            requirements["special_requirements"].append("compliance-ready")
        
        return requirements
    
    async def _select_architecture_pattern(self, 
                                         requirements: Dict[str, Any],
                                         context: Any) -> str:
        """Select appropriate architecture pattern."""
        # Decision matrix for pattern selection
        if requirements["scale"] == "small" and requirements["complexity"] == "simple":
            return ArchitecturePattern.MONOLITHIC.value
        
        if requirements["performance"] == "real-time":
            return ArchitecturePattern.EVENT_DRIVEN.value
        
        if requirements["scale"] in ["large", "enterprise"]:
            if len(requirements["integrations"]) > 5:
                return ArchitecturePattern.MESH.value
            else:
                return ArchitecturePattern.MICROSERVICES.value
        
        if "data processing" in str(context) or "pipeline" in str(context):
            return ArchitecturePattern.PIPELINE.value
        
        if requirements["special_requirements"]:
            if "offline-capable" in requirements["special_requirements"]:
                return ArchitecturePattern.EDGE.value
        
        # Default to serverless for modern, scalable architecture
        return ArchitecturePattern.SERVERLESS.value
    
    async def _design_components(self,
                               pattern: str,
                               requirements: Dict[str, Any],
                               context: Any) -> List[Dict[str, Any]]:
        """Design system components based on pattern."""
        components = []
        
        # Core components based on pattern
        if pattern == ArchitecturePattern.MICROSERVICES.value:
            components.extend([
                {
                    "name": "API Gateway",
                    "type": "gateway",
                    "responsibilities": ["Request routing", "Authentication", "Rate limiting"],
                    "technology": "Kong/Envoy",
                    "scaling": "horizontal"
                },
                {
                    "name": "Agent Service",
                    "type": "service",
                    "responsibilities": ["Core agent logic", "Request processing"],
                    "technology": "FastAPI/gRPC",
                    "scaling": "horizontal"
                },
                {
                    "name": "Knowledge Service",
                    "type": "service",
                    "responsibilities": ["Knowledge base management", "Context retrieval"],
                    "technology": "Vector DB + API",
                    "scaling": "horizontal"
                },
                {
                    "name": "Integration Service",
                    "type": "service",
                    "responsibilities": ["External integrations", "Data transformation"],
                    "technology": "Apache Camel/Spring Integration",
                    "scaling": "horizontal"
                }
            ])
        
        elif pattern == ArchitecturePattern.SERVERLESS.value:
            components.extend([
                {
                    "name": "API Functions",
                    "type": "function",
                    "responsibilities": ["HTTP endpoints", "Request handling"],
                    "technology": "Cloud Functions/Lambda",
                    "scaling": "automatic"
                },
                {
                    "name": "Processing Functions",
                    "type": "function",
                    "responsibilities": ["Agent logic", "Task processing"],
                    "technology": "Cloud Run/Fargate",
                    "scaling": "automatic"
                },
                {
                    "name": "State Store",
                    "type": "database",
                    "responsibilities": ["Session state", "Context storage"],
                    "technology": "Firestore/DynamoDB",
                    "scaling": "automatic"
                }
            ])
        
        elif pattern == ArchitecturePattern.EVENT_DRIVEN.value:
            components.extend([
                {
                    "name": "Event Router",
                    "type": "messaging",
                    "responsibilities": ["Event routing", "Topic management"],
                    "technology": "Kafka/Pub-Sub",
                    "scaling": "horizontal"
                },
                {
                    "name": "Event Processors",
                    "type": "processor",
                    "responsibilities": ["Event handling", "Stream processing"],
                    "technology": "Kafka Streams/Dataflow",
                    "scaling": "horizontal"
                },
                {
                    "name": "Event Store",
                    "type": "database",
                    "responsibilities": ["Event sourcing", "Audit trail"],
                    "technology": "EventStore/Kafka",
                    "scaling": "horizontal"
                }
            ])
        
        # Add common components
        components.extend([
            {
                "name": "Monitoring Stack",
                "type": "infrastructure",
                "responsibilities": ["Metrics", "Logging", "Tracing"],
                "technology": "Prometheus/Grafana/Jaeger",
                "scaling": "vertical"
            },
            {
                "name": "Security Layer",
                "type": "infrastructure",
                "responsibilities": ["Authentication", "Authorization", "Encryption"],
                "technology": "OAuth2/JWT/TLS",
                "scaling": "horizontal"
            }
        ])
        
        # Add specialized components based on requirements
        if requirements["performance"] == "real-time":
            components.append({
                "name": "Cache Layer",
                "type": "cache",
                "responsibilities": ["Response caching", "Session caching"],
                "technology": "Redis/Memcached",
                "scaling": "horizontal"
            })
        
        if requirements["data_volume"] in ["high", "massive"]:
            components.append({
                "name": "Data Pipeline",
                "type": "pipeline",
                "responsibilities": ["Data ingestion", "ETL", "Analytics"],
                "technology": "Apache Beam/Dataflow",
                "scaling": "horizontal"
            })
        
        return components
    
    async def _plan_integrations(self,
                               components: List[Dict[str, Any]],
                               context: Any) -> List[Dict[str, Any]]:
        """Plan system integrations."""
        integrations = []
        
        # Standard integrations
        integrations.extend([
            {
                "name": "LLM Integration",
                "type": "api",
                "protocol": "REST/gRPC",
                "authentication": "API Key/OAuth",
                "patterns": ["Circuit breaker", "Retry", "Fallback"],
                "libraries": ["OpenAI SDK", "Anthropic SDK", "Google AI SDK"]
            },
            {
                "name": "Vector Database",
                "type": "database",
                "protocol": "Native SDK",
                "authentication": "Connection string",
                "patterns": ["Connection pooling", "Query optimization"],
                "libraries": ["Pinecone", "Weaviate", "ChromaDB"]
            }
        ])
        
        # Check for specific integration needs in context
        if hasattr(context, 'discovered_requirements'):
            required_integrations = context.discovered_requirements.get('integrations', [])
            
            for integration in required_integrations:
                if "database" in integration.lower():
                    integrations.append({
                        "name": f"{integration} Integration",
                        "type": "database",
                        "protocol": "JDBC/ODBC",
                        "authentication": "Credentials",
                        "patterns": ["Connection pooling", "Transaction management"],
                        "libraries": ["SQLAlchemy", "Prisma"]
                    })
                elif "api" in integration.lower():
                    integrations.append({
                        "name": f"{integration} Integration",
                        "type": "api",
                        "protocol": "REST",
                        "authentication": "OAuth2/API Key",
                        "patterns": ["Rate limiting", "Caching"],
                        "libraries": ["Requests", "HTTPX"]
                    })
        
        # Add monitoring integrations
        integrations.append({
            "name": "Observability Stack",
            "type": "monitoring",
            "protocol": "OpenTelemetry",
            "authentication": "Service account",
            "patterns": ["Distributed tracing", "Metrics aggregation"],
            "libraries": ["OpenTelemetry SDK", "Prometheus client"]
        })
        
        return integrations
    
    async def _design_data_flow(self,
                              components: List[Dict[str, Any]],
                              integrations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Design data flow architecture."""
        data_flow = {
            "ingestion": {
                "methods": ["REST API", "Webhooks", "Event streams"],
                "formats": ["JSON", "Protocol Buffers", "Avro"],
                "validation": "Schema-based"
            },
            "processing": {
                "stages": ["Validation", "Transformation", "Enrichment", "Routing"],
                "patterns": ["Pipeline", "Stream processing", "Batch processing"],
                "error_handling": "Dead letter queue"
            },
            "storage": {
                "patterns": ["Event sourcing", "CQRS", "Data lake"],
                "partitioning": "Time-based/Hash-based",
                "retention": "Policy-based"
            },
            "distribution": {
                "methods": ["Push notifications", "Webhooks", "Polling"],
                "formats": ["JSON", "XML", "Binary"],
                "caching": "Multi-level"
            }
        }
        
        # Adjust based on component types
        service_components = [c for c in components if c["type"] == "service"]
        if len(service_components) > 3:
            data_flow["processing"]["patterns"].append("Service mesh")
            data_flow["distribution"]["methods"].append("gRPC streaming")
        
        return data_flow
    
    async def _plan_scalability(self,
                              requirements: Dict[str, Any],
                              pattern: str) -> str:
        """Plan scalability strategy."""
        # Determine base strategy
        if pattern in [ArchitecturePattern.SERVERLESS.value, ArchitecturePattern.EDGE.value]:
            return ScalabilityStrategy.ELASTIC.value
        
        if requirements["scale"] in ["large", "enterprise"]:
            return ScalabilityStrategy.HORIZONTAL.value
        
        if requirements["performance"] == "real-time":
            return ScalabilityStrategy.DISTRIBUTED.value
        
        if requirements["user_load"] in ["high", "extreme"]:
            return ScalabilityStrategy.HORIZONTAL.value
        
        # Default to elastic for cloud-native
        return ScalabilityStrategy.ELASTIC.value
    
    async def _design_security_layers(self,
                                    requirements: Dict[str, Any],
                                    context: Any) -> List[str]:
        """Design security architecture layers."""
        security_layers = [
            "TLS encryption for all communications",
            "API authentication (OAuth2/JWT)",
            "Role-based access control (RBAC)",
            "Input validation and sanitization",
            "Rate limiting and DDoS protection"
        ]
        
        # Add based on requirements
        if "compliance-ready" in requirements.get("special_requirements", []):
            security_layers.extend([
                "Audit logging and compliance tracking",
                "Data encryption at rest",
                "Key management service integration",
                "Regular security scanning"
            ])
        
        if requirements["scale"] in ["large", "enterprise"]:
            security_layers.extend([
                "Web Application Firewall (WAF)",
                "Intrusion detection system",
                "Security information and event management (SIEM)",
                "Zero-trust network architecture"
            ])
        
        if "multi-tenancy" in requirements.get("special_requirements", []):
            security_layers.extend([
                "Tenant isolation",
                "Resource quotas per tenant",
                "Separate encryption keys per tenant"
            ])
        
        return security_layers
    
    async def _select_technology_stack(self,
                                     requirements: Dict[str, Any],
                                     context: Any) -> Dict[str, List[str]]:
        """Select appropriate technology stack."""
        # Check for specific platform preference
        if hasattr(context, 'platform_preference'):
            platform = context.platform_preference
        else:
            # Default to Google ADK as per project
            platform = "google_adk"
        
        # Get base stack
        stack = self.tech_stacks.get(platform, self.tech_stacks["google_adk"]).copy()
        
        # Enhance based on requirements
        if requirements["performance"] == "real-time":
            stack["messaging"] = ["Kafka", "Redis Streams"] + stack.get("messaging", [])
            stack["cache"] = ["Redis", "Memcached"]
        
        if requirements["data_volume"] in ["high", "massive"]:
            stack["analytics"] = ["BigQuery", "Databricks", "Snowflake"]
            stack["storage"] = ["Object storage", "Data lake"]
        
        if requirements["scale"] in ["large", "enterprise"]:
            stack["orchestration"] = ["Kubernetes", "Service mesh"]
            stack["ci_cd"] = ["GitOps", "ArgoCD", "Flux"]
        
        return stack
    
    async def _create_monitoring_strategy(self,
                                        components: List[Dict[str, Any]],
                                        requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Create comprehensive monitoring strategy."""
        strategy = {
            "metrics": {
                "business": ["Request rate", "Success rate", "User satisfaction"],
                "technical": ["Latency", "Error rate", "Resource utilization"],
                "custom": ["Agent performance", "Knowledge accuracy"]
            },
            "logging": {
                "levels": ["ERROR", "WARN", "INFO", "DEBUG"],
                "structured": True,
                "centralized": True,
                "retention": "30 days" if requirements["scale"] == "small" else "90 days"
            },
            "tracing": {
                "enabled": True,
                "sampling": "1%" if requirements["scale"] == "large" else "10%",
                "propagation": "W3C Trace Context"
            },
            "alerting": {
                "channels": ["Email", "Slack", "PagerDuty"],
                "rules": [
                    "Error rate > 5%",
                    "Latency p99 > 1s",
                    "Availability < 99.9%"
                ]
            },
            "dashboards": [
                "System overview",
                "Performance metrics",
                "Business KPIs",
                "Security events"
            ]
        }
        
        # Enhance for enterprise
        if requirements["scale"] in ["large", "enterprise"]:
            strategy["slo_monitoring"] = {
                "availability": "99.95%",
                "latency": "p99 < 500ms",
                "error_budget": "0.05%"
            }
            strategy["synthetic_monitoring"] = {
                "enabled": True,
                "frequency": "5 minutes",
                "locations": ["global"]
            }
        
        return strategy
    
    def _determine_deployment_model(self, requirements: Dict[str, Any]) -> str:
        """Determine deployment model based on requirements."""
        if "offline-capable" in requirements.get("special_requirements", []):
            return "Hybrid (Cloud + Edge)"
        
        if requirements["scale"] == "enterprise":
            return "Multi-region cloud"
        
        if requirements["scale"] == "small":
            return "Single region cloud"
        
        return "Multi-zone cloud"
    
    def _define_performance_targets(self, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Define performance targets based on requirements."""
        targets = {
            "latency": {
                "p50": "100ms",
                "p95": "500ms",
                "p99": "1s"
            },
            "throughput": "1000 req/s",
            "availability": "99.9%",
            "error_rate": "< 1%"
        }
        
        # Adjust based on requirements
        if requirements["performance"] == "real-time":
            targets["latency"] = {
                "p50": "10ms",
                "p95": "50ms",
                "p99": "100ms"
            }
            targets["throughput"] = "10000 req/s"
        
        elif requirements["performance"] == "high":
            targets["latency"] = {
                "p50": "50ms",
                "p95": "200ms",
                "p99": "500ms"
            }
            targets["throughput"] = "5000 req/s"
        
        if requirements["availability"] == "critical":
            targets["availability"] = "99.99%"
            targets["error_rate"] = "< 0.1%"
        
        return targets
    
    async def _generate_architecture_diagram(self, system_design: SystemDesign) -> Dict[str, Any]:
        """Generate architecture diagram specification."""
        diagram = {
            "type": "system_architecture",
            "format": "mermaid",
            "components": [],
            "connections": [],
            "layers": []
        }
        
        # Add components to diagram
        for component in system_design.components:
            diagram["components"].append({
                "id": component["name"].lower().replace(" ", "_"),
                "label": component["name"],
                "type": component["type"],
                "layer": self._determine_layer(component["type"])
            })
        
        # Define layers
        diagram["layers"] = [
            {"name": "Client Layer", "components": ["gateway", "api"]},
            {"name": "Application Layer", "components": ["service", "function", "processor"]},
            {"name": "Data Layer", "components": ["database", "cache", "storage"]},
            {"name": "Infrastructure Layer", "components": ["infrastructure", "monitoring"]}
        ]
        
        # Add connections based on typical patterns
        # This is simplified - in real implementation would analyze actual dependencies
        diagram["connections"] = [
            {"from": "client", "to": "api_gateway", "label": "HTTPS"},
            {"from": "api_gateway", "to": "agent_service", "label": "REST/gRPC"},
            {"from": "agent_service", "to": "knowledge_service", "label": "Internal API"},
            {"from": "agent_service", "to": "cache_layer", "label": "Cache"}
        ]
        
        return diagram
    
    async def _analyze_deployment_requirements(self, system_design: SystemDesign) -> Dict[str, Any]:
        """Analyze deployment requirements from system design."""
        requirements = {
            "compute": [],
            "storage": [],
            "networking": [],
            "security": [],
            "dependencies": []
        }
        
        # Analyze compute needs
        for component in system_design.components:
            if component["type"] in ["service", "function", "processor"]:
                requirements["compute"].append({
                    "component": component["name"],
                    "cpu": "2 vCPU" if component["scaling"] == "horizontal" else "4 vCPU",
                    "memory": "4 GB" if component["scaling"] == "horizontal" else "8 GB",
                    "instances": "3" if component["scaling"] == "horizontal" else "1"
                })
        
        # Storage requirements
        storage_components = [c for c in system_design.components if c["type"] in ["database", "cache", "storage"]]
        for component in storage_components:
            requirements["storage"].append({
                "component": component["name"],
                "type": "SSD" if "cache" in component["type"] else "Standard",
                "size": "100 GB" if system_design.scalability_strategy == "horizontal" else "50 GB",
                "backup": "Daily"
            })
        
        # Networking
        requirements["networking"] = [
            "Load balancer (L7)",
            "VPC with private subnets",
            "NAT gateway for outbound traffic",
            "CDN for static assets"
        ]
        
        # Security requirements
        requirements["security"] = system_design.security_layers
        
        return requirements
    
    async def _estimate_infrastructure_cost(self, system_design: SystemDesign) -> Dict[str, Any]:
        """Estimate infrastructure costs."""
        # Simplified cost estimation
        costs = {
            "monthly_estimate": 0,
            "breakdown": {},
            "assumptions": []
        }
        
        # Base costs by deployment model
        base_costs = {
            "Single region cloud": 500,
            "Multi-zone cloud": 1000,
            "Multi-region cloud": 3000,
            "Hybrid (Cloud + Edge)": 2000
        }
        
        costs["monthly_estimate"] = base_costs.get(system_design.deployment_model, 1000)
        
        # Add component costs
        compute_cost = len([c for c in system_design.components if c["type"] in ["service", "function"]]) * 200
        storage_cost = len([c for c in system_design.components if c["type"] in ["database", "storage"]]) * 150
        
        costs["breakdown"] = {
            "compute": compute_cost,
            "storage": storage_cost,
            "networking": 100,
            "monitoring": 50,
            "backup": 50
        }
        
        costs["monthly_estimate"] += sum(costs["breakdown"].values())
        
        costs["assumptions"] = [
            "Costs based on typical cloud provider pricing",
            "Assumes standard usage patterns",
            "Does not include data transfer costs",
            "Based on " + system_design.deployment_model
        ]
        
        return costs
    
    async def _generate_recommendations(self, 
                                      system_design: SystemDesign,
                                      context: Any) -> List[str]:
        """Generate architecture recommendations."""
        recommendations = []
        
        # Pattern-specific recommendations
        if system_design.architecture_pattern == ArchitecturePattern.MICROSERVICES.value:
            recommendations.append(
                "Implement service mesh for advanced traffic management and observability"
            )
            recommendations.append(
                "Use distributed tracing to debug issues across services"
            )
        
        elif system_design.architecture_pattern == ArchitecturePattern.SERVERLESS.value:
            recommendations.append(
                "Implement cold start optimization strategies"
            )
            recommendations.append(
                "Use function composition for complex workflows"
            )
        
        # Scalability recommendations
        if system_design.scalability_strategy == ScalabilityStrategy.HORIZONTAL.value:
            recommendations.append(
                "Implement database sharding for data layer scalability"
            )
            recommendations.append(
                "Use consistent hashing for load distribution"
            )
        
        # Performance recommendations
        if any("real-time" in str(t) for t in system_design.performance_targets.values()):
            recommendations.append(
                "Implement edge caching for global performance"
            )
            recommendations.append(
                "Consider using WebSockets for real-time updates"
            )
        
        # Security recommendations
        if len(system_design.security_layers) > 7:
            recommendations.append(
                "Consider implementing a Security Operations Center (SOC)"
            )
            recommendations.append(
                "Regular penetration testing and security audits"
            )
        
        # Cost optimization
        if system_design.deployment_model == "Multi-region cloud":
            recommendations.append(
                "Implement intelligent request routing to minimize cross-region traffic"
            )
            recommendations.append(
                "Use reserved instances for predictable workloads"
            )
        
        return recommendations
    
    def _determine_layer(self, component_type: str) -> str:
        """Determine architectural layer for component type."""
        layer_mapping = {
            "gateway": "Client Layer",
            "api": "Client Layer",
            "service": "Application Layer",
            "function": "Application Layer",
            "processor": "Application Layer",
            "database": "Data Layer",
            "cache": "Data Layer",
            "storage": "Data Layer",
            "messaging": "Infrastructure Layer",
            "infrastructure": "Infrastructure Layer",
            "monitoring": "Infrastructure Layer"
        }
        
        return layer_mapping.get(component_type, "Application Layer")