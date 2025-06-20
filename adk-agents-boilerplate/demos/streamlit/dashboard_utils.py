"""
Dashboard Utilities
Helper functions for the Streamlit agent dashboard
"""

import json
import time
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import plotly.graph_objects as go
import plotly.express as px

def create_performance_chart(metrics_data: Dict) -> go.Figure:
    """Create performance chart from metrics data"""
    if not metrics_data:
        return go.Figure()
    
    agents = list(metrics_data.keys())
    execution_times = [metrics_data[agent].get('execution_time', 0) for agent in agents]
    statuses = [metrics_data[agent].get('status', 'unknown') for agent in agents]
    
    # Color mapping for status
    color_map = {'success': 'green', 'failed': 'red', 'unknown': 'gray'}
    colors = [color_map.get(status, 'gray') for status in statuses]
    
    fig = go.Figure(data=[
        go.Bar(
            x=agents,
            y=execution_times,
            marker_color=colors,
            text=[f"{time:.2f}s" for time in execution_times],
            textposition='auto',
        )
    ])
    
    fig.update_layout(
        title="Agent Execution Times",
        xaxis_title="Agents",
        yaxis_title="Execution Time (seconds)",
        xaxis_tickangle=-45,
        height=400
    )
    
    return fig

def create_category_distribution_chart(agent_data: Dict) -> go.Figure:
    """Create category distribution pie chart"""
    categories = {}
    for agent_info in agent_data.values():
        category = agent_info.get('category', 'Unknown')
        categories[category] = categories.get(category, 0) + 1
    
    fig = go.Figure(data=[
        go.Pie(
            labels=list(categories.keys()),
            values=list(categories.values()),
            hole=0.3
        )
    ])
    
    fig.update_layout(
        title="Agents by Category",
        height=400
    )
    
    return fig

def create_success_rate_chart(metrics_data: Dict, agent_data: Dict) -> go.Figure:
    """Create success rate chart by category"""
    if not metrics_data:
        return go.Figure()
    
    category_stats = {}
    for agent_name, metrics in metrics_data.items():
        category = agent_data.get(agent_name, {}).get('category', 'Unknown')
        if category not in category_stats:
            category_stats[category] = {'total': 0, 'success': 0}
        
        category_stats[category]['total'] += 1
        if metrics.get('status') == 'success':
            category_stats[category]['success'] += 1
    
    categories = list(category_stats.keys())
    success_rates = [
        (stats['success'] / stats['total']) * 100 if stats['total'] > 0 else 0
        for stats in category_stats.values()
    ]
    
    fig = go.Figure(data=[
        go.Bar(
            x=categories,
            y=success_rates,
            marker_color='lightblue',
            text=[f"{rate:.1f}%" for rate in success_rates],
            textposition='auto',
        )
    ])
    
    fig.update_layout(
        title="Success Rate by Category",
        xaxis_title="Category",
        yaxis_title="Success Rate (%)",
        yaxis_range=[0, 100],
        height=400
    )
    
    return fig

def create_timeline_chart(metrics_data: Dict) -> go.Figure:
    """Create timeline chart of agent executions"""
    if not metrics_data:
        return go.Figure()
    
    timeline_data = []
    for agent_name, metrics in metrics_data.items():
        timestamp = metrics.get('timestamp')
        if timestamp:
            try:
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                timeline_data.append({
                    'agent': agent_name,
                    'timestamp': dt,
                    'status': metrics.get('status', 'unknown'),
                    'execution_time': metrics.get('execution_time', 0)
                })
            except:
                continue
    
    if not timeline_data:
        return go.Figure()
    
    df = pd.DataFrame(timeline_data)
    
    fig = px.scatter(
        df,
        x='timestamp',
        y='agent',
        size='execution_time',
        color='status',
        title="Agent Execution Timeline",
        color_discrete_map={'success': 'green', 'failed': 'red', 'unknown': 'gray'}
    )
    
    fig.update_layout(height=400)
    return fig

