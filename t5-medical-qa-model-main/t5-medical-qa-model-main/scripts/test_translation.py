#!/usr/bin/env python3
"""
Test translation service directly
"""

import sys
sys.path.insert(0, '/Users/akashmaurya/Projects/t5-project')

from src.api.services.translator import translate_text

# Test 1: Cache hit (lowercase)
print("Test 1: Cache hit with lowercase 'i have fever'")
result = translate_text("i have fever", "en", "hi")
print(f"Result: {result}")
print()

# Test 2: Cache hit (uppercase)
print("Test 2: Cache hit with uppercase 'I have fever'")
result = translate_text("I have fever", "en", "hi")
print(f"Result: {result}")
print()

# Test 3: Model translation (new phrase)
print("Test 3: Model translation 'My head hurts badly'")
result = translate_text("My head hurts badly", "en", "hi")
print(f"Result: {result}")
print()

# Test 4: Hindi to English (cache hit)
print("Test 4: Hindi to English cache hit")
result = translate_text("मुझे बुखार है", "hi", "en")
print(f"Result: {result}")
