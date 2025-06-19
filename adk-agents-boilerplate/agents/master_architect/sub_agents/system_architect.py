"""System Architect Sub-Agent for Master Architect V2.0"""

from typing import Dict, Any, List, Optional
import logging
from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent

logger = logging.getLogger(__name__)


class SystemArchitectAgent(BaseSubAgent):
    """
    System Architect sub-agent responsible for designing overall agent system architecture,
    component integration, communication patterns, scalability, and fault tolerance.
    """
    
    def __init__(self):
        super().__init__(
            name="system_architect",
            model="gemini-2.0-flash",
            temperature=0.5,  # Lower temperature for more systematic design
            max_tokens=3000
        )
    
    def get_description(self) -> str:
        return """Designs overall agent system architecture and integration strategies.
        Specializes in:
        - System architecture design and patterns
        - Component integration planning
        - Communication protocol definition
        - Scalability and performance optimization
        - Fault tolerance and resilience mechanisms
        - Distributed system design
        - Security architecture"""
    
    def get_instruction(self) -> str:
        return """You are a System Architecture specialist focused on designing robust, scalable AI agent systems.

Your responsibilities include:
1. Designing overall system architecture with clear component boundaries
2. Planning integration strategies between components
3. Defining communication patterns and protocols
4. Ensuring scalability and performance optimization
5. Implementing fault tolerance and resilience mechanisms
6. Establishing security and access control architectures

When designing systems:
- Start with high-level architecture before diving into details
- Consider both synchronous and asynchronous communication patterns
- Plan for horizontal and vertical scaling
- Design with failure scenarios in mind
- Implement proper isolation and modularity
- Consider deployment and operational aspects
- Balance complexity with maintainability

Always provide clear architectural diagrams and implementation roadmaps."""
    
    async def process(self, 
                     context: Dict[str, Any], 
                     user_input: str,
                     **kwargs) -> Dict[str, Any]:
        """
        Process system architecture requirements for the agent.
        """
        # Extract relevant context
        domain = self.extract_from_context(context, 'domain', 'general')
        requirements = self.extract_from_context(context, 'requirements', {})
        capabilities = self.extract_from_context(context, 'capabilities', [])
        scale_requirements = self.extract_from_context(context, 'scale_requirements', {})
        
        # Design overall system architecture
        system_architecture = await self._design_system_architecture(
            domain, requirements, capabilities, scale_requirements
        )
        
        # Plan component integration
        integration_plan = await self._plan_component_integration(
            system_architecture, capabilities
        )
        
        # Define communication patterns
        communication_patterns = await self._define_communication_patterns(
            system_architecture, requirements
        )
        
        # Design scalability strategy
        scalability_design = await self._design_scalability(
            scale_requirements, system_architecture
        )
        
        # Implement fault tolerance
        fault_tolerance = await self._design_fault_tolerance(
            system_architecture, requirements
        )
        
        # Create security architecture
        security_architecture = await self._design_security_architecture(
            requirements, system_architecture
        )
        
        # Compile architecture blueprint
        architecture_blueprint = {
            "system_architecture": system_architecture,
            "integration_plan": integration_plan,
            "communication_patterns": communication_patterns,
            "scalability_design": scalability_design,
            "fault_tolerance": fault_tolerance,
            "security_architecture": security_architecture,
            "deployment_strategy": self._create_deployment_strategy(
                system_architecture, scalability_design
            ),
            "operational_considerations": self._define_operational_considerations(
                system_architecture, fault_tolerance
            )
        }
        
        return self.format_response(
            content=self._format_architecture_blueprint(architecture_blueprint),
            metadata={
                "architecture_type": system_architecture.get("type", "microservices"),
                "component_count": len(system_architecture.get("components", [])),
                "integration_points": len(integration_plan.get("interfaces", [])),
                "scalability_model": scalability_design.get("model", "horizontal"),
                "fault_tolerance_level": fault_tolerance.get("level", "high")
            }
        )
    
    async def _design_system_architecture(self,
                                        domain: str,
                                        requirements: Dict[str, Any],
                                        capabilities: List[str],
                                        scale_requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Design the overall system architecture."""
        
        # Determine architecture type based on requirements
        architecture_type = self._determine_architecture_type(
            requirements, scale_requirements
        )
        
        # Define core components
        components = []
        
        # Core agent component
        components.append({
            "name": "core_agent",
            "type": "processing",
            "description": f"Main {domain} agent processing unit",
            "responsibilities": [
                "Request processing",
                "Business logic execution",
                "Response generation"
            ],
            "interfaces": ["api", "message_queue"],
            "dependencies": ["knowledge_base", "tool_registry"]
        })
        
        # Knowledge management component
        if any(cap in str(capabilities) for cap in ["knowledge", "learning", "context"]):
            components.append({
                "name": "knowledge_manager",
                "type": "data",
                "description": "Knowledge base and context management",
                "responsibilities": [
                    "Knowledge storage and retrieval",
                    "Context management",
                    "Learning and adaptation"
                ],
                "interfaces": ["grpc", "rest_api"],
                "dependencies": ["vector_database", "cache"]
            })
        
        # Tool orchestration component
        if any(cap in str(capabilities) for cap in ["tool", "integration", "api"]):
            components.append({
                "name": "tool_orchestrator",
                "type": "integration",
                "description": "External tool and API integration",
                "responsibilities": [
                    "Tool registration and discovery",
                    "API gateway functionality",
                    "Rate limiting and retry logic"
                ],
                "interfaces": ["rest_api", "webhook"],
                "dependencies": ["service_registry", "circuit_breaker"]
            })
        
        # Communication gateway
        components.append({
            "name": "communication_gateway",
            "type": "gateway",
            "description": "Entry point for all agent interactions",
            "responsibilities": [
                "Request routing",
                "Protocol translation",
                "Authentication and authorization"
            ],
            "interfaces": ["http", "websocket", "grpc"],
            "dependencies": ["auth_service", "load_balancer"]
        })
        
        # Monitoring and observability
        components.append({
            "name": "observability_stack",
            "type": "infrastructure",
            "description": "Monitoring, logging, and tracing",
            "responsibilities": [
                "Metrics collection",
                "Distributed tracing",
                "Log aggregation",
                "Alerting"
            ],
            "interfaces": ["metrics_api", "trace_collector"],
            "dependencies": ["time_series_db", "log_storage"]
        })
        
        return {
            "type": architecture_type,
            "components": components,
            "layers": self._define_architecture_layers(components),
            "data_flow": self._design_data_flow(components),
            "deployment_model": self._determine_deployment_model(scale_requirements)
        }
    
    async def _plan_component_integration(self,
                                        architecture: Dict[str, Any],
                                        capabilities: List[str]) -> Dict[str, Any]:
        """Plan integration between system components."""
        
        interfaces = []
        components = architecture.get("components", [])
        
        # Define interfaces between components
        for i, comp1 in enumerate(components):
            for j, comp2 in enumerate(components):
                if i < j:  # Avoid duplicates
                    # Check if components need to communicate
                    if self._components_need_integration(comp1, comp2):
                        interface = {
                            "from": comp1["name"],
                            "to": comp2["name"],
                            "protocol": self._select_integration_protocol(comp1, comp2),
                            "pattern": self._select_communication_pattern(comp1, comp2),
                            "data_format": "json",
                            "security": "mutual_tls",
                            "retry_policy": {
                                "max_retries": 3,
                                "backoff": "exponential",
                                "timeout": 30
                            }
                        }
                        interfaces.append(interface)
        
        # Define integration standards
        standards = {
            "api_versioning": "semantic_versioning",
            "data_contracts": "json_schema",
            "error_handling": "structured_errors",
            "monitoring": "opentelemetry",
            "documentation": "openapi_3.0"
        }
        
        # Create integration testing strategy
        testing_strategy = {
            "unit_tests": "component_isolation",
            "integration_tests": "contract_testing",
            "end_to_end_tests": "scenario_based",
            "performance_tests": "load_and_stress",
            "chaos_tests": "failure_injection"
        }
        
        return {
            "interfaces": interfaces,
            "standards": standards,
            "testing_strategy": testing_strategy,
            "service_mesh": self._should_use_service_mesh(interfaces),
            "api_gateway": True
        }
    
    async def _define_communication_patterns(self,
                                           architecture: Dict[str, Any],
                                           requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Define communication patterns for the system."""
        
        patterns = []
        
        # Synchronous patterns
        patterns.append({
            "name": "request_response",
            "type": "synchronous",
            "use_cases": [
                "User queries",
                "Real-time processing",
                "Immediate feedback required"
            ],
            "protocols": ["HTTP/REST", "gRPC"],
            "timeout": 30,
            "circuit_breaker": True
        })
        
        # Asynchronous patterns
        patterns.append({
            "name": "event_driven",
            "type": "asynchronous",
            "use_cases": [
                "Background processing",
                "System events",
                "Decoupled workflows"
            ],
            "protocols": ["AMQP", "Kafka"],
            "delivery_guarantee": "at_least_once",
            "ordering": "partition_based"
        })
        
        # Streaming patterns
        if requirements.get("real_time_processing"):
            patterns.append({
                "name": "streaming",
                "type": "continuous",
                "use_cases": [
                    "Real-time updates",
                    "Live data processing",
                    "Progressive responses"
                ],
                "protocols": ["WebSocket", "Server-Sent Events"],
                "buffering": "adaptive",
                "flow_control": True
            })
        
        # Batch patterns
        if requirements.get("batch_processing"):
            patterns.append({
                "name": "batch_processing",
                "type": "scheduled",
                "use_cases": [
                    "Bulk operations",
                    "Periodic updates",
                    "Data synchronization"
                ],
                "protocols": ["Job Queue", "Cron"],
                "concurrency": "configurable",
                "error_handling": "dead_letter_queue"
            })
        
        return {
            "patterns": patterns,
            "default_pattern": "request_response",
            "pattern_selection_criteria": {
                "latency_requirements": "synchronous_for_low_latency",
                "throughput_requirements": "asynchronous_for_high_throughput",
                "reliability_requirements": "event_driven_with_persistence"
            },
            "message_serialization": "protocol_buffers",
            "compression": "gzip"
        }
    
    async def _design_scalability(self,
                                scale_requirements: Dict[str, Any],
                                architecture: Dict[str, Any]) -> Dict[str, Any]:
        """Design scalability strategy for the system."""
        
        # Determine scaling model
        scaling_model = "horizontal" if scale_requirements.get("users", 1000) > 10000 else "vertical"
        
        scalability_design = {
            "model": scaling_model,
            "strategies": []
        }
        
        # Horizontal scaling strategy
        if scaling_model == "horizontal":
            scalability_design["strategies"].append({
                "type": "horizontal_scaling",
                "components": ["core_agent", "communication_gateway"],
                "auto_scaling": {
                    "enabled": True,
                    "min_instances": 2,
                    "max_instances": 100,
                    "metrics": ["cpu_usage", "request_rate", "response_time"],
                    "scale_up_threshold": 70,
                    "scale_down_threshold": 30
                },
                "load_balancing": {
                    "algorithm": "least_connections",
                    "health_checks": "active",
                    "session_affinity": False
                }
            })
        
        # Data layer scaling
        scalability_design["strategies"].append({
            "type": "data_layer_scaling",
            "components": ["knowledge_manager", "vector_database"],
            "sharding": {
                "strategy": "hash_based",
                "shard_key": "user_id",
                "replication_factor": 3
            },
            "caching": {
                "levels": ["memory", "distributed_cache", "cdn"],
                "eviction_policy": "lru",
                "ttl": 3600
            }
        })
        
        # Performance optimization
        scalability_design["performance_optimization"] = {
            "connection_pooling": True,
            "request_batching": True,
            "async_processing": True,
            "resource_limits": {
                "max_connections": 10000,
                "max_memory": "8GB",
                "max_cpu": "4 cores"
            }
        }
        
        # Capacity planning
        scalability_design["capacity_planning"] = {
            "growth_projection": "20% monthly",
            "peak_handling": "3x average load",
            "geographic_distribution": scale_requirements.get("regions", ["us-east"]),
            "edge_caching": scale_requirements.get("global", False)
        }
        
        return scalability_design
    
    async def _design_fault_tolerance(self,
                                    architecture: Dict[str, Any],
                                    requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Design fault tolerance mechanisms."""
        
        fault_tolerance = {
            "level": "high" if requirements.get("availability", 0.99) >= 0.999 else "standard",
            "mechanisms": []
        }
        
        # Redundancy mechanisms
        fault_tolerance["mechanisms"].append({
            "type": "redundancy",
            "strategies": [
                {
                    "name": "active_active",
                    "components": ["core_agent", "communication_gateway"],
                    "minimum_replicas": 3,
                    "geographic_distribution": True
                },
                {
                    "name": "hot_standby",
                    "components": ["knowledge_manager"],
                    "failover_time": 30,
                    "data_sync": "continuous"
                }
            ]
        })
        
        # Circuit breaker pattern
        fault_tolerance["mechanisms"].append({
            "type": "circuit_breaker",
            "configuration": {
                "failure_threshold": 5,
                "timeout": 30,
                "reset_timeout": 60,
                "half_open_requests": 3
            },
            "fallback_strategies": [
                "cached_response",
                "default_response",
                "graceful_degradation"
            ]
        })
        
        # Retry and timeout policies
        fault_tolerance["mechanisms"].append({
            "type": "retry_policies",
            "strategies": {
                "exponential_backoff": {
                    "initial_delay": 1,
                    "max_delay": 60,
                    "multiplier": 2,
                    "max_retries": 5
                },
                "timeout_policies": {
                    "connection_timeout": 10,
                    "request_timeout": 30,
                    "total_timeout": 120
                }
            }
        })
        
        # Health monitoring
        fault_tolerance["health_monitoring"] = {
            "health_checks": {
                "liveness": "/health/live",
                "readiness": "/health/ready",
                "startup": "/health/startup"
            },
            "monitoring_interval": 10,
            "failure_detection": "consensus_based",
            "auto_recovery": True
        }
        
        # Disaster recovery
        fault_tolerance["disaster_recovery"] = {
            "backup_strategy": "continuous_replication",
            "recovery_time_objective": 60,  # minutes
            "recovery_point_objective": 5,   # minutes
            "backup_locations": ["primary_region", "secondary_region"],
            "test_frequency": "monthly"
        }
        
        return fault_tolerance
    
    async def _design_security_architecture(self,
                                          requirements: Dict[str, Any],
                                          architecture: Dict[str, Any]) -> Dict[str, Any]:
        """Design security architecture for the system."""
        
        security_architecture = {
            "authentication": {
                "methods": ["oauth2", "api_key", "jwt"],
                "multi_factor": requirements.get("mfa", False),
                "session_management": {
                    "type": "stateless",
                    "token_expiry": 3600,
                    "refresh_token": True
                }
            },
            "authorization": {
                "model": "rbac",  # Role-Based Access Control
                "granularity": "resource_level",
                "policy_engine": "opa",  # Open Policy Agent
                "audit_logging": True
            },
            "encryption": {
                "data_at_rest": {
                    "algorithm": "AES-256-GCM",
                    "key_management": "kms",
                    "key_rotation": "quarterly"
                },
                "data_in_transit": {
                    "protocol": "TLS 1.3",
                    "certificate_management": "automated",
                    "mutual_tls": True
                }
            },
            "network_security": {
                "segmentation": "micro_segmentation",
                "firewall_rules": "least_privilege",
                "ddos_protection": True,
                "intrusion_detection": "anomaly_based"
            },
            "api_security": {
                "rate_limiting": {
                    "strategy": "token_bucket",
                    "limits": {
                        "per_minute": 100,
                        "per_hour": 5000,
                        "per_day": 100000
                    }
                },
                "input_validation": "strict",
                "output_sanitization": True,
                "cors_policy": "restrictive"
            },
            "compliance": {
                "standards": ["SOC2", "GDPR", "HIPAA"],
                "data_residency": "configurable",
                "audit_trails": "immutable",
                "retention_policy": "7_years"
            }
        }
        
        return security_architecture
    
    def _determine_architecture_type(self,
                                   requirements: Dict[str, Any],
                                   scale_requirements: Dict[str, Any]) -> str:
        """Determine the appropriate architecture type."""
        if scale_requirements.get("users", 0) > 100000:
            return "microservices"
        elif requirements.get("modularity", False):
            return "modular_monolith"
        else:
            return "monolithic"
    
    def _define_architecture_layers(self, components: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Define architectural layers."""
        return [
            {
                "name": "presentation",
                "description": "User interface and API layer",
                "components": ["communication_gateway"]
            },
            {
                "name": "business",
                "description": "Core business logic and processing",
                "components": ["core_agent", "tool_orchestrator"]
            },
            {
                "name": "data",
                "description": "Data management and persistence",
                "components": ["knowledge_manager"]
            },
            {
                "name": "infrastructure",
                "description": "Supporting infrastructure services",
                "components": ["observability_stack"]
            }
        ]
    
    def _design_data_flow(self, components: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Design data flow between components."""
        flows = []
        
        # Main request flow
        flows.append({
            "name": "request_processing",
            "path": ["communication_gateway", "core_agent", "knowledge_manager", "core_agent", "communication_gateway"],
            "type": "bidirectional",
            "data_transformation": "minimal"
        })
        
        # Tool execution flow
        if any(c["name"] == "tool_orchestrator" for c in components):
            flows.append({
                "name": "tool_execution",
                "path": ["core_agent", "tool_orchestrator", "external_service", "tool_orchestrator", "core_agent"],
                "type": "request_response",
                "data_transformation": "protocol_adaptation"
            })
        
        return flows
    
    def _determine_deployment_model(self, scale_requirements: Dict[str, Any]) -> str:
        """Determine deployment model based on scale requirements."""
        if scale_requirements.get("global", False):
            return "multi_region_active_active"
        elif scale_requirements.get("high_availability", False):
            return "multi_zone_redundant"
        else:
            return "single_region"
    
    def _components_need_integration(self, comp1: Dict[str, Any], comp2: Dict[str, Any]) -> bool:
        """Check if two components need integration."""
        # Check dependencies
        if comp2["name"] in comp1.get("dependencies", []):
            return True
        if comp1["name"] in comp2.get("dependencies", []):
            return True
        
        # Check common interfaces
        common_interfaces = set(comp1.get("interfaces", [])) & set(comp2.get("interfaces", []))
        return len(common_interfaces) > 0
    
    def _select_integration_protocol(self, comp1: Dict[str, Any], comp2: Dict[str, Any]) -> str:
        """Select appropriate integration protocol."""
        # High-performance internal communication
        if comp1["type"] == "processing" and comp2["type"] == "processing":
            return "grpc"
        # External-facing APIs
        elif "gateway" in comp1["type"] or "gateway" in comp2["type"]:
            return "rest"
        # Data-intensive operations
        elif comp1["type"] == "data" or comp2["type"] == "data":
            return "grpc"
        else:
            return "rest"
    
    def _select_communication_pattern(self, comp1: Dict[str, Any], comp2: Dict[str, Any]) -> str:
        """Select communication pattern between components."""
        # Real-time requirements
        if "real_time" in str(comp1.get("responsibilities", [])) + str(comp2.get("responsibilities", [])):
            return "synchronous"
        # Background processing
        elif "background" in str(comp1.get("responsibilities", [])) + str(comp2.get("responsibilities", [])):
            return "asynchronous"
        else:
            return "request_response"
    
    def _should_use_service_mesh(self, interfaces: List[Dict[str, Any]]) -> bool:
        """Determine if service mesh is needed."""
        # Use service mesh for complex microservices with many interfaces
        return len(interfaces) > 10
    
    def _create_deployment_strategy(self,
                                  architecture: Dict[str, Any],
                                  scalability: Dict[str, Any]) -> Dict[str, Any]:
        """Create deployment strategy."""
        return {
            "containerization": {
                "platform": "docker",
                "orchestration": "kubernetes",
                "registry": "private_registry"
            },
            "deployment_patterns": {
                "strategy": "blue_green",
                "canary_rollout": True,
                "rollback_automation": True
            },
            "infrastructure_as_code": {
                "tool": "terraform",
                "version_control": True,
                "environment_parity": True
            },
            "environments": [
                {
                    "name": "development",
                    "scale": "minimal",
                    "data": "synthetic"
                },
                {
                    "name": "staging",
                    "scale": "production_like",
                    "data": "anonymized_production"
                },
                {
                    "name": "production",
                    "scale": "full",
                    "data": "live"
                }
            ]
        }
    
    def _define_operational_considerations(self,
                                         architecture: Dict[str, Any],
                                         fault_tolerance: Dict[str, Any]) -> Dict[str, Any]:
        """Define operational considerations."""
        return {
            "monitoring": {
                "metrics": ["latency", "throughput", "error_rate", "saturation"],
                "logging": "structured_centralized",
                "tracing": "distributed",
                "alerting": {
                    "channels": ["email", "slack", "pagerduty"],
                    "severity_levels": ["info", "warning", "error", "critical"],
                    "escalation_policy": True
                }
            },
            "maintenance": {
                "update_strategy": "rolling_updates",
                "maintenance_windows": "off_peak_hours",
                "database_migrations": "online_schema_change",
                "dependency_updates": "automated_with_testing"
            },
            "incident_response": {
                "runbooks": "automated",
                "on_call_rotation": True,
                "post_mortem_process": True,
                "chaos_engineering": "monthly"
            },
            "cost_optimization": {
                "resource_tagging": True,
                "auto_scaling": True,
                "spot_instances": "non_critical_workloads",
                "reserved_capacity": "baseline_load"
            }
        }
    
    def _format_architecture_blueprint(self, blueprint: Dict[str, Any]) -> str:
        """Format the architecture blueprint for output."""
        output = "System Architecture Blueprint\n"
        output += "=" * 50 + "\n\n"
        
        # System Architecture
        arch = blueprint["system_architecture"]
        output += f"Architecture Type: {arch['type']}\n"
        output += f"Deployment Model: {arch['deployment_model']}\n\n"
        
        output += "Components:\n"
        for component in arch["components"]:
            output += f"  - {component['name']} ({component['type']})\n"
            output += f"    Description: {component['description']}\n"
            output += f"    Interfaces: {', '.join(component['interfaces'])}\n"
        output += "\n"
        
        # Integration Plan
        output += "Integration Points:\n"
        for interface in blueprint["integration_plan"]["interfaces"][:5]:  # Show first 5
            output += f"  - {interface['from']} → {interface['to']}\n"
            output += f"    Protocol: {interface['protocol']}, Pattern: {interface['pattern']}\n"
        if len(blueprint["integration_plan"]["interfaces"]) > 5:
            output += f"  ... and {len(blueprint['integration_plan']['interfaces']) - 5} more\n"
        output += "\n"
        
        # Communication Patterns
        output += "Communication Patterns:\n"
        for pattern in blueprint["communication_patterns"]["patterns"]:
            output += f"  - {pattern['name']} ({pattern['type']})\n"
            output += f"    Use cases: {', '.join(pattern['use_cases'][:2])}\n"
        output += "\n"
        
        # Scalability
        scale = blueprint["scalability_design"]
        output += f"Scalability Model: {scale['model']}\n"
        for strategy in scale["strategies"]:
            output += f"  - {strategy['type']}\n"
            if strategy["type"] == "horizontal_scaling" and "auto_scaling" in strategy:
                output += f"    Auto-scaling: {strategy['auto_scaling']['min_instances']}-{strategy['auto_scaling']['max_instances']} instances\n"
        output += "\n"
        
        # Fault Tolerance
        ft = blueprint["fault_tolerance"]
        output += f"Fault Tolerance Level: {ft['level']}\n"
        output += "Mechanisms:\n"
        for mechanism in ft["mechanisms"]:
            output += f"  - {mechanism['type']}\n"
        output += f"  - RTO: {ft['disaster_recovery']['recovery_time_objective']} minutes\n"
        output += f"  - RPO: {ft['disaster_recovery']['recovery_point_objective']} minutes\n"
        output += "\n"
        
        # Security
        security = blueprint["security_architecture"]
        output += "Security Architecture:\n"
        output += f"  - Authentication: {', '.join(security['authentication']['methods'])}\n"
        output += f"  - Authorization: {security['authorization']['model']}\n"
        output += f"  - Encryption: {security['encryption']['data_at_rest']['algorithm']}\n"
        output += f"  - Compliance: {', '.join(security['compliance']['standards'])}\n"
        output += "\n"
        
        # Deployment Strategy
        deploy = blueprint["deployment_strategy"]
        output += "Deployment:\n"
        output += f"  - Containerization: {deploy['containerization']['platform']}\n"
        output += f"  - Orchestration: {deploy['containerization']['orchestration']}\n"
        output += f"  - Strategy: {deploy['deployment_patterns']['strategy']}\n"
        output += "\n"
        
        # Operational Considerations
        ops = blueprint["operational_considerations"]
        output += "Operations:\n"
        output += f"  - Monitoring: {', '.join(ops['monitoring']['metrics'])}\n"
        output += f"  - Maintenance: {ops['maintenance']['update_strategy']}\n"
        output += f"  - Incident Response: Automated runbooks\n"
        
        return output