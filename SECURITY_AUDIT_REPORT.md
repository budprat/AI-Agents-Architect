# Security Audit Report - Exposed Secrets and API Keys

**Date:** 2025-11-04
**Auditor:** AI Security Analysis
**Repository:** ai-architect/adk-agents-boilerplate

---

## Executive Summary

**CRITICAL SECURITY ISSUE DETECTED**

A comprehensive security audit has identified **8 exposed API keys and credentials** in the codebase that require immediate action. This includes real production API keys from Google, OpenAI, and Langfuse that are currently hardcoded in test files and potentially committed to version control.

### Severity Breakdown
- **HIGH SEVERITY:** 8 real API keys exposed (Google, OpenAI, Langfuse)
- **MEDIUM SEVERITY:** 1 test credential in production code
- **LOW SEVERITY:** Multiple safe template files (no action needed)

---

## 🚨 CRITICAL FINDINGS - IMMEDIATE ACTION REQUIRED

### 1. Google API Key - Exposed in 4 Files

**Key Value:** `AIzaSyBf8_a8MozYPOuJM6jyPbq3W10tiuHjDSE`
**Service:** Google Generative AI API
**Severity:** 🔴 HIGH

**Files Affected:**
1. `adk-agents-boilerplate/test_gemini_api_key.py:11`
2. `adk-agents-boilerplate/interactive_test.py:10`
3. `adk-agents-boilerplate/test_real_gemini_responses.py:12`
4. `adk-agents-boilerplate/quick_test_gemini.py:11`

**Exposure Pattern:**
```python
os.environ["GOOGLE_API_KEY"] = "AIzaSyBf8_a8MozYPOuJM6jyPbq3W10tiuHjDSE"
```

**Immediate Actions:**
1. ✅ **REVOKE this key from Google Cloud Console immediately**
2. ✅ Generate a new Google API key
3. ✅ Remove hardcoded values from all 4 files
4. ✅ Update code to read from environment variables: `os.getenv("GOOGLE_API_KEY")`

---

### 2. OpenAI API Key (Legacy Format)

**Key Value:** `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`
**Service:** OpenAI API
**Severity:** 🔴 HIGH

**File:** `adk-agents-boilerplate/test_new_openai_key.py:12`

**Exposure Pattern:**
```python
api_key = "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"
client = AsyncOpenAI(api_key=api_key)
```

**Immediate Actions:**
1. ✅ **REVOKE this key from OpenAI dashboard**
2. ✅ Generate a new OpenAI API key
3. ✅ Update code to use environment variables

---

### 3. OpenAI API Key (Project Format)

**Key Value:** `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`
**Service:** OpenAI API (Project Key)
**Severity:** 🔴 HIGH

**File:** `adk-agents-boilerplate/test_openai_functionality.py:15`

**Exposure Pattern:**
```python
os.environ["OPENAI_API_KEY"] = "sk-proj-bbsCyVPJ..."
```

**Immediate Actions:**
1. ✅ **REVOKE this key from OpenAI dashboard**
2. ✅ Generate a new OpenAI project API key
3. ✅ Update code to use environment variables

---

### 4. Langfuse Public & Secret Keys

**Public Key:** `pk-lf-d0ef9fb1-346e-44f3-af48-c99a1cbab9d2`
**Secret Key:** `sk-lf-908f48da-2a72-4602-bf6a-1d00b0704752`
**Service:** Langfuse API
**Severity:** 🔴 HIGH

**File:** `adk-agents-boilerplate/test_langfuse.py:13-14`

**Exposure Pattern:**
```python
client = Langfuse(
    public_key="pk-lf-d0ef9fb1-346e-44f3-af48-c99a1cbab9d2",
    secret_key="sk-lf-908f48da-2a72-4602-bf6a-1d00b0704752"
)
```

**Immediate Actions:**
1. ✅ **REVOKE both keys from Langfuse dashboard**
2. ✅ Generate new Langfuse key pair
3. ✅ Update code to use environment variables

---

## 🟡 MEDIUM SEVERITY FINDINGS

### 5. Hardcoded OAuth Test Credentials in Production Code

**File:** `adk-agents-boilerplate/common/auth_handler.py:217`
**Severity:** 🟡 MEDIUM

**Exposure:**
```python
if client_id == "test_client" and client_secret == "test_secret":
    token = auth_handler.create_jwt_token(...)
```

**Issue:** Test credentials hardcoded in production authentication code. While these are test values, they should not exist in production code paths.

**Recommendation:**
- Move test credentials to environment variables or test-only configuration
- Use dependency injection for test scenarios
- Ensure test code paths are not included in production builds

---

## ✅ SAFE FINDINGS (No Action Required)

### Template Files with Placeholder Values
- `.env.example` files (contain only placeholder examples)
- `.env.adk.template` (contains only placeholders)
- Test files with dummy keys like `"test_key_dummy_for_testing"`

