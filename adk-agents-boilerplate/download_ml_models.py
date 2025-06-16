#!/usr/bin/env python3
"""Download all required ML models and data."""

import os
import sys

print("Downloading ML models and data...")

# 1. Spacy models
print("\n1. Downloading Spacy models...")
try:
    import spacy
    os.system("python -m spacy download en_core_web_sm")
    print("✓ Spacy models downloaded")
except Exception as e:
    print(f"✗ Error downloading Spacy models: {e}")

# 2. NLTK data
print("\n2. Downloading NLTK data...")
try:
    import nltk
    # Set NLTK data path
    nltk_data_dir = os.path.expanduser("~/nltk_data")
    os.makedirs(nltk_data_dir, exist_ok=True)
    nltk.data.path.append(nltk_data_dir)
    
    # Download required datasets
    datasets = ['punkt', 'vader_lexicon', 'stopwords', 'wordnet', 'averaged_perceptron_tagger']
    for dataset in datasets:
        try:
            nltk.download(dataset, quiet=True)
            print(f"  ✓ Downloaded {dataset}")
        except:
            print(f"  ✗ Failed to download {dataset}")
except Exception as e:
    print(f"✗ Error with NLTK: {e}")

# 3. Sentence Transformer models
print("\n3. Pre-loading Sentence Transformer models...")
try:
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    print("✓ Sentence transformer model cached")
except Exception as e:
    print(f"✗ Error loading sentence transformer: {e}")

# 4. TextBlob corpora
print("\n4. Downloading TextBlob corpora...")
try:
    import textblob
    os.system("python -m textblob.download_corpora")
    print("✓ TextBlob corpora downloaded")
except Exception as e:
    print(f"✗ Error with TextBlob: {e}")

print("\n✅ Model download complete!")