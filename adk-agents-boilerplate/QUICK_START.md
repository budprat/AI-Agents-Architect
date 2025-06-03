# 🚀 Quick Start Guide - Data Analysis Agent with Google ADK

## ✨ **1-Minute Setup**

```bash
# 1. Navigate to project
cd /home/user/adk/adk-agents-boilerplate

# 2. Create environment
python -m venv agent_env && source agent_env/bin/activate

# 3. Install dependencies
pip install pandas numpy python-dotenv fastapi uvicorn

# 4. Test the agent
python run_agent_simple.py --mode test
```

## 🎯 **Instant Demo**

### Test Mode (Immediate Results)
```bash
python run_agent_simple.py --mode test
```
**Output**: Complete financial analysis with trends, correlations, and insights

### Server Mode (HTTP API)
```bash
# Start server
python run_agent_simple.py --mode server

# Test via HTTP (in another terminal)
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Analyze sales performance",
    "context": {
      "data": [
        {"month": "Q1", "sales": 100000},
        {"month": "Q2", "sales": 120000},
        {"month": "Q3", "sales": 140000}
      ]
    }
  }'
```

### Console Mode (Interactive)
```bash
python run_agent_simple.py --mode console
# Follow prompts to enter data and analysis requests
```

## 📊 **What You Get**

### ✅ **Immediate Capabilities**
- **Statistical Analysis**: Mean, median, correlations, distributions
- **Trend Detection**: Growth patterns, forecasting, linear regression
- **Data Quality**: Completeness, missing values, duplicates  
- **Outlier Detection**: Anomaly identification using Z-scores
- **Business Insights**: Contextual recommendations and next steps

### 📈 **Analysis Types Supported**
- **Descriptive**: Summary statistics and data overview
- **Statistical**: Correlations and significance testing
- **Predictive**: Trend analysis and forecasting
- **Exploratory**: Pattern discovery and data exploration

### 🔧 **Data Formats Supported**
- JSON objects and arrays
- CSV data (as strings)
- Python lists and dictionaries  
- Any pandas-compatible format

## 🚀 **Production Setup (Google ADK)**

### Step 1: Google Cloud Configuration
```bash
# Install Google Cloud CLI
curl https://sdk.cloud.google.com | bash

# Initialize and authenticate
gcloud init
gcloud auth application-default login

# Enable required APIs
gcloud services enable aiplatform.googleapis.com
```

### Step 2: Create Service Account
```bash
gcloud iam service-accounts create adk-data-analysis
gcloud iam service-accounts keys create ~/adk-service-account.json \
  --iam-account=adk-data-analysis@YOUR_PROJECT_ID.iam.gserviceaccount.com
```

### Step 3: Install Google ADK
```bash
pip install google-adk a2a-sdk
```

### Step 4: Configure Environment
```bash
# Create .env file
cat > .env << 'EOF'
GOOGLE_APPLICATION_CREDENTIALS="/path/to/adk-service-account.json"
GOOGLE_CLOUD_PROJECT="your-project-id"
GOOGLE_ADK_API_KEY="your-adk-api-key"
A2A_SERVER_HOST="0.0.0.0"
A2A_SERVER_PORT="8000"
EOF
```

### Step 5: Run with Full ADK
```bash
# Using the original ADK framework
python scripts/run_agent.py data_analysis

# Using A2A protocol
python scripts/run_a2a_agent.py data_analysis
```

## 🧪 **Test Scenarios**

### Business Analytics
```json
{
  "message": "Analyze quarterly business performance",
  "context": {
    "data": [
      {"quarter": "Q1", "revenue": 250000, "expenses": 180000, "customers": 1200},
      {"quarter": "Q2", "revenue": 280000, "expenses": 190000, "customers": 1350}, 
      {"quarter": "Q3", "revenue": 320000, "expenses": 200000, "customers": 1500}
    ]
  }
}
```

