"""Code Execution Module for safe code running in sandboxed environments."""

import logging
from typing import Dict, Any, List, Optional
import uuid
from agents.master_architect.modules.base_module import BaseModule

logger = logging.getLogger(__name__)


class CodeExecutionModule(BaseModule):
    """Safe code execution in sandboxed environment."""
    
    def __init__(self):
        super().__init__()
        self.name = "code_execution_module"
        self.description = "Execute code safely in sandboxed environments"
        self.dependencies = [
            "docker>=6.1.0",
            "jupyter-client>=8.0.0",
            "nbformat>=5.9.0",
            "ipykernel>=6.25.0"
        ]
        self.imports = ["subprocess", "tempfile", "json", "uuid", "asyncio", "docker"]
    
    def generate_code(self, config: Dict[str, Any]) -> str:
        """Generate code execution module."""
        languages = config.get('languages', ['python', 'javascript'])
        timeout = config.get('timeout', 30)
        memory_limit = config.get('memory_limit', '512MB')
        sandbox_type = config.get('sandbox_type', 'docker')
        
        if sandbox_type == 'docker':
            return self._generate_docker_sandbox_code(config)
        elif sandbox_type == 'jupyter':
            return self._generate_jupyter_sandbox_code(config)
        else:
            return self._generate_subprocess_sandbox_code(config)
    
    def _generate_docker_sandbox_code(self, config: Dict[str, Any]) -> str:
        """Generate Docker-based sandbox code."""
        return f'''
    # Code Execution Module - Docker Sandbox
    
    def _init_docker_sandbox(self):
        """Initialize Docker client for sandboxed execution."""
        import docker
        
        try:
            self.docker_client = docker.from_env()
            self.execution_timeout = {config.get('timeout', 30)}
            self.memory_limit = "{config.get('memory_limit', '512MB')}"
            self.cpu_limit = {config.get('cpu_limit', 1.0)}
            
            # Language to Docker image mapping
            self.language_images = {{
                "python": "python:3.11-slim",
                "javascript": "node:18-slim",
                "java": "openjdk:17-slim",
                "go": "golang:1.21-alpine",
                "rust": "rust:1.73-slim",
                "ruby": "ruby:3.2-slim"
            }}
            
            # Ensure required images are available
            self._pull_required_images()
            
            logger.info("Docker sandbox initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Docker: {{str(e)}}")
            self.docker_client = None
    
    def _pull_required_images(self):
        """Pull required Docker images."""
        languages = {config.get('languages', ['python', 'javascript'])}
        
        for lang in languages:
            if lang in self.language_images:
                image_name = self.language_images[lang]
                try:
                    self.docker_client.images.get(image_name)
                    logger.debug(f"Image {{image_name}} already available")
                except:
                    logger.info(f"Pulling Docker image: {{image_name}}")
                    self.docker_client.images.pull(image_name)
    
    async def execute_code(
        self,
        code: str,
        language: str = "python",
        stdin: str = "",
        env_vars: Dict[str, str] = None
    ) -> Dict[str, Any]:
        """Execute code in Docker sandbox.
        
        Args:
            code: Code to execute
            language: Programming language
            stdin: Standard input for the program
            env_vars: Environment variables
            
        Returns:
            Execution result with stdout, stderr, exit code
        """
        if not self.docker_client:
            return {{
                "error": "Docker not available",
                "stdout": "",
                "stderr": "Docker client not initialized",
                "exit_code": -1
            }}
        
        if language not in self.language_images:
            return {{
                "error": f"Unsupported language: {{language}}",
                "stdout": "",
                "stderr": f"Supported languages: {{list(self.language_images.keys())}}",
                "exit_code": -1
            }}
        
        try:
            import tempfile
            import os
            
            # Create temporary file for code
            with tempfile.NamedTemporaryFile(mode='w', suffix=self._get_file_extension(language), delete=False) as f:
                f.write(code)
                code_path = f.name
            
            # Prepare Docker command
            image = self.language_images[language]
            command = self._get_run_command(language, "/code/script" + self._get_file_extension(language))
            
            # Run container
            container = self.docker_client.containers.run(
                image=image,
                command=command,
                volumes={{
                    os.path.dirname(code_path): {{"bind": "/code", "mode": "ro"}}
                }},
                working_dir="/code",
                mem_limit=self.memory_limit,
                nano_cpus=int(self.cpu_limit * 1_000_000_000),
                environment=env_vars or {{}},
                stdin_open=bool(stdin),
                detach=True,
                remove=False
            )
            
            # Send stdin if provided
            if stdin:
                container.attach(stdin=True).send(stdin.encode())
            
            # Wait for completion with timeout
            try:
                exit_code = container.wait(timeout=self.execution_timeout)["StatusCode"]
            except:
                container.kill()
                exit_code = -1
                logger.warning(f"Container execution timed out after {{self.execution_timeout}}s")
            
            # Get output
            stdout = container.logs(stdout=True, stderr=False).decode('utf-8', errors='replace')
            stderr = container.logs(stdout=False, stderr=True).decode('utf-8', errors='replace')
            
            # Cleanup
            container.remove()
            os.unlink(code_path)
            
            return {{
                "stdout": stdout,
                "stderr": stderr,
                "exit_code": exit_code,
                "language": language,
                "execution_time": self.execution_timeout if exit_code == -1 else None
            }}
            
        except Exception as e:
            logger.error(f"Docker execution error: {{str(e)}}")
            return {{
                "error": str(e),
                "stdout": "",
                "stderr": str(e),
                "exit_code": -1
            }}
    
    def _get_file_extension(self, language: str) -> str:
        """Get file extension for language."""
        extensions = {{
            "python": ".py",
            "javascript": ".js",
            "java": ".java",
            "go": ".go",
            "rust": ".rs",
            "ruby": ".rb"
        }}
        return extensions.get(language, ".txt")
    
    def _get_run_command(self, language: str, file_path: str) -> str:
        """Get command to run code file."""
        commands = {{
            "python": f"python {{file_path}}",
            "javascript": f"node {{file_path}}",
            "java": f"java {{file_path}}",
            "go": f"go run {{file_path}}",
            "rust": f"rustc {{file_path}} -o /tmp/program && /tmp/program",
            "ruby": f"ruby {{file_path}}"
        }}
        return commands.get(language, f"cat {{file_path}}")
'''
    
    def _generate_jupyter_sandbox_code(self, config: Dict[str, Any]) -> str:
        """Generate Jupyter kernel-based sandbox code."""
        return f'''
    # Code Execution Module - Jupyter Sandbox
    
    def _init_jupyter_sandbox(self):
        """Initialize Jupyter kernel for code execution."""
        from jupyter_client import KernelManager
        
        self.kernel_managers = {{}}
        self.execution_timeout = {config.get('timeout', 30)}
        self.supported_kernels = {{
            "python": "python3",
            "javascript": "javascript",
            "r": "ir",
            "julia": "julia-1.9"
        }}
        
        logger.info("Jupyter sandbox initialized")
    
    async def execute_code(
        self,
        code: str,
        language: str = "python",
        session_id: str = None,
        variables: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Execute code in Jupyter kernel.
        
        Args:
            code: Code to execute
            language: Programming language
            session_id: Session ID for persistent kernel
            variables: Variables to inject into kernel
            
        Returns:
            Execution result with output and display data
        """
        kernel_name = self.supported_kernels.get(language)
        if not kernel_name:
            return {{
                "error": f"Unsupported language: {{language}}",
                "outputs": [],
                "execution_count": 0
            }}
        
        try:
            from jupyter_client import KernelManager
            import asyncio
            import uuid
            
            # Get or create kernel
            kernel_id = session_id or str(uuid.uuid4())
            
            if kernel_id not in self.kernel_managers:
                km = KernelManager(kernel_name=kernel_name)
                km.start_kernel()
                self.kernel_managers[kernel_id] = km
            else:
                km = self.kernel_managers[kernel_id]
            
            # Create client
            kc = km.client()
            kc.start_channels()
            
            # Inject variables if provided
            if variables:
                for name, value in variables.items():
                    setup_code = f"{{name}} = {{repr(value)}}"
                    kc.execute(setup_code)
                    # Wait for setup to complete
                    await self._wait_for_idle(kc)
            
            # Execute code
            msg_id = kc.execute(code)
            
            # Collect outputs
            outputs = []
            execution_count = 0
            
            # Wait for execution with timeout
            timeout_task = asyncio.create_task(asyncio.sleep(self.execution_timeout))
            done_task = asyncio.create_task(self._collect_outputs(kc, msg_id))
            
            done, pending = await asyncio.wait(
                {{timeout_task, done_task}},
                return_when=asyncio.FIRST_COMPLETED
            )
            
            if timeout_task in done:
                # Timeout occurred
                kc.interrupt()
                outputs.append({{
                    "output_type": "error",
                    "ename": "TimeoutError",
                    "evalue": f"Execution timed out after {{self.execution_timeout}}s"
                }})
            else:
                # Execution completed
                outputs, execution_count = done_task.result()
                timeout_task.cancel()
            
            # Clean up if not persistent session
            if not session_id:
                kc.stop_channels()
                km.shutdown_kernel()
                del self.kernel_managers[kernel_id]
            
            return {{
                "outputs": outputs,
                "execution_count": execution_count,
                "kernel_id": kernel_id if session_id else None
            }}
            
        except Exception as e:
            logger.error(f"Jupyter execution error: {{str(e)}}")
            return {{
                "error": str(e),
                "outputs": [{{"output_type": "error", "ename": "ExecutionError", "evalue": str(e)}}],
                "execution_count": 0
            }}
    
    async def _collect_outputs(self, kernel_client, msg_id: str) -> tuple:
        """Collect outputs from kernel execution."""
        outputs = []
        execution_count = 0
        
        while True:
            try:
                msg = kernel_client.get_iopub_msg(timeout=0.1)
                
                if msg["parent_header"].get("msg_id") != msg_id:
                    continue
                
                msg_type = msg["header"]["msg_type"]
                content = msg["content"]
                
                if msg_type == "execute_result":
                    outputs.append({{
                        "output_type": "execute_result",
                        "execution_count": content["execution_count"],
                        "data": content["data"]
                    }})
                    execution_count = content["execution_count"]
                
                elif msg_type == "display_data":
                    outputs.append({{
                        "output_type": "display_data",
                        "data": content["data"],
                        "metadata": content.get("metadata", {{}})
                    }})
                
                elif msg_type == "stream":
                    outputs.append({{
                        "output_type": "stream",
                        "name": content["name"],
                        "text": content["text"]
                    }})
                
                elif msg_type == "error":
                    outputs.append({{
                        "output_type": "error",
                        "ename": content["ename"],
                        "evalue": content["evalue"],
                        "traceback": content["traceback"]
                    }})
                
                elif msg_type == "status" and content["execution_state"] == "idle":
                    break
                    
            except:
                # Timeout waiting for message
                await asyncio.sleep(0.01)
        
        return outputs, execution_count
    
    async def _wait_for_idle(self, kernel_client):
        """Wait for kernel to become idle."""
        while True:
            msg = kernel_client.get_iopub_msg(timeout=1)
            if msg["header"]["msg_type"] == "status" and msg["content"]["execution_state"] == "idle":
                break
'''
    
    def _generate_subprocess_sandbox_code(self, config: Dict[str, Any]) -> str:
        """Generate subprocess-based sandbox code (less secure)."""
        return f'''
    # Code Execution Module - Subprocess Sandbox (Limited Security)
    
    def _init_subprocess_sandbox(self):
        """Initialize subprocess-based code execution."""
        import shutil
        
        self.execution_timeout = {config.get('timeout', 30)}
        self.supported_languages = {{}}
        
        # Check available interpreters
        if shutil.which("python3"):
            self.supported_languages["python"] = "python3"
        if shutil.which("node"):
            self.supported_languages["javascript"] = "node"
        if shutil.which("ruby"):
            self.supported_languages["ruby"] = "ruby"
        
        logger.warning("Using subprocess sandbox - limited security!")
        logger.info(f"Available languages: {{list(self.supported_languages.keys())}}")
    
    async def execute_code(
        self,
        code: str,
        language: str = "python",
        stdin: str = "",
        working_dir: str = None
    ) -> Dict[str, Any]:
        """Execute code using subprocess (limited security).
        
        Args:
            code: Code to execute
            language: Programming language
            stdin: Standard input
            working_dir: Working directory
            
        Returns:
            Execution result
        """
        if language not in self.supported_languages:
            return {{
                "error": f"Language {{language}} not available",
                "stdout": "",
                "stderr": f"Available: {{list(self.supported_languages.keys())}}",
                "exit_code": -1
            }}
        
        try:
            import subprocess
            import tempfile
            import os
            
            # Create temporary file
            suffix = {{
                "python": ".py",
                "javascript": ".js",
                "ruby": ".rb"
            }}.get(language, ".txt")
            
            with tempfile.NamedTemporaryFile(mode='w', suffix=suffix, delete=False) as f:
                f.write(code)
                script_path = f.name
            
            # Prepare command
            interpreter = self.supported_languages[language]
            cmd = [interpreter, script_path]
            
            # Run with timeout
            try:
                result = subprocess.run(
                    cmd,
                    input=stdin.encode() if stdin else None,
                    capture_output=True,
                    timeout=self.execution_timeout,
                    cwd=working_dir
                )
                
                stdout = result.stdout.decode('utf-8', errors='replace')
                stderr = result.stderr.decode('utf-8', errors='replace')
                exit_code = result.returncode
                
            except subprocess.TimeoutExpired:
                stdout = ""
                stderr = f"Execution timed out after {{self.execution_timeout}}s"
                exit_code = -1
            
            # Cleanup
            os.unlink(script_path)
            
            return {{
                "stdout": stdout,
                "stderr": stderr,
                "exit_code": exit_code,
                "language": language
            }}
            
        except Exception as e:
            logger.error(f"Subprocess execution error: {{str(e)}}")
            return {{
                "error": str(e),
                "stdout": "",
                "stderr": str(e),
                "exit_code": -1
            }}
'''
    
    def generate_imports(self) -> List[str]:
        """Generate import statements."""
        return [
            "import subprocess",
            "import tempfile",
            "import json",
            "import uuid",
            "import asyncio",
            "import os",
            "from typing import Dict, Any, Optional"
        ]
    
    def get_initialization_code(self, config: Dict[str, Any]) -> str:
        """Generate initialization code."""
        sandbox_type = config.get('sandbox_type', 'docker')
        
        if sandbox_type == 'docker':
            return """
        # Initialize Docker sandbox
        self._init_docker_sandbox()"""
        elif sandbox_type == 'jupyter':
            return """
        # Initialize Jupyter sandbox
        self._init_jupyter_sandbox()"""
        else:
            return """
        # Initialize subprocess sandbox
        self._init_subprocess_sandbox()"""
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate code execution configuration."""
        sandbox_type = config.get('sandbox_type', 'docker')
        valid_types = ['docker', 'jupyter', 'subprocess']
        
        if sandbox_type not in valid_types:
            logger.error(f"Invalid sandbox type: {sandbox_type}. Must be one of {valid_types}")
            return False
        
        timeout = config.get('timeout', 30)
        if not isinstance(timeout, (int, float)) or timeout <= 0:
            logger.error("Timeout must be a positive number")
            return False
        
        if sandbox_type == 'docker':
            memory_limit = config.get('memory_limit', '512MB')
            # Validate memory limit format
            import re
            if not re.match(r'^\d+[MG]B?$', memory_limit):
                logger.error("Invalid memory limit format. Use format like '512MB' or '1G'")
                return False
        
        return True