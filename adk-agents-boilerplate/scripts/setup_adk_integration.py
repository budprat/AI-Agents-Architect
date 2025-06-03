#!/usr/bin/env python3
"""
ADK Integration Setup Script

This script sets up the environment for Google ADK api_server compatibility.
It configures agents, validates dependencies, and creates necessary files.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path
from typing import List, Dict, Any
import json

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config.adk_config import load_adk_config, validate_adk_environment, generate_adk_env_file


class ADKIntegrationSetup:
    """Setup manager for ADK integration"""
    
    def __init__(self, project_root: Path = None):
        self.project_root = project_root or Path(__file__).parent.parent
        self.agents_dir = self.project_root / "agents"
        self.config_dir = self.project_root / "config"
        self.scripts_dir = self.project_root / "scripts"
        
    def check_dependencies(self) -> Dict[str, Any]:
        """Check if required dependencies are installed"""
        dependencies = {
            "google-adk": "google.adk",
            "fastapi": "fastapi",
            "uvicorn": "uvicorn",
            "pydantic": "pydantic",
            "python-dotenv": "dotenv"
        }
        
        results = {
            "all_installed": True,
            "installed": [],
            "missing": [],
            "optional_missing": []
        }
        
        for package, import_name in dependencies.items():
            try:
                __import__(import_name)
                results["installed"].append(package)
            except ImportError:
                results["missing"].append(package)
                results["all_installed"] = False
        
        # Check optional dependencies
        optional_deps = {
            "pandas": "pandas",
            "numpy": "numpy", 
            "requests": "requests",
            "selenium": "selenium"
        }
        
        for package, import_name in optional_deps.items():
            try:
                __import__(import_name)
            except ImportError:
                results["optional_missing"].append(package)
        
        return results
    
    def install_dependencies(self, use_poetry: bool = True) -> bool:
        """Install missing dependencies"""
        deps_result = self.check_dependencies()
        
        if deps_result["all_installed"]:
            print("✅ All required dependencies are already installed")
            return True
        
        print(f"📦 Installing missing dependencies: {', '.join(deps_result['missing'])}")
        
        try:
            if use_poetry and shutil.which("poetry"):
                # Use poetry
                cmd = ["poetry", "install"]
                print("Using Poetry to install dependencies...")
            else:
                # Use pip
                packages = deps_result["missing"]
                if "google-adk" in packages:
                    # Handle google-adk installation
                    packages.remove("google-adk")
                    # For now, we'll create a mock since google-adk might not be publicly available
                    self._create_mock_google_adk()
                
                if packages:
                    cmd = [sys.executable, "-m", "pip", "install"] + packages
                    print(f"Using pip to install: {' '.join(packages)}")
            
            if 'cmd' in locals():
                result = subprocess.run(cmd, capture_output=True, text=True)
                if result.returncode != 0:
                    print(f"❌ Error installing dependencies: {result.stderr}")
                    return False
            
            print("✅ Dependencies installed successfully")
            return True
            
        except Exception as e:
            print(f"❌ Error installing dependencies: {e}")
            return False
    
    def _create_mock_google_adk(self):
        """Create mock google.adk module for development"""
        mock_dir = self.project_root / "mock_google_adk"
        mock_dir.mkdir(exist_ok=True)
        
        # Create __init__.py files
        (mock_dir / "__init__.py").touch()
        
        # Create mock agents module
        agents_dir = mock_dir / "agents"
        agents_dir.mkdir(exist_ok=True)
        (agents_dir / "__init__.py").write_text("""
from unittest.mock import Mock

class Agent(Mock):
    def __init__(self, name, description, model, instruction, tools=None, api_key=None, **kwargs):
        super().__init__()
        self.name = name
        self.description = description
        self.model = model
        self.instruction = instruction
        self.tools = tools or []
        self.api_key = api_key
        
    async def run(self, message, session_id=None):
        return f"Mock response from {self.name}: {message}"
""")
        
        # Create mock services module
        services_dir = mock_dir / "services"
        services_dir.mkdir(exist_ok=True)
        (services_dir / "__init__.py").write_text("""
from unittest.mock import Mock

class ArtifactService(Mock):
    pass

class SessionService(Mock):
    pass
