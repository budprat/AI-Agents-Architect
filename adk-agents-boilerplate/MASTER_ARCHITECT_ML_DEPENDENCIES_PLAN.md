# Master Architect V2.0 - Complete ML Dependencies Installation Plan

## 🎯 Overview
This document provides a comprehensive plan to install all Machine Learning dependencies required for the Master Architect V2.0 to function properly.

## 📋 Complete ML Dependencies List

### 1. Core ML Frameworks ✅ (Already Installed)
- **torch** (2.2.0+cu121) - PyTorch deep learning framework
- **transformers** (4.52.4) - Hugging Face transformers
- **sentence-transformers** (4.1.0) - Sentence embeddings
- **scikit-learn** (1.4.2) - Machine learning library
- **spacy** (3.7.4) - NLP library

### 2. Missing Core Dependencies ❌
```bash
# Natural Language Processing
nltk>=3.8                    # Natural Language Toolkit
textblob>=0.17.1            # Text processing library
vaderSentiment>=3.3.2       # Sentiment analysis

# Vector Databases & Search
chromadb>=0.4.0             # Vector database
faiss-cpu>=1.7.4            # Facebook AI Similarity Search

# Audio Processing
librosa>=0.10.0             # Audio analysis
soundfile>=0.12.0           # Audio file I/O

# Image/Video Processing
imageio>=2.31.0             # Image I/O library
matplotlib>=3.7.0           # Plotting library
plotly>=5.15.0              # Interactive visualizations

# Bias Detection (Optional)
aif360                      # AI Fairness 360 (IBM)
```

### 3. Model Downloads Required 🤖

#### a) Spacy Language Models
```bash
# English language model for NLP
python -m spacy download en_core_web_sm
python -m spacy download en_core_web_md  # Medium model (recommended)
# python -m spacy download en_core_web_lg  # Large model (optional)
```

#### b) NLTK Data
```bash
# Download required NLTK datasets
python -c "
import nltk
nltk.download('punkt')
nltk.download('vader_lexicon')
nltk.download('stopwords')
nltk.download('wordnet')
nltk.download('averaged_perceptron_tagger')
"
```

#### c) Sentence Transformer Models
```bash
# Pre-download the model to avoid runtime downloads
python -c "
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
print('Model downloaded successfully!')
"
```

## 🚀 Installation Script

### Step 1: Install Missing Python Packages
```bash
# Create a requirements file for missing ML dependencies
cat > ml_requirements.txt << EOF
nltk>=3.8
textblob>=0.17.1
vaderSentiment>=3.3.2
chromadb>=0.4.0
faiss-cpu>=1.7.4
librosa>=0.10.0
soundfile>=0.12.0
imageio>=2.31.0
matplotlib>=3.7.0
plotly>=5.15.0
accelerate>=0.25.0
EOF

# Install all at once
pip install -r ml_requirements.txt
```

### Step 2: Install Optional Dependencies
```bash
# For bias detection (optional, heavy dependency)
# pip install aif360

# For audio processing on Linux
# sudo apt-get install libsndfile1 ffmpeg

# For image processing optimizations
# pip install imageio-ffmpeg
```

### Step 3: Download Language Models and Data
```bash
# Create a Python script to download all models
cat > download_ml_models.py << 'EOF'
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
EOF

python download_ml_models.py
```

## 🔧 Configuration & Environment Variables

### 1. Set Environment Variables
```bash
# Add to .env or export
export TRANSFORMERS_CACHE="$HOME/.cache/huggingface"
export SENTENCE_TRANSFORMERS_HOME="$HOME/.cache/sentence-transformers"
export NLTK_DATA="$HOME/nltk_data"
export SPACY_DATA="$HOME/.spacy"
```

### 2. GPU Configuration (if available)
```bash
# Check CUDA availability
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"

# For CPU-only environments
export CUDA_VISIBLE_DEVICES=""
```

## 🧪 Verification Script

```bash
# Create verification script
cat > verify_ml_deps.py << 'EOF'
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
EOF

python verify_ml_deps.py
```

## 🐳 Docker Alternative

For a clean installation, use this Dockerfile:

```dockerfile
FROM python:3.10-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    libsndfile1 \
    ffmpeg \
    git \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements-master-architect.txt .
RUN pip install --no-cache-dir -r requirements-master-architect.txt

# Download models
RUN python -m spacy download en_core_web_sm && \
    python -m nltk.downloader punkt vader_lexicon stopwords wordnet && \
    python -m textblob.download_corpora && \
    python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"

COPY . .

CMD ["streamlit", "run", "test_master_architect_chat.py"]
```

## 📝 Troubleshooting

### Common Issues:

1. **Memory Issues**
   ```bash
   # Reduce batch size in code
   export TOKENIZERS_PARALLELISM=false
   ```

2. **Model Download Failures**
   ```bash
   # Use offline mode after first download
   export TRANSFORMERS_OFFLINE=1
   ```

3. **CUDA/GPU Issues**
   ```bash
   # Force CPU usage
   export CUDA_VISIBLE_DEVICES=""
   ```

4. **Permission Issues**
   ```bash
   # Use user install
   pip install --user <package>
   ```

## ✅ Final Checklist

- [ ] Install all Python packages from ml_requirements.txt
- [ ] Download Spacy language models
- [ ] Download NLTK datasets
- [ ] Pre-cache sentence transformer models
- [ ] Download TextBlob corpora
- [ ] Set environment variables
- [ ] Run verification script
- [ ] Test with minimal chat app

## 🚦 Status After Installation

Once all steps are completed, the Master Architect V2.0 should have:
- ✅ All ML libraries installed
- ✅ All language models downloaded
- ✅ All datasets cached locally
- ✅ Ready for full functionality

This will enable:
- Bias detection in agent designs
- Multi-modal processing (images, audio)
- Advanced NLP capabilities
- Sentiment analysis
- Vector search and RAG
- Emotional intelligence modules