#!/usr/bin/env python3
"""
Quick diagnostic to check your .env file
"""

import os
from pathlib import Path

print("="*70)
print("  ENV FILE DIAGNOSTIC")
print("="*70)

# Check if .env exists
env_file = Path('.env')
if not env_file.exists():
    print("❌ .env file not found in current directory")
    print(f"   Current directory: {os.getcwd()}")
    print("\n💡 Make sure you're running this from the project root folder")
    exit(1)

print(f"✓ .env file found at: {env_file.absolute()}")

# Read and parse .env
print("\n" + "="*70)
print("  CHECKING API KEYS IN .ENV FILE")
print("="*70)

with open('.env', 'r') as f:
    lines = f.readlines()

keys_found = {
    'GEMINI_API_KEY_1': False,
    'GEMINI_API_KEY_2': False,
    'MISTRAL_API_KEY_1': False,
    'MISTRAL_API_KEY_2': False,
    'OPENROUTER_API_KEY': False
}

for line in lines:
    line = line.strip()
    if line and not line.startswith('#'):
        if '=' in line:
            key = line.split('=')[0].strip()
            value = line.split('=')[1].strip()
            
            if key in keys_found:
                # Check if it's a real key or placeholder
                if value and not value.startswith('your_') and value != 'your_openrouter_key_here':
                    keys_found[key] = True
                    print(f"✓ {key}: Configured")
                else:
                    print(f"⚠️  {key}: Placeholder value detected")

# Summary
print("\n" + "="*70)
print("  SUMMARY")
print("="*70)

gemini_ok = keys_found['GEMINI_API_KEY_1'] or keys_found['GEMINI_API_KEY_2']
mistral_ok = keys_found['MISTRAL_API_KEY_1'] or keys_found['MISTRAL_API_KEY_2']

if gemini_ok and mistral_ok:
    print("✅ Your API keys are configured correctly!")
    print("\nYou can now run: python start.py")
elif gemini_ok:
    print("✅ Gemini keys configured (rule extraction will work)")
    print("⚠️  Mistral keys missing (ad image checks won't work)")
    print("\n💡 You can still test the app with Gemini only")
else:
    print("❌ No API keys configured")
    print("\n📝 TO FIX:")
    print("1. Open .env file in a text editor")
    print("2. Replace placeholder values with your actual API keys")
    print("3. Save the file")
    print("4. Run this diagnostic again")

print("\n" + "="*70)
