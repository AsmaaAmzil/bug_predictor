"""
Git Repository Handler for Bug Predictor
Handles cloning, scanning, and cleanup of Git repositories
"""

import os
import tempfile
import shutil
from pathlib import Path
from typing import List, Optional, Dict, Any
from urllib.parse import urlparse
import re


def clone_repository(
    git_url: str,
    branch: str = "main",
    token: Optional[str] = None,
    temp_dir: Optional[str] = None
) -> Dict[str, Any]:
    """
    Clone a Git repository to a temporary directory
    
    Args:
        git_url: URL of the Git repository
        branch: Branch to checkout (default: main)
        token: Optional authentication token for private repos
        temp_dir: Optional custom temp directory path
        
    Returns:
        Dict with 'path' (clone location), 'success', and 'error' if any
    """
    import git
    
    try:
        # Create temp directory if not provided
        if temp_dir is None:
            temp_dir = tempfile.mkdtemp(prefix="bug_predictor_")
        else:
            os.makedirs(temp_dir, exist_ok=True)
        
        # Prepare URL with token if provided (for private repos)
        clone_url = git_url
        if token:
            clone_url = inject_token_in_url(git_url, token)
        
        print(f"🔄 Cloning repository: {git_url}")
        print(f"   Branch: {branch}")
        print(f"   Destination: {temp_dir}")
        
        # Clone the repository
        repo = git.Repo.clone_from(
            clone_url,
            temp_dir,
            branch=branch,
            depth=1,  # Shallow clone for performance
            single_branch=True
        )
        
        print(f"✅ Repository cloned successfully")
        
        # Check for submodules
        submodules = detect_submodules(temp_dir)
        if submodules:
            print(f"📦 Detected {len(submodules)} submodule(s): {submodules}")
        
        return {
            'success': True,
            'path': temp_dir,
            'submodules': submodules,
            'error': None
        }
        
    except git.exc.GitCommandError as e:
        error_msg = str(e)
        # Clean error message (remove token if present)
        if token:
            error_msg = error_msg.replace(token, "***")
        print(f"❌ Git error: {error_msg}")
        return {
            'success': False,
            'path': None,
            'submodules': [],
            'error': f"Git clone failed: {error_msg}"
        }
    except Exception as e:
        print(f"❌ Error cloning repository: {e}")
        return {
            'success': False,
            'path': None,
            'submodules': [],
            'error': str(e)
        }


def inject_token_in_url(git_url: str, token: str) -> str:
    """
    Inject authentication token into Git URL
    
    Supports GitHub, GitLab, and Bitbucket URL formats
    """
    parsed = urlparse(git_url)
    
    if 'github.com' in parsed.netloc:
        # GitHub: https://token@github.com/user/repo.git
        return git_url.replace('https://', f'https://{token}@')
    elif 'gitlab.com' in parsed.netloc:
        # GitLab: https://oauth2:token@gitlab.com/user/repo.git
        return git_url.replace('https://', f'https://oauth2:{token}@')
    elif 'bitbucket.org' in parsed.netloc:
        # Bitbucket: https://x-token-auth:token@bitbucket.org/user/repo.git
        return git_url.replace('https://', f'https://x-token-auth:{token}@')
    else:
        # Generic: try simple token injection
        return git_url.replace('https://', f'https://{token}@')


def detect_submodules(repo_path: str) -> List[str]:
    """
    Detect Git submodules in a repository
    
    Args:
        repo_path: Path to the cloned repository
        
    Returns:
        List of submodule names/paths
    """
    gitmodules_path = os.path.join(repo_path, '.gitmodules')
    submodules = []
    
    if os.path.exists(gitmodules_path):
        try:
            with open(gitmodules_path, 'r') as f:
                content = f.read()
                # Parse submodule paths
                matches = re.findall(r'path\s*=\s*(.+)', content)
                submodules = [m.strip() for m in matches]
        except Exception as e:
            print(f"⚠️ Error reading .gitmodules: {e}")
    
    return submodules


def find_java_files(repo_path: str) -> List[Dict[str, str]]:
    """
    Find all Java files in a repository
    
    Args:
        repo_path: Path to the cloned repository
        
    Returns:
        List of dicts with 'path' (relative) and 'absolute_path'
    """
    java_files = []
    repo_path = Path(repo_path)
    
    for java_file in repo_path.rglob("*.java"):
        # Skip test files and build directories (optional, can be configurable)
        relative_path = java_file.relative_to(repo_path)
        str_path = str(relative_path)
        
        # Skip common non-production directories
        skip_patterns = ['/build/', '/target/', '/out/', '/.gradle/']
        if not any(pattern in str_path.replace('\\', '/') for pattern in skip_patterns):
            java_files.append({
                'path': str(relative_path),
                'absolute_path': str(java_file)
            })
    
    print(f"📂 Found {len(java_files)} Java file(s)")
    return java_files


def read_java_file(file_path: str) -> Optional[str]:
    """
    Read and return contents of a Java file
    
    Args:
        file_path: Absolute path to the Java file
        
    Returns:
        File contents or None if error
    """
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception as e:
        print(f"⚠️ Error reading {file_path}: {e}")
        return None


def cleanup_repository(repo_path: str) -> bool:
    """
    Clean up (delete) a cloned repository
    
    Args:
        repo_path: Path to the cloned repository
        
    Returns:
        True if cleanup successful, False otherwise
    """
    try:
        if repo_path and os.path.exists(repo_path):
            shutil.rmtree(repo_path, ignore_errors=True)
            print(f"🧹 Cleaned up temporary repository: {repo_path}")
            return True
        return False
    except Exception as e:
        print(f"⚠️ Error cleaning up {repo_path}: {e}")
        return False


def validate_git_url(git_url: str) -> Dict[str, Any]:
    """
    Validate a Git repository URL
    
    Args:
        git_url: URL to validate
        
    Returns:
        Dict with 'valid', 'provider', and 'error' if invalid
    """
    if not git_url:
        return {'valid': False, 'provider': None, 'error': 'URL is empty'}
    
    # Check for supported protocols
    if not (git_url.startswith('https://') or git_url.startswith('git@')):
        return {
            'valid': False,
            'provider': None,
            'error': 'URL must start with https:// or git@'
        }
    
    # Detect provider
    provider = None
    if 'github.com' in git_url:
        provider = 'github'
    elif 'gitlab.com' in git_url:
        provider = 'gitlab'
    elif 'bitbucket.org' in git_url:
        provider = 'bitbucket'
    else:
        provider = 'other'
    
    # Basic URL format validation
    url_pattern = r'^(https://|git@)[\w\.\-]+[:/][\w\.\-]+/[\w\.\-]+.*$'
    if not re.match(url_pattern, git_url):
        return {
            'valid': False,
            'provider': provider,
            'error': 'Invalid Git URL format'
        }
    
    return {'valid': True, 'provider': provider, 'error': None}


# Test
if __name__ == '__main__':
    # Test URL validation
    test_urls = [
        'https://github.com/user/repo.git',
        'https://gitlab.com/user/repo.git',
        'invalid-url',
        ''
    ]
    
    print("Testing URL validation:")
    for url in test_urls:
        result = validate_git_url(url)
        print(f"  {url}: {result}")
