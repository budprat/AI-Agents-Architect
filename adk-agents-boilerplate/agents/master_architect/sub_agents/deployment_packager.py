"""Deployment Packager Sub-Agent for Master Architect v2.0

This sub-agent specializes in preparing agents for deployment, including
containerization, configuration, documentation, and deployment strategies.
"""

import logging
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from agents.master_architect.sub_agents.base_sub_agent import BaseSubAgent
from agents.master_architect.models import AgentDesignSpec

logger = logging.getLogger(__name__)


class DeploymentTarget(str, Enum):
    """Deployment target platforms."""
    CLOUD_RUN = "cloud_run"
    KUBERNETES = "kubernetes"
    VERTEX_AI = "vertex_ai"
    LAMBDA = "lambda"
    EDGE = "edge"
    ON_PREMISE = "on_premise"
    HYBRID = "hybrid"


class PackageType(str, Enum):
    """Types of deployment packages."""
    CONTAINER = "container"
    SERVERLESS = "serverless"
    BINARY = "binary"
    SOURCE = "source"
    HELM = "helm"
    TERRAFORM = "terraform"


class ScalingStrategy(str, Enum):
    """Scaling strategies."""
    MANUAL = "manual"
    HORIZONTAL = "horizontal"
    VERTICAL = "vertical"
    AUTO = "auto"
    PREDICTIVE = "predictive"


@dataclass
class DeploymentArtifact:
    """Represents a deployment artifact."""
    name: str
    type: str
    path: str
    size_mb: float
    checksum: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DeploymentPackage:
    """Complete deployment package specification."""
    package_type: PackageType
    target_platform: DeploymentTarget
    artifacts: List[DeploymentArtifact]
    configuration: Dict[str, Any]
    infrastructure: Dict[str, Any]
    scaling_config: Dict[str, Any]
    monitoring_config: Dict[str, Any]
    security_config: Dict[str, Any]
    documentation: Dict[str, Any]
    rollback_plan: Dict[str, Any]


