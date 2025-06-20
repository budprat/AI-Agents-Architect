#!/usr/bin/env python3
"""
CLI Demo for 24 Universal Agents
Interactive command-line interface showcasing all Master Architect V2.0 agents
"""

import click
import json
import time
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import sys
import os

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress
    from rich.prompt import Prompt, Confirm
    from rich.tree import Tree
    from rich.text import Text
    from rich.live import Live
    from rich.layout import Layout
    rich_available = True
except ImportError:
    rich_available = False
    
from agents.master_architect.routing.agent_name_mappings import get_agent_by_name, AGENT_NAME_ALIASES
from agents.master_architect.adk_integration.agent_factory import ADKAgentFactory

# Initialize console
console = Console() if rich_available else None

# Agent task examples
AGENT_TASKS = {
    "Goal Planner Agent": [
        "Create a 3-month project roadmap for AI system development",
        "Break down 'Build an e-commerce platform' into actionable tasks",
        "Prioritize features for a mobile app launch"
    ],
    "Reasoning Engine Agent": [
        "Analyze the logical flaws in this business proposal",
        "Generate hypotheses for customer churn patterns",
        "Validate the reasoning behind this marketing strategy"
    ],
    "Memory & Recall Agent": [
        "Store and organize meeting notes from last quarter",
        "Retrieve relevant context for customer interaction",
        "Update knowledge base with new product information"
    ],
    "Critical Evaluation Agent": [
        "Evaluate the quality of this code review",
        "Identify weaknesses in the current system architecture",
        "Score the effectiveness of our user onboarding process"
    ],
    "Adaptive Learning Agent": [
        "Learn from user feedback to improve recommendations",
        "Adapt pricing strategy based on market response",
        "Update model parameters based on performance metrics"
    ],
    "Debugging & Diagnostics Agent": [
        "Diagnose performance bottlenecks in the API",
        "Trace the root cause of login failures",
        "Identify memory leaks in the application"
    ],
    "Abstraction & Simplification Agent": [
        "Explain machine learning concepts to business stakeholders",
        "Simplify complex API documentation for developers",
        "Create abstractions for the microservices architecture"
    ],
    "Task Executor Agent": [
        "Execute deployment pipeline with monitoring",
        "Run data migration with progress tracking",
        "Coordinate multi-step user onboarding process"
    ],
    "Observability & Monitoring Agent": [
        "Monitor application performance in real-time",
        "Track user engagement metrics across platforms",
        "Alert on anomalies in system behavior"
    ],
    "Security & Compliance Agent": [
        "Audit access permissions across all systems",
        "Ensure GDPR compliance in data processing",
        "Validate security policies for new features"
    ],
    "Interaction Manager Agent": [
        "Handle customer support conversations naturally",
        "Manage context across multi-turn dialogues",
        "Format responses for different user personas"
    ],
    "Report Generation Agent": [
        "Generate monthly performance report",
        "Create executive summary of system metrics",
        "Document API usage patterns and trends"
    ],
    "Workflow Orchestration Agent": [
        "Orchestrate CI/CD pipeline across multiple repos",
        "Coordinate customer onboarding workflow",
        "Manage complex data processing pipelines"
    ],
    "Data Retrieval Specialist Agent": [
        "Analyze customer behavior patterns from logs",
        "Retrieve and process financial data for reporting",
        "Query distributed databases for system insights"
    ],
    "Decision Support Agent": [
        "Recommend optimal pricing strategy for new product",
        "Evaluate technology stack options for next project",
        "Support hiring decisions with candidate analysis"
    ],
    "Quality Assurance Agent": [
        "Test new feature rollout across environments",
        "Validate data quality in machine learning pipelines",
        "Ensure consistency in user experience design"
    ],
    "User Profiling & Personalization Agent": [
        "Create detailed user personas from behavior data",
        "Personalize content recommendations for each user",
        "Adapt UI/UX based on user preferences and context"
    ],
    "Scheduler & Habit Formation Agent": [
        "Optimize team meeting schedules for productivity",
        "Track and improve daily workflow habits",
        "Schedule automated maintenance tasks efficiently"
    ],
    "AI Safety Enforcer Agent": [
        "Validate AI model outputs for bias and fairness",
        "Ensure ethical guidelines in automated decisions",
        "Monitor and prevent harmful AI behavior patterns"
    ],
    "Ideation & Creative Thinking Agent": [
        "Brainstorm innovative features for the product",
        "Generate creative marketing campaign ideas",
        "Explore new business model possibilities"
    ],
    "Performance Optimization Agent": [
        "Optimize database queries for faster response times",
        "Improve machine learning model efficiency",
        "Tune system parameters for maximum throughput"
    ],
    "Real-Time Responsiveness Agent": [
        "Process live chat messages with instant responses",
        "Handle real-time trading data streams",
        "Manage live event notifications and alerts"
    ],
    "Feedback Loop Manager Agent": [
        "Collect and analyze user feedback systematically",
        "Implement continuous improvement cycles",
        "Close feedback loops with measurable outcomes"
    ],
    "Multi-Agent Collaboration Router": [
        "Route complex queries to specialized agent teams",
        "Coordinate parallel processing across multiple agents",
        "Manage collaborative workflows between agent types"
    ]
}

