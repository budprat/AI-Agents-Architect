# Master Architect V2.0 - Demo Suite

This directory contains interactive demonstrations of the Master Architect V2.0 system, showcasing all 24 Universal Agents through both command-line and web interfaces.

## 🎯 Overview

The demo suite provides two main interfaces:

1. **CLI Demo** - Command-line interface for developer-focused interactions
2. **Streamlit Dashboard** - Modern web interface for visual agent exploration

## 📁 Directory Structure

```
demos/
├── cli/                              # Command-line interface demo
│   ├── demo_24_agents_cli.py        # Main CLI application
│   ├── agent_tasks.json             # Agent task configurations
│   └── cli_utils.py                 # CLI utility functions
├── streamlit/                        # Web dashboard demo
│   ├── streamlit_agent_dashboard.py # Main Streamlit application
│   ├── dashboard_utils.py           # Dashboard utility functions
│   ├── styles.css                   # Custom CSS styles
│   └── config.yaml                  # Dashboard configuration
└── README_DEMOS.md                  # This file
```

## 🚀 Quick Start

### CLI Demo

```bash
# Navigate to project root
cd /workspaces/ai-architect/adk-agents-boilerplate

# Run interactive CLI demo
python demos/cli/demo_24_agents_cli.py interactive

# List all agents
python demos/cli/demo_24_agents_cli.py list

# Test specific agent
python demos/cli/demo_24_agents_cli.py demo "Goal Planner Agent"

# Run comprehensive test of all agents
python demos/cli/demo_24_agents_cli.py all

# Run performance benchmark
python demos/cli/demo_24_agents_cli.py benchmark
```

### Streamlit Dashboard

```bash
# Install Streamlit if not already installed
pip install streamlit plotly

# Launch the dashboard
streamlit run demos/streamlit/streamlit_agent_dashboard.py

# The dashboard will open in your browser at http://localhost:8501
```

## 🛠️ CLI Demo Features

### Interactive Commands

- **`list`** - Display all 24 agents with categories and descriptions
- **`demo <agent_name>`** - Test a specific agent with custom or default tasks
- **`all`** - Run comprehensive testing of all agents
- **`interactive`** - Enter interactive mode for step-by-step exploration
- **`benchmark`** - Performance testing with detailed metrics

### Key Features

- **Rich Terminal Output** - Beautiful formatting with colors and progress bars
- **Agent Name Resolution** - Supports both formal names and aliases
- **Performance Metrics** - Execution time tracking and success rate analysis
- **Batch Operations** - Test multiple agents simultaneously
- **Export Results** - Save benchmark results to JSON files

### Example Usage

```bash
# Test by alias (backward compatible)
python demos/cli/demo_24_agents_cli.py demo calculator

# Test by formal name
python demos/cli/demo_24_agents_cli.py demo "Goal Planner Agent"

# Custom task execution
python demos/cli/demo_24_agents_cli.py demo "Data Retrieval Specialist Agent" \
    --task "Analyze customer behavior patterns from the last quarter"

# Interactive exploration
python demos/cli/demo_24_agents_cli.py interactive
```

## 🌐 Streamlit Dashboard Features

### Multiple Views

1. **🏠 Dashboard** - Overview with metrics and agent cards
2. **🤖 Agent Explorer** - Detailed agent exploration with custom tasks
3. **💬 Chat Interface** - Conversational interaction with agents
4. **📊 Performance Metrics** - Visual analytics and charts
5. **🔧 System Status** - Health monitoring and diagnostics

### Key Features

- **Visual Agent Cards** - Interactive cards for each of the 24 agents
- **Real-time Metrics** - Live performance monitoring and statistics
- **Interactive Charts** - Plotly-powered visualizations
- **Chat Interface** - Natural language interaction with agents
- **Export Capabilities** - Download reports in multiple formats
- **Responsive Design** - Works on desktop and mobile devices

### Dashboard Sections

#### Main Dashboard
- Agent overview with category filtering
- Performance metrics and success rates
- Quick access to agent testing
- System health indicators

#### Agent Explorer
- Detailed agent information and capabilities
- Custom task execution interface
- Sample task suggestions
- Agent performance history

#### Chat Interface
- Real-time conversation with agents
- Message history tracking
- Agent switching during conversations
- Export conversation logs

#### Performance Metrics
- Execution time analysis
- Success rate by category
- Timeline visualizations
- Performance trending

## 📊 Agent Coverage

The demos showcase all **24 Universal Agents** across **23 categories**:

### Planning & Strategy (1 agent)
- Goal Planner Agent

### Reasoning & Analysis (4 agents)
- Reasoning Engine Agent
- Critical Evaluation Agent
- Decision Support Agent
- Memory & Recall Agent

### Learning & Adaptation (1 agent)
- Adaptive Learning Agent

### Technical Operations (2 agents)
- Debugging & Diagnostics Agent
- Abstraction & Simplification Agent