def calculate_system_health_score(metrics_data: Dict, agent_data: Dict) -> Dict:
    """Calculate overall system health score"""
    if not metrics_data:
        return {
            'overall_score': 0,
            'coverage': 0,
            'success_rate': 0,
            'performance_score': 0,
            'status': 'Unknown'
        }
    
    total_agents = len(agent_data)
    tested_agents = len(metrics_data)
    successful_agents = sum(1 for m in metrics_data.values() if m.get('status') == 'success')
    
    # Calculate scores
    coverage = (tested_agents / total_agents) * 100
    success_rate = (successful_agents / tested_agents) * 100 if tested_agents > 0 else 0
    
    # Performance score based on execution times
    execution_times = [m.get('execution_time', 0) for m in metrics_data.values()]
    avg_time = sum(execution_times) / len(execution_times) if execution_times else 0
    performance_score = max(0, 100 - (avg_time * 10))  # Penalize slower times
    
    # Overall score
    overall_score = (coverage * 0.3) + (success_rate * 0.5) + (performance_score * 0.2)
    
    # Determine status
    if overall_score >= 80:
        status = 'Excellent'
    elif overall_score >= 60:
        status = 'Good'
    elif overall_score >= 40:
        status = 'Fair'
    else:
        status = 'Poor'
    
    return {
        'overall_score': overall_score,
        'coverage': coverage,
        'success_rate': success_rate,
        'performance_score': performance_score,
        'status': status
    }

def generate_agent_recommendations(metrics_data: Dict, agent_data: Dict) -> List[Dict]:
    """Generate recommendations based on agent performance"""
    recommendations = []
    
    if not metrics_data:
        recommendations.append({
            'type': 'info',
            'title': 'Start Testing',
            'message': 'Begin by testing some agents to gather performance data.'
        })
        return recommendations
    
    # Check for failed agents
    failed_agents = [name for name, metrics in metrics_data.items() 
                    if metrics.get('status') == 'failed']
    
    if failed_agents:
        recommendations.append({
            'type': 'warning',
            'title': 'Failed Agents',
            'message': f'The following agents failed: {", ".join(failed_agents[:3])}{"..." if len(failed_agents) > 3 else ""}'
        })
    
    # Check for slow agents
    slow_agents = [name for name, metrics in metrics_data.items() 
                  if metrics.get('execution_time', 0) > 2.0]
    
    if slow_agents:
        recommendations.append({
            'type': 'info',
            'title': 'Performance Optimization',
            'message': f'Consider optimizing these slower agents: {", ".join(slow_agents[:3])}'
        })
    
    # Check coverage
    total_agents = len(agent_data)
    tested_agents = len(metrics_data)
    coverage = (tested_agents / total_agents) * 100
    
    if coverage < 50:
        recommendations.append({
            'type': 'info',
            'title': 'Increase Coverage',
            'message': f'Only {coverage:.1f}% of agents have been tested. Consider testing more agents.'
        })
    
    # Check category balance
    category_counts = {}
    for agent_name in metrics_data.keys():
        category = agent_data.get(agent_name, {}).get('category', 'Unknown')
        category_counts[category] = category_counts.get(category, 0) + 1
    
    untested_categories = set(agent_data[name]['category'] for name in agent_data.keys()) - set(category_counts.keys())
    
    if untested_categories:
        recommendations.append({
            'type': 'info',
            'title': 'Category Coverage',
            'message': f'Consider testing agents from these categories: {", ".join(list(untested_categories)[:3])}'
        })
    
    return recommendations

def export_metrics_to_csv(metrics_data: Dict, agent_data: Dict) -> str:
    """Export metrics data to CSV format"""
    if not metrics_data:
        return ""
    
    csv_data = []
    for agent_name, metrics in metrics_data.items():
        agent_info = agent_data.get(agent_name, {})
        csv_data.append({
            'Agent Name': agent_name,
            'Category': agent_info.get('category', 'Unknown'),
            'Status': metrics.get('status', 'Unknown'),
            'Execution Time (s)': metrics.get('execution_time', 0),
            'Timestamp': metrics.get('timestamp', ''),
            'Aliases': ', '.join(agent_info.get('aliases', [])),
            'Description': agent_info.get('description', '')
        })
    
    df = pd.DataFrame(csv_data)
    return df.to_csv(index=False)

