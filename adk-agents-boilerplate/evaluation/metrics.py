from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import asyncio
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)


@dataclass
class AgentMetrics:
    """Metrics for a single agent."""
    agent_name: str
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    total_execution_time: float = 0.0
    min_execution_time: Optional[float] = None
    max_execution_time: Optional[float] = None
    avg_execution_time: float = 0.0
    error_types: Dict[str, int] = field(default_factory=dict)
    tools_usage: Dict[str, int] = field(default_factory=dict)
    complexity_distribution: Dict[str, int] = field(default_factory=dict)
    first_request_time: Optional[datetime] = None
    last_request_time: Optional[datetime] = None
    
    def update(self, execution_time: float, success: bool, error_type: Optional[str] = None,
               tools_used: List[str] = None, complexity: Optional[str] = None):
        """Update metrics with a new request."""
        self.total_requests += 1
        self.total_execution_time += execution_time
        
        if success:
            self.successful_requests += 1
        else:
            self.failed_requests += 1
            if error_type:
                self.error_types[error_type] = self.error_types.get(error_type, 0) + 1
        
        # Update execution time stats
        if self.min_execution_time is None or execution_time < self.min_execution_time:
            self.min_execution_time = execution_time
        if self.max_execution_time is None or execution_time > self.max_execution_time:
            self.max_execution_time = execution_time
        self.avg_execution_time = self.total_execution_time / self.total_requests
        
        # Update tools usage
        if tools_used:
            for tool in tools_used:
                self.tools_usage[tool] = self.tools_usage.get(tool, 0) + 1
        
        # Update complexity distribution
        if complexity:
            self.complexity_distribution[complexity] = self.complexity_distribution.get(complexity, 0) + 1
        
        # Update timestamps
        now = datetime.utcnow()
        if self.first_request_time is None:
            self.first_request_time = now
        self.last_request_time = now
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate."""
        if self.total_requests == 0:
            return 0.0
        return self.successful_requests / self.total_requests
    
    @property
    def uptime(self) -> Optional[timedelta]:
        """Calculate uptime from first to last request."""
        if self.first_request_time and self.last_request_time:
            return self.last_request_time - self.first_request_time
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for reporting."""
        return {
            "agent_name": self.agent_name,
            "total_requests": self.total_requests,
            "successful_requests": self.successful_requests,
            "failed_requests": self.failed_requests,
            "success_rate": self.success_rate,
            "execution_time": {
                "total": self.total_execution_time,
                "min": self.min_execution_time,
                "max": self.max_execution_time,
                "avg": self.avg_execution_time
            },
            "error_types": self.error_types,
            "tools_usage": self.tools_usage,
            "complexity_distribution": self.complexity_distribution,
            "uptime_seconds": self.uptime.total_seconds() if self.uptime else 0,
            "first_request": self.first_request_time.isoformat() if self.first_request_time else None,
            "last_request": self.last_request_time.isoformat() if self.last_request_time else None
        }