These are intentionally dummy values and are safe.

---

## 📋 COMPLETE FINDINGS TABLE

| File | Line | Secret Type | Severity | Action Required |
|------|------|-------------|----------|-----------------|
| test_gemini_api_key.py | 11 | Google API Key | 🔴 HIGH | REVOKE + MOVE TO .ENV |
| interactive_test.py | 10 | Google API Key | 🔴 HIGH | REVOKE + MOVE TO .ENV |
| test_real_gemini_responses.py | 12 | Google API Key | 🔴 HIGH | REVOKE + MOVE TO .ENV |
| quick_test_gemini.py | 11 | Google API Key | 🔴 HIGH | REVOKE + MOVE TO .ENV |
| test_new_openai_key.py | 12 | OpenAI API Key (Legacy) | 🔴 HIGH | REVOKE + MOVE TO .ENV |
| test_openai_functionality.py | 15 | OpenAI API Key (Project) | 🔴 HIGH | REVOKE + MOVE TO .ENV |
| test_langfuse.py | 13 | Langfuse Public Key | 🔴 HIGH | REVOKE + MOVE TO .ENV |
| test_langfuse.py | 14 | Langfuse Secret Key | 🔴 HIGH | REVOKE + MOVE TO .ENV |
| auth_handler.py | 217 | OAuth Test Secret | 🟡 MEDIUM | MOVE TO TEST CONFIG |

---

## 🔧 REMEDIATION STEPS

### Step 1: Revoke All Compromised Keys (DO THIS FIRST)

