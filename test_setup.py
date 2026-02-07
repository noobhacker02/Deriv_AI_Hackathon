#!/usr/bin/env python3
"""
Pre-Deployment Test Script
Verifies all components are working correctly before deployment
"""

import os
import sys
from pathlib import Path

def print_header(text):
    print("\n" + "="*70)
    print(f"  {text}")
    print("="*70)

def print_check(text, status):
    symbol = "✓" if status else "✗"
    color = "\033[92m" if status else "\033[91m"
    reset = "\033[0m"
    print(f"{color}{symbol}{reset} {text}")

def check_file_exists(filepath, description):
    """Check if a required file exists"""
    exists = Path(filepath).exists()
    print_check(f"{description}: {filepath}", exists)
    return exists

def check_dependencies():
    """Check if required Python packages are installed"""
    print_header("CHECKING DEPENDENCIES")
    
    packages = {
        'flask': 'Flask',
        'flask_cors': 'Flask-CORS',
        'google.generativeai': 'Google Generative AI',
        'requests': 'Requests',
        'pdfplumber': 'PDFPlumber',
        'werkzeug': 'Werkzeug'
    }
    
    all_installed = True
    for module, name in packages.items():
        try:
            __import__(module)
            print_check(f"{name} installed", True)
        except ImportError:
            print_check(f"{name} NOT installed", False)
            all_installed = False
    
    return all_installed

def check_project_structure():
    """Check if all required files and folders exist"""
    print_header("CHECKING PROJECT STRUCTURE")
    
    required_files = {
        'app.py': 'Main application',
        'requirements.txt': 'Dependencies file',
        'Procfile': 'Deployment configuration',
        '.env.example': 'Environment template',
        'README.md': 'Documentation',
        'DEPLOYMENT.md': 'Deployment guide',
        '.gitignore': 'Git ignore file',
        'module_slicer.py': 'PDF slicer module',
        'module_chunker.py': 'Chunker module',
        'module_ai.py': 'AI module',
        'templates/index.html': 'Frontend template',
        'static/favicon.svg': 'Favicon'
    }
    
    all_exist = True
    for filepath, description in required_files.items():
        exists = check_file_exists(filepath, description)
        if not exists:
            all_exist = False
    
    # Check directories
    directories = ['uploads', 'rules_db', 'static', 'templates']
    print()
    for directory in directories:
        exists = Path(directory).is_dir()
        print_check(f"Directory: {directory}/", exists)
        if not exists:
            all_exist = False
    
    return all_exist

def check_env_file():
    """Check if .env file is configured"""
    print_header("CHECKING ENVIRONMENT CONFIGURATION")
    
    env_exists = Path('.env').exists()
    print_check(".env file exists", env_exists)
    
    if not env_exists:
        print("\n⚠️  Warning: .env file not found!")
        print("   Run: cp .env.example .env")
        print("   Then add your API keys to .env")
        return False
    
    # Check if .env has keys (not example values)
    with open('.env', 'r') as f:
        content = f.read()
        
    has_gemini = 'GEMINI_API_KEY' in content and 'your_' not in content
    has_mistral = 'MISTRAL_API_KEY' in content and 'your_' not in content
    
    print_check("Gemini API key configured", has_gemini)
    print_check("Mistral API key configured", has_mistral)
    
    if not (has_gemini and has_mistral):
        print("\n⚠️  Warning: API keys not configured in .env")
        print("   Edit .env and add your actual API keys")
        return False
    
    return True

def check_api_keys():
    """Test if API keys actually work"""
    print_header("TESTING API KEYS")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    gemini_key = os.getenv('GEMINI_API_KEY_1')
    mistral_key = os.getenv('MISTRAL_API_KEY_1')
    
    # Test Gemini
    if gemini_key and gemini_key != 'your_gemini_key_here':
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel('gemini-flash-latest')
            response = model.generate_content("Say 'test' only")
            if response and response.text:
                print_check("Gemini API key works", True)
            else:
                print_check("Gemini API key - no response", False)
        except Exception as e:
            print_check(f"Gemini API key - error: {str(e)[:50]}", False)
    else:
        print_check("Gemini API key - not configured", False)
    
    # Test Mistral (just check format)
    if mistral_key and mistral_key != 'your_mistral_key_here':
        print_check("Mistral API key configured", True)
        print("   (Vision API will be tested during actual image upload)")
    else:
        print_check("Mistral API key - not configured", False)

def check_git_setup():
    """Check if git is properly configured"""
    print_header("CHECKING GIT CONFIGURATION")
    
    is_git_repo = Path('.git').exists()
    print_check("Git repository initialized", is_git_repo)
    
    if is_git_repo:
        gitignore_exists = Path('.gitignore').exists()
        print_check(".gitignore exists", gitignore_exists)
        
        # Check if .env is in .gitignore
        if gitignore_exists:
            with open('.gitignore', 'r') as f:
                gitignore_content = f.read()
            env_ignored = '.env' in gitignore_content
            print_check(".env is in .gitignore (CRITICAL!)", env_ignored)
            
            if not env_ignored:
                print("\n🚨 CRITICAL: .env is NOT in .gitignore!")
                print("   Your API keys could be exposed!")
                print("   Add '.env' to .gitignore immediately!")
                return False
    else:
        print("\n⚠️  Git not initialized. Run: git init")
        return False
    
    return True

def run_import_test():
    """Test if main application can be imported"""
    print_header("TESTING APPLICATION IMPORT")
    
    try:
        # Try importing the main app
        sys.path.insert(0, os.getcwd())
        
        # Import modules
        from module_slicer import extract_text_from_pdf
        print_check("module_slicer imports successfully", True)
        
        from module_chunker import ClauseChunker
        print_check("module_chunker imports successfully", True)
        
        from module_ai import LLMExtractor, MockExtractor
        print_check("module_ai imports successfully", True)
        
        # Try importing app (without running it)
        import app as main_app
        print_check("app.py imports successfully", True)
        
        return True
    except Exception as e:
        print_check(f"Import failed: {str(e)}", False)
        return False

def main():
    print_header("DERIV REGULATORY RADAR - PRE-DEPLOYMENT TEST")
    print("\nRunning comprehensive system check...\n")
    
    results = {
        'dependencies': check_dependencies(),
        'structure': check_project_structure(),
        'env': check_env_file(),
        'git': check_git_setup(),
        'imports': run_import_test()
    }
    
    # Only test API keys if .env is configured
    if results['env']:
        try:
            check_api_keys()
        except Exception as e:
            print(f"\n⚠️  Could not test API keys: {e}")
    
    # Summary
    print_header("SUMMARY")
    
    all_passed = all(results.values())
    
    for check, passed in results.items():
        status = "PASSED" if passed else "FAILED"
        symbol = "✓" if passed else "✗"
        color = "\033[92m" if passed else "\033[91m"
        reset = "\033[0m"
        print(f"{color}{symbol} {check.upper()}: {status}{reset}")
    
    print("\n" + "="*70)
    
    if all_passed:
        print("\n✅ ALL CHECKS PASSED!")
        print("\nYou're ready to deploy! Next steps:")
        print("1. Run: python app.py (test locally)")
        print("2. Follow DEPLOYMENT.md for going live")
        return 0
    else:
        print("\n❌ SOME CHECKS FAILED")
        print("\nFix the issues above before deploying.")
        print("See README.md for detailed instructions.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