class MetricsCollector:
    """
    Collects and aggregates metrics across all agents.
    Inspired by Google ADK's evaluation approach.
    """
    
    def __init__(self):
        self.agent_metrics: Dict[str, AgentMetrics] = {}
        self.global_metrics = {
            "total_requests": 0,
            "total_successful": 0,
            "total_failed": 0,
            "start_time": datetime.utcnow(),
            "request_distribution": defaultdict(int),  # Requests per minute
            "concurrent_requests": 0,
            "max_concurrent_requests": 0
        }
        self._lock = asyncio.Lock()
    
    async def record_request_start(self, agent_name: str) -> str:
        """Record the start of a request."""
        async with self._lock:
            request_id = f"{agent_name}_{datetime.utcnow().timestamp()}"
            self.global_metrics["concurrent_requests"] += 1
            
            if self.global_metrics["concurrent_requests"] > self.global_metrics["max_concurrent_requests"]:
                self.global_metrics["max_concurrent_requests"] = self.global_metrics["concurrent_requests"]
            
            # Update request distribution
            minute_key = datetime.utcnow().strftime("%Y-%m-%d %H:%M")
            self.global_metrics["request_distribution"][minute_key] += 1
            
            return request_id
    
    async def record_request_end(
        self,
        agent_name: str,
        request_id: str,
        execution_time: float,
        success: bool,
        error_type: Optional[str] = None,
        tools_used: List[str] = None,
        complexity: Optional[str] = None
    ):
        """Record the end of a request with metrics."""
        async with self._lock:
            # Update global metrics
            self.global_metrics["total_requests"] += 1
            self.global_metrics["concurrent_requests"] -= 1
            
            if success:
                self.global_metrics["total_successful"] += 1
            else:
                self.global_metrics["total_failed"] += 1
            
            # Update agent-specific metrics
            if agent_name not in self.agent_metrics:
                self.agent_metrics[agent_name] = AgentMetrics(agent_name=agent_name)
            
            self.agent_metrics[agent_name].update(
                execution_time=execution_time,
                success=success,
                error_type=error_type,
                tools_used=tools_used,
                complexity=complexity
            )
            
            logger.debug(f"Recorded metrics for {agent_name}: success={success}, time={execution_time:.2f}s")
    
    def get_agent_metrics(self, agent_name: str) -> Optional[AgentMetrics]:
        """Get metrics for a specific agent."""
        return self.agent_metrics.get(agent_name)
    
    def get_all_metrics(self) -> Dict[str, Any]:
        """Get all collected metrics."""
        uptime = (datetime.utcnow() - self.global_metrics["start_time"]).total_seconds()
        
        return {
            "global": {
                "total_requests": self.global_metrics["total_requests"],
                "total_successful": self.global_metrics["total_successful"],
                "total_failed": self.global_metrics["total_failed"],
                "success_rate": self.global_metrics["total_successful"] / self.global_metrics["total_requests"]
                               if self.global_metrics["total_requests"] > 0 else 0,
                "uptime_seconds": uptime,
                "requests_per_minute": self.global_metrics["total_requests"] / (uptime / 60) if uptime > 0 else 0,
                "max_concurrent_requests": self.global_metrics["max_concurrent_requests"],
                "request_distribution": dict(self.global_metrics["request_distribution"])
            },
            "agents": {name: metrics.to_dict() for name, metrics in self.agent_metrics.items()}
        }
    
    def get_summary_report(self) -> str:
        """Generate a summary report of all metrics."""
        metrics = self.get_all_metrics()
        global_metrics = metrics["global"]
        
        lines = [
            "=== Metrics Summary Report ===",
            f"\nGlobal Metrics:",
            f"  Total Requests: {global_metrics['total_requests']}",
            f"  Success Rate: {global_metrics['success_rate']:.2%}",
            f"  Uptime: {global_metrics['uptime_seconds']:.0f} seconds",
            f"  Requests/minute: {global_metrics['requests_per_minute']:.2f}",
            f"  Max Concurrent: {global_metrics['max_concurrent_requests']}",
            "\nAgent Metrics:"
        ]
        
        for agent_name, agent_data in metrics["agents"].items():
            lines.extend([
                f"\n  {agent_name}:",
                f"    Requests: {agent_data['total_requests']}",
                f"    Success Rate: {agent_data['success_rate']:.2%}",
                f"    Avg Time: {agent_data['execution_time']['avg']:.2f}s",
                f"    Tools Used: {', '.join(agent_data['tools_usage'].keys()) if agent_data['tools_usage'] else 'None'}"
            ])
        
        return "\n".join(lines)
    
    def reset_metrics(self):
        """Reset all collected metrics."""
        self.agent_metrics.clear()
        self.global_metrics = {
            "total_requests": 0,
            "total_successful": 0,
            "total_failed": 0,
            "start_time": datetime.utcnow(),
            "request_distribution": defaultdict(int),
            "concurrent_requests": 0,
            "max_concurrent_requests": 0
        }
        logger.info("Metrics reset")


# Global metrics collector instance
metrics_collector = MetricsCollector()