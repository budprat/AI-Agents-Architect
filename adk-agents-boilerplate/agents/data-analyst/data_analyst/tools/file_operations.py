"""Read, write, and list files"""

import os
import logging


logger = logging.getLogger(__name__)


def read_file(file_path: str) -> str:
    """Read contents of a file.
    
    Args:
        file_path: Path to the file
        
    Returns:
        File contents as string
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        logger.error(f"Error reading file {file_path}: {str(e)}")
        return f"Error: Could not read file - {str(e)}"

def write_file(file_path: str, content: str) -> bool:
    """Write content to a file.
    
    Args:
        file_path: Path to the file
        content: Content to write
        
    Returns:
        True if successful, False otherwise
    """
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return True
    except Exception as e:
        logger.error(f"Error writing file {file_path}: {str(e)}")
        return False

def list_files(directory: str, pattern: str = "*") -> List[str]:
    """List files in a directory.
    
    Args:
        directory: Directory path
        pattern: Glob pattern for filtering
        
    Returns:
        List of file paths
    """
    try:
        from pathlib import Path
        import glob
        
        path = Path(directory)
        if not path.exists():
            return []
            
        files = []
        for file_path in path.glob(pattern):
            if file_path.is_file():
                files.append(str(file_path))
        return files
    except Exception as e:
        logger.error(f"Error listing files in {directory}: {str(e)}")
        return []