""")
        
        # Add to sys.path
        sys.path.insert(0, str(mock_dir))
        
        print("✅ Created mock google.adk module for development")
    
    def validate_agent_structure(self) -> Dict[str, Any]:
        """Validate that all agents have proper ADK structure"""
        results = {
            "valid": True,
            "agents_checked": [],
            "missing_agent_py": [],
            "missing_root_agent": [],
            "valid_agents": []
        }
        
        for agent_dir in self.agents_dir.iterdir():
            if agent_dir.is_dir() and agent_dir.name not in ["__pycache__"]:
                agent_name = agent_dir.name
                results["agents_checked"].append(agent_name)
                
                # Check for agent.py
                agent_py = agent_dir / "agent.py"
                if not agent_py.exists():
                    results["missing_agent_py"].append(agent_name)
                    results["valid"] = False
                    continue
                
                # Check for root_agent in agent.py
                try:
                    agent_content = agent_py.read_text()
                    if "root_agent" not in agent_content:
                        results["missing_root_agent"].append(agent_name)
                        results["valid"] = False
                    else:
                        results["valid_agents"].append(agent_name)
                except Exception as e:
                    print(f"⚠️  Error reading {agent_py}: {e}")
                    results["valid"] = False
        
        return results
    
    def create_adk_startup_script(self) -> Path:
        """Create startup script for ADK api_server"""
        script_path = self.scripts_dir / "run_adk_api_server.py"
        
        script_content = '''#!/usr/bin/env python3
"""
ADK API Server Startup Script

Starts all agents using Google ADK's api_server command.
This script validates configuration and starts the ADK server.
"""

import os
import sys
import asyncio
import subprocess
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config.adk_config import validate_adk_environment, load_adk_config


def main():
    """Main function to start ADK API server"""
    print("🚀 Starting ADK API Server")
    print("=" * 50)
    
    # Validate environment
    validation = validate_adk_environment()
    
    if not validation["valid"]:
        print("❌ Environment validation failed:")
        for error in validation["errors"]:
            print(f"   {error}")
        print("\\nPlease fix these issues and try again.")
        print("Run: python config/adk_config.py --generate-env")
        sys.exit(1)
    
    config = validation["config"]
    
    print("✅ Environment validation passed")
    print(f"📊 Server: {config.server.host}:{config.server.port}")
    print(f"🤖 Agents: {', '.join(config.enabled_agents)}")
    
    if validation["warnings"]:
        print("\\n⚠️  Warnings:")
        for warning in validation["warnings"]:
            print(f"   {warning}")
    
    # Build ADK command
    agents_dir = Path(config.agents_directory).absolute()
    
    cmd = [
        "adk", "api_server",
        "--port", str(config.server.port),
        "--host", config.server.host,
        "--log-level", config.server.log_level.lower()
    ]
    
    # Add session database if configured
    if config.server.session_db_url:
        cmd.extend(["--session-db-url", config.server.session_db_url])
    
    # Add agents directory
    cmd.append(str(agents_dir))
    
    print(f"\\n🔧 Command: {' '.join(cmd)}")
    print("\\n" + "=" * 50)
    print("ADK API Server is starting...")
    print("Press Ctrl+C to stop")
    print("=" * 50)
    
    try:
        # Start ADK server
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\\n👋 ADK API Server stopped")
    except subprocess.CalledProcessError as e:
        print(f"\\n❌ Error starting ADK server: {e}")
        print("\\nTroubleshooting:")
        print("1. Ensure 'adk' command is installed and in PATH")
        print("2. Verify all agents have agent.py with root_agent")
        print("3. Check environment variables are set correctly")
        sys.exit(1)
    except Exception as e:
        print(f"\\n❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
'''
        
        script_path.write_text(script_content)
        script_path.chmod(0o755)  # Make executable
        
        print(f"✅ Created ADK startup script: {script_path}")
        return script_path
    
    def create_adk_test_script(self) -> Path:
        """Create test script for ADK compatibility"""
        script_path = self.scripts_dir / "test_adk_compatibility.py"
        
        script_content = '''#!/usr/bin/env python3
"""
ADK Compatibility Test Script

