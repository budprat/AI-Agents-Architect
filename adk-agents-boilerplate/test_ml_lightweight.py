#!/usr/bin/env python3
"""Lightweight ML test"""

import sys

# Test individual imports
modules = [
    ('nltk', 'NLTK'),
    ('textblob', 'TextBlob'),
    ('chromadb', 'ChromaDB'),
    ('faiss', 'FAISS'),
    ('librosa', 'Librosa'),
    ('plotly', 'Plotly')
]

print("Testing ML module imports...")
for module, name in modules:
    try:
        __import__(module)
        print(f"✓ {name}")
    except ImportError as e:
        print(f"✗ {name}: {e}")
    except Exception as e:
        print(f"✗ {name}: Unexpected error - {e}")

print("\nTest complete!")