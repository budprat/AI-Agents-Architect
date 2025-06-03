#!/usr/bin/env python3
"""
Simple Data Analysis Agent Runner
Works without Google ADK dependencies - perfect for testing and demonstration.
"""

import asyncio
import logging
import sys
import os
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Union, Optional

# Add current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Simple Data Analysis Agent (standalone version)
class SimpleDataAnalysisAgent:
    """Standalone Data Analysis Agent that works without external dependencies."""
    
    def __init__(self):
        self.name = "data_analysis"
        self.description = "Data analysis agent with comprehensive statistical capabilities"
        self.capabilities = [
            "data_processing",
            "statistical_analysis", 
            "correlation_analysis",
            "trend_detection",
            "outlier_identification",
            "data_quality_assessment",
            "business_insights"
        ]
        
        # Load pandas and numpy
        try:
            import pandas as pd
            import numpy as np
            self.pd = pd
            self.np = np
            logger.info("✅ Loaded pandas and numpy")
        except ImportError as e:
            logger.error(f"❌ Required libraries not available: {e}")
            raise
    
    def get_capabilities(self) -> List[str]:
        return self.capabilities
    
    async def analyze_data(self, data: Union[str, List, Dict], analysis_type: str = "descriptive") -> Dict[str, Any]:
        """Analyze data with specified analysis type."""
        import json
        import re
        from io import StringIO
        
        # Parse data
        parsed_data = self._parse_data(data)
        if parsed_data is None:
            return {"success": False, "error": "Failed to parse data"}
        
        # Convert to DataFrame
        df = self._to_dataframe(parsed_data)
        if df.empty:
            return {"success": False, "error": "No data to analyze"}
        
        # Perform analysis based on type
        if analysis_type == "descriptive":
            results = await self._descriptive_analysis(df)
        elif analysis_type == "statistical":
            results = await self._statistical_analysis(df)
        elif analysis_type == "predictive":
            results = await self._predictive_analysis(df)
        elif analysis_type == "exploratory":
            results = await self._exploratory_analysis(df)
        else:
            results = await self._descriptive_analysis(df)
        
        return {
            "success": True,
            "analysis_type": analysis_type,
            "results": results,
            "data_shape": df.shape,
            "columns": list(df.columns)
        }
    
    def _parse_data(self, data):
        """Parse various data formats."""
        if isinstance(data, (list, dict)):
            return data
        
        if isinstance(data, str):
            try:
                return json.loads(data)
            except json.JSONDecodeError:
                pass
            
            try:
                df = self.pd.read_csv(StringIO(data))
                return df.to_dict('records')
            except:
                pass
            
            array_match = re.search(r'\\[.*\\]', data)
            if array_match:
                try:
                    return json.loads(array_match.group(0))
                except:
                    pass
        
        return None
    
    def _to_dataframe(self, data):
        """Convert data to pandas DataFrame."""
        if isinstance(data, list):
            if all(isinstance(item, (int, float)) for item in data):
                return self.pd.DataFrame({'value': data})
            else:
                return self.pd.DataFrame(data)
        elif isinstance(data, dict):
            try:
                return self.pd.DataFrame(data)
            except:
                return self.pd.DataFrame([data])
        else:
            return self.pd.DataFrame()
    
    async def _descriptive_analysis(self, df):
        """Perform descriptive statistical analysis."""
        results = {
            "summary_statistics": {},
            "data_types": df.dtypes.to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "unique_counts": {}
        }
        
        # Numeric columns statistics
        numeric_cols = df.select_dtypes(include=[self.np.number]).columns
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
        
        # Categorical columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            results["unique_counts"][col] = df[col].nunique()
            top_values = df[col].value_counts().head(5)
            results[f"{col}_top_values"] = top_values.to_dict()
        
        return results
    
    async def _statistical_analysis(self, df):
        """Perform statistical analysis."""
        results = await self._descriptive_analysis(df)
        
        # Correlation analysis
        numeric_cols = df.select_dtypes(include=[self.np.number]).columns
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
        
        return results
    
    async def _predictive_analysis(self, df):
        """Perform predictive analysis."""
        results = await self._statistical_analysis(df)
        
        # Trend analysis
        numeric_cols = df.select_dtypes(include=[self.np.number]).columns
        for col in numeric_cols[:2]:
            values = df[col].values
            x = self.np.arange(len(values))
            
            if len(values) > 1:
                coeffs = self.np.polyfit(x, values, 1)
                trend = "increasing" if coeffs[0] > 0 else "decreasing"
                
                results[f"{col}_trend"] = {
                    "direction": trend,
                    "slope": coeffs[0],
                    "intercept": coeffs[1],
                    "next_value_estimate": coeffs[0] * len(values) + coeffs[1]
                }
        
        # Outlier detection
        for col in numeric_cols[:2]:
            values = df[col].values
            if len(values) > 3:
                mean = self.np.mean(values)
                std = self.np.std(values)
                z_scores = self.np.abs((values - mean) / std) if std > 0 else self.np.zeros_like(values)
                outliers = self.np.where(z_scores > 2.5)[0]
                
                results[f"{col}_outliers"] = {
                    "count": len(outliers),
                    "indices": outliers.tolist(),
                    "values": values[outliers].tolist() if len(outliers) > 0 else []
                }
        
        return results
    
    async def _exploratory_analysis(self, df):
        """Perform exploratory analysis."""
        results = await self._descriptive_analysis(df)
        
        # Data quality
        total_cells = df.size
        missing_cells = df.isnull().sum().sum()
        
        results["data_quality"] = {
            "completeness": 1 - (missing_cells / total_cells) if total_cells > 0 else 0,
            "total_cells": total_cells,
            "missing_cells": missing_cells,
            "duplicate_rows": df.duplicated().sum()
        }
        
        return results
    
    async def process_request(self, message: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Process analysis requests."""
        message_lower = message.lower()
        
        # Check for data in context
        data = context.get("data")
        if not data:
            # Try to extract data from message
            data = self._parse_data(message)
        
        if not data:
            return {
                "message": "Please provide data to analyze. You can include data in the context or embed it in your message.",
                "status": "error",
                "data": {}
            }
        
        # Determine analysis type
        analysis_type = "descriptive"
        if "statistic" in message_lower:
            analysis_type = "statistical"
        elif "predict" in message_lower or "forecast" in message_lower or "trend" in message_lower:
            analysis_type = "predictive"
        elif "explor" in message_lower:
            analysis_type = "exploratory"
        
        try:
            # Perform analysis
            analysis = await self.analyze_data(data, analysis_type)
            
            if analysis["success"]:
                response = self._format_response(analysis, message)
                return {
                    "message": response,
                    "status": "success",
                    "data": analysis
                }
            else:
                return {
                    "message": f"Analysis failed: {analysis.get('error', 'Unknown error')}",
                    "status": "error",
                    "data": {}
                }
        
        except Exception as e:
            logger.error(f"Processing error: {e}")
            return {
                "message": f"Error processing request: {str(e)}",
                "status": "error",
                "data": {"error": str(e)}
            }
    
    def _format_response(self, analysis: Dict[str, Any], original_message: str) -> str:
        """Format analysis results into readable response."""
        response = f"📊 Data Analysis Results ({analysis['analysis_type']} analysis)\\n\\n"
        
        results = analysis["results"]
        data_shape = analysis["data_shape"]
        
        # Data overview
        response += f"📋 Dataset Overview:\\n"
        response += f"  Rows: {data_shape[0]}, Columns: {data_shape[1]}\\n"
        response += f"  Analysis Type: {analysis['analysis_type']}\\n\\n"
        
        # Summary statistics
        if "summary_statistics" in results and results["summary_statistics"]:
            response += "📈 Summary Statistics:\\n"
            for col, stats in list(results["summary_statistics"].items())[:3]:
                response += f"\\n  {col}:\\n"
                response += f"    Mean: {stats.get('mean', 0):.2f}\\n"
                response += f"    Median: {stats.get('median', 0):.2f}\\n"
                response += f"    Std Dev: {stats.get('std', 0):.2f}\\n"
                if 'min' in stats and 'max' in stats:
                    response += f"    Range: [{stats['min']:.2f}, {stats['max']:.2f}]\\n"
        
        # Data quality
        if "data_quality" in results:
            quality = results["data_quality"]
            response += f"\\n🔍 Data Quality:\\n"
            response += f"  Completeness: {quality['completeness']:.1%}\\n"
            response += f"  Missing values: {quality['missing_cells']}\\n"
            response += f"  Duplicate rows: {quality['duplicate_rows']}\\n"
        
        # Correlations
        if "strong_correlations" in results and results["strong_correlations"]:
            response += "\\n🔗 Strong Correlations Found:\\n"
            for corr in results["strong_correlations"][:3]:
                response += f"  {corr['var1']} ↔ {corr['var2']}: {corr['correlation']:.3f}\\n"
        
        # Trends
        trend_found = False
        for key, value in results.items():
            if "_trend" in key and isinstance(value, dict):
                if not trend_found:
                    response += "\\n📈 Trends Detected:\\n"
                    trend_found = True
                col_name = key.replace("_trend", "")
                response += f"  {col_name}: {value['direction']} trend\\n"
                response += f"    Next estimate: {value.get('next_value_estimate', 0):.2f}\\n"
        
        # Outliers
        outlier_found = False
        for key, value in results.items():
            if "_outliers" in key and isinstance(value, dict) and value['count'] > 0:
                if not outlier_found:
                    response += "\\n⚠️ Outliers Detected:\\n"
                    outlier_found = True
                col_name = key.replace("_outliers", "")
                response += f"  {col_name}: {value['count']} outliers\\n"
        
        # Insights and recommendations
        response += "\\n💡 Key Insights:\\n"
        
        insights = []
        if results.get("strong_correlations"):
            insights.append("Strong relationships found between variables")
        if any("_trend" in k for k in results.keys()):
            insights.append("Clear directional trends identified")
        if any(v.get("count", 0) > 0 for k, v in results.items() if "_outliers" in k):
            insights.append("Anomalies detected requiring investigation")
        
        if "sales" in original_message.lower():
            insights.append("Sales performance patterns analyzed")
        if "customer" in original_message.lower():
            insights.append("Customer behavior patterns identified")
        
        for insight in insights:
            response += f"  • {insight}\\n"
        
        if not insights:
            response += "  • Statistical patterns computed successfully\\n"
        
        response += "\\n📋 Recommendations:\\n"
        response += "  • Monitor key metrics for trend changes\\n"
        response += "  • Investigate any outliers for data quality\\n"
        response += "  • Consider deeper analysis with additional context\\n"
        
        return response

# Simple HTTP Server
class SimpleHTTPServer:
    """Simple HTTP server for the agent."""
    
    def __init__(self, agent: SimpleDataAnalysisAgent):
        self.agent = agent
        
    async def start_server(self, host: str = "localhost", port: int = 8000):
        """Start HTTP server."""
        try:
            from http.server import HTTPServer, BaseHTTPRequestHandler
            import threading
            import urllib.parse
            
            class RequestHandler(BaseHTTPRequestHandler):
                def do_GET(self):
                    if self.path == "/":
                        self.send_response(200)
                        self.send_header('Content-type', 'application/json')
                        self.end_headers()
                        response = {
                            "message": "Data Analysis Agent is running",
                            "agent": self.server.agent.name,
                            "capabilities": self.server.agent.get_capabilities(),
                            "endpoints": {
                                "health": "/health",
                                "info": "/info", 
                                "analyze": "/analyze (POST)"
                            }
                        }
                        self.wfile.write(json.dumps(response, indent=2).encode())
                    
                    elif self.path == "/health":
                        self.send_response(200)
                        self.send_header('Content-type', 'application/json')
                        self.end_headers()
                        response = {
                            "status": "healthy",
                            "agent": self.server.agent.name,
                            "timestamp": datetime.now().isoformat()
                        }
                        self.wfile.write(json.dumps(response).encode())
                    
                    elif self.path == "/info":
                        self.send_response(200)
                        self.send_header('Content-type', 'application/json')
                        self.end_headers()
                        response = {
                            "name": self.server.agent.name,
                            "description": self.server.agent.description,
                            "capabilities": self.server.agent.get_capabilities()
                        }
                        self.wfile.write(json.dumps(response, indent=2).encode())
                    
                    else:
                        self.send_response(404)
                        self.end_headers()
                        self.wfile.write(b"Not Found")
                
                def do_POST(self):
                    if self.path == "/analyze":
                        content_length = int(self.headers['Content-Length'])
                        post_data = self.rfile.read(content_length)
                        
                        try:
                            request_data = json.loads(post_data.decode('utf-8'))
                            message = request_data.get('message', 'Analyze this data')
                            context = request_data.get('context', {})
                            
                            # Process with agent (sync version)
                            loop = asyncio.new_event_loop()
                            asyncio.set_event_loop(loop)
                            result = loop.run_until_complete(
                                self.server.agent.process_request(message, context)
                            )
                            loop.close()
                            
                            self.send_response(200)
                            self.send_header('Content-type', 'application/json')
                            self.end_headers()
                            self.wfile.write(json.dumps(result, indent=2).encode())
                        
                        except Exception as e:
                            self.send_response(500)
                            self.send_header('Content-type', 'application/json')
                            self.end_headers()
                            error_response = {
                                "status": "error",
                                "message": f"Processing error: {str(e)}"
                            }
                            self.wfile.write(json.dumps(error_response).encode())
                    else:
                        self.send_response(404)
                        self.end_headers()
                        self.wfile.write(b"Not Found")
                
                def log_message(self, format, *args):
                    # Suppress default logging
                    pass
            
            # Create server
            httpd = HTTPServer((host, port), RequestHandler)
            httpd.agent = self.agent
            
            logger.info(f"🚀 Server started at http://{host}:{port}")
            logger.info(f"📊 Endpoints:")
            logger.info(f"   GET  /        - Welcome message")
            logger.info(f"   GET  /health  - Health check")
            logger.info(f"   GET  /info    - Agent information")
            logger.info(f"   POST /analyze - Data analysis")
            logger.info(f"")
            logger.info(f"💡 Example curl command:")
            logger.info(f'   curl -X POST http://{host}:{port}/analyze \\\\')
            logger.info(f'     -H "Content-Type: application/json" \\\\')
            logger.info(f'     -d \'{{"message": "Analyze sales data", "context": {{"data": [{{"sales": 100}}]}}}}\'')
            
            # Start server in background thread
            server_thread = threading.Thread(target=httpd.serve_forever)
            server_thread.daemon = True
            server_thread.start()
            
            return httpd
            
        except ImportError:
            logger.error("HTTP server not available, running console mode")
            return None

async def run_console_mode(agent: SimpleDataAnalysisAgent):
    """Run agent in console mode."""
    logger.info("🖥️  Running in console mode")
    logger.info("Type 'quit' to exit")
    
    while True:
        try:
            message = input("\\nEnter your analysis request: ").strip()
            
            if message.lower() in ['quit', 'exit', 'q']:
                break
            
            if not message:
                continue
            
            # Simple data input
            data_input = input("Enter data (JSON format, or press Enter for sample): ").strip()
            
            if not data_input:
                # Use sample data
                sample_data = [
                    {"month": "Jan", "sales": 10000, "customers": 100},
                    {"month": "Feb", "sales": 12000, "customers": 120},
                    {"month": "Mar", "sales": 15000, "customers": 140}
                ]
                context = {"data": sample_data}
                logger.info("Using sample sales data")
            else:
                try:
                    data = json.loads(data_input)
                    context = {"data": data}
                except json.JSONDecodeError:
                    logger.error("Invalid JSON format")
                    continue
            
            # Process request
            logger.info("Processing...")
            result = await agent.process_request(message, context)
            
            print("\\n" + "="*60)
            print(result["message"])
            print("="*60)
        
        except KeyboardInterrupt:
            break
        except Exception as e:
            logger.error(f"Error: {e}")
    
    logger.info("👋 Console mode ended")

async def main():
    """Main function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Simple Data Analysis Agent")
    parser.add_argument("--mode", choices=["server", "console", "test"], default="server", 
                       help="Run mode (default: server)")
    parser.add_argument("--host", default="localhost", help="Server host")
    parser.add_argument("--port", type=int, default=8000, help="Server port")
    
    args = parser.parse_args()
    
    logger.info("🔬 Simple Data Analysis Agent")
    logger.info("=" * 40)
    
    try:
        # Create agent
        agent = SimpleDataAnalysisAgent()
        logger.info(f"✅ Created agent: {agent.name}")
        logger.info(f"📝 Description: {agent.description}")
        logger.info(f"🛠️  Capabilities: {', '.join(agent.get_capabilities())}")
        
        if args.mode == "test":
            # Run basic test
            logger.info("\\n🧪 Running test mode...")
            
            test_data = [
                {"quarter": "Q1", "revenue": 100000, "expenses": 70000},
                {"quarter": "Q2", "revenue": 120000, "expenses": 80000},
                {"quarter": "Q3", "revenue": 140000, "expenses": 85000}
            ]
            
            result = await agent.process_request(
                "Analyze quarterly financial performance and identify trends",
                {"data": test_data}
            )
            
            print("\\n" + "="*60)
            print("TEST RESULT:")
            print("="*60)
            print(result["message"])
            print("="*60)
        
        elif args.mode == "console":
            # Run console mode
            await run_console_mode(agent)
        
        else:
            # Run server mode
            server = SimpleHTTPServer(agent)
            httpd = await server.start_server(args.host, args.port)
            
            if httpd:
                try:
                    while True:
                        await asyncio.sleep(1)
                except KeyboardInterrupt:
                    logger.info("\\n👋 Shutting down server...")
                    httpd.shutdown()
            else:
                # Fallback to console mode
                logger.info("Falling back to console mode...")
                await run_console_mode(agent)
    
    except Exception as e:
        logger.error(f"💥 Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())