class DeploymentPackager(BaseSubAgent):
    """
    Prepares comprehensive deployment packages for AI agents,
    including all necessary artifacts, configurations, and documentation.
    """
    
    def __init__(self):
        super().__init__(
            name="deployment_packager",
            capabilities=[
                "Deployment package creation",
                "Container orchestration",
                "Configuration management",
                "Infrastructure as code",
                "Security hardening",
                "Documentation generation",
                "CI/CD pipeline setup",
                "Rollback planning"
            ]
        )
        
        # Platform-specific configurations
        self.platform_configs = {
            DeploymentTarget.CLOUD_RUN: {
                "package_type": PackageType.CONTAINER,
                "runtime": "python:3.11",
                "memory": "2Gi",
                "cpu": "2",
                "timeout": 3600,
                "concurrency": 1000
            },
            DeploymentTarget.KUBERNETES: {
                "package_type": PackageType.HELM,
                "replicas": 3,
                "resources": {
                    "requests": {"memory": "1Gi", "cpu": "500m"},
                    "limits": {"memory": "2Gi", "cpu": "2"}
                }
            },
            DeploymentTarget.VERTEX_AI: {
                "package_type": PackageType.CONTAINER,
                "machine_type": "n1-standard-4",
                "accelerator": "optional",
                "serving_container": "gcr.io/vertex-ai/prediction/tf2-cpu.2-11:latest"
            },
            DeploymentTarget.LAMBDA: {
                "package_type": PackageType.SERVERLESS,
                "runtime": "python3.11",
                "memory": 3008,
                "timeout": 900,
                "architecture": "arm64"
            }
        }
        
        # Security templates
        self.security_templates = {
            "basic": {
                "authentication": "api_key",
                "encryption": "tls_1_2",
                "network": "vpc_isolated"
            },
            "enhanced": {
                "authentication": "oauth2",
                "encryption": "tls_1_3",
                "network": "private_endpoint",
                "secrets": "managed",
                "scanning": "enabled"
            },
            "maximum": {
                "authentication": "mtls",
                "encryption": "e2e_encryption",
                "network": "zero_trust",
                "secrets": "hsm",
                "scanning": "continuous",
                "compliance": "automated"
            }
        }
    
    async def process(self, context: Any, goal: str) -> Dict[str, Any]:
        """
        Create deployment package for the agent.
        
        Args:
            context: Planning context with agent design
            goal: Deployment goal
            
        Returns:
            Complete deployment package specification
        """
        logger.info(f"Creating deployment package for: {goal}")
        
        # Analyze deployment requirements
        requirements = await self._analyze_deployment_requirements(context, goal)
        
        # Select deployment target
        target_platform = await self._select_deployment_target(requirements, context)
        
        # Determine package type
        package_type = await self._determine_package_type(target_platform, requirements)
        
        # Create deployment artifacts
        artifacts = await self._create_deployment_artifacts(
            package_type, context, requirements
        )
        
        # Generate configuration
        configuration = await self._generate_configuration(
            target_platform, requirements, context
        )
        
        # Design infrastructure
        infrastructure = await self._design_infrastructure(
            target_platform, requirements
        )
        
        # Configure scaling
        scaling_config = await self._configure_scaling(
            requirements, target_platform
        )
        
        # Setup monitoring
        monitoring_config = await self._setup_monitoring(
            requirements, target_platform
        )
        
        # Configure security
        security_config = await self._configure_security(
            requirements, context
        )
        
        # Generate documentation
        documentation = await self._generate_documentation(
            context, target_platform, artifacts
        )
        
        # Create rollback plan
        rollback_plan = await self._create_rollback_plan(
            target_platform, artifacts
        )
        
        # Compile deployment package
        deployment_package = DeploymentPackage(
            package_type=package_type,
            target_platform=target_platform,
            artifacts=artifacts,
            configuration=configuration,
            infrastructure=infrastructure,
            scaling_config=scaling_config,
            monitoring_config=monitoring_config,
            security_config=security_config,
            documentation=documentation,
            rollback_plan=rollback_plan
        )
        
        return {
            "deployment_package": deployment_package,
            "deployment_scripts": await self._generate_deployment_scripts(deployment_package),
            "ci_cd_pipeline": await self._create_ci_cd_pipeline(deployment_package),
            "validation_checklist": await self._create_validation_checklist(deployment_package),
            "recommendations": await self._generate_recommendations(deployment_package, context)
        }
    
    async def _analyze_deployment_requirements(self, context: Any, goal: str) -> Dict[str, Any]:
        """Analyze deployment requirements from context and goal."""
        requirements = {
            "environment": "production",  # development, staging, production
            "scale": "medium",  # small, medium, large, enterprise
            "availability": "high",  # standard, high, critical
            "regions": ["us-central1"],  # deployment regions
            "compliance": [],  # regulatory requirements
            "performance": "standard",  # standard, high, extreme
            "security_level": "enhanced",  # basic, enhanced, maximum
            "update_strategy": "rolling",  # rolling, blue_green, canary
            "budget": "standard"  # minimal, standard, unlimited
        }
        
        # Extract from goal
        goal_lower = goal.lower()
        
        # Environment detection
        if any(env in goal_lower for env in ["dev", "development", "test"]):
            requirements["environment"] = "development"
        elif any(env in goal_lower for env in ["staging", "pre-prod"]):
            requirements["environment"] = "staging"
        
        # Scale analysis
        if any(term in goal_lower for term in ["enterprise", "global", "large-scale"]):
            requirements["scale"] = "enterprise"
            requirements["regions"] = ["us-central1", "europe-west1", "asia-east1"]
        elif any(term in goal_lower for term in ["small", "prototype", "poc"]):
            requirements["scale"] = "small"
        
        # Availability requirements
        if any(term in goal_lower for term in ["critical", "mission", "24/7"]):
            requirements["availability"] = "critical"
        
        # Performance needs
        if any(term in goal_lower for term in ["high-performance", "real-time", "low-latency"]):
            requirements["performance"] = "high"
        
        # Security requirements
        if any(term in goal_lower for term in ["secure", "confidential", "sensitive"]):
            requirements["security_level"] = "maximum"
        
        # Extract from context
        if hasattr(context, 'discovered_requirements'):
            discovered = context.discovered_requirements
            if discovered.get('regulations'):
                requirements["compliance"] = discovered['regulations']
            if discovered.get('multi_region'):
                requirements["regions"] = ["us-central1", "europe-west1", "asia-east1"]
        
        return requirements
    
    async def _select_deployment_target(self,
                                      requirements: Dict[str, Any],
                                      context: Any) -> DeploymentTarget:
        """Select appropriate deployment target platform."""
        # Check for explicit platform preference
        if hasattr(context, 'platform_preference'):
            platform_map = {
                "google": DeploymentTarget.CLOUD_RUN,
                "vertex": DeploymentTarget.VERTEX_AI,
                "kubernetes": DeploymentTarget.KUBERNETES,
                "aws": DeploymentTarget.LAMBDA,
                "edge": DeploymentTarget.EDGE
            }
            for key, target in platform_map.items():
                if key in context.platform_preference.lower():
                    return target
        
        # Decision based on requirements
        if requirements["scale"] == "enterprise":
            return DeploymentTarget.KUBERNETES
        
        if requirements["performance"] == "high" and requirements["scale"] == "small":
            return DeploymentTarget.EDGE
        
        if requirements["availability"] == "critical":
            return DeploymentTarget.KUBERNETES
        
        if requirements["budget"] == "minimal":
            return DeploymentTarget.LAMBDA
        
        # Check for AI/ML specific needs
        if hasattr(context, 'design_spec') and context.design_spec.selected_modules:
            if any("ml" in module.lower() for module in context.design_spec.selected_modules):
                return DeploymentTarget.VERTEX_AI
        
        # Default to Cloud Run for Google ADK projects
        return DeploymentTarget.CLOUD_RUN
    
    async def _determine_package_type(self,
                                    target_platform: DeploymentTarget,
                                    requirements: Dict[str, Any]) -> PackageType:
        """Determine the package type based on platform and requirements."""
        # Platform-specific defaults
        platform_defaults = {
            DeploymentTarget.CLOUD_RUN: PackageType.CONTAINER,
            DeploymentTarget.KUBERNETES: PackageType.HELM,
            DeploymentTarget.VERTEX_AI: PackageType.CONTAINER,
            DeploymentTarget.LAMBDA: PackageType.SERVERLESS,
            DeploymentTarget.EDGE: PackageType.BINARY,
            DeploymentTarget.ON_PREMISE: PackageType.SOURCE
        }
        
        package_type = platform_defaults.get(target_platform, PackageType.CONTAINER)
        
        # Override based on requirements
        if requirements.get("infrastructure_as_code"):
            package_type = PackageType.TERRAFORM
        
        return package_type
    
    async def _create_deployment_artifacts(self,
                                         package_type: PackageType,
                                         context: Any,
                                         requirements: Dict[str, Any]) -> List[DeploymentArtifact]:
        """Create deployment artifacts based on package type."""
        artifacts = []
        
        if package_type == PackageType.CONTAINER:
            # Dockerfile
            artifacts.append(DeploymentArtifact(
                name="Dockerfile",
                type="dockerfile",
                path="deployment/Dockerfile",
                size_mb=0.001,
                checksum="sha256:abcd1234",
                metadata={
                    "base_image": "python:3.11-slim",
                    "multi_stage": True
                }
            ))
            
            # Container image
            artifacts.append(DeploymentArtifact(
                name="agent-image",
                type="container_image",
                path="gcr.io/project/agent:latest",
                size_mb=150.0,
                checksum="sha256:efgh5678",
                metadata={
                    "layers": 15,
                    "compressed": True
                }
            ))
        
        elif package_type == PackageType.HELM:
            # Helm chart
            artifacts.append(DeploymentArtifact(
                name="agent-chart",
                type="helm_chart",
                path="deployment/helm/agent",
                size_mb=0.5,
                checksum="sha256:ijkl9012",
                metadata={
                    "version": "1.0.0",
                    "app_version": "1.0.0"
                }
            ))
        
        elif package_type == PackageType.SERVERLESS:
            # Lambda package
            artifacts.append(DeploymentArtifact(
                name="lambda-package",
                type="zip",
                path="deployment/lambda-package.zip",
                size_mb=50.0,
                checksum="sha256:mnop3456",
                metadata={
                    "handler": "main.lambda_handler",
                    "layers": ["common-layer"]
                }
            ))
        
        # Common artifacts
        artifacts.extend([
            DeploymentArtifact(
                name="requirements.txt",
                type="dependencies",
                path="requirements.txt",
                size_mb=0.001,
                checksum="sha256:qrst7890",
                metadata={"packages": 50}
            ),
            DeploymentArtifact(
                name="config.yaml",
                type="configuration",
                path="config/production.yaml",
                size_mb=0.01,
                checksum="sha256:uvwx1234",
                metadata={"environment": requirements["environment"]}
            )
        ])
        
        # Add source code
        if hasattr(context, 'design_spec') and context.design_spec.name:
            artifacts.append(DeploymentArtifact(
                name=f"{context.design_spec.name}-source",
                type="source_code",
                path=f"src/{context.design_spec.name}",
                size_mb=2.0,
                checksum="sha256:yzab5678",
                metadata={
                    "language": "python",
                    "files": 50
                }
            ))
        
        return artifacts
    
    async def _generate_configuration(self,
                                    target_platform: DeploymentTarget,
                                    requirements: Dict[str, Any],
                                    context: Any) -> Dict[str, Any]:
        """Generate deployment configuration."""
        config = {
            "runtime": {},
            "environment": {},
            "resources": {},
            "networking": {},
            "features": {}
        }
        
        # Get platform-specific base config
        base_config = self.platform_configs.get(target_platform, {})
        
        # Runtime configuration
        config["runtime"] = {
            "version": base_config.get("runtime", "python:3.11"),
            "entrypoint": "main.py",
            "args": [],
            "working_directory": "/app"
        }
        
        # Environment variables
        config["environment"] = {
            "ENVIRONMENT": requirements["environment"],
            "LOG_LEVEL": "INFO" if requirements["environment"] == "production" else "DEBUG",
            "API_TIMEOUT": "30",
            "MAX_RETRIES": "3"
        }
        
        # Add LLM configuration
        if hasattr(context, 'design_spec'):
            config["environment"].update({
                "AGENT_NAME": context.design_spec.name or "agent",
                "AGENT_VERSION": "1.0.0",
                "LLM_PROVIDER": "google",  # Based on ADK
                "LLM_MODEL": "gemini-pro"
            })
        
        # Resource allocation
        if target_platform == DeploymentTarget.CLOUD_RUN:
            config["resources"] = {
                "memory": base_config.get("memory", "2Gi"),
                "cpu": base_config.get("cpu", "2"),
                "min_instances": 1 if requirements["availability"] == "critical" else 0,
                "max_instances": 100 if requirements["scale"] == "enterprise" else 10,
                "timeout": base_config.get("timeout", 3600)
            }
        elif target_platform == DeploymentTarget.KUBERNETES:
            config["resources"] = base_config.get("resources", {})
        
        # Networking configuration
        config["networking"] = {
            "ingress": "all" if requirements["environment"] == "development" else "internal",
            "egress": "all",
            "service_mesh": requirements["scale"] in ["large", "enterprise"],
            "load_balancing": "round_robin"
        }
        
        # Feature flags
        config["features"] = {
            "rate_limiting": True,
            "circuit_breaker": requirements["availability"] in ["high", "critical"],
            "caching": requirements["performance"] in ["high", "extreme"],
            "tracing": True,
            "metrics": True
        }
        
        return config
    
    async def _design_infrastructure(self,
                                   target_platform: DeploymentTarget,
                                   requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Design infrastructure requirements."""
        infrastructure = {
            "compute": {},
            "storage": {},
            "networking": {},
            "data": {},
            "supporting_services": {}
        }
        
        # Compute infrastructure
        if target_platform == DeploymentTarget.KUBERNETES:
            infrastructure["compute"] = {
                "cluster": {
                    "name": "agent-cluster",
                    "node_pools": [
                        {
                            "name": "default",
                            "machine_type": "n2-standard-4",
                            "min_nodes": 3,
                            "max_nodes": 10,
                            "auto_scaling": True
                        }
                    ],
                    "regions": requirements["regions"]
                }
            }
        elif target_platform == DeploymentTarget.CLOUD_RUN:
            infrastructure["compute"] = {
                "service": {
                    "name": "agent-service",
                    "regions": requirements["regions"],
                    "traffic_split": {"latest": 100}
                }
            }
        
        # Storage infrastructure
        infrastructure["storage"] = {
            "persistent": {
                "type": "managed_disk",
                "size_gb": 100,
                "performance": "ssd" if requirements["performance"] == "high" else "standard",
                "backup": requirements["availability"] in ["high", "critical"]
            },
            "cache": {
                "type": "redis",
                "size": "medium",
                "eviction_policy": "lru"
            }
        }
        
        # Networking infrastructure
        infrastructure["networking"] = {
            "vpc": {
                "name": "agent-vpc",
                "cidr": "10.0.0.0/16",
                "subnets": len(requirements["regions"]),
                "nat_gateway": True
            },
            "load_balancer": {
                "type": "application",
                "scheme": "internal" if requirements["security_level"] == "maximum" else "internet-facing",
                "ssl_policy": "tls_1_2_minimum"
            },
            "cdn": requirements["scale"] in ["large", "enterprise"]
        }
        
        # Data infrastructure
        infrastructure["data"] = {
            "database": {
                "type": "cloud_sql",
                "engine": "postgresql",
                "version": "15",
                "tier": "db-n1-standard-2",
                "high_availability": requirements["availability"] in ["high", "critical"],
                "backup": {
                    "enabled": True,
                    "schedule": "daily",
                    "retention_days": 30
                }
            },
            "vector_store": {
                "type": "vertex_ai_matching_engine",
                "index_size": "medium",
                "similarity_metric": "cosine"
            }
        }
        
        # Supporting services
        infrastructure["supporting_services"] = {
            "monitoring": "cloud_monitoring",
            "logging": "cloud_logging",
            "tracing": "cloud_trace",
            "secret_management": "secret_manager",
            "artifact_registry": "gcr"
        }
        
        return infrastructure
    
    async def _configure_scaling(self,
                               requirements: Dict[str, Any],
                               target_platform: DeploymentTarget) -> Dict[str, Any]:
        """Configure scaling strategy."""
        scaling = {
            "strategy": ScalingStrategy.AUTO,
            "metrics": {},
            "policies": {},
            "limits": {}
        }
        
        # Determine scaling strategy
        if requirements["scale"] == "small":
            scaling["strategy"] = ScalingStrategy.MANUAL
        elif requirements["performance"] == "high":
            scaling["strategy"] = ScalingStrategy.HORIZONTAL
        elif requirements["scale"] == "enterprise":
            scaling["strategy"] = ScalingStrategy.PREDICTIVE
        
        # Scaling metrics
        scaling["metrics"] = {
            "cpu_utilization": {
                "target": 70,
                "scale_up_threshold": 80,
                "scale_down_threshold": 30
            },
            "memory_utilization": {
                "target": 75,
                "scale_up_threshold": 85,
                "scale_down_threshold": 40
            },
            "request_rate": {
                "target": 1000,
                "scale_up_threshold": 1500,
                "scale_down_threshold": 500
            },
            "response_time": {
                "target": 200,
                "scale_up_threshold": 500,
                "scale_down_threshold": 100
            }
        }
        
        # Scaling policies
        scaling["policies"] = {
            "scale_up": {
                "increment": 2 if requirements["performance"] == "high" else 1,
                "cooldown": 60,
                "max_increment": 5
            },
            "scale_down": {
                "decrement": 1,
                "cooldown": 300,
                "min_instances": 1 if requirements["availability"] == "critical" else 0
            },
            "schedule": {
                "enabled": requirements["scale"] in ["large", "enterprise"],
                "rules": [
                    {
                        "schedule": "0 8 * * MON-FRI",
                        "min_instances": 5,
                        "timezone": "UTC"
                    }
                ]
            }
        }
        
        # Scaling limits
        if target_platform == DeploymentTarget.CLOUD_RUN:
            scaling["limits"] = {
                "min_instances": 0,
                "max_instances": 1000,
                "max_concurrent_requests": 1000
            }
        elif target_platform == DeploymentTarget.KUBERNETES:
            scaling["limits"] = {
                "min_replicas": 3,
                "max_replicas": 50,
                "max_pods_per_node": 10
            }
        
        return scaling
    
    async def _setup_monitoring(self,
                              requirements: Dict[str, Any],
                              target_platform: DeploymentTarget) -> Dict[str, Any]:
        """Setup monitoring configuration."""
        monitoring = {
            "metrics": {},
            "logging": {},
            "alerting": {},
            "dashboards": {},
            "slo": {}
        }
        
        # Metrics collection
        monitoring["metrics"] = {
            "system": [
                "cpu_utilization",
                "memory_utilization",
                "disk_io",
                "network_io"
            ],
            "application": [
                "request_count",
                "response_time",
                "error_rate",
                "active_connections"
            ],
            "business": [
                "agent_interactions",
                "task_completion_rate",
                "user_satisfaction"
            ],
            "custom": [
                "llm_token_usage",
                "cache_hit_rate",
                "model_inference_time"
            ],
            "collection_interval": "60s",
            "retention": "30d" if requirements["environment"] == "production" else "7d"
        }
        
        # Logging configuration
        monitoring["logging"] = {
            "level": "INFO" if requirements["environment"] == "production" else "DEBUG",
            "structured": True,
            "destinations": ["cloud_logging"],
            "retention": "90d" if requirements["compliance"] else "30d",
            "filters": {
                "exclude_health_checks": True,
                "include_request_headers": requirements["security_level"] != "maximum"
            }
        }
        
        # Alerting rules
        monitoring["alerting"] = {
            "channels": ["email", "slack", "pagerduty"],
            "rules": [
                {
                    "name": "high_error_rate",
                    "condition": "error_rate > 5%",
                    "duration": "5m",
                    "severity": "critical",
                    "notification": ["pagerduty", "slack"]
                },
                {
                    "name": "high_latency",
                    "condition": "p95_latency > 1000ms",
                    "duration": "10m",
                    "severity": "warning",
                    "notification": ["slack"]
                },
                {
                    "name": "low_availability",
                    "condition": "availability < 99.9%",
                    "duration": "15m",
                    "severity": "critical",
                    "notification": ["pagerduty", "email"]
                }
            ]
        }
        
        # Dashboard configuration
        monitoring["dashboards"] = [
            {
                "name": "System Overview",
                "refresh": "30s",
                "panels": [
                    "request_rate",
                    "error_rate",
                    "latency_percentiles",
                    "resource_utilization"
                ]
            },
            {
                "name": "Agent Performance",
                "refresh": "60s",
                "panels": [
                    "agent_interactions",
                    "task_success_rate",
                    "llm_usage",
                    "response_quality"
                ]
            }
        ]
        
        # Service Level Objectives
        if requirements["availability"] in ["high", "critical"]:
            monitoring["slo"] = {
                "availability": {
                    "target": 99.95 if requirements["availability"] == "critical" else 99.9,
                    "window": "30d"
                },
                "latency": {
                    "target": "95% < 500ms",
                    "window": "7d"
                },
                "error_rate": {
                    "target": "< 0.1%",
                    "window": "24h"
                }
            }
        
        return monitoring
    
    async def _configure_security(self,
                                requirements: Dict[str, Any],
                                context: Any) -> Dict[str, Any]:
        """Configure security settings."""
        # Get base security template
        security_level = requirements["security_level"]
        security = self.security_templates.get(security_level, self.security_templates["enhanced"]).copy()
        
        # Enhance with specific configurations
        security.update({
            "authentication": {
                "type": security["authentication"],
                "providers": ["google", "oauth2"] if security["authentication"] == "oauth2" else ["api_key"],
                "token_expiry": "1h",
                "refresh_enabled": True
            },
            "authorization": {
                "type": "rbac",
                "roles": ["admin", "operator", "user", "viewer"],
                "permissions": {
                    "admin": ["*"],
                    "operator": ["read", "write", "execute"],
                    "user": ["read", "execute"],
                    "viewer": ["read"]
                }
            },
            "encryption": {
                "in_transit": security["encryption"],
                "at_rest": "aes-256-gcm",
                "key_management": "cloud_kms" if security_level == "maximum" else "managed"
            },
            "network_security": {
                "firewall": {
                    "ingress_rules": [
                        {"protocol": "tcp", "port": 443, "source": "0.0.0.0/0"},
                        {"protocol": "tcp", "port": 80, "source": "0.0.0.0/0", "redirect": 443}
                    ],
                    "egress_rules": [
                        {"protocol": "tcp", "port": 443, "destination": "0.0.0.0/0"}
                    ]
                },
                "ddos_protection": requirements["scale"] in ["large", "enterprise"],
                "waf": security_level == "maximum"
            },
            "secrets_management": {
                "provider": "secret_manager",
                "rotation": {
                    "enabled": True,
                    "frequency": "90d"
                },
                "access_control": "least_privilege"
            },
            "compliance": {
                "frameworks": requirements["compliance"],
                "audit_logging": True,
                "data_residency": requirements["regions"],
                "pii_handling": "encrypted" if requirements["compliance"] else "standard"
            },
            "vulnerability_management": {
                "scanning": {
                    "containers": True,
                    "dependencies": True,
                    "frequency": "daily" if security_level == "maximum" else "weekly"
                },
                "patching": {
                    "auto_patch": security_level != "maximum",
                    "maintenance_window": "sunday 2am-4am UTC"
                }
            }
        })
        
        return security
    
    async def _generate_documentation(self,
                                    context: Any,
                                    target_platform: DeploymentTarget,
                                    artifacts: List[DeploymentArtifact]) -> Dict[str, Any]:
        """Generate deployment documentation."""
        documentation = {
            "deployment_guide": {},
            "operations_manual": {},
            "api_documentation": {},
            "runbook": {},
            "architecture_diagram": {}
        }
        
        # Deployment guide
        documentation["deployment_guide"] = {
            "format": "markdown",
            "sections": [
                "Prerequisites",
                "Environment Setup",
                "Deployment Steps",
                "Configuration",
                "Validation",
                "Troubleshooting"
            ],
            "examples": {
                "quick_start": f"gcloud run deploy {context.design_spec.name if hasattr(context, 'design_spec') else 'agent'} --image gcr.io/project/agent:latest",
                "full_deployment": "See detailed steps in deployment guide"
            }
        }
        
        # Operations manual
        documentation["operations_manual"] = {
            "format": "markdown",
            "sections": [
                "System Overview",
                "Monitoring and Alerts",
                "Backup and Recovery",
                "Scaling Operations",
                "Maintenance Procedures",
                "Incident Response"
            ],
            "sop_count": 15,
            "automation_scripts": 10
        }
        
        # API documentation
        if hasattr(context, 'design_spec'):
            documentation["api_documentation"] = {
                "format": "openapi",
                "version": "3.0",
                "endpoints": [
                    {
                        "path": "/health",
                        "method": "GET",
                        "description": "Health check endpoint"
                    },
                    {
                        "path": "/agent/chat",
                        "method": "POST",
                        "description": "Main agent interaction endpoint"
                    },
                    {
                        "path": "/agent/status",
                        "method": "GET",
                        "description": "Agent status and metrics"
                    }
                ],
                "authentication": "Bearer token",
                "rate_limits": "1000 requests/minute"
            }
        
        # Runbook
        documentation["runbook"] = {
            "scenarios": [
                {
                    "name": "High Error Rate",
                    "symptoms": ["Error rate > 5%", "Increased latency"],
                    "diagnosis": ["Check logs", "Verify external services", "Review recent changes"],
                    "resolution": ["Rollback if needed", "Scale up instances", "Clear cache"]
                },
                {
                    "name": "Memory Leak",
                    "symptoms": ["Gradual memory increase", "OOM errors"],
                    "diagnosis": ["Memory profiling", "Heap dump analysis"],
                    "resolution": ["Restart instances", "Apply memory fix", "Adjust limits"]
                }
            ],
            "emergency_contacts": ["On-call engineer", "Team lead", "Platform team"]
        }
        
        # Architecture diagram
        documentation["architecture_diagram"] = {
            "format": "mermaid",
            "components": [a.name for a in artifacts],
            "connections": [
                "Client -> Load Balancer",
                "Load Balancer -> Agent Service",
                "Agent Service -> LLM API",
                "Agent Service -> Database",
                "Agent Service -> Cache"
            ],
            "deployment_view": target_platform.value
        }
        
        return documentation
    
    async def _create_rollback_plan(self,
                                  target_platform: DeploymentTarget,
                                  artifacts: List[DeploymentArtifact]) -> Dict[str, Any]:
        """Create rollback plan for deployment."""
        rollback_plan = {
            "strategy": "automated",
            "triggers": {},
            "procedures": {},
            "validation": {},
            "communication": {}
        }
        
        # Rollback triggers
        rollback_plan["triggers"] = {
            "automatic": [
                {
                    "condition": "error_rate > 10%",
                    "duration": "5 minutes",
                    "action": "immediate_rollback"
                },
                {
                    "condition": "availability < 95%",
                    "duration": "10 minutes",
                    "action": "immediate_rollback"
                },
                {
                    "condition": "critical_alerts > 3",
                    "duration": "15 minutes",
                    "action": "notify_and_rollback"
                }
            ],
            "manual": [
                "Customer complaints",
                "Data corruption detected",
                "Security breach"
            ]
        }
        
        # Rollback procedures
        if target_platform == DeploymentTarget.CLOUD_RUN:
            rollback_plan["procedures"] = {
                "steps": [
                    "1. Identify the last known good revision",
                    "2. Execute: gcloud run services update-traffic --to-revisions=REVISION=100",
                    "3. Verify traffic shift completed",
                    "4. Monitor error rates and latency",
                    "5. Document incident"
                ],
                "automation": "CI/CD pipeline rollback job",
                "time_estimate": "< 5 minutes"
            }
        elif target_platform == DeploymentTarget.KUBERNETES:
            rollback_plan["procedures"] = {
                "steps": [
                    "1. Check deployment history: kubectl rollout history",
                    "2. Rollback: kubectl rollout undo deployment/agent",
                    "3. Verify pods are healthy",
                    "4. Test endpoints",
                    "5. Update monitoring"
                ],
                "automation": "Flux/ArgoCD automatic rollback",
                "time_estimate": "< 10 minutes"
            }
        
        # Validation steps
        rollback_plan["validation"] = {
            "health_checks": [
                "Endpoint availability",
                "Error rate < 1%",
                "Response time < baseline"
            ],
            "functional_tests": [
                "Smoke tests pass",
                "Critical user journeys work",
                "Integrations functional"
            ],
            "data_integrity": [
                "No data loss",
                "Consistency checks pass",
                "Backups available"
            ]
        }
        
        # Communication plan
        rollback_plan["communication"] = {
            "internal": [
                "Engineering team - Slack alert",
                "Product team - Email notification",
                "Leadership - Status page update"
            ],
            "external": [
                "Status page - Incident notification",
                "Customer support - Talking points",
                "Major customers - Direct contact"
            ],
            "templates": {
                "initial": "We're experiencing issues with the latest deployment and are rolling back",
                "progress": "Rollback in progress, ETA: {time}",
                "complete": "Rollback completed, services restored"
            }
        }
        
        return rollback_plan
    
    async def _generate_deployment_scripts(self, deployment_package: DeploymentPackage) -> Dict[str, str]:
        """Generate deployment automation scripts."""
        scripts = {}
        
        # Main deployment script
        if deployment_package.target_platform == DeploymentTarget.CLOUD_RUN:
            scripts["deploy.sh"] = """#!/bin/bash
set -e

# Configuration
PROJECT_ID="${PROJECT_ID}"
SERVICE_NAME="${SERVICE_NAME}"
REGION="${REGION:-us-central1}"
IMAGE="${IMAGE}"

# Build and push image
echo "Building container image..."
docker build -t ${IMAGE} .
docker push ${IMAGE}

# Deploy to Cloud Run
echo "Deploying to Cloud Run..."
gcloud run deploy ${SERVICE_NAME} \\
    --image ${IMAGE} \\
    --region ${REGION} \\
    --platform managed \\
    --allow-unauthenticated \\
    --memory 2Gi \\
    --cpu 2 \\
    --timeout 3600 \\
    --max-instances 100

echo "Deployment complete!"
"""
        
        # Environment setup script
        scripts["setup_env.sh"] = """#!/bin/bash
# Environment setup script

# Install dependencies
pip install -r requirements.txt

# Setup configuration
cp config/${ENVIRONMENT}.yaml config/active.yaml

# Initialize secrets
gcloud secrets versions access latest --secret="api-key" > .env

echo "Environment setup complete!"
"""
        
        # Health check script
        scripts["health_check.sh"] = """#!/bin/bash
# Health check script

ENDPOINT="${ENDPOINT}/health"
MAX_RETRIES=30
RETRY_DELAY=10

for i in $(seq 1 $MAX_RETRIES); do
    response=$(curl -s -o /dev/null -w "%{http_code}" $ENDPOINT)
    if [ $response -eq 200 ]; then
        echo "Health check passed!"
        exit 0
    fi
    echo "Attempt $i/$MAX_RETRIES failed, retrying in ${RETRY_DELAY}s..."
    sleep $RETRY_DELAY
done

echo "Health check failed after $MAX_RETRIES attempts"
exit 1
"""
        
        # Rollback script
        scripts["rollback.sh"] = """#!/bin/bash
# Rollback script

REVISION="${1:-PREVIOUS}"

echo "Rolling back to revision: $REVISION"
gcloud run services update-traffic ${SERVICE_NAME} \\
    --to-revisions=${REVISION}=100 \\
    --region=${REGION}

# Verify rollback
./health_check.sh
"""
        
        return scripts
    
    async def _create_ci_cd_pipeline(self, deployment_package: DeploymentPackage) -> Dict[str, Any]:
        """Create CI/CD pipeline configuration."""
        pipeline = {
            "provider": "cloudbuild",  # or github_actions, gitlab_ci, jenkins
            "triggers": {},
            "stages": [],
            "artifacts": {},
            "notifications": {}
        }
        
        # Pipeline triggers
        pipeline["triggers"] = {
            "push": {
                "branches": ["main", "develop"],
                "paths": ["src/**", "requirements.txt", "Dockerfile"]
            },
            "pull_request": {
                "target_branches": ["main"],
                "require_approval": True
            },
            "schedule": {
                "cron": "0 2 * * SUN",  # Weekly security scan
                "job": "security_scan"
            }
        }
        
        # Pipeline stages
        pipeline["stages"] = [
            {
                "name": "build",
                "steps": [
                    {"name": "checkout", "action": "git clone"},
                    {"name": "install", "action": "pip install -r requirements.txt"},
                    {"name": "lint", "action": "pylint src/"},
                    {"name": "test", "action": "pytest tests/"}
                ]
            },
            {
                "name": "security",
                "steps": [
                    {"name": "dependency_scan", "action": "safety check"},
                    {"name": "code_scan", "action": "bandit -r src/"},
                    {"name": "container_scan", "action": "trivy image"}
                ]
            },
            {
                "name": "package",
                "steps": [
                    {"name": "build_image", "action": "docker build"},
                    {"name": "push_image", "action": "docker push"},
                    {"name": "create_artifacts", "action": "package artifacts"}
                ]
            },
            {
                "name": "deploy",
                "steps": [
                    {"name": "deploy_staging", "action": "deploy to staging", "environment": "staging"},
                    {"name": "run_tests", "action": "integration tests"},
                    {"name": "deploy_production", "action": "deploy to production", "manual": True}
                ]
            }
        ]
        
        # Artifact management
        pipeline["artifacts"] = {
            "storage": "artifact_registry",
            "retention": "30 days",
            "types": ["docker_images", "test_reports", "deployment_configs"]
        }
        
        # Notifications
        pipeline["notifications"] = {
            "channels": ["email", "slack"],
            "events": ["pipeline_start", "pipeline_failure", "deployment_success"],
            "recipients": {
                "email": ["team@example.com"],
                "slack": ["#deployments", "#alerts"]
            }
        }
        
        # Generate pipeline file (example for Cloud Build)
        pipeline["config_file"] = """
steps:
  # Build
  - name: 'gcr.io/cloud-builders/docker'
    args: ['build', '-t', 'gcr.io/$PROJECT_ID/agent:$COMMIT_SHA', '.']
  
  # Test
  - name: 'python:3.11'
    entrypoint: 'bash'
    args: ['-c', 'pip install -r requirements.txt && pytest']
  
  # Push
  - name: 'gcr.io/cloud-builders/docker'
    args: ['push', 'gcr.io/$PROJECT_ID/agent:$COMMIT_SHA']
  
  # Deploy
  - name: 'gcr.io/cloud-builders/gcloud'
    args:
      - 'run'
      - 'deploy'
      - 'agent-service'
      - '--image=gcr.io/$PROJECT_ID/agent:$COMMIT_SHA'
      - '--region=us-central1'

images:
  - 'gcr.io/$PROJECT_ID/agent:$COMMIT_SHA'
"""
        
        return pipeline
    
    async def _create_validation_checklist(self, deployment_package: DeploymentPackage) -> List[Dict[str, Any]]:
        """Create deployment validation checklist."""
        checklist = [
            {
                "category": "Pre-deployment",
                "items": [
                    {"task": "Code review completed", "required": True},
                    {"task": "Tests passing (>95% coverage)", "required": True},
                    {"task": "Security scan clean", "required": True},
                    {"task": "Documentation updated", "required": True},
                    {"task": "Change log prepared", "required": True}
                ]
            },
            {
                "category": "Infrastructure",
                "items": [
                    {"task": "Resources provisioned", "required": True},
                    {"task": "Networking configured", "required": True},
                    {"task": "SSL certificates valid", "required": True},
                    {"task": "Backup systems operational", "required": True},
                    {"task": "Monitoring configured", "required": True}
                ]
            },
            {
                "category": "Deployment",
                "items": [
                    {"task": "Deployment scripts tested", "required": True},
                    {"task": "Rollback plan verified", "required": True},
                    {"task": "Health checks passing", "required": True},
                    {"task": "Smoke tests completed", "required": True},
                    {"task": "Performance baseline established", "required": False}
                ]
            },
            {
                "category": "Post-deployment",
                "items": [
                    {"task": "Application accessible", "required": True},
                    {"task": "All endpoints responding", "required": True},
                    {"task": "Error rate < 1%", "required": True},
                    {"task": "Latency within SLA", "required": True},
                    {"task": "Alerts configured", "required": True}
                ]
            },
            {
                "category": "Communication",
                "items": [
                    {"task": "Team notified", "required": True},
                    {"task": "Status page updated", "required": False},
                    {"task": "Customer communication sent", "required": False},
                    {"task": "Documentation published", "required": True},
                    {"task": "Support team briefed", "required": True}
                ]
            }
        ]
        
        # Add platform-specific items
        if deployment_package.target_platform == DeploymentTarget.KUBERNETES:
            checklist.append({
                "category": "Kubernetes-specific",
                "items": [
                    {"task": "Pods healthy and running", "required": True},
                    {"task": "Services exposed correctly", "required": True},
                    {"task": "Ingress configured", "required": True},
                    {"task": "Resource limits set", "required": True},
                    {"task": "HPA configured", "required": True}
                ]
            })
        
        return checklist
    
    async def _generate_recommendations(self,
                                      deployment_package: DeploymentPackage,
                                      context: Any) -> List[str]:
        """Generate deployment recommendations."""
        recommendations = []
        
        # Platform-specific recommendations
        if deployment_package.target_platform == DeploymentTarget.CLOUD_RUN:
            recommendations.append(
                "Use Cloud Run's built-in autoscaling for cost-effective scaling"
            )
            recommendations.append(
                "Enable Cloud Run's CPU allocation for background tasks"
            )
        elif deployment_package.target_platform == DeploymentTarget.KUBERNETES:
            recommendations.append(
                "Implement pod disruption budgets for high availability"
            )
            recommendations.append(
                "Use Kubernetes operators for complex stateful workloads"
            )
        
        # Security recommendations
        if deployment_package.security_config.get("authentication", {}).get("type") == "api_key":
            recommendations.append(
                "Consider upgrading to OAuth2 for better security"
            )
        
        if deployment_package.security_config.get("vulnerability_management", {}).get("scanning", {}).get("frequency") == "weekly":
            recommendations.append(
                "Increase vulnerability scanning to daily for production environments"
            )
        
        # Monitoring recommendations
        if deployment_package.monitoring_config.get("slo"):
            recommendations.append(
                "Implement error budgets based on SLOs for better reliability"
            )
            recommendations.append(
                "Use SLO burn rate alerts for proactive incident management"
            )
        
        # Scaling recommendations
        if deployment_package.scaling_config["strategy"] == ScalingStrategy.PREDICTIVE:
            recommendations.append(
                "Train predictive models on historical traffic patterns"
            )
            recommendations.append(
                "Implement pre-warming for predictable traffic spikes"
            )
        
        # Cost optimization
        recommendations.append(
            "Use spot/preemptible instances for non-critical workloads"
        )
        recommendations.append(
            "Implement resource tagging for cost allocation"
        )
        
        # Operational excellence
        recommendations.append(
            "Practice disaster recovery drills quarterly"
        )
        recommendations.append(
            "Automate routine maintenance tasks"
        )
        recommendations.append(
            "Implement progressive rollouts for safer deployments"
        )
        
        return recommendations