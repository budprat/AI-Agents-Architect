#!/bin/bash

# Comprehensive Agent Testing Script
# Tests all agents and generates error report

# Configuration
BASE_URL="http://localhost:8000"
USER_ID="test-user"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
REPORT_FILE="agent_test_report_${TIMESTAMP}.json"

# Initialize report
echo '{"test_timestamp": "'$(date -Iseconds)'", "results": {' > $REPORT_FILE

# Function to test an agent
test_agent() {
    local agent_name=$1
    local test_message=$2
    
    echo "Testing $agent_name agent..."
    echo "\"$agent_name\": {" >> $REPORT_FILE
    
    # Create session
    echo "  Creating session..."
    SESSION_RESPONSE=$(curl -s -X POST ${BASE_URL}/apps/${agent_name}/users/${USER_ID}/sessions \
        -H "Content-Type: application/json" \
        -d '{"session_id": "test-'${agent_name}'-'${TIMESTAMP}'"}' 2>&1)
    
    echo "  \"session_creation\": {" >> $REPORT_FILE
    echo "    \"response\": $(echo "$SESSION_RESPONSE" | jq -c . 2>/dev/null || echo "\"$SESSION_RESPONSE\"")" >> $REPORT_FILE
    
    # Check if session creation was successful
    if echo "$SESSION_RESPONSE" | grep -q '"id"'; then
        SESSION_ID=$(echo $SESSION_RESPONSE | grep -o '"id":"[^"]*' | grep -o '[^"]*$')
        echo "  , \"session_id\": \"$SESSION_ID\"" >> $REPORT_FILE
        echo "  , \"status\": \"success\"" >> $REPORT_FILE
        
        # Send test message
        echo "  Sending test message..."
        MESSAGE_RESPONSE=$(curl -s -X POST ${BASE_URL}/run \
            -H "Content-Type: application/json" \
            -d '{
                "appName": "'${agent_name}'",
                "userId": "'${USER_ID}'",
                "sessionId": "'${SESSION_ID}'",
                "newMessage": {
                    "role": "user",
                    "parts": [{"text": "'"$test_message"'"}]
                }
            }' 2>&1)
        
        echo "  }," >> $REPORT_FILE
        echo "  \"message_test\": {" >> $REPORT_FILE
        echo "    \"test_message\": \"$test_message\"," >> $REPORT_FILE
        echo "    \"response\": $(echo "$MESSAGE_RESPONSE" | jq -c . 2>/dev/null || echo "\"$MESSAGE_RESPONSE\"")" >> $REPORT_FILE
        
        # Check for errors in response
        if echo "$MESSAGE_RESPONSE" | grep -q '"error"'; then
            echo "  , \"status\": \"error\"" >> $REPORT_FILE
            echo "  , \"error\": $(echo "$MESSAGE_RESPONSE" | jq -r '.error' 2>/dev/null || echo "\"unknown\"")" >> $REPORT_FILE
        elif echo "$MESSAGE_RESPONSE" | grep -q '"detail"'; then
            echo "  , \"status\": \"error\"" >> $REPORT_FILE
            echo "  , \"error\": $(echo "$MESSAGE_RESPONSE" | jq -r '.detail' 2>/dev/null || echo "\"unknown\"")" >> $REPORT_FILE
        else
            echo "  , \"status\": \"success\"" >> $REPORT_FILE
            # Try to extract agent response
            AGENT_RESPONSE=$(echo "$MESSAGE_RESPONSE" | jq -r '.[-1].content.parts[0].text' 2>/dev/null || echo "")
            if [ ! -z "$AGENT_RESPONSE" ] && [ "$AGENT_RESPONSE" != "null" ]; then
                echo "  , \"agent_response\": $(echo "$AGENT_RESPONSE" | jq -Rs . 2>/dev/null)" >> $REPORT_FILE
            fi
        fi
        echo "  }" >> $REPORT_FILE
    else
        echo "  , \"status\": \"error\"" >> $REPORT_FILE
        echo "  , \"error\": \"Failed to create session\"" >> $REPORT_FILE
        echo "  }" >> $REPORT_FILE
    fi
    
    echo "}," >> $REPORT_FILE
    echo ""
}

# Test each agent
echo "Starting comprehensive agent testing..."
echo ""

# Calculator Agent
test_agent "calculator" "What is 25 * 4 + 10?"

# Data Analysis Agent  
test_agent "data_analysis" "Analyze this data: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] and give me basic statistics"

# Translator Agent
test_agent "translator" "Translate 'Hello, how are you today?' to Spanish"

# Weather Agent
test_agent "weather" "What is the weather in New York?"

# Web Research Agent
test_agent "web_research" "Search for recent news about artificial intelligence"

# Router Agent
test_agent "router" "Help me calculate 100 divided by 5"

# Vision Agent
test_agent "vision" "Can you analyze images? What formats do you support?"

# Coordinator Agent
test_agent "coordinator" "I need to calculate 50+50 and then translate the result to French"

# Notion Agent (last because it might have issues)
test_agent "notion" "Can you help me with Notion? What can you do?"

# Close the JSON properly
# Remove last comma and close brackets
sed -i '$ s/,$//' $REPORT_FILE
echo "}" >> $REPORT_FILE
echo "}" >> $REPORT_FILE

echo ""
echo "Testing complete! Report saved to: $REPORT_FILE"
echo ""
echo "Generating summary..."

# Create summary
python3 - << 'EOF' "$REPORT_FILE"
import json
import sys

report_file = sys.argv[1]

try:
    with open(report_file, 'r') as f:
        report = json.load(f)
    
    print("\n=== AGENT TEST SUMMARY ===")
    print(f"Test Date: {report['test_timestamp']}")
    print("\nResults by Agent:")
    print("-" * 60)
    
    total_agents = 0
    successful_agents = 0
    session_errors = 0
    message_errors = 0
    
    for agent, results in report['results'].items():
        total_agents += 1
        status_symbol = "❌"
        error_details = []
        
        # Check session creation
        if 'session_creation' in results:
            if results['session_creation'].get('status') == 'error':
                session_errors += 1
                error_details.append("Session creation failed")
            elif 'message_test' in results:
                if results['message_test'].get('status') == 'error':
                    message_errors += 1
                    error_msg = results['message_test'].get('error', 'Unknown error')
                    error_details.append(f"Message error: {error_msg}")
                else:
                    status_symbol = "✅"
                    successful_agents += 1
        
        print(f"{status_symbol} {agent:15} - ", end="")
        if status_symbol == "✅":
            print("Working properly")
            if 'message_test' in results and 'agent_response' in results['message_test']:
                response_preview = results['message_test']['agent_response'][:50] + "..." if len(results['message_test']['agent_response']) > 50 else results['message_test']['agent_response']
                print(f"   Response preview: {response_preview}")
        else:
            print("FAILED")
            for error in error_details:
                print(f"   - {error}")
    
    print("-" * 60)
    print(f"\nTOTAL AGENTS TESTED: {total_agents}")
    print(f"SUCCESSFUL: {successful_agents}")
    print(f"FAILED: {total_agents - successful_agents}")
    print(f"  - Session Errors: {session_errors}")
    print(f"  - Message Errors: {message_errors}")
    print(f"\nSuccess Rate: {(successful_agents/total_agents)*100:.1f}%")
    
except Exception as e:
    print(f"Error parsing report: {e}")
EOF

chmod +x test_all_agents_comprehensive.sh