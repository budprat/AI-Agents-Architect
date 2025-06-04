#!/usr/bin/env python3
"""
Python Launch Script for Notion Agent Chat App

This script provides a more robust way to start the Streamlit app
with proper port conflict handling and server management.
"""

import subprocess
import requests
import time
import signal
import sys
import os
from pathlib import Path

class NotionChatLauncher:
    """Launcher for Notion Agent Chat Application"""
    
    def __init__(self):
        self.adk_server_process = None
        self.adk_server_was_running = False
        self.base_url = "http://localhost:8000"
    
    def check_port_in_use(self, port: int) -> bool:
        """Check if a port is in use"""
        try:
            result = subprocess.run(
                ["lsof", "-i", f":{port}"], 
                capture_output=True, 
                text=True
            )
            return result.returncode == 0
        except FileNotFoundError:
            # lsof not available, try netstat
            try:
                result = subprocess.run(
                    ["netstat", "-ln"], 
                    capture_output=True, 
                    text=True
                )
                return f":{port}" in result.stdout
            except FileNotFoundError:
                # Fall back to attempting connection
                import socket
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    return s.connect_ex(('localhost', port)) == 0
    
    def check_adk_server_responsive(self) -> bool:
        """Check if ADK server is running and responsive"""
        try:
            # Try multiple endpoints
            for endpoint in ["/", "/health"]:
                try:
                    response = requests.get(f"{self.base_url}{endpoint}", timeout=5)
                    if response.status_code in [200, 404]:  # 404 is ok for root endpoint
                        return True
                except requests.exceptions.RequestException:
                    continue
            return False
        except Exception:
            return False
    
    def stop_existing_adk_server(self):
        """Stop any existing ADK server processes"""
        print("🛑 Stopping existing ADK server...")
        
        # Kill by process name
        try:
            subprocess.run(["pkill", "-f", "adk api_server"], check=False)
            subprocess.run(["pkill", "-f", "run_adk_api_server.py"], check=False)
            time.sleep(3)
        except FileNotFoundError:
            pass
        
        # Force kill processes on port 8000 if still occupied
        if self.check_port_in_use(8000):
            print("🔧 Force stopping processes on port 8000...")
            try:
                result = subprocess.run(
                    ["lsof", "-ti:8000"], 
                    capture_output=True, 
                    text=True
                )
                if result.stdout.strip():
                    pids = result.stdout.strip().split('\n')
                    for pid in pids:
                        try:
                            subprocess.run(["kill", "-9", pid], check=False)
                        except:
                            pass
                time.sleep(2)
            except FileNotFoundError:
                pass
    
    def start_adk_server(self) -> bool:
        """Start the ADK API server"""
        print("🚀 Starting ADK API server...")
        
        # Ensure we're in the right directory
        script_path = Path("scripts/run_adk_api_server.py")
        if not script_path.exists():
            print(f"❌ Could not find {script_path}")
            return False
        
        try:
            # Start server with output redirection
            self.adk_server_process = subprocess.Popen(
                [sys.executable, str(script_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                preexec_fn=os.setsid  # Create new process group
            )
            
            # Wait for server to start
            print("⏳ Waiting for ADK server to start...")
            for i in range(30):
                if self.check_adk_server_responsive():
                    print("✅ ADK API server started successfully")
                    return True
                time.sleep(1)
            
            print("❌ ADK API server failed to start within 30 seconds")
            if self.adk_server_process:
                self.adk_server_process.terminate()
            return False
            
        except Exception as e:
            print(f"❌ Error starting ADK server: {e}")
            return False
    
    def ensure_adk_server_running(self) -> bool:
        """Ensure ADK server is running and responsive"""
        print("🔍 Checking ADK API server status...")
        
        if self.check_port_in_use(8000):
            if self.check_adk_server_responsive():
                print("✅ ADK API server is already running and responsive")
                self.adk_server_was_running = True
                return True
            else:
                print("⚠️  Port 8000 is in use but server not responsive. Restarting...")
                self.stop_existing_adk_server()
                return self.start_adk_server()
        else:
            return self.start_adk_server()
    
    def start_streamlit_app(self):
        """Start the Streamlit application"""
        print("🌐 Starting Streamlit chat interface...")
        print("")
        print("📋 Application Details:")
        print("   • ADK API Server: http://localhost:8000")
        print("   • Streamlit App: Will open automatically")
        print("   • Agent: Notion Agent (with all tools)")
        print("")
        print("💡 Tips:")
        print("   • Set NOTION_API_KEY environment variable for full functionality")
        print("   • Use the sidebar to monitor connection status")
        print("   • Try the quick action buttons for common tasks")
        print("")
        print("🔗 Opening Notion Agent Chat Interface...")
        
        try:
            # Start Streamlit app
            subprocess.run([
                "streamlit", "run", "notion_chat_app.py",
                "--server.port", "8501",
                "--server.address", "localhost",
                "--browser.gatherUsageStats", "false"
            ], check=True)
        except KeyboardInterrupt:
            print("\n🛑 Streamlit app interrupted by user")
        except subprocess.CalledProcessError as e:
            print(f"❌ Error starting Streamlit app: {e}")
        except FileNotFoundError:
            print("❌ Streamlit not found. Installing...")
            subprocess.run([sys.executable, "-m", "pip", "install", "streamlit"], check=True)
            print("✅ Streamlit installed. Please run the script again.")
    
    def cleanup(self):
        """Clean up processes on exit"""
        print("\n🛑 Shutting down services...")
        
        # Only stop ADK server if we started it
        if self.adk_server_process and not self.adk_server_was_running:
            print("🛑 Stopping ADK API server...")
            try:
                # Kill the entire process group
                os.killpg(os.getpgid(self.adk_server_process.pid), signal.SIGTERM)
                time.sleep(2)
                
                # Force kill if still running
                if self.adk_server_process.poll() is None:
                    os.killpg(os.getpgid(self.adk_server_process.pid), signal.SIGKILL)
                
                print("✅ ADK API server stopped")
            except Exception as e:
                print(f"⚠️  Error stopping ADK server: {e}")
        else:
            print("ℹ️  ADK API server was already running - leaving it active")
        
        print("✅ Streamlit app stopped")
        print("👋 Goodbye!")
    
    def run(self):
        """Main entry point"""
        print("🚀 Starting Notion Agent Chat Application")
        print("========================================")
        
        # Set up signal handlers for cleanup
        def signal_handler(signum, frame):
            self.cleanup()
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        try:
            # Ensure dependencies
            print("📦 Checking dependencies...")
            try:
                import streamlit
                import requests
                print("✅ Dependencies available")
            except ImportError as e:
                print(f"❌ Missing dependency: {e}")
                print("Installing required packages...")
                subprocess.run([
                    sys.executable, "-m", "pip", "install", 
                    "streamlit", "requests"
                ], check=True)
                print("✅ Dependencies installed")
            
            # Ensure ADK server is running
            if not self.ensure_adk_server_running():
                print("❌ Failed to start ADK API server")
                return False
            
            # Wait a moment for full initialization
            time.sleep(2)
            
            # Start Streamlit app
            self.start_streamlit_app()
            
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
            return False
        finally:
            self.cleanup()
        
        return True

def main():
    """Main function"""
    launcher = NotionChatLauncher()
    success = launcher.run()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()