#!/usr/bin/env python3
"""
ADK-compatible Data Analysis Agent

This file exposes the data analysis agent as 'root_agent' for Google ADK's api_server.
Uses hybrid approach to preserve advanced functionality while maintaining ADK compatibility.
Usage: adk api_server agents/
"""

import os
import sys
from pathlib import Path
from typing import Dict, Any, List
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from dotenv import load_dotenv

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

# Load environment variables
load_dotenv()

def _create_analysis_tool(advanced_agent):
    """Create data analysis tool from advanced agent"""
    def analyze_data(data: str, analysis_type: str = "descriptive") -> str:
        """Analyze data with specified type (descriptive, statistical, predictive, exploratory)"""
        try:
            # Import the synchronous analyze function
            from agents.data_analysis.data_analysis_agent import analyze_data_sync
            result = analyze_data_sync(data, analysis_type)
            return result
        except Exception as e:
            return f"Error during analysis: {str(e)}"
    
    return analyze_data

def _create_statistical_tool(advanced_agent):
    """Create statistical analysis tool"""
    def statistical_analysis(data: str) -> str:
        """Perform detailed statistical analysis including correlations and distributions"""
        try:
            # Import the synchronous analyze function
            from agents.data_analysis.data_analysis_agent import analyze_data_sync
            result = analyze_data_sync(data, "statistical")
            return result
        except Exception as e:
            return f"Error during statistical analysis: {str(e)}"
    
    return statistical_analysis

def _create_data_processing_tool(advanced_agent):
    """Create data processing tool"""
    def process_data(data: str, operation: str = "clean") -> str:
        """Process and clean data (operations: clean, transform, enhance)"""
        try:
            from agents.data_analysis.data_analysis_agent import process_data_sync
            result = process_data_sync(data, operation)
            return result
        except Exception as e:
            return f"Error processing data: {str(e)}"
    
    return process_data

def _create_visualization_tool(advanced_agent):
    """Create data visualization insights tool"""
    def generate_insights(data: str) -> str:
        """Generate data insights and visualization recommendations"""
        try:
            from agents.data_analysis.data_analysis_agent import generate_insights_sync
            result = generate_insights_sync(data)
            return result
        except Exception as e:
            return f"Error generating insights: {str(e)}"
    
    return generate_insights

def _create_advanced_statistical_tool(advanced_agent):
    """Create advanced statistical analysis tool with hypothesis testing"""
    def advanced_statistical_analysis(data: str, include_tests: bool = False) -> str:
        """Perform advanced statistical analysis including correlations, distributions, and outlier detection"""
        try:
            from agents.data_analysis.data_analysis_agent import analyze_data_sync
            import json
            import pandas as pd
            import numpy as np
            
            # First get basic analysis
            basic_result = analyze_data_sync(data, "statistical")
            
            # Try to parse data for advanced analysis
            try:
                # Extract data from various formats
                if data.strip().startswith('[') or data.strip().startswith('{'):
                    parsed_data = json.loads(data)
                else:
                    # Try to extract JSON-like structures from text
                    import re
                    json_match = re.search(r'[\[{].*[\]}]', data, re.DOTALL)
                    if json_match:
                        parsed_data = json.loads(json_match.group())
                    else:
                        return basic_result
                
                # Convert to DataFrame for analysis
                df = pd.DataFrame(parsed_data) if isinstance(parsed_data, (list, dict)) else pd.DataFrame([parsed_data])
                
                # Calculate correlations for numeric columns
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 1:
                    corr_matrix = df[numeric_cols].corr()
                    strong_correlations = []
                    for i in range(len(corr_matrix.columns)):
                        for j in range(i+1, len(corr_matrix.columns)):
                            corr_val = corr_matrix.iloc[i, j]
                            if abs(corr_val) > 0.7:
                                strong_correlations.append(f"{corr_matrix.columns[i]} & {corr_matrix.columns[j]}: {corr_val:.3f}")
                    
                    if strong_correlations:
                        basic_result += f"\n\nStrong Correlations Found:\n" + "\n".join(strong_correlations)
                
                # Detect outliers using Z-score
                outliers_info = []
                for col in numeric_cols:
                    z_scores = np.abs((df[col] - df[col].mean()) / df[col].std())
                    outliers = df[z_scores > 3]
                    if len(outliers) > 0:
                        outliers_info.append(f"{col}: {len(outliers)} outliers detected")
                
                if outliers_info:
                    basic_result += f"\n\nOutlier Detection:\n" + "\n".join(outliers_info)
                
                # Add distribution analysis
                dist_info = []
                for col in numeric_cols:
                    skewness = df[col].skew()
                    kurtosis = df[col].kurtosis()
                    dist_info.append(f"{col}: Skewness={skewness:.3f}, Kurtosis={kurtosis:.3f}")
                    if abs(skewness) < 0.5:
                        dist_info.append(f"  → Appears normally distributed")
                    elif skewness > 0.5:
                        dist_info.append(f"  → Right-skewed distribution")
                    else:
                        dist_info.append(f"  → Left-skewed distribution")
                
                if dist_info:
                    basic_result += f"\n\nDistribution Analysis:\n" + "\n".join(dist_info)
                
            except Exception as e:
                # If advanced analysis fails, return basic result
                pass
            
            return basic_result
            
        except Exception as e:
            return f"Error during advanced statistical analysis: {str(e)}"
    
    return advanced_statistical_analysis

