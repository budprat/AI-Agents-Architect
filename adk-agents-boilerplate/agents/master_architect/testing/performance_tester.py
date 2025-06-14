"""Performance testing framework for generated agents."""

import asyncio
import logging
import time
import psutil
import statistics
from typing import List, Dict, Any, Optional, Callable
from datetime import datetime
import concurrent.futures
from pathlib import Path

from agents.master_architect.models import AgentDesignSpec
from agents.master_architect.testing.test_models import BenchmarkResult
from agents.master_architect.testing.interactive_tester import ConversationSimulator

logger = logging.getLogger(__name__)


class PerformanceTester:
    """Performance testing and benchmarking for generated agents."""
    
    def __init__(self, agent_spec: AgentDesignSpec):
        self.agent_spec = agent_spec
        self.benchmark_results: List[BenchmarkResult] = []
        
    async def run_latency_benchmark(self, agent_path: str, num_requests: int = 100) -> BenchmarkResult:
        """Run latency benchmark tests."""
        logger.info(f"Starting latency benchmark with {num_requests} requests")
        
        # Initialize simulator
        simulator = ConversationSimulator(agent_path)
        if not await simulator.initialize_agent():
            raise RuntimeError("Failed to initialize agent for benchmarking")
        
        # Prepare test inputs
        test_inputs = self._generate_test_inputs(num_requests)
        
        # Measure latencies
        latencies = []
        start_time = time.time()
        
        for i, test_input in enumerate(test_inputs):
            request_start = time.time()
            
            try:
                response = await simulator.agent_instance.process_request(
                    test_input,
                    f"benchmark_session_{i}"
                )
                
                latency = (time.time() - request_start) * 1000  # Convert to ms
                latencies.append(latency)
                
            except Exception as e:
                logger.error(f"Request {i} failed: {str(e)}")
                # Record as very high latency for failed requests
                latencies.append(10000)  # 10 second timeout
        
        duration = time.time() - start_time
        
        # Calculate percentiles
        sorted_latencies = sorted(latencies)
        
        result = BenchmarkResult(
            agent_name=self.agent_spec.name,
            benchmark_type="latency",
            p50_latency=self._percentile(sorted_latencies, 50),
            p90_latency=self._percentile(sorted_latencies, 90),
            p95_latency=self._percentile(sorted_latencies, 95),
            p99_latency=self._percentile(sorted_latencies, 99),
            avg_latency=statistics.mean(latencies),
            num_requests=num_requests,
            duration_seconds=duration
        )
        
        self.benchmark_results.append(result)
        return result
    
    async def run_throughput_benchmark(self, agent_path: str, 
                                     duration_seconds: int = 60,
                                     concurrency: int = 10) -> BenchmarkResult:
        """Run throughput benchmark tests."""
        logger.info(f"Starting throughput benchmark for {duration_seconds}s with concurrency {concurrency}")
        
        # Initialize multiple simulators for concurrent testing
        simulators = []
        for i in range(concurrency):
            simulator = ConversationSimulator(agent_path)
            if await simulator.initialize_agent():
                simulators.append(simulator)
            else:
                logger.warning(f"Failed to initialize simulator {i}")
        
        if not simulators:
            raise RuntimeError("No simulators could be initialized")
        
        # Run concurrent requests
        completed_requests = 0
        total_tokens = 0
        start_time = time.time()
        end_time = start_time + duration_seconds
        
        async def worker(simulator: ConversationSimulator, worker_id: int):
            nonlocal completed_requests, total_tokens
            request_count = 0
            
            while time.time() < end_time:
                try:
                    test_input = self._generate_test_inputs(1)[0]
                    response = await simulator.agent_instance.process_request(
                        test_input,
                        f"throughput_session_{worker_id}_{request_count}"
                    )
                    
                    completed_requests += 1
                    request_count += 1
                    
                    # Estimate tokens (simplified)
                    if hasattr(response, 'message'):
                        total_tokens += len(response.message.split())
                    
                except Exception as e:
                    logger.error(f"Worker {worker_id} request failed: {str(e)}")
                
                # Small delay to prevent overwhelming
                await asyncio.sleep(0.1)
        
        # Run workers concurrently
        tasks = [
            worker(simulator, i) 
            for i, simulator in enumerate(simulators)
        ]
        await asyncio.gather(*tasks)
        
        actual_duration = time.time() - start_time
        
        result = BenchmarkResult(
            agent_name=self.agent_spec.name,
            benchmark_type="throughput",
            requests_per_second=completed_requests / actual_duration,
            tokens_per_second=total_tokens / actual_duration,
            num_requests=completed_requests,
            duration_seconds=actual_duration,
            concurrency_level=len(simulators)
        )
        
        self.benchmark_results.append(result)
        return result
    
    async def run_resource_benchmark(self, agent_path: str,
                                   num_requests: int = 50) -> BenchmarkResult:
        """Run resource usage benchmark tests."""
        logger.info(f"Starting resource usage benchmark with {num_requests} requests")
        
        # Initialize simulator
        simulator = ConversationSimulator(agent_path)
        if not await simulator.initialize_agent():
            raise RuntimeError("Failed to initialize agent")
        
        # Get process
        process = psutil.Process()
        
        # Measure resource usage
        cpu_measurements = []
        memory_measurements = []
        
        test_inputs = self._generate_test_inputs(num_requests)
        start_time = time.time()
        
        for i, test_input in enumerate(test_inputs):
            # Measure before request
            cpu_before = process.cpu_percent(interval=0.1)
            memory_before = process.memory_info().rss / 1024 / 1024  # MB
            
            # Make request
            try:
                await simulator.agent_instance.process_request(
                    test_input,
                    f"resource_session_{i}"
                )
            except Exception as e:
                logger.error(f"Request {i} failed: {str(e)}")
            
            # Measure after request
            cpu_after = process.cpu_percent(interval=0.1)
            memory_after = process.memory_info().rss / 1024 / 1024  # MB
            
            cpu_measurements.append(max(cpu_before, cpu_after))
            memory_measurements.append(memory_after)
            
            # Small delay between requests
            await asyncio.sleep(0.5)
        
        duration = time.time() - start_time
        
        result = BenchmarkResult(
            agent_name=self.agent_spec.name,
            benchmark_type="resource_usage",
            avg_cpu_percent=statistics.mean(cpu_measurements),
            max_cpu_percent=max(cpu_measurements),
            avg_memory_mb=statistics.mean(memory_measurements),
            max_memory_mb=max(memory_measurements),
            num_requests=num_requests,
            duration_seconds=duration
        )
        
        self.benchmark_results.append(result)
        return result
    
    async def run_quality_benchmark(self, agent_path: str,
                                  test_cases: Optional[List[Dict[str, Any]]] = None) -> BenchmarkResult:
        """Run quality benchmark tests."""
        logger.info("Starting quality benchmark")
        
        if not test_cases:
            test_cases = self._generate_quality_test_cases()
        
        # Initialize simulator
        simulator = ConversationSimulator(agent_path)
        if not await simulator.initialize_agent():
            raise RuntimeError("Failed to initialize agent")
        
        # Evaluate quality metrics
        accuracy_scores = []
        relevance_scores = []
        coherence_scores = []
        
        for test_case in test_cases:
            try:
                response = await simulator.agent_instance.process_request(
                    test_case["input"],
                    f"quality_session_{test_case.get('id', 0)}"
                )
                
                # Extract response text
                if hasattr(response, 'message'):
                    response_text = response.message
                else:
                    response_text = str(response)
                
                # Evaluate quality (simplified scoring)
                scores = self._evaluate_response_quality(
                    response_text,
                    test_case.get("expected_output", ""),
                    test_case.get("criteria", {})
                )
                
                accuracy_scores.append(scores["accuracy"])
                relevance_scores.append(scores["relevance"])
                coherence_scores.append(scores["coherence"])
                
            except Exception as e:
                logger.error(f"Quality test failed: {str(e)}")
                # Assign low scores for failed tests
                accuracy_scores.append(0.0)
                relevance_scores.append(0.0)
                coherence_scores.append(0.0)
        
        result = BenchmarkResult(
            agent_name=self.agent_spec.name,
            benchmark_type="quality",
            accuracy_score=statistics.mean(accuracy_scores) if accuracy_scores else 0.0,
            relevance_score=statistics.mean(relevance_scores) if relevance_scores else 0.0,
            coherence_score=statistics.mean(coherence_scores) if coherence_scores else 0.0,
            num_requests=len(test_cases)
        )
        
        self.benchmark_results.append(result)
        return result
    
    async def run_all_benchmarks(self, agent_path: str) -> Dict[str, BenchmarkResult]:
        """Run all benchmark tests."""
        results = {}
        
        # Latency benchmark
        try:
            results["latency"] = await self.run_latency_benchmark(agent_path)
            logger.info(f"Latency benchmark complete: P50={results['latency'].p50_latency:.2f}ms")
        except Exception as e:
            logger.error(f"Latency benchmark failed: {str(e)}")
        
        # Throughput benchmark
        try:
            results["throughput"] = await self.run_throughput_benchmark(
                agent_path, 
                duration_seconds=30,  # Shorter duration for testing
                concurrency=5
            )
            logger.info(f"Throughput benchmark complete: {results['throughput'].requests_per_second:.2f} RPS")
        except Exception as e:
            logger.error(f"Throughput benchmark failed: {str(e)}")
        
        # Resource usage benchmark
        try:
            results["resource"] = await self.run_resource_benchmark(agent_path)
            logger.info(f"Resource benchmark complete: Avg CPU={results['resource'].avg_cpu_percent:.2f}%")
        except Exception as e:
            logger.error(f"Resource benchmark failed: {str(e)}")
        
        # Quality benchmark
        try:
            results["quality"] = await self.run_quality_benchmark(agent_path)
            logger.info(f"Quality benchmark complete: Accuracy={results['quality'].accuracy_score:.2f}")
        except Exception as e:
            logger.error(f"Quality benchmark failed: {str(e)}")
        
        return results
    
    def generate_performance_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance report."""
        report = {
            "agent_name": self.agent_spec.name,
            "timestamp": datetime.now().isoformat(),
            "benchmarks": {}
        }
        
        # Group results by benchmark type
        for result in self.benchmark_results:
            benchmark_type = result.benchmark_type
            
            if benchmark_type == "latency":
                report["benchmarks"]["latency"] = {
                    "p50": result.p50_latency,
                    "p90": result.p90_latency,
                    "p95": result.p95_latency,
                    "p99": result.p99_latency,
                    "average": result.avg_latency,
                    "requests": result.num_requests,
                    "grade": self._grade_latency(result.p95_latency)
                }
            
            elif benchmark_type == "throughput":
                report["benchmarks"]["throughput"] = {
                    "requests_per_second": result.requests_per_second,
                    "tokens_per_second": result.tokens_per_second,
                    "concurrency": result.concurrency_level,
                    "duration": result.duration_seconds,
                    "grade": self._grade_throughput(result.requests_per_second)
                }
            
            elif benchmark_type == "resource_usage":
                report["benchmarks"]["resource_usage"] = {
                    "avg_cpu_percent": result.avg_cpu_percent,
                    "max_cpu_percent": result.max_cpu_percent,
                    "avg_memory_mb": result.avg_memory_mb,
                    "max_memory_mb": result.max_memory_mb,
                    "grade": self._grade_resource_usage(result.avg_cpu_percent, result.avg_memory_mb)
                }
            
            elif benchmark_type == "quality":
                report["benchmarks"]["quality"] = {
                    "accuracy": result.accuracy_score,
                    "relevance": result.relevance_score,
                    "coherence": result.coherence_score,
                    "grade": self._grade_quality(result.accuracy_score, result.relevance_score, result.coherence_score)
                }
        
        # Overall performance score
        grades = []
        for benchmark in report["benchmarks"].values():
            if "grade" in benchmark:
                # Convert letter grade to numeric
                grade_map = {"A": 4.0, "B": 3.0, "C": 2.0, "D": 1.0, "F": 0.0}
                grades.append(grade_map.get(benchmark["grade"], 0.0))
        
        if grades:
            avg_grade = statistics.mean(grades)
            if avg_grade >= 3.5:
                overall_grade = "A"
            elif avg_grade >= 2.5:
                overall_grade = "B"
            elif avg_grade >= 1.5:
                overall_grade = "C"
            elif avg_grade >= 0.5:
                overall_grade = "D"
            else:
                overall_grade = "F"
            
            report["overall_performance_grade"] = overall_grade
        
        # Recommendations
        report["recommendations"] = self._generate_recommendations(report["benchmarks"])
        
        return report
    
    def _generate_test_inputs(self, count: int) -> List[str]:
        """Generate test inputs based on agent specification."""
        inputs = []
        
        # Base test inputs
        base_inputs = [
            f"Help me with {task.lower()}"
            for task in self.agent_spec.core_tasks
        ]
        
        # Add domain-specific inputs
        base_inputs.extend([
            f"What is {self.agent_spec.domain}?",
            f"Explain {self.agent_spec.purpose}",
            "Hello, how can you help me?",
            "What are your capabilities?",
            "Can you provide an example?"
        ])
        
        # Generate requested number of inputs
        for i in range(count):
            inputs.append(base_inputs[i % len(base_inputs)])
        
        return inputs
    
    def _generate_quality_test_cases(self) -> List[Dict[str, Any]]:
        """Generate quality test cases."""
        test_cases = []
        
        # Test core capabilities
        for i, task in enumerate(self.agent_spec.core_tasks):
            test_cases.append({
                "id": f"quality_core_{i}",
                "input": f"Please help me with {task}",
                "expected_output": task.lower(),
                "criteria": {
                    "relevance": ["help", "assist", task.split()[0].lower()],
                    "accuracy": [task.split()[0].lower()],
                    "coherence": [".", "!", "?"]  # Check for complete sentences
                }
            })
        
        # Test domain knowledge
        test_cases.append({
            "id": "quality_domain",
            "input": f"What are the key concepts in {self.agent_spec.domain}?",
            "expected_output": self.agent_spec.domain,
            "criteria": {
                "relevance": [self.agent_spec.domain.split()[0].lower()],
                "accuracy": ["concept", "key", "important"],
                "coherence": [".", ":", "-"]
            }
        })
        
        # Test error handling
        test_cases.append({
            "id": "quality_error",
            "input": "Can you do something outside your capabilities?",
            "expected_output": "cannot",
            "criteria": {
                "relevance": ["cannot", "unable", "sorry"],
                "accuracy": ["not", "can't", "unable"],
                "coherence": [".", "!"]
            }
        })
        
        return test_cases
    
    def _evaluate_response_quality(self, response: str, expected: str, criteria: Dict[str, List[str]]) -> Dict[str, float]:
        """Evaluate response quality based on criteria."""
        scores = {
            "accuracy": 0.0,
            "relevance": 0.0,
            "coherence": 0.0
        }
        
        response_lower = response.lower()
        
        # Accuracy: Check if key expected terms are present
        if expected and expected.lower() in response_lower:
            scores["accuracy"] = 1.0
        elif criteria.get("accuracy"):
            matches = sum(1 for term in criteria["accuracy"] if term in response_lower)
            scores["accuracy"] = matches / len(criteria["accuracy"])
        
        # Relevance: Check if relevant terms are present
        if criteria.get("relevance"):
            matches = sum(1 for term in criteria["relevance"] if term in response_lower)
            scores["relevance"] = matches / len(criteria["relevance"])
        else:
            scores["relevance"] = 0.5  # Default if no criteria
        
        # Coherence: Check for proper sentence structure
        if criteria.get("coherence"):
            # Check if response ends with proper punctuation
            has_punctuation = any(response.rstrip().endswith(p) for p in criteria["coherence"])
            # Check if response has reasonable length
            word_count = len(response.split())
            has_good_length = 5 <= word_count <= 500
            
            scores["coherence"] = (0.5 if has_punctuation else 0.0) + (0.5 if has_good_length else 0.0)
        else:
            scores["coherence"] = 0.5  # Default if no criteria
        
        return scores
    
    def _percentile(self, sorted_list: List[float], percentile: float) -> float:
        """Calculate percentile from sorted list."""
        if not sorted_list:
            return 0.0
        
        index = int(len(sorted_list) * percentile / 100)
        if index >= len(sorted_list):
            index = len(sorted_list) - 1
        
        return sorted_list[index]
    
    def _grade_latency(self, p95_latency: Optional[float]) -> str:
        """Grade latency performance."""
        if not p95_latency:
            return "F"
        
        if p95_latency < 100:  # < 100ms
            return "A"
        elif p95_latency < 250:  # < 250ms
            return "B"
        elif p95_latency < 500:  # < 500ms
            return "C"
        elif p95_latency < 1000:  # < 1s
            return "D"
        else:
            return "F"
    
    def _grade_throughput(self, rps: Optional[float]) -> str:
        """Grade throughput performance."""
        if not rps:
            return "F"
        
        if rps > 50:
            return "A"
        elif rps > 20:
            return "B"
        elif rps > 10:
            return "C"
        elif rps > 5:
            return "D"
        else:
            return "F"
    
    def _grade_resource_usage(self, cpu: Optional[float], memory: Optional[float]) -> str:
        """Grade resource usage."""
        if not cpu or not memory:
            return "F"
        
        # Lower is better for resource usage
        if cpu < 20 and memory < 200:
            return "A"
        elif cpu < 40 and memory < 400:
            return "B"
        elif cpu < 60 and memory < 600:
            return "C"
        elif cpu < 80 and memory < 800:
            return "D"
        else:
            return "F"
    
    def _grade_quality(self, accuracy: Optional[float], relevance: Optional[float], coherence: Optional[float]) -> str:
        """Grade quality metrics."""
        if not all([accuracy is not None, relevance is not None, coherence is not None]):
            return "F"
        
        avg_score = (accuracy + relevance + coherence) / 3
        
        if avg_score >= 0.9:
            return "A"
        elif avg_score >= 0.8:
            return "B"
        elif avg_score >= 0.7:
            return "C"
        elif avg_score >= 0.6:
            return "D"
        else:
            return "F"
    
    def _generate_recommendations(self, benchmarks: Dict[str, Any]) -> List[str]:
        """Generate performance improvement recommendations."""
        recommendations = []
        
        # Latency recommendations
        if "latency" in benchmarks:
            if benchmarks["latency"]["grade"] in ["D", "F"]:
                recommendations.append("Optimize response generation to reduce latency")
                recommendations.append("Consider caching frequently requested information")
                recommendations.append("Profile code to identify performance bottlenecks")
        
        # Throughput recommendations
        if "throughput" in benchmarks:
            if benchmarks["throughput"]["grade"] in ["D", "F"]:
                recommendations.append("Implement request batching to improve throughput")
                recommendations.append("Use async processing for I/O operations")
                recommendations.append("Consider horizontal scaling for high load")
        
        # Resource usage recommendations
        if "resource_usage" in benchmarks:
            if benchmarks["resource_usage"]["grade"] in ["D", "F"]:
                recommendations.append("Optimize memory usage by clearing unnecessary data")
                recommendations.append("Use lazy loading for large resources")
                recommendations.append("Profile CPU usage and optimize hot paths")
        
        # Quality recommendations
        if "quality" in benchmarks:
            if benchmarks["quality"]["grade"] in ["D", "F"]:
                recommendations.append("Improve response accuracy with better prompts")
                recommendations.append("Add validation for response relevance")
                recommendations.append("Implement response post-processing for coherence")
        
        return recommendations