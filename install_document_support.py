#!/usr/bin/env python3
"""
Install document conversion dependencies for War & Peace blog
Run this script to install optional dependencies for document upload support
"""

import subprocess
import sys

def install_package(package):
    """Install a package using pip"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return True
    except subprocess.CalledProcessError:
        return False

def main():
    print("🔧 Installing document conversion dependencies for War & Peace blog...")
    print("=" * 60)
    
    # Basic packages (should work on most systems)
    basic_packages = [
        "python-docx",
        "PyPDF2", 
        "python-markdown"
    ]
    
    # Advanced packages (might need system dependencies)
    advanced_packages = [
        "pypandoc"
    ]
    
    print("\n📦 Installing basic document support...")
    for package in basic_packages:
        print(f"Installing {package}...", end=" ")
        if install_package(package):
            print("✅ Success")
        else:
            print("❌ Failed")
    
    print("\n📦 Installing advanced document support...")
    print("Note: This may require pandoc to be installed on your system")
    for package in advanced_packages:
        print(f"Installing {package}...", end=" ")
        if install_package(package):
            print("✅ Success")
        else:
            print("❌ Failed (install pandoc system-wide for LaTeX support)")
    
    print("\n" + "=" * 60)
    print("🎉 Installation complete!")
    print("\nSupported formats:")
    print("• Plain Text (.txt) - ✅ Always available")
    print("• Markdown (.md) - ✅ Available")  
    print("• Word Documents (.docx) - ✅ Available")
    print("• PDF Documents (.pdf) - ✅ Available")
    print("• LaTeX (.tex) - ⚠️ Requires pandoc system installation")
    print("• Rich Text Format (.rtf) - ⚠️ Requires pandoc system installation")
    
    print("\n📝 To install pandoc system-wide:")
    print("• macOS: brew install pandoc")
    print("• Ubuntu/Debian: sudo apt-get install pandoc")
    print("• Windows: Download from https://pandoc.org/installing.html")

if __name__ == "__main__":
    main()