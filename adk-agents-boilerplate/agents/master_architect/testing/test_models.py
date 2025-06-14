"""Data models for testing framework."""

from typing import List, Dict, Any, Optional, Literal
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class TestStatus(str, Enum):
    """Test execution status."""
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"


class TestType(str, Enum):
    """Types of tests."""
    UNIT = "unit"
    INTEGRATION = "integration"
    CONVERSATION = "conversation"
    PERFORMANCE = "performance"
    SECURITY = "security"
    E2E = "end_to_end"


class ConversationTurn(BaseModel):
    """Single turn in a conversation test."""
    user_input: str
    expected_response_pattern: Optional[str] = None
    expected_keywords: List[str] = Field(default_factory=list)
    forbidden_keywords: List[str] = Field(default_factory=list)
    max_response_time: Optional[float] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class TestScenario(BaseModel):
    """Complete test scenario definition."""
    id: str
    name: str
    description: str
    test_type: TestType
    agent_name: str
    conversation_turns: List[ConversationTurn] = Field(default_factory=list)
    setup_commands: List[str] = Field(default_factory=list)
    teardown_commands: List[str] = Field(default_factory=list)
    expected_capabilities: List[str] = Field(default_factory=list)
    timeout: float = Field(default=300.0)
    tags: List[str] = Field(default_factory=list)


class TestResult(BaseModel):
    """Result of a single test execution."""
    scenario_id: str
    status: TestStatus
    start_time: datetime
    end_time: Optional[datetime] = None
    duration_seconds: Optional[float] = None
    
    # Results
    passed_checks: int = 0
    failed_checks: int = 0
    error_message: Optional[str] = None
    stack_trace: Optional[str] = None
    
    # Conversation results
    conversation_log: List[Dict[str, Any]] = Field(default_factory=list)
    response_times: List[float] = Field(default_factory=list)
    
    # Performance metrics
    avg_response_time: Optional[float] = None
    max_response_time: Optional[float] = None
    min_response_time: Optional[float] = None
    tokens_used: Optional[int] = None
    
    # Quality metrics
    code_quality_score: Optional[float] = None
    security_issues: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Artifacts
    generated_files: List[str] = Field(default_factory=list)
    logs: List[str] = Field(default_factory=list)


class TestSuite(BaseModel):
    """Collection of test scenarios."""
    id: str
    name: str
    description: str
    scenarios: List[TestScenario]
    created_at: datetime = Field(default_factory=datetime.now)
    tags: List[str] = Field(default_factory=list)


class BenchmarkResult(BaseModel):
    """Performance benchmark results."""
    agent_name: str
    benchmark_type: Literal["latency", "throughput", "resource_usage", "quality"]
    
    # Latency metrics (ms)
    p50_latency: Optional[float] = None
    p90_latency: Optional[float] = None
    p95_latency: Optional[float] = None
    p99_latency: Optional[float] = None
    avg_latency: Optional[float] = None
    
    # Throughput metrics
    requests_per_second: Optional[float] = None
    tokens_per_second: Optional[float] = None
    
    # Resource usage
    avg_cpu_percent: Optional[float] = None
    max_cpu_percent: Optional[float] = None
    avg_memory_mb: Optional[float] = None
    max_memory_mb: Optional[float] = None
    
    # Quality metrics
    accuracy_score: Optional[float] = None
    relevance_score: Optional[float] = None
    coherence_score: Optional[float] = None
    
    # Test conditions
    num_requests: int = 0
    duration_seconds: float = 0
    concurrency_level: int = 1
    
    timestamp: datetime = Field(default_factory=datetime.now)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class QualityReport(BaseModel):
    """Quality assurance report for generated agent."""
    agent_name: str
    timestamp: datetime = Field(default_factory=datetime.now)
    
    # Code quality
    code_quality_score: float = Field(ge=0, le=100)
    linting_issues: List[Dict[str, Any]] = Field(default_factory=list)
    type_checking_issues: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Security
    security_score: float = Field(ge=0, le=100)
    vulnerabilities: List[Dict[str, Any]] = Field(default_factory=list)
    
    # Documentation
    documentation_coverage: float = Field(ge=0, le=100)
    missing_docs: List[str] = Field(default_factory=list)
    
    # Testing
    test_coverage: float = Field(ge=0, le=100)
    untested_functions: List[str] = Field(default_factory=list)
    
    # Compliance
    compliance_checks: Dict[str, bool] = Field(default_factory=dict)
    compliance_issues: List[str] = Field(default_factory=list)
    
    # Performance
    performance_grade: Literal["A", "B", "C", "D", "F"] = "C"
    performance_issues: List[str] = Field(default_factory=list)
    
    # Overall
    overall_score: float = Field(ge=0, le=100)
    ready_for_production: bool = False
    recommendations: List[str] = Field(default_factory=list)