def _create_predictive_analysis_tool(advanced_agent):
    """Create predictive analysis and forecasting tool"""
    def predictive_analysis(data: str, forecast_periods: int = 5) -> str:
        """Generate predictions and forecasts from time series data"""
        try:
            from agents.data_analysis.data_analysis_agent import analyze_data_sync
            import json
            import pandas as pd
            import numpy as np
            from datetime import datetime, timedelta
            
            # Get base analysis
            result = analyze_data_sync(data, "predictive")
            
            # Try to enhance with actual predictions
            try:
                # Parse data
                if data.strip().startswith('[') or data.strip().startswith('{'):
                    parsed_data = json.loads(data)
                else:
                    import re
                    json_match = re.search(r'[\[{].*[\]}]', data, re.DOTALL)
                    if json_match:
                        parsed_data = json.loads(json_match.group())
                    else:
                        return result
                
                df = pd.DataFrame(parsed_data) if isinstance(parsed_data, (list, dict)) else pd.DataFrame([parsed_data])
                
                # Look for time series data
                date_cols = []
                for col in df.columns:
                    try:
                        pd.to_datetime(df[col])
                        date_cols.append(col)
                    except:
                        pass
                
                if date_cols and len(df) > 3:
                    # Simple linear trend forecasting
                    numeric_cols = df.select_dtypes(include=[np.number]).columns
                    if len(numeric_cols) > 0:
                        target_col = numeric_cols[0]
                        y = df[target_col].values
                        x = np.arange(len(y))
                        
                        # Linear regression
                        coeffs = np.polyfit(x, y, 1)
                        trend = coeffs[0]
                        
                        # Generate forecasts
                        forecasts = []
                        last_val = y[-1]
                        for i in range(1, forecast_periods + 1):
                            forecast_val = last_val + (trend * i)
                            forecasts.append(f"Period +{i}: {forecast_val:.2f}")
                        
                        result += f"\n\nForecasted Values for {target_col}:\n" + "\n".join(forecasts)
                        result += f"\nTrend: {'Increasing' if trend > 0 else 'Decreasing'} by {abs(trend):.2f} per period"
                
            except Exception as e:
                # If enhanced prediction fails, return base result
                pass
            
            return result
            
        except Exception as e:
            return f"Error during predictive analysis: {str(e)}"
    
    return predictive_analysis

