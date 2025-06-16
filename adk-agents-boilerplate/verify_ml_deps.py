#!/usr/bin/env python3
"""Verify all ML dependencies are properly installed."""

import sys

def check_import(module_name, display_name=None):
    """Check if a module can be imported."""
    if display_name is None:
        display_name = module_name
    try:
        __import__(module_name)
        print(f"✅ {display_name}")
        return True
    except ImportError as e:
        print(f"❌ {display_name}: {e}")
        return False

print("Checking ML Dependencies...\n")

# Core ML
print("=== Core ML Libraries ===")
check_import("torch", "PyTorch")
check_import("transformers", "Transformers")
check_import("sentence_transformers", "Sentence Transformers")
check_import("sklearn", "Scikit-learn")
check_import("spacy", "spaCy")

# NLP
print("\n=== NLP Libraries ===")
check_import("nltk", "NLTK")
check_import("textblob", "TextBlob")
check_import("vaderSentiment", "VADER Sentiment")

# Vector DBs
print("\n=== Vector Databases ===")
check_import("chromadb", "ChromaDB")
check_import("faiss", "FAISS")

# Audio/Visual
print("\n=== Audio/Visual Processing ===")
check_import("librosa", "Librosa")
check_import("soundfile", "SoundFile")
check_import("imageio", "ImageIO")
check_import("cv2", "OpenCV")
check_import("PIL", "Pillow")
check_import("matplotlib", "Matplotlib")
check_import("plotly", "Plotly")

# Test model loading
print("\n=== Model Loading Tests ===")
try:
    import spacy
    nlp = spacy.load("en_core_web_sm")
    print("✅ Spacy model loaded")
except:
    print("❌ Spacy model not loaded")

try:
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    print("✅ Sentence transformer model loaded")
except:
    print("❌ Sentence transformer model failed")

try:
    import nltk
    nltk.data.find('tokenizers/punkt')
    print("✅ NLTK data found")
except:
    print("❌ NLTK data not found")

print("\n✅ Verification complete!")