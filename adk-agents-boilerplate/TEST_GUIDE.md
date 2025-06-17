# Master Architect Testing Guide 🧪

## Quick Start Testing

### 1. Web Interface (Recommended)
Open in your browser:
```
http://localhost:8501
```

### 2. Command Line Quick Test
```bash
cd /home/ai-architect/adk-agents-boilerplate
python quick_test_gemini.py
```

### 3. Interactive Terminal Test
```bash
python interactive_test.py
```

## Test Scenarios

### Basic Agent Design Tests

1. **Customer Service Agent**
   ```
   Prompt: "Help me design a customer service agent for an e-commerce platform"
   
   Expected: Detailed 8-step workflow with:
   - Requirements analysis
   - E-commerce specific features
   - Tool recommendations
   - Architecture diagram
   - Implementation code
   ```

2. **Data Analysis Agent**
   ```
   Prompt: "Create a data analysis agent that can process CSV files and generate reports"
   
   Expected:
   - Data ingestion strategies
   - Analysis capabilities
   - Visualization options
   - Code examples with pandas
   ```

3. **Code Review Agent**
   ```
   Prompt: "Build a code review agent for Python projects"
   
   Expected:
   - AST parsing approach
   - Code quality metrics
   - Security scanning
   - Integration with Git
   ```

### Advanced Tests

1. **Multi-Agent System**
   ```
   Prompt: "Design a multi-agent system for supply chain management"
   
   Expected:
   - Agent communication protocols
   - Distributed architecture
   - Coordination strategies
   - Scalability considerations
   ```

2. **Real-time Processing**
   ```
   Prompt: "Create a real-time fraud detection agent for banking"
   
   Expected:
   - Stream processing architecture
   - ML model integration
   - Low-latency requirements
   - Alert mechanisms
   ```

3. **AI Integration**
   ```
   Prompt: "Build an agent that integrates multiple AI models for content creation"
   
   Expected:
   - Model orchestration
   - API integration patterns
   - Content pipeline design
   - Quality control measures
   ```

## Verification Checklist

### ✅ Response Quality
- [ ] Responses are 1000+ characters
- [ ] Follows 8-step workflow
- [ ] Includes specific technical details
- [ ] Provides code examples
- [ ] Suggests best practices

### ✅ Performance
- [ ] Response starts within 2-3 seconds
- [ ] Streaming works smoothly
- [ ] Memory stays under 150MB
- [ ] No timeouts or errors

### ✅ API Verification
- [ ] No "Demo Mode" text appears
- [ ] Responses are unique each time
- [ ] Content is contextually relevant
- [ ] Technical accuracy is high

## How to Verify It's Real Gemini

1. **Check Response Time**: Real API takes 5-10 seconds vs instant mock
2. **Look for Variety**: Each response should be unique
3. **Test Current Events**: Ask about "2024 technologies"
4. **Check Details**: Real responses have 4000+ characters

## Troubleshooting

### If you see "Demo Mode":
- API key is not set correctly
- Run: `export GOOGLE_API_KEY="AIzaSyBf8_a8MozYPOuJM6jyPbq3W10tiuHjDSE"`

### If you get errors:
- Check API key is valid
- Ensure internet connection
- Verify Streamlit is running

### If responses are short:
- Ask more specific questions
- Request "detailed implementation"
- Ask for "step by step guide"

## Sample Test Session

```
You: Help me design a recommendation engine agent

Master Architect: [Should provide 4000+ character response with:]
- User profiling strategies
- Collaborative filtering approach
- Content-based recommendations
- Hybrid model architecture
- Implementation with Python
- Testing strategies
- Deployment considerations
- Performance optimization
```

## Success Indicators

✅ Long, detailed responses (4000+ chars)
✅ Technical accuracy and depth
✅ Code examples included
✅ Follows Master Architect workflow
✅ No mock/demo indicators
✅ Response time 5-10 seconds
✅ Unique responses each time