def _create_data_quality_tool(advanced_agent):
    """Create data quality assessment tool"""
    def data_quality_report(data: str) -> str:
        """Generate comprehensive data quality assessment"""
        try:
            from agents.data_analysis.data_analysis_agent import analyze_data_sync
            import json
            import pandas as pd
            import numpy as np
            
            # Get basic analysis
            result = "Data Quality Assessment Report\n" + "="*40 + "\n"
            
            try:
                # Parse data
                if data.strip().startswith('[') or data.strip().startswith('{'):
                    parsed_data = json.loads(data)
                else:
                    import re
                    json_match = re.search(r'[\[{].*[\]}]', data, re.DOTALL)
                    if json_match:
                        parsed_data = json.loads(json_match.group())
                    else:
                        return result + "\nUnable to parse data for quality assessment"
                
                df = pd.DataFrame(parsed_data) if isinstance(parsed_data, (list, dict)) else pd.DataFrame([parsed_data])
                
                # Overall metrics
                result += f"\nDataset Overview:\n"
                result += f"- Total Records: {len(df)}\n"
                result += f"- Total Columns: {len(df.columns)}\n"
                result += f"- Memory Usage: {df.memory_usage(deep=True).sum() / 1024:.2f} KB\n"
                
                # Completeness analysis
                result += f"\nCompleteness Analysis:\n"
                total_cells = df.size
                missing_cells = df.isna().sum().sum()
                completeness = ((total_cells - missing_cells) / total_cells * 100) if total_cells > 0 else 0
                result += f"- Overall Completeness: {completeness:.1f}%\n"
                result += f"- Missing Values: {missing_cells} out of {total_cells}\n"
                
                # Per-column analysis
                result += f"\nColumn-wise Quality:\n"
                for col in df.columns:
                    missing = df[col].isna().sum()
                    unique = df[col].nunique()
                    dtype = str(df[col].dtype)
                    result += f"\n{col}:\n"
                    result += f"  - Data Type: {dtype}\n"
                    result += f"  - Missing: {missing} ({missing/len(df)*100:.1f}%)\n"
                    result += f"  - Unique Values: {unique}\n"
                    result += f"  - Cardinality: {'High' if unique/len(df) > 0.5 else 'Low'}\n"
                
                # Duplicate analysis
                duplicates = df.duplicated().sum()
                result += f"\nDuplicate Analysis:\n"
                result += f"- Duplicate Rows: {duplicates} ({duplicates/len(df)*100:.1f}%)\n"
                
                # Data consistency checks
                result += f"\nData Consistency:\n"
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                for col in numeric_cols:
                    if df[col].min() < 0 and 'price' in col.lower():
                        result += f"- Warning: Negative values in {col}\n"
                    if df[col].std() == 0 and len(df) > 1:
                        result += f"- Warning: No variation in {col}\n"
                
                # Recommendations
                result += f"\nRecommendations:\n"
                if completeness < 80:
                    result += "- Consider imputation strategies for missing values\n"
                if duplicates > len(df) * 0.05:
                    result += "- Review and remove duplicate records\n"
                if len(numeric_cols) == 0:
                    result += "- No numeric columns found for statistical analysis\n"
                
            except Exception as e:
                result += f"\nError generating detailed quality report: {str(e)}"
            
            return result
            
        except Exception as e:
            return f"Error during data quality assessment: {str(e)}"
    
    return data_quality_report