### Customer Segmentation  
```json
{
  "message": "Perform customer segmentation analysis",
  "context": {
    "data": [
      {"age": 25, "income": 50000, "purchases": 5, "satisfaction": 4.2},
      {"age": 35, "income": 75000, "purchases": 12, "satisfaction": 4.5},
      {"age": 45, "income": 95000, "purchases": 18, "satisfaction": 4.8}
    ]
  }
}
```

### A/B Testing
```json
{
  "message": "Evaluate A/B test statistical significance",
  "context": {
    "data": [
      {"variant": "Control", "conversions": 142, "visitors": 1000, "revenue": 14200},
      {"variant": "Test_A", "conversions": 165, "visitors": 1000, "revenue": 16500}
    ]
  }
}
```

## 📁 **File Structure**

```
/home/user/adk/adk-agents-boilerplate/
├── run_agent_simple.py          # ⭐ Simple agent (works immediately)
├── setup_google_adk.py          # 🔧 Automated ADK setup
├── scripts/
│   ├── run_agent.py             # 🏭 Full ADK integration
│   └── run_a2a_agent.py         # 🤝 A2A protocol support
├── agents/data_analysis/        # 📊 Core agent implementation
├── docs/
│   ├── HOW_TO_RUN_AGENT.md      # 📖 Complete setup guide
│   ├── GOOGLE_ADK_SETUP.md      # ☁️  Google Cloud setup
│   ├── TESTING_GUIDE.md         # 🧪 Testing documentation
│   └── DSPY_INTEGRATION_PLAN.md # 🧠 AI optimization plan
└── examples/                    # 💡 Usage examples
```

## 🎯 **Choose Your Path**

### 🚀 **Quick Demo** (5 minutes)
```bash
python run_agent_simple.py --mode test
```
Perfect for: Testing, development, proof of concept

### 🔧 **Development Setup** (15 minutes)  
```bash
python run_agent_simple.py --mode server
```
Perfect for: Local development, API integration, prototyping

### 🏭 **Production Setup** (30 minutes)
```bash
python setup_google_adk.py
python scripts/run_agent.py data_analysis
```
Perfect for: Production deployment, enterprise integration, scaling

## 📊 **Expected Results**

### Test Mode Output Example:
```
📊 Data Analysis Results (predictive analysis)

📋 Dataset Overview:
  Rows: 3, Columns: 3
  Analysis Type: predictive

📈 Summary Statistics:
  revenue:
    Mean: 120000.00
    Median: 120000.00
    Std Dev: 20000.00
    Range: [100000.00, 140000.00]

🔗 Strong Correlations Found:
  revenue ↔ expenses: 0.982

📈 Trends Detected:
  revenue: increasing trend
    Next estimate: 160000.00

💡 Key Insights:
  • Strong relationships found between variables
  • Clear directional trends identified

📋 Recommendations:
  • Monitor key metrics for trend changes
  • Consider deeper analysis with additional context
```

## 🛠️ **Troubleshooting**

### Issue: Import Error
```bash
# Solution: Install dependencies
pip install pandas numpy python-dotenv
```

### Issue: Port in Use
```bash
# Solution: Use different port
python run_agent_simple.py --mode server --port 8001
```

### Issue: Permission Denied
```bash
# Solution: Use port > 1024
python run_agent_simple.py --mode server --port 8080
```

## 📞 **Support**

- 📖 **Complete Guide**: `docs/HOW_TO_RUN_AGENT.md`
- 🧪 **Testing Info**: `docs/TESTING_GUIDE.md`  
- ☁️ **Google Setup**: `docs/GOOGLE_ADK_SETUP.md`
- 🧠 **AI Features**: `docs/DSPY_INTEGRATION_PLAN.md`

## 🎉 **Success!**

You now have a fully functional Data Analysis agent that can:

✅ **Analyze any dataset** with statistical rigor  
✅ **Detect trends and patterns** automatically  
✅ **Provide business insights** and recommendations  
✅ **Handle multiple data formats** seamlessly  
✅ **Scale from prototype to production** easily  

**Choose your setup method and start analyzing data in minutes!**