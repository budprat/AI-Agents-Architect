#!/usr/bin/env python3
"""Test ML imports for Master Architect"""

import sys
import os
sys.path.insert(0, os.path.abspath('.'))

print("Testing ML imports for Master Architect...")

# Test 1: Basic ML imports
print("\n1. Testing basic ML imports...")
try:
    import torch
    print(f"  ✓ PyTorch {torch.__version__}")
except Exception as e:
    print(f"  ✗ PyTorch: {e}")

try:
    import transformers
    print(f"  ✓ Transformers {transformers.__version__}")
except Exception as e:
    print(f"  ✗ Transformers: {e}")

try:
    import sentence_transformers
    print(f"  ✓ Sentence Transformers {sentence_transformers.__version__}")
except Exception as e:
    print(f"  ✗ Sentence Transformers: {e}")

# Test 2: NLP libraries
print("\n2. Testing NLP libraries...")
try:
    import nltk
    print(f"  ✓ NLTK {nltk.__version__}")
except Exception as e:
    print(f"  ✗ NLTK: {e}")

try:
    import textblob
    print(f"  ✓ TextBlob {textblob.__version__}")
except Exception as e:
    print(f"  ✗ TextBlob: {e}")

try:
    import spacy
    print(f"  ✓ spaCy {spacy.__version__}")
except Exception as e:
    print(f"  ✗ spaCy: {e}")

# Test 3: Vector DBs
print("\n3. Testing vector databases...")
try:
    import chromadb
    print(f"  ✓ ChromaDB {chromadb.__version__}")
except Exception as e:
    print(f"  ✗ ChromaDB: {e}")

try:
    import faiss
    print(f"  ✓ FAISS")
except Exception as e:
    print(f"  ✗ FAISS: {e}")

# Test 4: Master Architect specific imports
print("\n4. Testing Master Architect imports...")
try:
    from agents.master_architect.tools.bias_detector import BiasDetector
    print("  ✓ BiasDetector imported")
except Exception as e:
    print(f"  ✗ BiasDetector: {e}")

try:
    from agents.master_architect.modules.specialized.emotional_intelligence_module import EmotionalIntelligenceModule
    print("  ✓ EmotionalIntelligenceModule imported")
except Exception as e:
    print(f"  ✗ EmotionalIntelligenceModule: {e}")

# Test 5: Model loading
print("\n5. Testing model loading...")
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    print("  ✓ Spacy model loaded")
except Exception as e:
    print(f"  ✗ Spacy model: {e}")

print("\n✅ ML import test complete!")