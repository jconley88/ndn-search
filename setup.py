#!/usr/bin/env python3
"""
Setup script for Newspaper Searcher application
"""

import subprocess
import sys
import os

def install_dependencies():
    """Install required dependencies"""
    print("Installing dependencies...")
    
    # Read requirements from file
    if os.path.exists('requirements.txt'):
        with open('requirements.txt', 'r') as f:
            requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    else:
        # Fallback requirements
        requirements = [
            'requests>=2.31.0',
            'beautifulsoup4>=4.12.0',
            'lxml>=4.9.0',
            'tkcalendar>=1.6.1',
            'pillow>=10.0.0',
            'pyinstaller>=6.0.0'
        ]
    
    # Install each requirement
    for req in requirements:
        print(f"Installing {req}...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', req])
        except subprocess.CalledProcessError as e:
            print(f"Failed to install {req}: {e}")
            return False
    
    print("Dependencies installed successfully!")
    return True

def run_application():
    """Run the application directly"""
    print("Starting Newspaper Searcher...")
    try:
        subprocess.run([sys.executable, 'newspaper_searcher.py'])
    except KeyboardInterrupt:
        print("\nApplication closed by user.")
    except Exception as e:
        print(f"Error running application: {e}")

def main():
    """Main setup process"""
    print("Newspaper Searcher Setup")
    print("=" * 30)
    
    if len(sys.argv) > 1:
        if sys.argv[1] == 'install':
            install_dependencies()
        elif sys.argv[1] == 'run':
            run_application()
        elif sys.argv[1] == 'build':
            print("Building application...")
            subprocess.run([sys.executable, 'build_app.py'])
        else:
            print("Usage: python setup.py [install|run|build]")
    else:
        print("Available commands:")
        print("  python setup.py install  - Install dependencies")
        print("  python setup.py run      - Run the application")
        print("  python setup.py build    - Build standalone app")
        print()
        
        choice = input("What would you like to do? (install/run/build): ").strip().lower()
        
        if choice == 'install':
            install_dependencies()
        elif choice == 'run':
            run_application()
        elif choice == 'build':
            print("Building application...")
            subprocess.run([sys.executable, 'build_app.py'])
        else:
            print("Invalid choice. Please run the script again.")

if __name__ == "__main__":
    main()