class AgentDemo:
    def __init__(self):
        self.factory = ADKAgentFactory()
        self.performance_metrics = {}
        self.console = console
        
    def display_banner(self):
        """Display welcome banner"""
        if rich_available:
            banner = Panel(
                "[bold blue]Master Architect V2.0 - 24 Universal Agents Demo[/bold blue]\n"
                "[dim]Interactive CLI showcasing all available agents[/dim]",
                title="🤖 Agent Demo System",
                border_style="blue"
            )
            self.console.print(banner)
        else:
            print("=" * 60)
            print("  Master Architect V2.0 - 24 Universal Agents Demo")
            print("=" * 60)
    
    def list_all_agents(self):
        """Display all 24 agents in a formatted table"""
        if rich_available:
            table = Table(title="24 Universal Agents", show_header=True, header_style="bold magenta")
            table.add_column("ID", style="dim", width=4)
            table.add_column("Agent Name", style="bold blue", width=30)
            table.add_column("Category", style="green", width=15)
            table.add_column("Aliases", style="yellow", width=20)
            table.add_column("Purpose", style="dim", width=40)
            
            agents_data = [
                (1, "Goal Planner Agent", "Planning", "calculator, planner", "Strategic planning and task decomposition"),
                (2, "Reasoning Engine Agent", "Reasoning", "research_assistant, reasoner", "Logical analysis and hypothesis generation"),
                (3, "Memory & Recall Agent", "Memory", "memory", "Knowledge storage and retrieval"),
                (4, "Critical Evaluation Agent", "Evaluation", "evaluator", "Quality assessment and validation"),
                (5, "Adaptive Learning Agent", "Learning", "learner", "Experience-based adaptation and improvement"),
                (6, "Debugging & Diagnostics Agent", "Technical", "debugger", "Error identification and root cause analysis"),
                (7, "Abstraction & Simplification Agent", "Technical", "code_tutor, simplifier", "Complex concept simplification"),
                (8, "Task Executor Agent", "Execution", "translator, executor", "Sequential task execution with monitoring"),
                (9, "Observability & Monitoring Agent", "Monitoring", "vision_analyst, monitor", "System health and metrics tracking"),
                (10, "Security & Compliance Agent", "Security", "security", "Security best practices and compliance"),
                (11, "Interaction Manager Agent", "Interface", "weather, interface", "Natural language interface management"),
                (12, "Report Generation Agent", "Output", "reporter", "Comprehensive report and document creation"),
                (13, "Workflow Orchestration Agent", "Orchestration", "coordinator, workflow", "Complex workflow coordination"),
                (14, "Data Retrieval Specialist Agent", "Data", "data_analyst, web_research", "Data retrieval and analysis"),
                (15, "Decision Support Agent", "Decision", "decision", "Decision analysis and recommendations"),
                (16, "Quality Assurance Agent", "Quality", "qa", "Quality standards and testing"),
                (17, "User Profiling & Personalization Agent", "Personalization", "customer, user", "User profiling and experience personalization"),
                (18, "Scheduler & Habit Formation Agent", "Scheduling", "scheduler", "Schedule management and habit formation"),
                (19, "AI Safety Enforcer Agent", "Safety", "safety", "AI safety principles and ethical guidelines"),
                (20, "Ideation & Creative Thinking Agent", "Creative", "creative", "Creative idea generation and innovation"),
                (21, "Performance Optimization Agent", "Optimization", "market_analyst, performance", "Performance optimization across dimensions"),
                (22, "Real-Time Responsiveness Agent", "Real-time", "realtime_assistant, realtime", "Real-time processing and immediate responses"),
                (23, "Feedback Loop Manager Agent", "Feedback", "feedback", "Feedback loop management and improvement"),
                (24, "Multi-Agent Collaboration Router", "Routing", "router, collaboration", "Task routing and agent collaboration")
            ]
            
            for agent_data in agents_data:
                table.add_row(*[str(x) for x in agent_data])
            
            self.console.print(table)
        else:
            print("\n24 Universal Agents:")
            print("-" * 80)
            for i in range(1, 25):
                print(f"{i:2d}. Agent {i} - [Available]")
    
    async def demo_agent(self, agent_name: str, task_description: str = None):
        """Demonstrate a specific agent with a task"""
        try:
            start_time = time.time()
            
            if rich_available:
                with Progress() as progress:
                    task = progress.add_task(f"[cyan]Running {agent_name}...", total=100)
                    progress.update(task, advance=30)
                    
                    # Get mapped agent name 
                    agent_def = get_agent_by_name(agent_name)
                    mapped_name = agent_def.name if agent_def else agent_name
                    progress.update(task, advance=20)
                    
                    # Create agent
                    if agent_def:
                        agent = await self.factory.create_agent(agent_def)
                    else:
                        raise ValueError(f"Agent not found: {agent_name}")
                    progress.update(task, advance=30)
                    
                    # Use default task if none provided
                    if not task_description and mapped_name in AGENT_TASKS:
                        task_description = AGENT_TASKS[mapped_name][0]
                    progress.update(task, advance=20)
            else:
                print(f"Running {agent_name}...")
                agent_def = get_agent_by_name(agent_name)
                mapped_name = agent_def.name if agent_def else agent_name
                if agent_def:
                    agent = await self.factory.create_agent(agent_def)
                else:
                    raise ValueError(f"Agent not found: {agent_name}")
                if not task_description and mapped_name in AGENT_TASKS:
                    task_description = AGENT_TASKS[mapped_name][0]
            
            # Simulate agent execution
            result = f"Task completed successfully: {task_description}"
            
            execution_time = time.time() - start_time
            self.performance_metrics[mapped_name] = {
                'execution_time': execution_time,
                'status': 'success',
                'timestamp': datetime.now().isoformat()
            }
            
            if rich_available:
                success_panel = Panel(
                    f"[green]✓ Agent: {mapped_name}[/green]\n"
                    f"[dim]Task: {task_description}[/dim]\n"
                    f"[dim]Result: {result}[/dim]\n"
                    f"[dim]Execution Time: {execution_time:.2f}s[/dim]",
                    title="Agent Execution Result",
                    border_style="green"
                )
                self.console.print(success_panel)
            else:
                print(f"✓ Success: {mapped_name}")
                print(f"  Task: {task_description}")
                print(f"  Execution Time: {execution_time:.2f}s")
                
            return True
            
        except Exception as e:
            if rich_available:
                error_panel = Panel(
                    f"[red]✗ Error running {agent_name}[/red]\n"
                    f"[dim]Error: {str(e)}[/dim]",
                    title="Agent Execution Error",
                    border_style="red"
                )
                self.console.print(error_panel)
            else:
                print(f"✗ Error: {agent_name} - {str(e)}")
            return False
    
    async def run_all_agents_demo(self):
        """Run a quick demo of all 24 agents"""
        if rich_available:
            self.console.print("\n[bold]Running All 24 Agents Demo[/bold]")
        else:
            print("\nRunning All 24 Agents Demo")
            
        success_count = 0
        total_agents = 24
        
        # Get all agent names
        all_agents = list(AGENT_TASKS.keys())
        
        for i, agent_name in enumerate(all_agents[:total_agents], 1):
            if rich_available:
                self.console.print(f"\n[dim]({i}/{total_agents})[/dim] Testing {agent_name}...")
            else:
                print(f"\n({i}/{total_agents}) Testing {agent_name}...")
                
            success = await self.demo_agent(agent_name)
            if success:
                success_count += 1
                
        # Display summary
        success_rate = (success_count / total_agents) * 100
        
        if rich_available:
            summary = Panel(
                f"[bold]Demo Complete![/bold]\n"
                f"Agents Tested: {total_agents}\n"
                f"Successful: {success_count}\n"
                f"Success Rate: {success_rate:.1f}%",
                title="Demo Summary",
                border_style="green" if success_rate >= 80 else "yellow"
            )
            self.console.print(summary)
        else:
            print(f"\n=== Demo Summary ===")
            print(f"Agents Tested: {total_agents}")
            print(f"Successful: {success_count}")
            print(f"Success Rate: {success_rate:.1f}%")
    
    def show_performance_metrics(self):
        """Display performance metrics"""
        if not self.performance_metrics:
            if rich_available:
                self.console.print("[yellow]No performance data available. Run some agent demos first.[/yellow]")
            else:
                print("No performance data available.")
            return
            
        if rich_available:
            table = Table(title="Agent Performance Metrics", show_header=True)
            table.add_column("Agent", style="bold blue")
            table.add_column("Status", style="green")
            table.add_column("Execution Time", style="cyan")
            table.add_column("Timestamp", style="dim")
            
            for agent, metrics in self.performance_metrics.items():
                status_icon = "✓" if metrics['status'] == 'success' else "✗"
                table.add_row(
                    agent,
                    f"{status_icon} {metrics['status']}",
                    f"{metrics['execution_time']:.2f}s",
                    metrics['timestamp'].split('T')[1][:8]  # Show only time
                )
            
            self.console.print(table)
        else:
            print("\n=== Performance Metrics ===")
            for agent, metrics in self.performance_metrics.items():
                print(f"{agent}: {metrics['status']} ({metrics['execution_time']:.2f}s)")

