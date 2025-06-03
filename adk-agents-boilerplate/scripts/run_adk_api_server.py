#!/usr/bin/env python3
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
        print("\nPlease fix these issues and try again.")
        print("Run: python config/adk_config.py --generate-env")
        sys.exit(1)
    
    config = validation["config"]
    
    print("✅ Environment validation passed")
    print(f"📊 Server: {config.server.host}:{config.server.port}")
    print(f"🤖 Agents: {', '.join(config.enabled_agents)}")
    
    if validation["warnings"]:
        print("\n⚠️  Warnings:")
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
    
    print(f"\n🔧 Command: {' '.join(cmd)}")
    print("\n" + "=" * 50)
    print("ADK API Server is starting...")
    print("Press Ctrl+C to stop")
    print("=" * 50)
    
    try:
        # Start ADK server
        subprocess.run(cmd, check=True)
    except KeyboardInterrupt:
        print("\n👋 ADK API Server stopped")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error starting ADK server: {e}")
        print("\nTroubleshooting:")
        print("1. Ensure 'adk' command is installed and in PATH")
        print("2. Verify all agents have agent.py with root_agent")
        print("3. Check environment variables are set correctly")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