def _create_pattern_detection_tool(advanced_agent):
    """Create pattern and anomaly detection tool"""
    def pattern_detection(data: str, pattern_type: str = "all") -> str:
        """Detect patterns, anomalies, and relationships in data"""
        try:
            from agents.data_analysis.data_analysis_agent import analyze_data_sync
            import json
            import pandas as pd
            import numpy as np
            
            result = "Pattern Detection Analysis\n" + "="*40 + "\n"
            
            try:
                # Parse data
                if data.strip().startswith('[') or data.strip().startswith('{'):
                    parsed_data = json.loads(data)
                else:
                    import re
                    json_match = re.search(r'[\[{].*[\]}]', data, re.DOTALL)
                    if json_match:
                        parsed_data = json.loads(json_match.group())
                    else:
                        return result + "\nUnable to parse data for pattern detection"
                
                df = pd.DataFrame(parsed_data) if isinstance(parsed_data, (list, dict)) else pd.DataFrame([parsed_data])
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                
                if pattern_type in ["all", "trends"]:
                    result += "\nTrend Patterns:\n"
                    for col in numeric_cols:
                        values = df[col].values
                        if len(values) > 2:
                            # Check for monotonic trends
                            increasing = all(values[i] <= values[i+1] for i in range(len(values)-1))
                            decreasing = all(values[i] >= values[i+1] for i in range(len(values)-1))
                            
                            if increasing:
                                result += f"- {col}: Monotonic increasing trend\n"
                            elif decreasing:
                                result += f"- {col}: Monotonic decreasing trend\n"
                            else:
                                # Check for general trend
                                x = np.arange(len(values))
                                trend = np.polyfit(x, values, 1)[0]
                                if abs(trend) > 0.1:
                                    result += f"- {col}: {'Upward' if trend > 0 else 'Downward'} trend (slope: {trend:.3f})\n"
                
                if pattern_type in ["all", "seasonality"] and len(df) > 12:
                    result += "\nSeasonality Patterns:\n"
                    for col in numeric_cols:
                        values = df[col].values
                        # Simple seasonality check (autocorrelation)
                        if len(values) > 12:
                            for lag in [7, 12, 30]:  # Weekly, monthly, yearly patterns
                                if len(values) > lag:
                                    correlation = np.corrcoef(values[:-lag], values[lag:])[0, 1]
                                    if correlation > 0.7:
                                        result += f"- {col}: Potential {lag}-period seasonality (correlation: {correlation:.3f})\n"
                
                if pattern_type in ["all", "anomalies"]:
                    result += "\nAnomaly Patterns:\n"
                    for col in numeric_cols:
                        values = df[col].values
                        if len(values) > 3:
                            # IQR method for outliers
                            Q1 = np.percentile(values, 25)
                            Q3 = np.percentile(values, 75)
                            IQR = Q3 - Q1
                            lower_bound = Q1 - 1.5 * IQR
                            upper_bound = Q3 + 1.5 * IQR
                            
                            outliers = [v for v in values if v < lower_bound or v > upper_bound]
                            if outliers:
                                result += f"- {col}: {len(outliers)} outliers detected (IQR method)\n"
                                result += f"  Range: [{lower_bound:.2f}, {upper_bound:.2f}]\n"
                                result += f"  Outlier values: {outliers[:5]}{'...' if len(outliers) > 5 else ''}\n"
                
                if pattern_type in ["all", "relationships"]:
                    result += "\nRelationship Patterns:\n"
                    if len(numeric_cols) > 1:
                        # Check for linear relationships
                        for i, col1 in enumerate(numeric_cols):
                            for col2 in numeric_cols[i+1:]:
                                correlation = df[col1].corr(df[col2])
                                if abs(correlation) > 0.7:
                                    result += f"- Strong {'positive' if correlation > 0 else 'negative'} relationship: {col1} ↔ {col2} (r={correlation:.3f})\n"
                
            except Exception as e:
                result += f"\nError in pattern detection: {str(e)}"
            
            return result
            
        except Exception as e:
            return f"Error during pattern detection: {str(e)}"
    
    return pattern_detection

def _create_enhanced_insights_tool(advanced_agent):
    """Create enhanced insights tool with DSPy capabilities if available"""
    def enhanced_insights(data: str, business_context: str = "") -> str:
        """Generate enhanced insights with business recommendations using advanced reasoning"""
        try:
            # Try to use DSPy-enhanced analysis if available
            try:
                from agents.data_analysis.enhanced_data_analysis_agent import EnhancedDataAnalysisAgent
                from agents.data_analysis.dspy_data_analysis_module import DataAnalysisModule
                
                # Create enhanced agent with DSPy capabilities
                enhanced_agent = EnhancedDataAnalysisAgent()
                
                # Prepare context
                context = f"Data: {data}\n"
                if business_context:
                    context += f"Business Context: {business_context}\n"
                
                # Get enhanced insights using Chain of Thought reasoning
                result = "Enhanced Business Insights (with Advanced Reasoning)\n" + "="*50 + "\n"
                
                # Use DSPy module for structured analysis
                analysis_module = DataAnalysisModule()
                
                # Get insights
                insights = analysis_module.forward(
                    data=data,
                    context=business_context or "General business analysis"
                )
                
                result += f"\n{insights.insights}\n"
                
                if hasattr(insights, 'recommendations'):
                    result += f"\nRecommendations:\n{insights.recommendations}\n"
                
                if hasattr(insights, 'next_steps'):
                    result += f"\nNext Steps:\n{insights.next_steps}\n"
                
                return result
                
            except ImportError:
                # Fallback to standard enhanced insights
                from agents.data_analysis.data_analysis_agent import analyze_data_sync, generate_insights_sync
                
                result = "Enhanced Business Insights\n" + "="*40 + "\n"
                
                # Get multiple analysis types
                descriptive = analyze_data_sync(data, "descriptive")
                statistical = analyze_data_sync(data, "statistical")
                insights = generate_insights_sync(data)
                
                # Combine results
                result += f"\nKey Findings:\n{descriptive}\n"
                
                if business_context:
                    result += f"\nBusiness Context Analysis:\n"
                    result += f"Given the context: '{business_context}'\n"
                    result += "- Focus on metrics that directly impact this area\n"
                    result += "- Consider industry-specific benchmarks\n"
                    result += "- Align insights with business objectives\n"
                
                result += f"\nStatistical Insights:\n{statistical}\n"
                result += f"\nVisualization Recommendations:\n{insights}\n"
                
                # Add strategic recommendations
                result += "\nStrategic Recommendations:\n"
                result += "1. Monitor key metrics identified in the analysis\n"
                result += "2. Set up alerts for outliers and anomalies\n"
                result += "3. Create dashboards for regular monitoring\n"
                result += "4. Consider predictive modeling for forecasting\n"
                
                return result
                
        except Exception as e:
            return f"Error generating enhanced insights: {str(e)}"
    
    return enhanced_insights