#### Google API Key
1. Go to [Google Cloud Console → Credentials](https://console.cloud.google.com/apis/credentials)
2. Find and delete key: `AIzaSyBf8_a8MozYPOuJM6jyPbq3W10tiuHjDSE`
3. Create a new API key for Generative AI
4. Add API restrictions (limit to Generative AI API only)

#### OpenAI API Keys
1. Go to [OpenAI Dashboard → API Keys](https://platform.openai.com/api-keys)
2. Delete both compromised keys:
   - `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`
   - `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`
3. Create a new API key

#### Langfuse Credentials
1. Go to Langfuse Dashboard → Settings → API Keys
2. Delete the compromised key pair
3. Create a new public/secret key pair

---

### Step 2: Set Up Environment Variables

Create/Update `.env` file in project root:

```bash
# Google API Configuration
GOOGLE_API_KEY=your_new_google_api_key_here

# OpenAI API Configuration
OPENAI_API_KEY=your_new_openai_api_key_here

# Langfuse Configuration
LANGFUSE_PUBLIC_KEY=your_new_langfuse_public_key_here
LANGFUSE_SECRET_KEY=your_new_langfuse_secret_key_here

# OAuth Test Configuration (for development/testing only)
TEST_CLIENT_ID=your_test_client_id
TEST_CLIENT_SECRET=your_test_client_secret
```

---

### Step 3: Update Code to Use Environment Variables

#### For Google API Key (4 files)
**Current (INSECURE):**
```python
os.environ["GOOGLE_API_KEY"] = "AIzaSyBf8_a8MozYPOuJM6jyPbq3W10tiuHjDSE"
```

**Updated (SECURE):**
```python
# Remove the hardcoded line entirely
# The code should use os.getenv() to read from environment
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("GOOGLE_API_KEY environment variable is not set")
```

#### For OpenAI API Keys (2 files)
**Current (INSECURE):**
```python
api_key = "sk-80ySCuBwMCN3..."
client = AsyncOpenAI(api_key=api_key)
```

**Updated (SECURE):**
```python
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY environment variable is not set")
client = AsyncOpenAI(api_key=api_key)
```

#### For Langfuse (1 file)
**Current (INSECURE):**
```python
client = Langfuse(
    public_key="pk-lf-d0ef9fb1-346e-44f3-af48-c99a1cbab9d2",
    secret_key="sk-lf-908f48da-2a72-4602-bf6a-1d00b0704752"
)
```

**Updated (SECURE):**
```python
import os

public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
secret_key = os.getenv("LANGFUSE_SECRET_KEY")

if not public_key or not secret_key:
    raise ValueError("LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY must be set")

client = Langfuse(
    public_key=public_key,
    secret_key=secret_key
)
```

---

### Step 4: Update .gitignore

Ensure `.gitignore` includes:
```gitignore
# Environment variables
.env
.env.local
.env.*.local
.env.production

# Secrets
*.pem
*.key
*.p12
credentials.json
service-account.json
client_secret*.json

# API Keys
*api_key*
*apikey*
*.secrets
```

---

### Step 5: Clean Git History (CRITICAL)

If these secrets were committed to git, they exist in history and must be removed:

```bash
# Option 1: Using git-filter-repo (recommended)
pip install git-filter-repo
git filter-repo --replace-text secrets.txt

# Create secrets.txt with:
# AIzaSyBf8_a8MozYPOuJM6jyPbq3W10tiuHjDSE==>REDACTED_GOOGLE_KEY
# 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==>REDACTED_OPENAI_KEY
# sk-proj-bbsCyVPJ...==>REDACTED_OPENAI_KEY
# pk-lf-d0ef9fb1-346e-44f3-af48-c99a1cbab9d2==>REDACTED_LANGFUSE_PUBLIC
# sk-lf-908f48da-2a72-4602-bf6a-1d00b0704752==>REDACTED_LANGFUSE_SECRET

# Option 2: Using BFG Repo-Cleaner
# Download from https://rtyley.github.io/bfg-repo-cleaner/
java -jar bfg.jar --replace-text secrets.txt

# After cleaning, force push
git push origin --force --all
git push origin --force --tags
```

**⚠️ WARNING:** Force pushing will rewrite git history. Coordinate with all team members.

---

## 🛡️ PREVENTIVE MEASURES

### 1. Install Pre-commit Hooks for Secret Detection

```bash
pip install detect-secrets pre-commit

# Initialize detect-secrets
detect-secrets scan > .secrets.baseline

# Add to .pre-commit-config.yaml
cat << EOF > .pre-commit-config.yaml
repos:
  - repo: https://github.com/Yelp/detect-secrets
    rev: v1.4.0
    hooks:
      - id: detect-secrets
        args: ['--baseline', '.secrets.baseline']
        exclude: package.lock.json
EOF

# Install the hooks
pre-commit install
```

### 2. Use Secret Scanning Tools in CI/CD

Add to GitHub Actions or similar:
```yaml
- name: Secret Scanning
  uses: trufflesecurity/trufflehog@main
  with:
    path: ./
    base: main
    head: HEAD
```

### 3. Implement Secret Management Service

Consider using:
- **AWS Secrets Manager**
- **Google Cloud Secret Manager**
- **Azure Key Vault**
- **HashiCorp Vault**
- **Doppler**
- **1Password Secrets Automation**

### 4. Developer Training

- Never commit credentials or API keys
- Always use environment variables or secret managers
- Use `.env.example` as templates with placeholder values
- Review code before committing
- Run secret scanners locally before pushing

### 5. Code Review Checklist

Add to PR template:
- [ ] No hardcoded credentials or API keys
- [ ] All secrets use environment variables
- [ ] `.env` files are in `.gitignore`
- [ ] Secret scanning tools passed

---

## 📊 AUDIT STATISTICS

- **Total Files Scanned:** 460+ Python files
- **Total Secrets Found:** 8 high-severity + 1 medium-severity
- **Services Affected:** Google Cloud, OpenAI, Langfuse
- **Files Requiring Changes:** 8 files
- **Estimated Remediation Time:** 2-4 hours

---

## ✅ VERIFICATION CHECKLIST

After completing remediation:

- [ ] All compromised API keys revoked
- [ ] New API keys generated and tested
- [ ] All hardcoded secrets removed from code
- [ ] `.env` file created with new keys
- [ ] `.env` added to `.gitignore`
- [ ] All affected files updated to use `os.getenv()`
- [ ] Code tested with new environment variables
- [ ] Git history cleaned (if secrets were committed)
- [ ] Pre-commit hooks installed for future prevention
- [ ] Team notified of new key management process
- [ ] Documentation updated with environment variable requirements

---

## 📞 SUPPORT

If you need assistance with:
- Revoking and regenerating API keys
- Cleaning git history
- Setting up secret management
- Implementing pre-commit hooks

Contact the security team or DevOps lead immediately.

---

**Report Generated:** 2025-11-04
**Audit Tool:** AI Security Scanner
**Next Review:** Recommend monthly security audits

---

## APPENDIX: Environment Variable Best Practices

### Loading Environment Variables

Use `python-dotenv` to load `.env` files:

```python
from dotenv import load_dotenv
import os

# Load .env file
load_dotenv()

# Access variables
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("Required environment variable GOOGLE_API_KEY is not set")
```

### Creating .env.example Template

```bash
# .env.example - Template for environment variables
# Copy this file to .env and fill in your actual values

# Google API Configuration
GOOGLE_API_KEY=your_google_api_key_here

# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Langfuse Configuration
LANGFUSE_PUBLIC_KEY=your_langfuse_public_key_here
LANGFUSE_SECRET_KEY=your_langfuse_secret_key_here

# Development/Test Configuration
TEST_CLIENT_ID=your_test_client_id
TEST_CLIENT_SECRET=your_test_client_secret
```

### Local Development Setup

For new developers:
```bash
# 1. Clone repository
git clone <repo-url>

# 2. Copy environment template
cp .env.example .env

# 3. Edit .env with your actual keys
nano .env

# 4. Install dependencies
pip install -r requirements.txt

# 5. Verify environment
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('API Key loaded:', bool(os.getenv('GOOGLE_API_KEY')))"
```

---

**END OF SECURITY AUDIT REPORT**