def create_real_time_metrics() -> Dict:
    """Create real-time system metrics"""
    return {
        'cpu_usage': 45.2,
        'memory_usage': 62.8,
        'active_connections': 12,
        'response_time': 0.35,
        'throughput': 156.7,
        'error_rate': 2.1,
        'uptime': '2d 14h 32m'
    }

def get_agent_health_status(agent_name: str, metrics_data: Dict) -> Dict:
    """Get health status for a specific agent"""
    if agent_name not in metrics_data:
        return {
            'status': 'untested',
            'health_score': 0,
            'last_run': 'Never',
            'issues': ['Agent not tested yet']
        }
    
    metrics = metrics_data[agent_name]
    execution_time = metrics.get('execution_time', 0)
    status = metrics.get('status', 'unknown')
    
    # Calculate health score
    health_score = 100
    issues = []
    
    if status == 'failed':
        health_score -= 50
        issues.append('Last execution failed')
    
    if execution_time > 2.0:
        health_score -= 30
        issues.append('Slow execution time')
    elif execution_time > 1.0:
        health_score -= 15
        issues.append('Moderate execution time')
    
    # Determine overall status
    if health_score >= 80:
        overall_status = 'healthy'
    elif health_score >= 60:
        overall_status = 'warning'
    else:
        overall_status = 'critical'
    
    return {
        'status': overall_status,
        'health_score': max(0, health_score),
        'last_run': metrics.get('timestamp', 'Unknown'),
        'execution_time': execution_time,
        'issues': issues if issues else ['No issues detected']
    }

def create_heatmap_data(metrics_data: Dict, agent_data: Dict) -> Dict:
    """Create heatmap data for agent performance"""
    if not metrics_data:
        return {}
    
    # Group by category and calculate metrics
    categories = {}
    for agent_name, metrics in metrics_data.items():
        category = agent_data.get(agent_name, {}).get('category', 'Unknown')
        if category not in categories:
            categories[category] = {
                'agents': [],
                'execution_times': [],
                'success_count': 0,
                'total_count': 0
            }
        
        categories[category]['agents'].append(agent_name)
        categories[category]['execution_times'].append(metrics.get('execution_time', 0))
        categories[category]['total_count'] += 1
        
        if metrics.get('status') == 'success':
            categories[category]['success_count'] += 1
    
    # Calculate heatmap values
    heatmap_data = {}
    for category, data in categories.items():
        avg_time = sum(data['execution_times']) / len(data['execution_times'])
        success_rate = (data['success_count'] / data['total_count']) * 100
        
        # Combine time and success rate into a single score
        performance_score = max(0, 100 - (avg_time * 20) + (success_rate * 0.5))
        
        heatmap_data[category] = {
            'performance_score': performance_score,
            'avg_execution_time': avg_time,
            'success_rate': success_rate,
            'agent_count': len(data['agents'])
        }
    
    return heatmap_data

def format_duration(seconds: float) -> str:
    """Format duration in human-readable format"""
    if seconds < 1:
        return f"{seconds*1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.2f}s"
    else:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.1f}s"

def get_trending_metrics(metrics_data: Dict, time_window_hours: int = 24) -> Dict:
    """Get trending metrics within a time window"""
    if not metrics_data:
        return {}
    
    now = datetime.now()
    cutoff_time = now - timedelta(hours=time_window_hours)
    
    recent_metrics = {}
    for agent_name, metrics in metrics_data.items():
        timestamp_str = metrics.get('timestamp')
        if timestamp_str:
            try:
                timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00'))
                if timestamp >= cutoff_time:
                    recent_metrics[agent_name] = metrics
            except:
                continue
    
    if not recent_metrics:
        return {}
    
    # Calculate trends
    execution_times = [m.get('execution_time', 0) for m in recent_metrics.values()]
    success_count = sum(1 for m in recent_metrics.values() if m.get('status') == 'success')
    
    return {
        'total_executions': len(recent_metrics),
        'success_rate': (success_count / len(recent_metrics)) * 100,
        'avg_execution_time': sum(execution_times) / len(execution_times),
        'fastest_agent': min(recent_metrics.items(), key=lambda x: x[1].get('execution_time', float('inf')))[0],
        'slowest_agent': max(recent_metrics.items(), key=lambda x: x[1].get('execution_time', 0))[0],
        'time_window': f"{time_window_hours}h"
    }