def create_data_analysis_agent():
    """Create a data analysis agent compatible with ADK with full functionality"""
    
    # Import the full-featured data analysis agent
    try:
        try:
            from .data_analysis_agent import DataAnalysisAgent
        except ImportError:
            from agents.data_analysis.data_analysis_agent import DataAnalysisAgent
        
        # Create instance of our advanced agent
        advanced_agent = DataAnalysisAgent()
        
        # Define a LiteLlm instance for ADK compatibility
        #llm = LiteLlm(model=os.getenv("GOOGLE_MODEL", "gemini-1.5-flash"), api_key=os.getenv("GOOGLE_API_KEY"))
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))

        # Create comprehensive instruction with all capabilities
        enhanced_instruction = f"""{advanced_agent.get_default_instruction()}

I have enhanced capabilities including:

1. **Advanced Statistical Analysis**: Correlation detection, distribution testing, outlier identification, skewness/kurtosis analysis
2. **Predictive Analytics**: Trend detection, time series forecasting, linear regression analysis
3. **Data Quality Assessment**: Completeness metrics, duplicate detection, consistency checks, quality recommendations
4. **Pattern Detection**: Trend patterns, seasonality detection, anomaly identification, relationship discovery
5. **Enhanced Business Insights**: Context-aware analysis, strategic recommendations, DSPy-powered reasoning when available

Use these tools to provide comprehensive data analysis:
- `analyze_data`: General data analysis (descriptive, statistical, predictive, exploratory)
- `statistical_analysis`: Basic statistical metrics
- `advanced_statistical_analysis`: Correlations, distributions, outliers
- `predictive_analysis`: Forecasting and trend analysis
- `process_data`: Data cleaning and transformation
- `generate_insights`: Visualization recommendations
- `data_quality_report`: Comprehensive quality assessment
- `pattern_detection`: Discover patterns and anomalies
- `enhanced_insights`: Business-focused insights with context

Always strive to provide actionable insights and clear recommendations based on the data."""

        # Create ADK Agent but with tools from our advanced agent
        data_analysis_agent = Agent(
            name="data_analysis",
            description="Advanced data analysis agent with comprehensive statistical, predictive, quality assessment, and pattern detection capabilities",
            model=llm,
            instruction=enhanced_instruction,
            tools=[
                _create_analysis_tool(advanced_agent),
                _create_statistical_tool(advanced_agent),
                _create_data_processing_tool(advanced_agent),
                _create_visualization_tool(advanced_agent),
                _create_advanced_statistical_tool(advanced_agent),
                _create_predictive_analysis_tool(advanced_agent),
                _create_data_quality_tool(advanced_agent),
                _create_pattern_detection_tool(advanced_agent),
                _create_enhanced_insights_tool(advanced_agent)
            ]
        )
        
        # Store reference to advanced agent for tool access
        data_analysis_agent._advanced_agent = advanced_agent
        
        return data_analysis_agent
        
    except Exception as e:
        print(f"Error creating advanced agent, falling back to basic: {e}")
        
        # Fallback to basic agent if advanced fails
        llm = LiteLlm(model="gemini/gemini-2.5-flash-preview-05-20", api_key=os.environ.get("GOOGLE_API_KEY"))
        
        return Agent(
            name="data_analysis",
            description="Basic data analysis agent",
            model=llm,
            instruction="You are a data analysis specialist. Help users analyze data, calculate statistics, and provide insights."
        )

# Expose root_agent for ADK
root_agent = create_data_analysis_agent()