### Execution & Monitoring (3 agents)
- Task Executor Agent
- Observability & Monitoring Agent
- Workflow Orchestration Agent

### Security & Safety (2 agents)
- Security & Compliance Agent
- AI Safety Enforcer Agent

### User Experience (3 agents)
- Interaction Manager Agent
- User Profiling & Personalization Agent
- Scheduler & Habit Formation Agent

### Data & Analytics (2 agents)
- Data Retrieval Specialist Agent
- Performance Optimization Agent

### Quality & Reliability (2 agents)
- Quality Assurance Agent
- Feedback Loop Manager Agent

### Creative & Innovation (1 agent)
- Ideation & Creative Thinking Agent

### Real-time & Collaboration (3 agents)
- Real-Time Responsiveness Agent
- Multi-Agent Collaboration Router
- Report Generation Agent

## ⚙️ Configuration

### CLI Configuration

Edit `demos/cli/agent_tasks.json` to customize:
- Sample tasks for each agent
- Workflow examples
- Complexity levels
- Agent capabilities

### Dashboard Configuration

Edit `demos/streamlit/config.yaml` to customize:
- UI themes and colors
- Performance thresholds
- Dashboard features
- Security settings
- Export options

## 🔧 Dependencies

### CLI Demo Requirements
```
click>=8.0.0
rich>=12.0.0  (optional, for enhanced formatting)
asyncio
json
datetime
pathlib
```

### Streamlit Dashboard Requirements
```
streamlit>=1.28.0
plotly>=5.15.0
pandas>=1.5.0
pyyaml>=6.0
asyncio
json
datetime
```

### Core System Requirements
```
# Master Architect V2.0 components
agents.master_architect.routing.agent_name_mappings
agents.master_architect.adk_integration.agent_factory
```

## 📈 Performance Metrics

Both demos track and display:

- **Execution Time** - How long each agent takes to process tasks
- **Success Rate** - Percentage of successful agent executions
- **Category Performance** - Performance breakdown by agent category
- **System Health** - Overall system status and reliability
- **Usage Patterns** - Agent usage frequency and trends

## 🎨 Customization

### Adding New Tasks

Edit `demos/cli/agent_tasks.json`:
```json
{
  "agent_name": [
    "New task description",
    "Another task example"
  ]
}
```

### Styling the Dashboard

Edit `demos/streamlit/styles.css`:
```css
.custom-agent-card {
    background: your-custom-gradient;
    border-radius: 15px;
    /* Your custom styles */
}
```

### Agent Categories

Add new categories in `config.yaml`:
```yaml
agents:
  categories:
    new_category: 24
```

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**
   ```bash
   # Ensure you're in the project root
   cd /workspaces/ai-architect/adk-agents-boilerplate
   
   # Check Python path
   export PYTHONPATH=$PYTHONPATH:$(pwd)
   ```

2. **Missing Dependencies**
   ```bash
   # Install CLI dependencies
   pip install click rich
   
   # Install Streamlit dependencies
   pip install streamlit plotly pandas pyyaml
   ```

3. **Agent Factory Issues**
   ```bash
   # Verify ADK integration
   python -c "from agents.master_architect.adk_integration.agent_factory import ADKAgentFactory; print('OK')"
   ```

4. **Streamlit Port Conflicts**
   ```bash
   # Use different port
   streamlit run demos/streamlit/streamlit_agent_dashboard.py --server.port 8502
   ```

### Performance Optimization

- Use `--max-agents` flag to limit testing scope
- Enable caching in `config.yaml` for faster dashboard loading
- Adjust timeout values for slower systems

## 📝 Development Notes

### Adding New Features

1. **CLI Extensions**: Add new commands in `demo_24_agents_cli.py`
2. **Dashboard Pages**: Create new views in `streamlit_agent_dashboard.py`
3. **Utilities**: Add helper functions in respective `*_utils.py` files

### Testing

```bash
# Test CLI functionality
python demos/cli/demo_24_agents_cli.py list

# Test dashboard components
python -c "from demos.streamlit.dashboard_utils import *; print('Dashboard utils OK')"
```

## 🤝 Contributing

When adding new demos or features:

1. Follow the existing code structure
2. Update configuration files appropriately
3. Add proper error handling
4. Include performance metrics
5. Update this README with new features

## 📞 Support

For issues or questions:

1. Check the troubleshooting section above
2. Review the main project documentation
3. Verify all dependencies are installed
4. Ensure you're using the correct Python environment

## 🔄 Future Enhancements

Planned improvements:
- Multi-agent workflow visualization
- Advanced analytics dashboard
- Agent collaboration demos
- Performance benchmarking suite
- Interactive agent builder
- Real-time monitoring alerts

---

**Note**: These demos are designed to showcase the Master Architect V2.0 system capabilities. For production use, ensure proper configuration and security measures are in place.