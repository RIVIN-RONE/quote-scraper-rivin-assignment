#!/usr/bin/env python3
"""
Project verification script - checks that all files are present and properly structured.
This can run without installing dependencies.
"""

import os
import sys
from pathlib import Path


def check_file_exists(filepath: str, description: str) -> bool:
    """Check if a file exists and report."""
    if Path(filepath).exists():
        print(f"✅ {description}: {filepath}")
        return True
    else:
        print(f"❌ MISSING {description}: {filepath}")
        return False


def check_directory_exists(dirpath: str, description: str) -> bool:
    """Check if a directory exists and report."""
    if Path(dirpath).exists() and Path(dirpath).is_dir():
        print(f"✅ {description}: {dirpath}")
        return True
    else:
        print(f"⚠️  {description} will be created: {dirpath}")
        return True  # Don't fail for directories that will be created


def main():
    """Run all verification checks."""
    print("=" * 60)
    print("QUOTE SCRAPER PROJECT - STRUCTURE VERIFICATION")
    print("=" * 60)
    print()
    
    all_checks_passed = True
    
    # Check core Python files
    print("📁 Core Application Files:")
    all_checks_passed &= check_file_exists("main.py", "Main FastAPI application")
    all_checks_passed &= check_file_exists("config.py", "Configuration module")
    all_checks_passed &= check_file_exists("models.py", "Data models")
    all_checks_passed &= check_file_exists("browser_manager.py", "Browser manager")
    all_checks_passed &= check_file_exists("login_service.py", "Login service")
    all_checks_passed &= check_file_exists("quote_scraper.py", "Quote scraper")
    all_checks_passed &= check_file_exists("storage_service.py", "Storage service")
    all_checks_passed &= check_file_exists("scraper_orchestrator.py", "Scraper orchestrator")
    print()
    
    # Check configuration files
    print("⚙️  Configuration Files:")
    all_checks_passed &= check_file_exists("requirements.txt", "Dependencies")
    all_checks_passed &= check_file_exists(".env.example", "Example environment file")
    all_checks_passed &= check_file_exists(".gitignore", "Git ignore rules")
    all_checks_passed &= check_file_exists("README.md", "Documentation")
    all_checks_passed &= check_file_exists("setup.sh", "Setup script")
    
    if check_file_exists(".env", "Environment variables"):
        print("   ℹ️  Remember: .env should never be committed to git!")
    else:
        print("   ⚠️  .env not found - copy from .env.example and configure")
    print()
    
    # Check directories
    print("📂 Directories:")
    check_directory_exists("screenshots", "Screenshots directory")
    print()
    
    # Check OOP structure in files
    print("🏗️  Architecture Check:")
    architecture_checks = {
        "browser_manager.py": "BrowserManager",
        "login_service.py": "LoginService",
        "quote_scraper.py": "QuoteScraper",
        "storage_service.py": "StorageService",
        "scraper_orchestrator.py": "ScraperOrchestrator"
    }
    
    for filepath, class_name in architecture_checks.items():
        if Path(filepath).exists():
            with open(filepath, 'r') as f:
                content = f.read()
                if f"class {class_name}" in content:
                    print(f"✅ {class_name} class found in {filepath}")
                else:
                    print(f"❌ {class_name} class NOT found in {filepath}")
                    all_checks_passed = False
        else:
            print(f"❌ File {filepath} not found")
            all_checks_passed = False
    print()
    
    # Summary
    print("=" * 60)
    if all_checks_passed:
        print("✅ ALL CHECKS PASSED!")
        print()
        print("Next steps:")
        print("1. Run: ./setup.sh (or manually install dependencies)")
        print("2. Configure your .env file")
        print("3. Run: python main.py")
        print("4. Test at http://localhost:8000/docs")
        return 0
    else:
        print("❌ SOME CHECKS FAILED!")
        print("Please ensure all required files are present.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
