"""
Tests for Git Handler module
"""

import pytest
import os
import sys
import tempfile
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from utils.git_handler import (
    validate_git_url,
    find_java_files,
    detect_submodules,
    cleanup_repository,
    inject_token_in_url
)


class TestValidateGitUrl:
    """Test URL validation"""
    
    def test_valid_github_url(self):
        result = validate_git_url('https://github.com/user/repo.git')
        assert result['valid'] is True
        assert result['provider'] == 'github'
        assert result['error'] is None
    
    def test_valid_gitlab_url(self):
        result = validate_git_url('https://gitlab.com/user/repo.git')
        assert result['valid'] is True
        assert result['provider'] == 'gitlab'
    
    def test_valid_bitbucket_url(self):
        result = validate_git_url('https://bitbucket.org/user/repo.git')
        assert result['valid'] is True
        assert result['provider'] == 'bitbucket'
    
    def test_empty_url(self):
        result = validate_git_url('')
        assert result['valid'] is False
        assert 'empty' in result['error'].lower()
    
    def test_invalid_protocol(self):
        result = validate_git_url('ftp://github.com/user/repo.git')
        assert result['valid'] is False
    
    def test_malformed_url(self):
        result = validate_git_url('not-a-valid-url')
        assert result['valid'] is False


class TestTokenInjection:
    """Test token injection into URLs"""
    
    def test_github_token(self):
        url = 'https://github.com/user/repo.git'
        token = 'ghp_test123'
        result = inject_token_in_url(url, token)
        assert 'ghp_test123@github.com' in result
    
    def test_gitlab_token(self):
        url = 'https://gitlab.com/user/repo.git'
        token = 'glpat_test123'
        result = inject_token_in_url(url, token)
        assert 'oauth2:glpat_test123@gitlab.com' in result
    
    def test_bitbucket_token(self):
        url = 'https://bitbucket.org/user/repo.git'
        token = 'bb_test123'
        result = inject_token_in_url(url, token)
        assert 'x-token-auth:bb_test123@bitbucket.org' in result


class TestFindJavaFiles:
    """Test Java file discovery"""
    
    def test_find_java_files_in_temp_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create some Java files
            src_dir = Path(tmpdir) / 'src'
            src_dir.mkdir()
            (src_dir / 'Main.java').write_text('public class Main {}')
            (src_dir / 'Utils.java').write_text('public class Utils {}')
            
            # Create a non-Java file
            (src_dir / 'readme.txt').write_text('readme')
            
            files = find_java_files(tmpdir)
            
            assert len(files) == 2
            filenames = [f['filename'] if 'filename' in f else os.path.basename(f['path']) for f in files]
            assert 'Main.java' in str(filenames) or 'Main.java' in str([f['path'] for f in files])
    
    def test_find_no_java_files(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            # No Java files
            Path(tmpdir, 'readme.txt').write_text('readme')
            
            files = find_java_files(tmpdir)
            assert len(files) == 0


class TestCleanup:
    """Test repository cleanup"""
    
    def test_cleanup_existing_directory(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            test_dir = Path(tmpdir) / 'test_repo'
            test_dir.mkdir()
            (test_dir / 'file.txt').write_text('test')
            
            result = cleanup_repository(str(test_dir))
            
            assert result is True
            assert not test_dir.exists()
    
    def test_cleanup_nonexistent_directory(self):
        result = cleanup_repository('/nonexistent/path/12345')
        assert result is False


class TestDetectSubmodules:
    """Test submodule detection"""
    
    def test_no_submodules(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            submodules = detect_submodules(tmpdir)
            assert submodules == []
    
    def test_with_gitmodules(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            gitmodules = Path(tmpdir) / '.gitmodules'
            gitmodules.write_text('''
[submodule "lib/external"]
    path = lib/external
    url = https://github.com/example/lib.git
[submodule "vendor/plugin"]
    path = vendor/plugin
    url = https://github.com/example/plugin.git
''')
            
            submodules = detect_submodules(tmpdir)
            assert len(submodules) == 2
            assert 'lib/external' in submodules
            assert 'vendor/plugin' in submodules


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
