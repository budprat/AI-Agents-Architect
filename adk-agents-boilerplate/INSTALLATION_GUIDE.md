# ADK API Server Installation Guide

## Quick Start

### Option 1: Automated Installation (Recommended)
```bash
chmod +x install_adk_dependencies.sh
./install_adk_dependencies.sh
```

### Option 2: Manual Installation

#### Minimal Dependencies (Basic functionality)
```bash
pip install -r requirements-minimal.txt
```

#### Full Dependencies (All features)
```bash
pip install -r requirements.txt
```

### Option 3: Environment Issues (Use Simple Server)
If you encounter installation issues, you can use the dependency-free simple server:
```bash
python simple_adk_server.py
```

## Installation Methods

### Method 1: Standard pip
```bash
pip install -r requirements.txt
```

### Method 2: User installation
```bash
pip install --user -r requirements.txt
```

### Method 3: Break system packages (if in managed environment)
```bash
pip install --break-system-packages -r requirements.txt
```

### Method 4: Virtual Environment (Recommended for development)
```bash
python -m venv adk_env
source adk_env/bin/activate  # Linux/Mac
# or
adk_env\Scripts\activate     # Windows
pip install -r requirements.txt
```

### Method 5: Poetry (If available)
```bash
poetry install
```

## Requirements Files

### `requirements.txt`
- **Full installation** with all features
- Includes development dependencies
- Recommended for complete functionality

### `requirements-minimal.txt`
- **Minimal installation** for basic functionality
- Only essential dependencies
- Faster installation, smaller footprint

## Key Dependencies Explained

### Core Google ADK
```
google-adk>=1.1.0                 # Main ADK framework
google-api-python-client>=2.157.0 # Google API client
google-cloud-aiplatform>=1.87.0  # AI Platform integration
```

### Web Framework
```
fastapi>=0.115.0     # API framework
uvicorn>=0.34.0      # ASGI server
pydantic>=2.0,<3.0.0 # Data validation
```

### Data Analysis
```
pandas>=2.1.0        # Data manipulation
numpy>=1.26.0        # Numerical computing
scikit-learn>=1.3.0  # Machine learning
```

### LLM Integration
```
openai>=1.0.0        # OpenAI API
anthropic>=0.3.0     # Anthropic API
litellm>=1.0.0       # Multi-LLM support
```

## Testing Installation

### Test 1: Check Critical Imports
```bash
python -c "
import google.adk
import fastapi
import pydantic
import pandas
print('✅ All critical dependencies available')
"
```

### Test 2: Start ADK Server
```bash
# With Google ADK
./scripts/run_adk_api_server.sh

# Fallback simple server
python simple_adk_server.py
```

### Test 3: Run Test Suite
```bash
python test_simple_adk_server.py --test-only
```

## Troubleshooting

### Issue: `google-adk` installation fails
**Solution:** Use the simple server implementation
```bash
python simple_adk_server.py
```

### Issue: Permission denied during installation
**Solutions:**
1. Use user installation: `pip install --user -r requirements.txt`
2. Use virtual environment
3. Use break system packages: `pip install --break-system-packages -r requirements.txt`

### Issue: Module not found errors
**Solutions:**
1. Verify installation: `pip list | grep package-name`
2. Check Python path: `python -c "import sys; print(sys.path)"`
3. Reinstall specific package: `pip install --force-reinstall package-name`

### Issue: Environment is externally managed
**Solutions:**
1. Use virtual environment (recommended)
2. Use `--break-system-packages` flag (careful)
3. Use the dependency-free simple server

### Issue: Version conflicts
**Solutions:**
1. Use requirements-minimal.txt for fewer conflicts
2. Update pip: `pip install --upgrade pip`
3. Use virtual environment with clean slate

## Environment Variables

Set these before running the server:

```bash
# Required
export GOOGLE_API_KEY="your_api_key_here"

# Optional
export ADK_HOST="0.0.0.0"
export ADK_PORT="8000"
export ADK_LOG_LEVEL="info"
export GOOGLE_MODEL="gemini-1.5-flash"
```

## Verification Checklist

After installation, verify:

- [ ] Python 3.8+ is installed
- [ ] Core dependencies are available
- [ ] Google API key is set (if using full ADK)
- [ ] Server starts without errors
- [ ] Health endpoint responds: `curl http://localhost:8000/health`
- [ ] Data analysis works: Test with sample data

## Next Steps

1. **Start the server:**
   ```bash
   # Full ADK (if google-adk installed)
   ./scripts/run_adk_api_server.sh
   
   # Simple server (always works)
   python simple_adk_server.py
   ```

2. **Test functionality:**
   ```bash
   curl http://localhost:8000/health
   ```

3. **Run data analysis:**
   ```bash
   curl -X POST http://localhost:8000/run \
     -H "Content-Type: application/json" \
     -d '{"app_name": "data_analysis", "session_id": "test", "new_message": {"parts": [{"text": "[1,2,3,4,5]"}]}}'
   ```

4. **Read documentation:**
   ```bash
   cat SIMPLE_ADK_SERVER_README.md
   ```

## Support

If you encounter issues:

1. Check the troubleshooting section above
2. Verify your Python version and environment
3. Try the simple server as a fallback
4. Review the logs for specific error messages

The simple server (`simple_adk_server.py`) is designed to work without any external dependencies and provides full ADK compatibility for testing and development.