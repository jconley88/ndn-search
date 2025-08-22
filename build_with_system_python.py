#!/usr/bin/env python3
"""
Build script using system Python for better tkinter compatibility
"""

import os
import subprocess
import sys
import shutil
from pathlib import Path

def install_requirements_system_python():
    """Install requirements using system Python"""
    print("Installing requirements with system Python...")
    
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
            subprocess.check_call(['/usr/bin/python3', '-m', 'pip', 'install', '--user', req])
        except subprocess.CalledProcessError as e:
            print(f"Failed to install {req}: {e}")
            return False
    
    return True

def create_simple_spec():
    """Create a simplified spec file for system Python"""
    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['newspaper_searcher.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('config.json', '.'),
        ('icon.ico', '.'),
    ],
    hiddenimports=[
        'requests',
        'bs4', 
        'lxml',
        'PIL',
        'PIL.Image',
        'PIL.ImageDraw'
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='Newspaper Searcher',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='icon.ico'
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='Newspaper Searcher'
)

app = BUNDLE(
    coll,
    name='Newspaper Searcher.app',
    icon='icon.ico',
    bundle_identifier='com.newspapersearcher.app',
    info_plist={
        'CFBundleDisplayName': 'Newspaper Searcher',
        'CFBundleName': 'Newspaper Searcher',
        'CFBundleVersion': '1.0.0',
        'CFBundleShortVersionString': '1.0.0',
        'NSHighResolutionCapable': True,
        'LSMinimumSystemVersion': '10.12',
    }
)
'''
    
    with open('system_python.spec', 'w') as f:
        f.write(spec_content)

def build_with_system_python():
    """Build the app using system Python"""
    print("Building with system Python...")
    
    # Clean previous builds
    if os.path.exists('dist'):
        shutil.rmtree('dist')
    if os.path.exists('build'):
        shutil.rmtree('build')
    
    # Create spec file
    create_simple_spec()
    
    # Check if pyinstaller is available for system python
    try:
        result = subprocess.run(['/usr/bin/python3', '-m', 'pyinstaller', '--version'], 
                              capture_output=True, text=True)
        if result.returncode != 0:
            print("Installing PyInstaller for system Python...")
            subprocess.check_call(['/usr/bin/python3', '-m', 'pip', 'install', '--user', 'pyinstaller'])
    except:
        print("Installing PyInstaller for system Python...")
        subprocess.check_call(['/usr/bin/python3', '-m', 'pip', 'install', '--user', 'pyinstaller'])
    
    # Build the application
    result = subprocess.run([
        '/usr/bin/python3', '-m', 'pyinstaller',
        '--clean',
        'system_python.spec'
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
    print("Building Newspaper Searcher with System Python")
    print("=" * 50)
    
    # Test system python
    try:
        result = subprocess.run(['/usr/bin/python3', '-c', 'import tkinter'], 
                              capture_output=True)
        if result.returncode != 0:
            print("System Python doesn't have tkinter available!")
            return False
    except:
        print("System Python not found!")
        return False
    
    print("System Python has tkinter - proceeding with build...")
    
    # Install requirements
    if not install_requirements_system_python():
        print("Failed to install requirements")
        return False
    
    # Build application
    if not build_with_system_python():
        print("Build failed")
        return False
    
    print("\\nBuild successful!")
    print("App location: dist/Newspaper Searcher.app")

if __name__ == "__main__":
    main()