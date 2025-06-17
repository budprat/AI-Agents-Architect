#!/usr/bin/env python3
"""
Run Master Architect v2.0 Conversational Demo
This script attempts to run the demo with better error handling
"""

import subprocess
import sys
import os
import signal

def run_with_timeout(cmd, timeout=30):
    """Run command with timeout"""
    print(f"Running: {' '.join(cmd)}")
    print(f"Timeout: {timeout}s")
    
    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        
        # Read output line by line
        output = []
        for line in iter(proc.stdout.readline, ''):
            if line:
                print(line.rstrip())
                output.append(line)
                
                # Check for specific errors or success messages
                if "Traceback" in line:
                    print("\n⚠️  Error detected in output")
                elif "What kind of agent would you like to create" in line:
                    print("\n✅ Demo started successfully!")
                    print("Note: Demo is running but may not accept input in this environment")
                    break
        
        # Wait a bit more
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            print("\n⏱️  Demo is running but waiting for input...")
            proc.terminate()
            
        return proc.returncode, ''.join(output)
        
    except subprocess.TimeoutExpired:
        print(f"\n⏱️  Command timed out after {timeout}s")
        proc.terminate()
        return -1, "Timeout"
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return -2, str(e)

def main():
    print("=" * 60)
    print("Master Architect v2.0 - Conversational Demo Runner")
    print("=" * 60)
    
    # Check if demo script exists
    demo_script = "demo_conversational_architect.py"
    if not os.path.exists(demo_script):
        print(f"❌ Demo script not found: {demo_script}")
        return 1
    
    # Try to run the demo
    print(f"\n🚀 Attempting to run {demo_script}...")
    
    # First, let's check if we can import the required modules
    print("\n📦 Checking imports...")
    check_cmd = [sys.executable, "-c", 
                 "import agents.master_architect.architect_core_v2; "
                 "print('✓ Imports successful')"]
    
    returncode, output = run_with_timeout(check_cmd, timeout=10)
    
    if returncode != 0 and "Imports successful" not in output:
        print("\n⚠️  Import issues detected. Trying alternative approach...")
        
        # Try running with PYTHONPATH set
        env = os.environ.copy()
        env['PYTHONPATH'] = os.getcwd()
        
        proc = subprocess.Popen(
            [sys.executable, demo_script],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True
        )
        
        # Just check if it starts
        import time
        time.sleep(2)
        
        if proc.poll() is None:
            print("\n⚠️  Demo appears to be hanging on import")
            proc.terminate()
            
            print("\n💡 Suggestion: There may be circular import issues.")
            print("   Try running the fixed demo instead:")
            print(f"   python demo_conversational_architect_fixed.py")
        else:
            # Get the output
            output, _ = proc.communicate()
            print(output)
    else:
        print("\n🎯 Running the demo...")
        returncode, output = run_with_timeout([sys.executable, demo_script], timeout=30)
        
        if "AttributeError" in output:
            print("\n❌ AttributeError detected - initialization order issue")
        elif "ImportError" in output:
            print("\n❌ ImportError detected - missing imports")
        elif "What kind of agent would you like to create" in output:
            print("\n✅ Demo started successfully!")
            print("\n📝 Note: The demo requires interactive input which may not work in this environment.")
            print("   In a proper terminal, you would be able to interact with the conversational interface.")

if __name__ == "__main__":
    sys.exit(main())