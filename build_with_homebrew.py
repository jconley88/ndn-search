#!/usr/bin/env python3
"""
Build script using Homebrew Python (which has tkinter)
"""

import os
import subprocess
import sys
import shutil
from pathlib import Path

def install_dependencies_homebrew():
    """Install dependencies using Homebrew Python"""
    print("Installing dependencies with Homebrew Python...")
    
    requirements = [
        'requests>=2.31.0',
        'beautifulsoup4>=4.12.0',
        'lxml>=4.9.0',
        'pillow>=10.0.0',
        'pyinstaller>=6.0.0'
    ]
    
    for req in requirements:
        print(f"Installing {req}...")
        try:
            subprocess.check_call(['/usr/local/bin/python3', '-m', 'pip', 'install', req])
        except subprocess.CalledProcessError as e:
            print(f"Failed to install {req}: {e}")
            return False
    
    return True

def build_with_homebrew():
    """Build the app using Homebrew Python"""
    print("Building with Homebrew Python...")
    
    # Clean previous builds
    if os.path.exists('dist'):
        shutil.rmtree('dist')
    if os.path.exists('build'):
        shutil.rmtree('build')
    
    # Build the application using our existing spec file
    result = subprocess.run([
        '/usr/local/bin/python3', '-m', 'pyinstaller',
        '--clean',
        'newspaper_searcher.spec'
    ], capture_output=True, text=True)
    
    if result.returncode != 0:
        print("Build failed!")
        print("Error output:")
        print(result.stderr)
        return False
    
    print("Build completed!")
    return True

def main():
    """Main build process"""
    print("Building Newspaper Searcher with Homebrew Python")
    print("=" * 50)
    
    # Test Homebrew python
    try:
        result = subprocess.run(['/usr/local/bin/python3', '-c', 'import tkinter'], 
                              capture_output=True)
        if result.returncode != 0:
            print("Homebrew Python doesn't have tkinter available!")
            return False
    except:
        print("Homebrew Python not found!")
        return False
    
    print("Homebrew Python has tkinter - proceeding with build...")
    
    # Install dependencies
    if not install_dependencies_homebrew():
        print("Failed to install dependencies")
        return False
    
    # Build application
    if not build_with_homebrew():
        print("Build failed")
        return False
    
    print("\\nBuild successful!")
    print("App location: dist/Newspaper Searcher.app")
    
    # Test the built app
    print("Testing the built app...")
    try:
        result = subprocess.run([
            'dist/Newspaper Searcher.app/Contents/MacOS/Newspaper Searcher'
        ], capture_output=True, text=True, timeout=5)
        
        if "ModuleNotFoundError" in result.stderr:
            print("⚠️  App still has import issues:")
            print(result.stderr)
        else:
            print("✅ App appears to start correctly!")
            
    except subprocess.TimeoutExpired:
        print("✅ App started (timed out waiting, which is normal for GUI apps)")
    except Exception as e:
        print(f"⚠️  Could not test app: {e}")

if __name__ == "__main__":
    main()