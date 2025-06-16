#!/bin/bash
# Installation script for Master Architect V2.0 dependencies

echo "🏗️ Installing Master Architect V2.0 Dependencies"
echo "=============================================="

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"

# Method 1: Using pip with requirements.txt (Recommended)
echo -e "\n📦 Method 1: Installing with pip..."
echo "=================================="

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install core dependencies for Master Architect
echo -e "\n📦 Installing core dependencies..."
pip install streamlit>=1.29.0
pip install langgraph>=0.2.0
pip install langchain>=0.3.0
pip install langchain-core>=0.3.0
pip install dspy-ai>=2.4.0
pip install langfuse>=2.0.0
pip install opentelemetry-api>=1.31.0
pip install opentelemetry-sdk>=1.31.0
pip install jinja2>=3.1.2
pip install pydantic>=2.0.0
pip install python-dotenv>=1.0.0
pip install asyncio
pip install aiofiles

# Install Google dependencies
echo -e "\n🔷 Installing Google dependencies..."
pip install google-adk>=1.1.0
pip install google-genai>=1.14.0
pip install google-cloud-aiplatform>=1.87.0

# Install additional modules dependencies
echo -e "\n📚 Installing module dependencies..."
pip install textblob>=0.17.1
pip install vaderSentiment>=3.3.2
pip install spacy>=3.7.0
pip install sentence-transformers>=2.2.0
pip install transformers>=4.35.0
pip install scikit-learn>=1.3.0
pip install nltk>=3.8
pip install numpy>=1.24.0
pip install pillow>=10.0.0
pip install opencv-python>=4.8.0
pip install librosa>=0.10.0
pip install soundfile>=0.12.0
pip install imageio>=2.31.0
pip install httpx>=0.25.0
pip install websockets>=12.0

# Download spaCy model
echo -e "\n📥 Downloading spaCy language model..."
python -m spacy download en_core_web_sm

# Install from requirements.txt for any missing dependencies
echo -e "\n📋 Installing from requirements.txt..."
pip install -r requirements.txt

echo -e "\n✅ Installation complete!"
echo "=================================="
echo ""
echo "To run Master Architect V2.0:"
echo "1. Activate virtual environment: source venv/bin/activate"
echo "2. Run interactive CLI: python run_master_architect.py"
echo "3. Run Streamlit chat: streamlit run test_master_architect_chat.py"
echo ""

# Method 2: Alternative using Poetry
echo -e "\n📦 Method 2: Using Poetry (Alternative)"
echo "======================================"
echo "If you prefer Poetry, run these commands:"
echo ""
echo "# Install Poetry"
echo "curl -sSL https://install.python-poetry.org | python3 -"
echo ""
echo "# Install dependencies"
echo "poetry install"
echo ""
echo "# Run with Poetry"
echo "poetry run python run_master_architect.py"
echo "poetry run streamlit run test_master_architect_chat.py"