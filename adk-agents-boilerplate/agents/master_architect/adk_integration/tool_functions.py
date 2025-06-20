"""Simple tool functions for ADK agents.

This module provides all tool functions as simple async/sync functions
following Google ADK patterns. No complex Tool wrapper classes.
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)


# ============= Planning Tools =============

async def decompose_goal(goal: str, max_depth: int = 3) -> Dict[str, Any]:
    """Decompose a high-level goal into actionable tasks."""
    # Simple implementation for now
    tasks = []
    for i in range(min(max_depth, 5)):
        tasks.append({
            'id': f'task_{i+1}',
            'name': f'Task {i+1} for {goal}',
            'priority': 'high' if i == 0 else 'medium' if i < 3 else 'low',
            'dependencies': [f'task_{i}'] if i > 0 else [],
            'estimated_hours': 8 * (i + 1)
        })
    
    return {
        'goal': goal,
        'tasks': tasks,
        'total_estimated_hours': sum(t['estimated_hours'] for t in tasks),
        'critical_path': [t['id'] for t in tasks[:2]]
    }


async def create_timeline(tasks: List[Dict[str, Any]], start_date: Optional[str] = None) -> Dict[str, Any]:
    """Create a timeline for tasks with milestones."""
    if not start_date:
        start_date = datetime.now().isoformat()
    
    timeline = []
    current_date = datetime.fromisoformat(start_date.replace('Z', '+00:00') if 'Z' in start_date else start_date)
    
    for task in tasks:
        duration = task.get('estimated_hours', 8) / 8  # Convert to days
        end_date = current_date + timedelta(days=duration)
        
        timeline.append({
            'task_id': task.get('id', f'task_{len(timeline)+1}'),
            'task_name': task.get('name', 'Unnamed Task'),
            'start_date': current_date.isoformat(),
            'end_date': end_date.isoformat(),
            'duration_days': duration
        })
        
        current_date = end_date
    
    return {
        'timeline': timeline,
        'total_duration_days': sum(t['duration_days'] for t in timeline),
        'completion_date': timeline[-1]['end_date'] if timeline else start_date
    }


async def prioritize_tasks(tasks: List[Dict[str, Any]], criteria: List[str] = None) -> List[Dict[str, Any]]:
    """Prioritize tasks based on various criteria."""
    if not criteria:
        criteria = ['impact', 'effort', 'dependencies']
    
    # Simple scoring system
    for task in tasks:
        score = 0
        if 'high' in str(task.get('priority', '')).lower():
            score += 3
        elif 'medium' in str(task.get('priority', '')).lower():
            score += 2
        else:
            score += 1
        
        # Factor in dependencies
        score += len(task.get('dependencies', [])) * 0.5
        
        task['priority_score'] = score
    
    # Sort by priority score
    prioritized = sorted(tasks, key=lambda x: x.get('priority_score', 0), reverse=True)
    
    return prioritized


async def track_milestones(project_id: str, update_type: str = 'status') -> Dict[str, Any]:
    """Track project milestones and progress."""
    # Mock implementation
    milestones = [
        {'id': 'm1', 'name': 'Phase 1 Complete', 'status': 'completed', 'completion': 100},
        {'id': 'm2', 'name': 'Phase 2 Complete', 'status': 'in_progress', 'completion': 65},
        {'id': 'm3', 'name': 'Phase 3 Complete', 'status': 'pending', 'completion': 0}
    ]
    
    return {
        'project_id': project_id,
        'milestones': milestones,
        'overall_completion': sum(m['completion'] for m in milestones) / len(milestones),
        'last_updated': datetime.now().isoformat()
    }


# ============= Reasoning Tools =============

async def analyze_logic(statement: str, logic_type: str = 'deductive') -> Dict[str, Any]:
    """Analyze logical structure and validity of statements."""
    # Simple pattern matching for demonstration
    logical_connectors = ['if', 'then', 'therefore', 'because', 'since', 'thus']
    premises = []
    conclusions = []
    
    # Extract potential premises and conclusions
    sentences = statement.split('.')
    for sent in sentences:
        sent_lower = sent.lower().strip()
        if any(conn in sent_lower for conn in ['if', 'since', 'because']):
            premises.append(sent.strip())
        elif any(conn in sent_lower for conn in ['therefore', 'thus', 'then']):
            conclusions.append(sent.strip())
    
    return {
        'statement': statement,
        'logic_type': logic_type,
        'premises': premises or ['No clear premises identified'],
        'conclusions': conclusions or ['No clear conclusions identified'],
        'validity': 'plausible' if premises and conclusions else 'unclear',
        'confidence': 0.7 if premises and conclusions else 0.3
    }


async def identify_patterns(data: List[Any], pattern_type: str = 'sequential') -> Dict[str, Any]:
    """Identify patterns in data sequences."""
    patterns = []
    
    if pattern_type == 'sequential' and isinstance(data, list):
        # Look for arithmetic sequences
        if len(data) >= 3 and all(isinstance(x, (int, float)) for x in data):
            diffs = [data[i+1] - data[i] for i in range(len(data)-1)]
            if len(set(diffs)) == 1:
                patterns.append({
                    'type': 'arithmetic',
                    'difference': diffs[0],
                    'next_value': data[-1] + diffs[0]
                })
        
        # Look for repetitions
        for size in range(1, len(data)//2 + 1):
            if data[:size] * (len(data)//size) == data[:len(data)//size*size]:
                patterns.append({
                    'type': 'repetition',
                    'pattern': data[:size],
                    'period': size
                })
                break
    
    return {
        'data_sample': data[:10] if len(data) > 10 else data,
        'patterns_found': patterns,
        'pattern_count': len(patterns),
        'confidence': 0.8 if patterns else 0.2
    }


async def validate_reasoning(reasoning_chain: List[str], check_type: str = 'consistency') -> Dict[str, Any]:
    """Validate reasoning chains for consistency and soundness."""
    issues = []
    
    # Check for common logical fallacies
    fallacy_keywords = {
        'ad_hominem': ['personally', 'character', 'person'],
        'straw_man': ['misrepresent', 'distort', 'exaggerate'],
        'false_dichotomy': ['either or', 'only two', 'must be'],
        'hasty_generalization': ['all', 'every', 'never', 'always']
    }
    
    for i, step in enumerate(reasoning_chain):
        step_lower = step.lower()
        for fallacy, keywords in fallacy_keywords.items():
            if any(kw in step_lower for kw in keywords):
                issues.append({
                    'step': i + 1,
                    'type': fallacy,
                    'severity': 'warning',
                    'description': f'Potential {fallacy.replace("_", " ")} detected'
                })
    
    return {
        'reasoning_chain': reasoning_chain,
        'check_type': check_type,
        'issues': issues,
        'valid': len(issues) == 0,
        'confidence': 1.0 - (len(issues) * 0.2)
    }


async def generate_hypotheses(observations: List[str], domain: str = 'general') -> List[Dict[str, Any]]:
    """Generate hypotheses based on observations."""
    hypotheses = []
    
    # Simple hypothesis generation based on keyword patterns
    keywords = {
        'correlation': ['related', 'associated', 'linked', 'connected'],
        'causation': ['causes', 'leads to', 'results in', 'produces'],
        'trend': ['increasing', 'decreasing', 'growing', 'declining']
    }
    
    for obs in observations:
        obs_lower = obs.lower()
        for hyp_type, words in keywords.items():
            if any(word in obs_lower for word in words):
                hypotheses.append({
                    'hypothesis': f'Based on observation: {obs}',
                    'type': hyp_type,
                    'testable': True,
                    'confidence': 0.6
                })
    
    # Add a general hypothesis if none found
    if not hypotheses and observations:
        hypotheses.append({
            'hypothesis': f'The observations suggest a pattern in {domain}',
            'type': 'exploratory',
            'testable': True,
            'confidence': 0.4
        })
    
    return hypotheses


# ============= Memory Tools =============

# In-memory storage for demonstration
_memory_store = {}

async def store_memory(key: str, value: Any, ttl_seconds: Optional[int] = None) -> Dict[str, Any]:
    """Store information in memory with optional TTL."""
    timestamp = datetime.now()
    expiry = timestamp + timedelta(seconds=ttl_seconds) if ttl_seconds else None
    
    _memory_store[key] = {
        'value': value,
        'timestamp': timestamp.isoformat(),
        'expiry': expiry.isoformat() if expiry else None,
        'access_count': 0
    }
    
    return {
        'key': key,
        'stored': True,
        'timestamp': timestamp.isoformat(),
        'ttl_seconds': ttl_seconds
    }


async def retrieve_memory(key: str) -> Dict[str, Any]:
    """Retrieve information from memory."""
    if key not in _memory_store:
        return {
            'key': key,
            'found': False,
            'value': None
        }
    
    entry = _memory_store[key]
    
    # Check expiry
    if entry['expiry']:
        expiry_time = datetime.fromisoformat(entry['expiry'])
        if datetime.now() > expiry_time:
            del _memory_store[key]
            return {
                'key': key,
                'found': False,
                'value': None,
                'reason': 'expired'
            }
    
    # Update access count
    entry['access_count'] += 1
    
    return {
        'key': key,
        'found': True,
        'value': entry['value'],
        'timestamp': entry['timestamp'],
        'access_count': entry['access_count']
    }


async def search_history(query: str, limit: int = 10) -> List[Dict[str, Any]]:
    """Search through stored memory history."""
    results = []
    query_lower = query.lower()
    
    for key, entry in _memory_store.items():
        # Simple string matching
        if query_lower in key.lower() or query_lower in str(entry['value']).lower():
            results.append({
                'key': key,
                'value': entry['value'],
                'timestamp': entry['timestamp'],
                'relevance_score': 0.8 if query_lower in key.lower() else 0.6
            })
    
    # Sort by relevance and limit
    results.sort(key=lambda x: x['relevance_score'], reverse=True)
    return results[:limit]


async def manage_context(session_id: str, action: str = 'get', context: Optional[Dict] = None) -> Dict[str, Any]:
    """Manage conversation context."""
    context_key = f'context_{session_id}'
    
    if action == 'get':
        result = await retrieve_memory(context_key)
        return {
            'session_id': session_id,
            'context': result['value'] if result['found'] else {},
            'found': result['found']
        }
    elif action == 'update' and context:
        await store_memory(context_key, context, ttl_seconds=3600)  # 1 hour TTL
        return {
            'session_id': session_id,
            'updated': True,
            'context': context
        }
    elif action == 'clear':
        if context_key in _memory_store:
            del _memory_store[context_key]
        return {
            'session_id': session_id,
            'cleared': True
        }
    
    return {'error': 'Invalid action or missing context'}


# ============= Execution Tools =============

async def execute_task(task_id: str, parameters: Dict[str, Any] = None) -> Dict[str, Any]:
    """Execute a specific task with given parameters."""
    # Mock task execution
    await asyncio.sleep(0.1)  # Simulate work
    
    return {
        'task_id': task_id,
        'status': 'completed',
        'parameters': parameters or {},
        'result': f'Task {task_id} executed successfully',
        'execution_time': 0.1,
        'timestamp': datetime.now().isoformat()
    }


async def manage_queue(action: str, queue_name: str = 'default', item: Optional[Dict] = None) -> Dict[str, Any]:
    """Manage task queues."""
    queue_key = f'queue_{queue_name}'
    
    if action == 'add' and item:
        queue = await retrieve_memory(queue_key)
        current_queue = queue['value'] if queue['found'] else []
        current_queue.append({**item, 'queued_at': datetime.now().isoformat()})
        await store_memory(queue_key, current_queue)
        return {'action': 'added', 'queue_size': len(current_queue)}
    
    elif action == 'get':
        queue = await retrieve_memory(queue_key)
        current_queue = queue['value'] if queue['found'] else []
        if current_queue:
            item = current_queue.pop(0)
            await store_memory(queue_key, current_queue)
            return {'action': 'retrieved', 'item': item, 'remaining': len(current_queue)}
        return {'action': 'empty', 'item': None}
    
    elif action == 'size':
        queue = await retrieve_memory(queue_key)
        current_queue = queue['value'] if queue['found'] else []
        return {'queue_name': queue_name, 'size': len(current_queue)}
    
    return {'error': 'Invalid action'}


async def handle_errors(error_info: Dict[str, Any], retry_count: int = 3) -> Dict[str, Any]:
    """Handle errors with retry logic."""
    error_type = error_info.get('type', 'unknown')
    error_message = error_info.get('message', 'Unknown error')
    
    strategies = {
        'timeout': {'retry': True, 'delay': 1.0, 'backoff': 2.0},
        'rate_limit': {'retry': True, 'delay': 5.0, 'backoff': 1.5},
        'connection': {'retry': True, 'delay': 2.0, 'backoff': 2.0},
        'validation': {'retry': False, 'delay': 0, 'backoff': 0}
    }
    
    strategy = strategies.get(error_type, {'retry': True, 'delay': 1.0, 'backoff': 1.5})
    
    return {
        'error_type': error_type,
        'error_message': error_message,
        'should_retry': strategy['retry'],
        'retry_delay': strategy['delay'],
        'max_retries': retry_count,
        'strategy': strategy
    }


async def report_status(task_id: str, status: str, details: Optional[Dict] = None) -> Dict[str, Any]:
    """Report task execution status."""
    status_update = {
        'task_id': task_id,
        'status': status,
        'timestamp': datetime.now().isoformat(),
        'details': details or {}
    }
    
    # Store in memory for tracking
    await store_memory(f'status_{task_id}', status_update, ttl_seconds=3600)
    
    return status_update


# Import additional tools from other modules
try:
    from .tool_functions_extended import *
    from .tool_functions_remaining import *
    EXTENDED_TOOLS_AVAILABLE = True
except ImportError:
    EXTENDED_TOOLS_AVAILABLE = False
    logger.warning("Extended tools not available")

try:
    from .database_tools import *
    DATABASE_TOOLS_AVAILABLE = True
except ImportError:
    DATABASE_TOOLS_AVAILABLE = False
    logger.warning("Database tools not available")

# ============= Tool Registry =============

# Simple function registry
TOOL_FUNCTIONS = {
    # Planning tools
    'decompose_goal': decompose_goal,
    'create_timeline': create_timeline,
    'prioritize_tasks': prioritize_tasks,
    'track_milestones': track_milestones,
    
    # Reasoning tools
    'analyze_logic': analyze_logic,
    'identify_patterns': identify_patterns,
    'validate_reasoning': validate_reasoning,
    'generate_hypotheses': generate_hypotheses,
    
    # Memory tools
    'store_memory': store_memory,
    'retrieve_memory': retrieve_memory,
    'search_history': search_history,
    'manage_context': manage_context,
    
    # Execution tools
    'execute_task': execute_task,
    'manage_queue': manage_queue,
    'handle_errors': handle_errors,
    'report_status': report_status,
}

# Add extended tools if available
if EXTENDED_TOOLS_AVAILABLE:
    # Import all the tool functions from extended modules
    from . import tool_functions_extended
    from . import tool_functions_remaining
    
    # Add tools from extended module
    for name in tool_functions_extended.__all__:
        func = getattr(tool_functions_extended, name, None)
        if func and callable(func):
            TOOL_FUNCTIONS[name] = func
    
    # Add tools from remaining module
    for name in tool_functions_remaining.__all__:
        func = getattr(tool_functions_remaining, name, None)
        if func and callable(func):
            TOOL_FUNCTIONS[name] = func

# Add database tools if available
if DATABASE_TOOLS_AVAILABLE:
    from . import database_tools
    
    for name in database_tools.__all__:
        func = getattr(database_tools, name, None)
        if func and callable(func):
            TOOL_FUNCTIONS[name] = func


def get_tool_function(name: str) -> Optional[callable]:
    """Get a tool function by name."""
    return TOOL_FUNCTIONS.get(name)


def list_available_tools() -> List[str]:
    """List all available tool names."""
    return list(TOOL_FUNCTIONS.keys())


# Export all tools
__all__ = [
    # Planning
    'decompose_goal',
    'create_timeline', 
    'prioritize_tasks',
    'track_milestones',
    
    # Reasoning
    'analyze_logic',
    'identify_patterns',
    'validate_reasoning',
    'generate_hypotheses',
    
    # Memory
    'store_memory',
    'retrieve_memory',
    'search_history',
    'manage_context',
    
    # Execution
    'execute_task',
    'manage_queue',
    'handle_errors',
    'report_status',
    
    # Registry
    'TOOL_FUNCTIONS',
    'get_tool_function',
    'list_available_tools'
]