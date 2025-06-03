#!/usr/bin/env python3
"""
Google ADK Setup Script for Data Analysis Agent
Automates the installation and configuration process.
"""

import os
import sys
import subprocess
import json
import argparse
from pathlib import Path
from typing import Dict, Any, Optional

class ADKSetup:
    """Automates Google ADK setup for the Data Analysis agent."""
    
    def __init__(self, project_dir: str = None):
        self.project_dir = Path(project_dir or os.getcwd())
        self.env_file = self.project_dir / ".env"
        self.requirements_installed = False
        
    def check_prerequisites(self) -> bool:
        """Check system prerequisites."""
        print("🔍 Checking prerequisites...")
        
        # Check Python version
        python_version = sys.version_info
        if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 11):
            print(f"❌ Python 3.11+ required, found {python_version.major}.{python_version.minor}")
            return False
        print(f"✅ Python {python_version.major}.{python_version.minor}.{python_version.micro}")
        
        # Check if we're in the right directory
        if not (self.project_dir / "agents" / "data_analysis").exists():
            print(f"❌ Data analysis agent not found in {self.project_dir}")
            print("Please run this script from the adk-agents-boilerplate directory")
            return False
        print(f"✅ Project directory: {self.project_dir}")
        
        # Check internet connectivity
        try:
            import urllib.request
            urllib.request.urlopen('https://pypi.org', timeout=5)
            print("✅ Internet connectivity")
        except:
            print("❌ No internet connection")
            return False
        
        return True
    
    def setup_virtual_environment(self) -> bool:
        """Set up Python virtual environment."""
        print("\n🐍 Setting up virtual environment...")
        
        venv_path = self.project_dir / "adk_env"
        
        try:
            if venv_path.exists():
                print(f"⚠️  Virtual environment already exists at {venv_path}")
                response = input("Recreate it? (y/N): ").strip().lower()
                if response == 'y':
                    import shutil
                    shutil.rmtree(venv_path)
                else:
                    print("✅ Using existing virtual environment")
                    return True
            
            # Create virtual environment
            subprocess.run([sys.executable, "-m", "venv", str(venv_path)], check=True)
            print(f"✅ Created virtual environment: {venv_path}")
            
            # Get activation instructions
            if os.name == 'nt':  # Windows
                activate_cmd = f"{venv_path}\\Scripts\\activate"
            else:  # Unix/Linux/macOS
                activate_cmd = f"source {venv_path}/bin/activate"
            
            print(f"💡 To activate: {activate_cmd}")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to create virtual environment: {e}")
            return False
    
    def install_dependencies(self) -> bool:
        """Install required dependencies."""
        print("\n📦 Installing dependencies...")
        
        # Check if we're in a virtual environment
        if not self.is_in_venv():
            print("⚠️  Not in a virtual environment. Installing system-wide.")
            response = input("Continue? (y/N): ").strip().lower()
            if response != 'y':
                return False
        
        try:
            # Core dependencies for testing (minimal set)
            core_deps = [
                "pandas>=2.2.0",
                "numpy>=1.26.0", 
                "python-dotenv>=1.0.0",
                "fastapi>=0.109.0",
                "uvicorn>=0.27.0",
                "pydantic>=2.5.0",
                "httpx>=0.26.0",
                "asyncio>=3.4.3"
            ]
            
            print("Installing core dependencies...")
            subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "pip"], check=True)
            
            for dep in core_deps:
                print(f"  Installing {dep}...")
                subprocess.run([sys.executable, "-m", "pip", "install", dep], check=True)
            
            # Optional: Google ADK (mock for testing)
            print("\n📚 Setting up Google ADK mock (for testing)...")
            self.create_google_adk_mock()
            
            self.requirements_installed = True
            print("✅ Dependencies installed successfully")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            return False
    
    def create_google_adk_mock(self):
        """Create a mock Google ADK module for testing."""
        mock_dir = self.project_dir / "mock_google_adk"
        mock_dir.mkdir(exist_ok=True)
        
        # Create mock google module
        google_dir = mock_dir / "google"
        google_dir.mkdir(exist_ok=True)
        
        # Create __init__.py files
        (google_dir / "__init__.py").write_text("# Mock Google module")
        
        # Create mock ADK module
        adk_dir = google_dir / "adk"
        adk_dir.mkdir(exist_ok=True)
        (adk_dir / "__init__.py").write_text("""
# Mock Google ADK module for testing
class MockADKRunner:
    def __init__(self, instruction=""):
        self.instruction = instruction
    
    async def run(self, message):
        return f"Mock ADK response to: {message}"

def create_runner(instruction=""):
    return MockADKRunner(instruction)
""")
        
        # Add to Python path
        mock_path_file = self.project_dir / "mock_adk_path.pth"
        mock_path_file.write_text(str(mock_dir))
        
        print(f"✅ Created Google ADK mock at {mock_dir}")
    
    def is_in_venv(self) -> bool:
        """Check if running in a virtual environment."""
        return hasattr(sys, 'real_prefix') or (
            hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix
        )
    
    def create_env_file(self, config: Dict[str, str] = None) -> bool:
        """Create .env configuration file."""
        print("\n⚙️  Creating environment configuration...")
        
        default_config = {
            "# Google ADK Configuration": "",
            "GOOGLE_APPLICATION_CREDENTIALS": "/path/to/your/service-account-key.json",
            "GOOGLE_CLOUD_PROJECT": "your-project-id",
            "GOOGLE_ADK_API_KEY": "your-adk-api-key",
            "": "",
            "# A2A Protocol Configuration": "",
            "A2A_SERVER_HOST": "0.0.0.0",
            "A2A_SERVER_PORT": "8000",
            "A2A_PROTOCOL_VERSION": "1.0",
            " ": "",
            "# Agent Configuration": "",
            "AGENT_NAME": "data_analysis",
            "AGENT_DESCRIPTION": "Data analysis agent with statistical capabilities",
            "LOG_LEVEL": "INFO",
            "  ": "",
            "# Optional: Enhanced capabilities": "",
            "OPENAI_API_KEY": "your-openai-key-here",
            "ANTHROPIC_API_KEY": "your-anthropic-key-here",
            "   ": "",
            "# Data Analysis Specific": "",
            "DATA_CACHE_SIZE": "100",
            "MAX_DATASET_SIZE": "10000",
            "ANALYSIS_TIMEOUT": "300",
            "    ": "",
            "# Performance Settings": "",
            "UVICORN_WORKERS": "1",
            "MAX_CONCURRENT_REQUESTS": "50",
            "REQUEST_TIMEOUT": "120"
        }
        
        if config:
            default_config.update(config)
        
        try:
            if self.env_file.exists():
                print(f"⚠️  .env file already exists at {self.env_file}")
                response = input("Overwrite it? (y/N): ").strip().lower()
                if response != 'y':
                    print("✅ Keeping existing .env file")
                    return True
            
            with open(self.env_file, 'w') as f:
                f.write("# Google ADK Data Analysis Agent Configuration\n")
                f.write(f"# Generated by setup script on {os.popen('date').read().strip()}\n\n")
                
                for key, value in default_config.items():
                    if key.startswith("#") or not key.strip():
                        f.write(f"{key}\n")
                    else:
                        f.write(f"{key}={value}\n")
            
            print(f"✅ Created .env file at {self.env_file}")
            print("💡 Please edit .env file with your actual API keys and configuration")
            return True
            
        except Exception as e:
            print(f"❌ Failed to create .env file: {e}")
            return False
    
    def create_test_runner(self) -> bool:
        """Create a test runner script."""
        print("\n🧪 Creating test runner...")
        
        test_runner_content = '''#!/usr/bin/env python3
"""
Test runner for Google ADK Data Analysis Agent
"""

import asyncio
import sys
import os
from pathlib import Path

# Add mock ADK to path if needed
mock_path = Path(__file__).parent / "mock_google_adk"
if mock_path.exists():
    sys.path.insert(0, str(mock_path))

from dotenv import load_dotenv
load_dotenv()

# Import our agent
try:
    from agents.data_analysis.data_analysis_agent import DataAnalysisAgent
    print("✅ Successfully imported DataAnalysisAgent")
except ImportError as e:
    print(f"❌ Failed to import DataAnalysisAgent: {e}")
    sys.exit(1)

async def test_agent():
    """Test the data analysis agent."""
    print("\\n🧪 Testing Data Analysis Agent...")
    
    # Create agent
    agent = DataAnalysisAgent()
    print(f"Agent: {agent.name}")
    print(f"Description: {agent.description}")
    print(f"Capabilities: {agent.get_capabilities()}")
    
    # Test data
    test_data = [
        {"month": "Jan", "sales": 10000, "customers": 100},
        {"month": "Feb", "sales": 12000, "customers": 120},
        {"month": "Mar", "sales": 15000, "customers": 140}
    ]
    
    # Test analysis
    try:
        result = await agent.analyze_data(test_data, "statistical")
        if result["success"]:
            print("\\n✅ Analysis successful!")
            print(f"Data shape: {result['data_shape']}")
            print(f"Analysis type: {result['analysis_type']}")
            print(f"Components: {list(result['results'].keys())}")
        else:
            print(f"\\n❌ Analysis failed: {result.get('error')}")
    except Exception as e:
        print(f"\\n💥 Analysis error: {e}")
    
    print("\\n🎉 Test completed!")

if __name__ == "__main__":
    asyncio.run(test_agent())
'''
        
        test_runner_path = self.project_dir / "test_adk_agent.py"
        
        try:
            test_runner_path.write_text(test_runner_content)
            os.chmod(test_runner_path, 0o755)  # Make executable
            print(f"✅ Created test runner: {test_runner_path}")
            return True
        except Exception as e:
            print(f"❌ Failed to create test runner: {e}")
            return False
    
    def create_startup_script(self) -> bool:
        """Create startup script for the agent."""
        print("\n🚀 Creating startup script...")
        
        startup_content = '''#!/usr/bin/env python3
"""
Startup script for Google ADK Data Analysis Agent
"""

import asyncio
import logging
import sys
import os
from pathlib import Path

# Add project to path
sys.path.insert(0, str(Path(__file__).parent))

# Add mock ADK if needed
mock_path = Path(__file__).parent / "mock_google_adk"
if mock_path.exists():
    sys.path.insert(0, str(mock_path))

from dotenv import load_dotenv
load_dotenv()

# Configure logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def start_agent():
    """Start the data analysis agent with Google ADK."""
    logger.info("Starting Google ADK Data Analysis Agent...")
    
    try:
        # Import required modules
        from agents.data_analysis.data_analysis_agent import DataAnalysisAgent
        from common.a2a_server import A2AServer
        import uvicorn
        
        # Create agent
        agent = DataAnalysisAgent()
        logger.info(f"Created agent: {agent.name}")
        
        # Create A2A server
        server = A2AServer(
            name=agent.name,
            description=agent.description,
            capabilities=agent.get_capabilities(),
            tags=["data_analysis", "google_adk", "statistics"]
        )
        
        # Register handler
        async def handle_request(request):
            logger.info(f"Processing request: {request.message[:100]}...")
            return await agent.process_request(request)
        
        server.register_handler(handle_request)
        
        # Get configuration
        host = os.getenv("A2A_SERVER_HOST", "0.0.0.0")
        port = int(os.getenv("A2A_SERVER_PORT", "8000"))
        
        # Start server
        app = server.get_app()
        config = uvicorn.Config(
            app,
            host=host,
            port=port,
            log_level=os.getenv("LOG_LEVEL", "info").lower()
        )
        
        logger.info(f"Starting server on {host}:{port}")
        logger.info(f"Agent endpoints:")
        logger.info(f"  Health: http://{host}:{port}/health")
        logger.info(f"  Info: http://{host}:{port}/info")
        logger.info(f"  Process: http://{host}:{port}/process")
        logger.info(f"  Docs: http://{host}:{port}/docs")
        
        server = uvicorn.Server(config)
        await server.serve()
        
    except ImportError as e:
        logger.error(f"Import error: {e}")
        logger.error("Make sure all dependencies are installed")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Failed to start agent: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(start_agent())
'''
        
        startup_path = self.project_dir / "start_adk_agent.py"
        
        try:
            startup_path.write_text(startup_content)
            os.chmod(startup_path, 0o755)  # Make executable
            print(f"✅ Created startup script: {startup_path}")
            return True
        except Exception as e:
            print(f"❌ Failed to create startup script: {e}")
            return False
    
    def run_setup(self, skip_dependencies: bool = False) -> bool:
        """Run the complete setup process."""
        print("🚀 Google ADK Data Analysis Agent Setup")
        print("=" * 50)
        
        # Check prerequisites
        if not self.check_prerequisites():
            return False
        
        # Setup virtual environment
        if not self.setup_virtual_environment():
            return False
        
        # Install dependencies
        if not skip_dependencies:
            if not self.install_dependencies():
                return False
        else:
            print("⏭️  Skipping dependency installation")
        
        # Create configuration
        if not self.create_env_file():
            return False
        
        # Create test runner
        if not self.create_test_runner():
            return False
        
        # Create startup script
        if not self.create_startup_script():
            return False
        
        return True
    
    def print_success_message(self):
        """Print success message with next steps."""
        print("\n" + "🎉" * 20)
        print("SETUP COMPLETED SUCCESSFULLY!")
        print("🎉" * 20)
        
        print(f"\n📁 Project directory: {self.project_dir}")
        print(f"🐍 Virtual environment: {self.project_dir}/adk_env")
        print(f"⚙️  Configuration file: {self.project_dir}/.env")
        
        # Activation instructions
        if os.name == 'nt':  # Windows
            activate_cmd = f"{self.project_dir}\\adk_env\\Scripts\\activate"
        else:  # Unix/Linux/macOS
            activate_cmd = f"source {self.project_dir}/adk_env/bin/activate"
        
        print(f"\n🔄 Next steps:")
        print(f"1. Activate virtual environment:")
        print(f"   {activate_cmd}")
        print(f"")
        print(f"2. Edit .env file with your API keys:")
        print(f"   nano {self.project_dir}/.env")
        print(f"")
        print(f"3. Test the agent:")
        print(f"   python test_adk_agent.py")
        print(f"")
        print(f"4. Start the agent:")
        print(f"   python start_adk_agent.py")
        print(f"")
        print(f"5. Access the agent:")
        print(f"   http://localhost:8000/docs")
        
        print(f"\n📚 Documentation:")
        print(f"   - Setup guide: docs/GOOGLE_ADK_SETUP.md")
        print(f"   - Testing guide: docs/TESTING_GUIDE.md")
        print(f"   - DSPy integration: docs/DSPY_INTEGRATION_PLAN.md")


def main():
    """Main setup function."""
    parser = argparse.ArgumentParser(description="Setup Google ADK Data Analysis Agent")
    parser.add_argument("--project-dir", help="Project directory (default: current)")
    parser.add_argument("--skip-deps", action="store_true", help="Skip dependency installation")
    parser.add_argument("--minimal", action="store_true", help="Minimal setup (no optional components)")
    
    args = parser.parse_args()
    
    # Create setup instance
    setup = ADKSetup(args.project_dir)
    
    # Run setup
    success = setup.run_setup(skip_dependencies=args.skip_deps)
    
    if success:
        setup.print_success_message()
        sys.exit(0)
    else:
        print("\n❌ Setup failed. Please check the errors above.")
        sys.exit(1)


if __name__ == "__main__":
    main()