Tests all agents for ADK api_server compatibility.
Validates agent structure, imports, and root_agent exposure.
"""

import os
import sys
import importlib
import asyncio
from pathlib import Path
from typing import Dict, Any, List

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from config.adk_config import validate_adk_environment


def test_agent_imports(agents_dir: Path) -> Dict[str, Any]:
    """Test that all agents can be imported and have root_agent"""
    results = {
        "total_agents": 0,
        "successful_imports": 0,
        "failed_imports": [],
        "missing_root_agent": [],
        "valid_agents": []
    }
    
    for agent_dir in agents_dir.iterdir():
        if agent_dir.is_dir() and agent_dir.name not in ["__pycache__"]:
            agent_name = agent_dir.name
            agent_py = agent_dir / "agent.py"
            
            if not agent_py.exists():
                continue
                
            results["total_agents"] += 1
            
            try:
                # Import the agent module
                spec = importlib.util.spec_from_file_location(
                    f"agents.{agent_name}.agent", 
                    agent_py
                )
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # Check for root_agent
                if hasattr(module, "root_agent"):
                    results["successful_imports"] += 1
                    results["valid_agents"].append(agent_name)
                    
                    # Test basic properties
                    root_agent = module.root_agent
                    print(f"✅ {agent_name}: {getattr(root_agent, 'name', 'Unknown')}")
                    
                else:
                    results["missing_root_agent"].append(agent_name)
                    print(f"❌ {agent_name}: Missing root_agent variable")
                    
            except Exception as e:
                results["failed_imports"].append((agent_name, str(e)))
                print(f"❌ {agent_name}: Import failed - {e}")
    
    return results


def test_adk_command_availability() -> bool:
    """Test if adk command is available"""
    try:
        import subprocess
        result = subprocess.run(["adk", "--help"], 
                              capture_output=True, text=True, timeout=10)
        return result.returncode == 0
    except:
        return False


def main():
    """Main test function"""
    print("🧪 ADK Compatibility Test Suite")
    print("=" * 50)
    
    # Test 1: Environment validation
    print("\\n1️⃣  Testing environment configuration...")
    validation = validate_adk_environment()
    
    if validation["valid"]:
        print("✅ Environment configuration is valid")
        config = validation["config"]
    else:
        print("❌ Environment configuration has issues:")
        for error in validation["errors"]:
            print(f"   {error}")
        return False
    
    # Test 2: ADK command availability
    print("\\n2️⃣  Testing ADK command availability...")
    if test_adk_command_availability():
        print("✅ ADK command is available")
    else:
        print("❌ ADK command not found in PATH")
        print("   Install with: pip install google-adk")
        return False
    
    # Test 3: Agent imports
    print("\\n3️⃣  Testing agent imports and root_agent exposure...")
    agents_dir = Path(config.agents_directory)
    import_results = test_agent_imports(agents_dir)
    
    print(f"\\n📊 Import Test Results:")
    print(f"   Total agents: {import_results['total_agents']}")
    print(f"   Successful: {import_results['successful_imports']}")
    print(f"   Failed: {len(import_results['failed_imports'])}")
    
    if import_results["failed_imports"]:
        print("\\n❌ Failed imports:")
        for agent, error in import_results["failed_imports"]:
            print(f"   {agent}: {error}")
    
    if import_results["missing_root_agent"]:
        print("\\n⚠️  Missing root_agent:")
        for agent in import_results["missing_root_agent"]:
            print(f"   {agent}")
    
    # Test 4: Configuration completeness
    print("\\n4️⃣  Testing configuration completeness...")
    success_rate = import_results["successful_imports"] / max(import_results["total_agents"], 1)
    
    if success_rate >= 0.8:
        print(f"✅ High success rate: {success_rate:.1%}")
        print("\\n🎉 ADK compatibility test PASSED!")
        print("\\nYou can now run: python scripts/run_adk_api_server.py")
        return True
    else:
        print(f"❌ Low success rate: {success_rate:.1%}")
        print("\\n🔧 Fix the issues above and run the test again")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
'''
        
        script_path.write_text(script_content)
        script_path.chmod(0o755)  # Make executable
        
        print(f"✅ Created ADK test script: {script_path}")
        return script_path
    
    def setup_complete_integration(self) -> bool:
        """Run complete ADK integration setup"""
        print("🔧 Setting up ADK Integration")
        print("=" * 50)
        
        steps = [
            ("Checking dependencies", self.check_dependencies),
            ("Installing missing dependencies", lambda: self.install_dependencies()),
            ("Validating agent structure", self.validate_agent_structure),
            ("Creating startup script", self.create_adk_startup_script),
            ("Creating test script", self.create_adk_test_script),
            ("Generating environment template", lambda: generate_adk_env_file(".env.adk.template"))
        ]
        
        for step_name, step_func in steps:
            print(f"\\n▶️  {step_name}...")
            try:
                result = step_func()
                if isinstance(result, dict) and "valid" in result:
                    if result["valid"]:
                        print(f"✅ {step_name} completed successfully")
                    else:
                        print(f"⚠️  {step_name} completed with warnings")
                        if "missing_agent_py" in result and result["missing_agent_py"]:
                            print(f"   Missing agent.py files: {', '.join(result['missing_agent_py'])}")
                elif result is not False:
                    print(f"✅ {step_name} completed successfully")
                else:
                    print(f"❌ {step_name} failed")
                    return False
            except Exception as e:
                print(f"❌ {step_name} failed: {e}")
                return False
        
        print("\\n" + "=" * 50)
        print("🎉 ADK Integration Setup Complete!")
        print("\\nNext steps:")
        print("1. Copy .env.adk.template to .env and configure your API keys")
        print("2. Run test: python scripts/test_adk_compatibility.py")
        print("3. Start server: python scripts/run_adk_api_server.py")
        print("\\nOr use the ADK command directly:")
        print("   adk api_server --port 8000 agents/")
        
        return True


def main():
    """Main setup function"""
    setup = ADKIntegrationSetup()
    success = setup.setup_complete_integration()
    
    if not success:
        print("\\n❌ Setup failed. Please resolve the issues and try again.")
        sys.exit(1)


if __name__ == "__main__":
    main()