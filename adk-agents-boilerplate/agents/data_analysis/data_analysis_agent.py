from typing import List, Dict, Any, Optional, Union
import json
import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from agents.base_agent import BaseAgent
from agents.agent_factory import AgentFactory
from tools.tool_registry import ToolRegistry
from tools.data.data_processor import DataProcessorTool
from tools.data.bigquery_tool import BigQueryTool
from tools.data.database_tool import DatabaseTool
import logging
import re
from io import StringIO

logger = logging.getLogger(__name__)


class DataAnalysisAgent(BaseAgent):
    """
    Data analysis agent with advanced capabilities for processing and analyzing data.
    Inspired by Google's data-driven approach in ADK samples.
    """
    
    def __init__(self, **kwargs):
        super().__init__(
            name="data_analysis",
            description="Specialized agent for data analysis, processing, and insights generation",
            **kwargs
        )
        
        # Initialize tools
        self.data_processor = ToolRegistry.get("data_processor") or DataProcessorTool()
        self.bigquery_tool = ToolRegistry.get("bigquery")
        self.database_tool = ToolRegistry.get("database")
        
        # Analysis configurations
        self.analysis_types = {
            "descriptive": self._descriptive_analysis,
            "statistical": self._statistical_analysis,
            "predictive": self._predictive_analysis,
            "exploratory": self._exploratory_analysis
        }
    
    def get_default_instruction(self) -> str:
        return """You are a data analysis specialist with expertise in processing, analyzing, and deriving insights from data.

Your capabilities include:
1. Data Processing - Clean, transform, and prepare data
2. Statistical Analysis - Calculate statistics and perform tests
3. Data Visualization - Create insights and summaries
4. Pattern Recognition - Identify trends and anomalies
5. Predictive Analytics - Basic forecasting and predictions
6. Database Operations - Query and analyze database data

When analyzing data:
- Start by understanding the data structure and quality
- Clean and prepare data as needed
- Apply appropriate analysis techniques
- Provide clear, actionable insights
- Include relevant statistics and metrics
- Suggest next steps or deeper analyses

Always explain your analysis approach and any assumptions made."""
    
    def get_capabilities(self) -> List[str]:
        return [
            "data_processing",
            "statistical_analysis",
            "data_cleaning",
            "pattern_recognition",
            "insights_generation",
            "data_transformation",
            "database_analysis",
            "keyword_generation"
        ]
    
    async def analyze_data(self, data: Union[str, List, Dict], analysis_type: str = "descriptive") -> Dict[str, Any]:
        """Analyze data with specified analysis type."""
        # Parse data if string
        parsed_data = self._parse_data(data)
        
        if parsed_data is None:
            return {
                "success": False,
                "error": "Failed to parse data"
            }
        
        # Convert to DataFrame for analysis
        df = self._to_dataframe(parsed_data)
        
        # Perform analysis
        if analysis_type in self.analysis_types:
            analysis_result = await self.analysis_types[analysis_type](df)
        else:
            analysis_result = await self._descriptive_analysis(df)
        
        return {
            "success": True,
            "analysis_type": analysis_type,
            "results": analysis_result,
            "data_shape": df.shape,
            "columns": list(df.columns) if not df.empty else []
        }
    
    def _parse_data(self, data: Union[str, List, Dict]) -> Optional[Union[List, Dict]]:
        """Parse various data formats."""
        if isinstance(data, (list, dict)):
            return data
        
        if isinstance(data, str):
            # Try JSON
            try:
                return json.loads(data)
            except json.JSONDecodeError:
                pass
            
            # Try CSV
            try:
                df = pd.read_csv(StringIO(data))
                return df.to_dict('records')
            except:
                pass
            
            # Try to extract lists/arrays from text
            array_match = re.search(r'\[.*\]', data)
            if array_match:
                try:
                    return json.loads(array_match.group(0))
                except:
                    pass
        
        return None
    
    def _to_dataframe(self, data: Union[List, Dict]) -> pd.DataFrame:
        """Convert data to pandas DataFrame."""
        if isinstance(data, list):
            if all(isinstance(item, (int, float)) for item in data):
                # Simple numeric list
                return pd.DataFrame({'value': data})
            else:
                # List of records
                return pd.DataFrame(data)
        elif isinstance(data, dict):
            # Try to create DataFrame from dict
            try:
                return pd.DataFrame(data)
            except:
                # Single record
                return pd.DataFrame([data])
        else:
            return pd.DataFrame()
    
    async def _descriptive_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Perform descriptive statistical analysis."""
        results = {
            "summary_statistics": {},
            "data_types": df.dtypes.to_dict() if not df.empty else {},
            "missing_values": df.isnull().sum().to_dict() if not df.empty else {},
            "unique_counts": {}
        }
        
        # Numeric columns statistics
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            stats = df[numeric_cols].describe()
            results["summary_statistics"] = stats.to_dict()
            
            # Additional statistics
            for col in numeric_cols:
                results["summary_statistics"][col].update({
                    "median": df[col].median(),
                    "mode": df[col].mode()[0] if not df[col].mode().empty else None,
                    "skewness": df[col].skew(),
                    "kurtosis": df[col].kurtosis()
                })
        
        # Categorical columns analysis
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            results["unique_counts"][col] = df[col].nunique()
            
            # Top values
            top_values = df[col].value_counts().head(5)
            results[f"{col}_top_values"] = top_values.to_dict()
        
        return results
    
    async def _statistical_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Perform statistical tests and analysis."""
        results = await self._descriptive_analysis(df)
        
        # Correlation analysis for numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 1:
            correlation_matrix = df[numeric_cols].corr()
            results["correlations"] = correlation_matrix.to_dict()
            
            # Find strong correlations
            strong_correlations = []
            for i in range(len(numeric_cols)):
                for j in range(i+1, len(numeric_cols)):
                    corr_value = correlation_matrix.iloc[i, j]
                    if abs(corr_value) > 0.7:
                        strong_correlations.append({
                            "var1": numeric_cols[i],
                            "var2": numeric_cols[j],
                            "correlation": corr_value
                        })
            
            results["strong_correlations"] = strong_correlations
        
        # Distribution tests
        for col in numeric_cols[:3]:  # Limit to first 3 columns for performance
            # Check for normal distribution (simplified)
            mean = df[col].mean()
            std = df[col].std()
            skew = df[col].skew()
            
            is_normal = abs(skew) < 0.5  # Simplified normality check
            results[f"{col}_distribution"] = {
                "appears_normal": is_normal,
                "skewness": skew,
                "mean": mean,
                "std": std
            }
        
        return results
    
    async def _predictive_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Perform basic predictive analysis."""
        results = await self._statistical_analysis(df)
        
        # Time series detection and basic trend analysis
        if 'date' in df.columns or 'time' in df.columns:
            time_col = 'date' if 'date' in df.columns else 'time'
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            
            for col in numeric_cols[:2]:  # Analyze first 2 numeric columns
                # Simple trend detection
                values = df[col].values
                x = np.arange(len(values))
                
                # Linear regression coefficients
                if len(values) > 1:
                    coeffs = np.polyfit(x, values, 1)
                    trend = "increasing" if coeffs[0] > 0 else "decreasing"
                    
                    results[f"{col}_trend"] = {
                        "direction": trend,
                        "slope": coeffs[0],
                        "intercept": coeffs[1],
                        "next_value_estimate": coeffs[0] * len(values) + coeffs[1]
                    }
        
        # Pattern detection
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols[:2]:
            values = df[col].values
            
            # Detect outliers (simple z-score method)
            if len(values) > 3:
                mean = np.mean(values)
                std = np.std(values)
                z_scores = np.abs((values - mean) / std) if std > 0 else np.zeros_like(values)
                outliers = np.where(z_scores > 3)[0]
                
                results[f"{col}_outliers"] = {
                    "count": len(outliers),
                    "indices": outliers.tolist(),
                    "values": values[outliers].tolist() if len(outliers) > 0 else []
                }
        
        return results
    
    async def _exploratory_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Perform exploratory data analysis."""
        results = await self._descriptive_analysis(df)
        
        # Data quality assessment
        total_cells = df.size
        missing_cells = df.isnull().sum().sum()
        
        results["data_quality"] = {
            "completeness": 1 - (missing_cells / total_cells) if total_cells > 0 else 0,
            "total_cells": total_cells,
            "missing_cells": missing_cells,
            "duplicate_rows": df.duplicated().sum()
        }
        
        # Feature relationships
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) >= 2:
            # Find best predictors for each numeric column
            for target_col in numeric_cols[:2]:
                predictors = []
                for pred_col in numeric_cols:
                    if pred_col != target_col:
                        corr = df[target_col].corr(df[pred_col])
                        predictors.append({"column": pred_col, "correlation": corr})
                
                predictors.sort(key=lambda x: abs(x["correlation"]), reverse=True)
                results[f"{target_col}_best_predictors"] = predictors[:3]
        
        return results
    
    async def process_database_query(self, query: str, db_type: str = "postgresql", 
                                   connection_string: Optional[str] = None) -> Dict[str, Any]:
        """Process database queries and analyze results."""
        if not self.database_tool:
            return {
                "success": False,
                "error": "Database tool not available"
            }
        
        # Execute query
        db_result = await self.database_tool.execute(
            db_type=db_type,
            operation="query",
            connection_string=connection_string or "",
            query=query
        )
        
        if not db_result.success:
            return {
                "success": False,
                "error": db_result.error
            }
        
        # Analyze query results
        data = db_result.data.get("rows", [])
        if data:
            analysis = await self.analyze_data(data, analysis_type="descriptive")
            return {
                "success": True,
                "query_results": {
                    "row_count": len(data),
                    "sample_data": data[:5]
                },
                "analysis": analysis
            }
        
        return {
            "success": True,
            "query_results": {"row_count": 0},
            "analysis": None
        }
    
    async def enhance_product_data(self, products: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Enhance product data with keywords and insights."""
        # Use data processor for enhancement
        processor_result = await self.data_processor.execute(
            operation="enhance",
            data=products,
            target_field="name",
            options={
                "fill_missing": True,
                "standardize_text": True,
                "add_derived_fields": True
            }
        )
        
        if not processor_result.success:
            return {
                "success": False,
                "error": processor_result.error
            }
        
        enhanced_data = processor_result.data.get("enhanced_data", [])
        
        # Generate keywords
        keyword_result = await self.data_processor.execute(
            operation="generate_keywords",
            data=enhanced_data,
            target_field="name"
        )
        
        results = {
            "success": True,
            "enhanced_products": enhanced_data[:10],  # Sample
            "total_enhanced": len(enhanced_data),
            "enhancements_applied": processor_result.data.get("enhancements", [])
        }
        
        if keyword_result.success:
            results["keywords"] = keyword_result.data.get("top_keywords", {})
            results["keyword_suggestions"] = keyword_result.data.get("keyword_suggestions", [])[:5]
        
        return results
    
    async def _run_agent(self, message: str, context: Dict[str, Any], session_id: str) -> Dict[str, Any]:
        """Process data analysis requests."""
        message_lower = message.lower()
        
        # Check for data in context
        data_from_context = context.get("data") or context.get("json_data")
        
        # Analyze command
        if "analyze" in message_lower:
            # Determine analysis type
            analysis_type = "descriptive"
            if "statistic" in message_lower:
                analysis_type = "statistical"
            elif "predict" in message_lower or "forecast" in message_lower:
                analysis_type = "predictive"
            elif "explor" in message_lower:
                analysis_type = "exploratory"
            
            # Extract data from message or use context
            data = data_from_context
            if not data:
                # Try to extract data from message
                data = self._parse_data(message)
            
            if data:
                analysis = await self.analyze_data(data, analysis_type)
                
                if analysis["success"]:
                    response = self._format_analysis_response(analysis)
                    
                    return {
                        "message": response,
                        "status": "success",
                        "data": {
                            "analysis": analysis,
                            "tools_used": ["data_processor"]
                        }
                    }
                else:
                    return {
                        "message": f"Analysis failed: {analysis.get('error', 'Unknown error')}",
                        "status": "error",
                        "error": analysis.get("error"),
                        "data": {}
                    }
            else:
                return {
                    "message": "No data found to analyze. Please provide data in your message or context.",
                    "status": "error",
                    "data": {}
                }
        
        elif "enhance" in message_lower and "product" in message_lower:
            # Product data enhancement
            products = data_from_context
            if products:
                enhancement = await self.enhance_product_data(products)
                
                if enhancement["success"]:
                    response = f"Enhanced {enhancement['total_enhanced']} products.\n\n"
                    response += f"Enhancements: {', '.join(enhancement['enhancements_applied'])}\n\n"
                    
                    if "keywords" in enhancement:
                        top_keywords = list(enhancement["keywords"].items())[:10]
                        response += "Top Keywords:\n"
                        for keyword, count in top_keywords:
                            response += f"- {keyword}: {count}\n"
                    
                    return {
                        "message": response,
                        "status": "success",
                        "data": enhancement
                    }
        
        elif "query" in message_lower or "sql" in message_lower:
            # Database query
            # Extract query from message
            query_match = re.search(r'(SELECT|INSERT|UPDATE|DELETE).*', message, re.IGNORECASE)
            if query_match:
                query = query_match.group(0)
                db_analysis = await self.process_database_query(query)
                
                if db_analysis["success"]:
                    response = f"Query executed successfully. Found {db_analysis['query_results']['row_count']} rows.\n\n"
                    if db_analysis["analysis"]:
                        response += self._format_analysis_response(db_analysis["analysis"])
                    
                    return {
                        "message": response,
                        "status": "success",
                        "data": db_analysis
                    }
        
        # Default response
        return {
            "message": "I can help you analyze data, enhance product information, or query databases. "
                      "Try: 'analyze this data: [1,2,3,4,5]', 'perform statistical analysis', "
                      "or 'enhance product data' (with data in context)",
            "status": "success",
            "data": {}
        }
    
    def _format_analysis_response(self, analysis: Dict[str, Any]) -> str:
        """Format analysis results into readable response."""
        response = f"Data Analysis Results ({analysis['analysis_type']} analysis):\n\n"
        
        results = analysis["results"]
        
        # Summary statistics
        if "summary_statistics" in results and results["summary_statistics"]:
            response += "Summary Statistics:\n"
            for col, stats in results["summary_statistics"].items():
                response += f"\n{col}:\n"
                response += f"  Mean: {stats.get('mean', 'N/A'):.2f}\n"
                response += f"  Median: {stats.get('median', 'N/A'):.2f}\n"
                response += f"  Std Dev: {stats.get('std', 'N/A'):.2f}\n"
                if 'min' in stats and 'max' in stats:
                    response += f"  Range: [{stats['min']:.2f}, {stats['max']:.2f}]\n"
        
        # Data quality
        if "data_quality" in results:
            quality = results["data_quality"]
            response += f"\nData Quality:\n"
            response += f"  Completeness: {quality['completeness']:.1%}\n"
            response += f"  Duplicate rows: {quality['duplicate_rows']}\n"
        
        # Correlations
        if "strong_correlations" in results and results["strong_correlations"]:
            response += "\nStrong Correlations Found:\n"
            for corr in results["strong_correlations"]:
                response += f"  {corr['var1']} ↔ {corr['var2']}: {corr['correlation']:.2f}\n"
        
        # Trends
        for key, value in results.items():
            if "_trend" in key and isinstance(value, dict):
                response += f"\n{key}:\n"
                response += f"  Direction: {value['direction']}\n"
                response += f"  Next estimate: {value.get('next_value_estimate', 'N/A'):.2f}\n"
        
        # Outliers
        for key, value in results.items():
            if "_outliers" in key and isinstance(value, dict):
                response += f"\n{key}:\n"
                response += f"  Found {value['count']} outliers\n"
        
        return response


# Synchronous wrapper functions for ADK compatibility
def analyze_data_sync(data: str, analysis_type: str = "descriptive") -> str:
    """
    Synchronous wrapper for data analysis functionality.
    """
    import asyncio
    import json
    import numpy as np
    import pandas as pd
    
    try:
        # Create agent instance
        agent = DataAnalysisAgent()
        
        # Parse the data
        parsed_data = agent._parse_data(data)
        if not parsed_data:
            return "Failed to parse data. Please provide data in JSON or CSV format."
        
        # Convert to DataFrame
        df = agent._to_dataframe(parsed_data)
        
        # Perform synchronous analysis based on type
        if analysis_type == "descriptive" or analysis_type == "statistical":
            # Basic statistics
            stats = df.describe()
            response = f"Data Analysis Results ({analysis_type} analysis):\n\n"
            response += "Summary Statistics:\n"
            
            for col in df.columns:
                if df[col].dtype in ['int64', 'float64']:
                    response += f"\n{col}:\n"
                    response += f"  Mean: {df[col].mean():.2f}\n"
                    response += f"  Median: {df[col].median():.2f}\n"
                    response += f"  Std Dev: {df[col].std():.2f}\n"
                    response += f"  Range: [{df[col].min():.2f}, {df[col].max():.2f}]\n"
            
            # Data quality
            response += f"\nData Quality:\n"
            response += f"  Total rows: {len(df)}\n"
            response += f"  Duplicate rows: {df.duplicated().sum()}\n"
            response += f"  Missing values: {df.isnull().sum().sum()}\n"
            
            return response
            
        elif analysis_type == "exploratory":
            # Basic insights
            insights = []
            insights.append(f"Dataset has {len(df)} rows and {len(df.columns)} columns")
            
            # Check for numeric columns
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                insights.append(f"Found {len(numeric_cols)} numeric columns")
                
                # Check for outliers (simple method using IQR)
                for col in numeric_cols:
                    Q1 = df[col].quantile(0.25)
                    Q3 = df[col].quantile(0.75)
                    IQR = Q3 - Q1
                    outliers = ((df[col] < (Q1 - 1.5 * IQR)) | (df[col] > (Q3 + 1.5 * IQR))).sum()
                    if outliers > 0:
                        insights.append(f"  {col} has {outliers} potential outliers")
            
            return "Data Insights:\n" + "\n".join(insights)
            
        else:
            return f"Analysis type '{analysis_type}' not fully implemented in sync mode"
            
    except Exception as e:
        return f"Error during analysis: {str(e)}"


def process_data_sync(data: str, operation: str = "clean") -> str:
    """
    Synchronous wrapper for data processing functionality.
    """
    try:
        # Create agent instance
        agent = DataAnalysisAgent()
        
        # Parse the data
        parsed_data = agent._parse_data(data)
        if parsed_data:
            df = agent._to_dataframe(parsed_data)
            return f"Data processed successfully. Shape: {df.shape}, Columns: {list(df.columns)}"
        else:
            return "Failed to parse data. Please provide data in JSON or CSV format."
    except Exception as e:
        return f"Error processing data: {str(e)}"


def generate_insights_sync(data: str) -> str:
    """
    Synchronous wrapper for insights generation functionality.
    """
    # Use the synchronous analyze_data function with exploratory type
    return analyze_data_sync(data, "exploratory")


# Register the agent
AgentFactory.register("data_analysis", DataAnalysisAgent)