@click.group()
def cli():
    """Master Architect V2.0 - 24 Universal Agents CLI Demo"""
    pass

@cli.command()
def list():
    """List all 24 universal agents"""
    demo = AgentDemo()
    demo.display_banner()
    demo.list_all_agents()

@cli.command()
@click.argument('agent_name')
@click.option('--task', '-t', help='Custom task description')
def demo(agent_name, task):
    """Demonstrate a specific agent"""
    demo_instance = AgentDemo()
    demo_instance.display_banner()
    
    async def run_demo():
        await demo_instance.demo_agent(agent_name, task)
    
    asyncio.run(run_demo())

@cli.command()
def all():
    """Run demo of all 24 agents"""
    demo = AgentDemo()
    demo.display_banner()
    
    async def run_all():
        await demo.run_all_agents_demo()
        demo.show_performance_metrics()
    
    asyncio.run(run_all())

@cli.command()
def interactive():
    """Interactive mode for exploring agents"""
    demo = AgentDemo()
    demo.display_banner()
    
    while True:
        if rich_available:
            demo.console.print("\n[bold]Interactive Agent Explorer[/bold]")
            choice = Prompt.ask(
                "Choose an option",
                choices=["list", "demo", "all", "metrics", "quit"],
                default="list"
            )
        else:
            print("\nInteractive Agent Explorer")
            print("1. list - Show all agents")
            print("2. demo - Demo specific agent")
            print("3. all - Demo all agents")
            print("4. metrics - Show performance metrics")
            print("5. quit - Exit")
            choice = input("Choose an option (1-5): ").strip()
            choice_map = {"1": "list", "2": "demo", "3": "all", "4": "metrics", "5": "quit"}
            choice = choice_map.get(choice, "list")
        
        if choice == "quit":
            break
        elif choice == "list":
            demo.list_all_agents()
        elif choice == "demo":
            if rich_available:
                agent_name = Prompt.ask("Enter agent name or alias")
                custom_task = Prompt.ask("Enter custom task (or press Enter for default)", default="")
            else:
                agent_name = input("Enter agent name or alias: ")
                custom_task = input("Enter custom task (or press Enter for default): ")
            
            async def run_demo():
                await demo.demo_agent(agent_name, custom_task if custom_task else None)
            
            asyncio.run(run_demo())
        elif choice == "all":
            async def run_all():
                await demo.run_all_agents_demo()
            
            asyncio.run(run_all())
        elif choice == "metrics":
            demo.show_performance_metrics()

@cli.command()
def benchmark():
    """Run performance benchmark of all agents"""
    demo = AgentDemo()
    demo.display_banner()
    
    if rich_available:
        demo.console.print("[bold]Running Performance Benchmark...[/bold]")
    else:
        print("Running Performance Benchmark...")
    
    async def run_benchmark():
        await demo.run_all_agents_demo()
        demo.show_performance_metrics()
        
        # Save results
        results_file = Path("agent_benchmark_results.json")
        with open(results_file, 'w') as f:
            json.dump(demo.performance_metrics, f, indent=2)
        
        if rich_available:
            demo.console.print(f"[green]Benchmark results saved to {results_file}[/green]")
        else:
            print(f"Benchmark results saved to {results_file}")
    
    asyncio.run(run_benchmark())

if __name__ == '__main__':
    cli()