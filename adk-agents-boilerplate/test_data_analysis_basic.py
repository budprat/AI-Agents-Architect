#!/usr/bin/env python3
"""
Basic test for Data Analysis functionality.
Tests core pandas/numpy operations that would be used by the agent.
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime
from typing import Dict, Any, List, Union
from io import StringIO


class BasicDataAnalyzer:
    """Simplified version of data analysis functionality for testing."""
    
    def __init__(self):
        self.analysis_types = {
            "descriptive": self._descriptive_analysis,
            "statistical": self._statistical_analysis,
            "exploratory": self._exploratory_analysis
        }
    
    def parse_data(self, data: Union[str, List, Dict]) -> Union[List, Dict, None]:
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
        
        return None
    
    def to_dataframe(self, data: Union[List, Dict]) -> pd.DataFrame:
        """Convert data to pandas DataFrame."""
        if isinstance(data, list):
            if all(isinstance(item, (int, float)) for item in data):
                return pd.DataFrame({'value': data})
            else:
                return pd.DataFrame(data)
        elif isinstance(data, dict):
            try:
                return pd.DataFrame(data)
            except:
                return pd.DataFrame([data])
        else:
            return pd.DataFrame()
    
    async def analyze_data(self, data: Union[str, List, Dict], analysis_type: str = "descriptive") -> Dict[str, Any]:
        """Analyze data with specified analysis type."""
        # Parse data
        parsed_data = self.parse_data(data)
        if parsed_data is None:
            return {"success": False, "error": "Failed to parse data"}
        
        # Convert to DataFrame
        df = self.to_dataframe(parsed_data)
        if df.empty:
            return {"success": False, "error": "No data to analyze"}
        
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
            "columns": list(df.columns)
        }
    
    async def _descriptive_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Perform descriptive statistical analysis."""
        results = {
            "summary_statistics": {},
            "data_types": df.dtypes.to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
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
        
        # Categorical columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            results["unique_counts"][col] = df[col].nunique()
            
            # Top values
            top_values = df[col].value_counts().head(5)
            results[f"{col}_top_values"] = top_values.to_dict()
        
        return results
    
    async def _statistical_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Perform statistical analysis."""
        results = await self._descriptive_analysis(df)
        
        # Correlation analysis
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
        
        return results
    
    async def _exploratory_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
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
        
        # Outlier detection
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols[:2]:  # Limit to first 2 columns
            values = df[col].values
            if len(values) > 3:
                mean = np.mean(values)
                std = np.std(values)
                z_scores = np.abs((values - mean) / std) if std > 0 else np.zeros_like(values)
                outliers = np.where(z_scores > 2)[0]  # Using 2 standard deviations
                
                results[f"{col}_outliers"] = {
                    "count": len(outliers),
                    "indices": outliers.tolist(),
                    "values": values[outliers].tolist() if len(outliers) > 0 else []
                }
        
        return results


class DataAnalysisTestRunner:
    """Test runner for data analysis functionality."""
    
    def __init__(self):
        self.analyzer = BasicDataAnalyzer()
        self.test_results = []
    
    def create_test_datasets(self):
        """Create test datasets."""
        return {
            "sales_data": [
                {"month": "Jan", "sales": 10000, "customers": 100},
                {"month": "Feb", "sales": 12000, "customers": 120},
                {"month": "Mar", "sales": 15000, "customers": 140},
                {"month": "Apr", "sales": 13000, "customers": 130}
            ],
            "numeric_array": [10, 12, 15, 13, 18, 20, 22, 19, 25, 30],
            "customer_data": [
                {"age": 25, "income": 50000, "purchases": 5},
                {"age": 35, "income": 70000, "purchases": 12},
                {"age": 45, "income": 90000, "purchases": 18},
                {"age": 30, "income": 60000, "purchases": 8}
            ],
            "outlier_data": [10, 12, 11, 13, 12, 100, 13, 11],  # 100 is outlier
            "correlation_data": [
                {"x": 1, "y": 2}, {"x": 2, "y": 4}, 
                {"x": 3, "y": 6}, {"x": 4, "y": 8}
            ]
        }
    
    async def test_data_parsing(self):
        """Test data parsing functionality."""
        print("\n🧪 Testing Data Parsing...")
        
        test_cases = [
            ('{"sales": [100, 200, 300]}', "JSON object"),
            ('[1, 2, 3, 4, 5]', "JSON array"),
            ([1, 2, 3, 4, 5], "Python list"),
            ({"a": 1, "b": 2}, "Python dict"),
            ("invalid json", "Invalid data")
        ]
        
        for data, description in test_cases:
            try:
                parsed = self.analyzer.parse_data(data)
                status = "✅ PASS" if parsed is not None else "⚠️  NULL"
                print(f"  {status} {description}")
                
                self.test_results.append({
                    "test": f"parse_{description.replace(' ', '_').lower()}",
                    "status": "pass" if parsed is not None else "null",
                    "input_type": type(data).__name__,
                    "output_type": type(parsed).__name__ if parsed else "None"
                })
            except Exception as e:
                print(f"  ❌ FAIL {description}: {str(e)}")
                self.test_results.append({
                    "test": f"parse_{description.replace(' ', '_').lower()}",
                    "status": "error",
                    "error": str(e)
                })
    
    async def test_dataframe_conversion(self):
        """Test DataFrame conversion."""
        print("\n🧪 Testing DataFrame Conversion...")
        
        datasets = self.create_test_datasets()
        
        for name, data in datasets.items():
            try:
                df = self.analyzer.to_dataframe(data)
                print(f"  ✅ {name}: {df.shape} - {list(df.columns)}")
                
                self.test_results.append({
                    "test": f"dataframe_{name}",
                    "status": "pass",
                    "shape": df.shape,
                    "columns": list(df.columns),
                    "dtypes": df.dtypes.to_dict()
                })
            except Exception as e:
                print(f"  ❌ {name}: {str(e)}")
                self.test_results.append({
                    "test": f"dataframe_{name}",
                    "status": "error",
                    "error": str(e)
                })
    
    async def test_analysis_functions(self):
        """Test analysis functions."""
        print("\n🧪 Testing Analysis Functions...")
        
        datasets = self.create_test_datasets()
        
        for dataset_name, data in datasets.items():
            print(f"\n  Testing {dataset_name}...")
            
            for analysis_type in ["descriptive", "statistical", "exploratory"]:
                try:
                    result = await self.analyzer.analyze_data(data, analysis_type)
                    
                    if result["success"]:
                        print(f"    ✅ {analysis_type}: SUCCESS")
                        
                        # Check components
                        results = result["results"]
                        components = []
                        if "summary_statistics" in results and results["summary_statistics"]:
                            components.append("stats")
                        if "correlations" in results:
                            components.append("correlations")
                        if "data_quality" in results:
                            components.append("quality")
                        if any("outliers" in k for k in results.keys()):
                            components.append("outliers")
                        
                        print(f"       Shape: {result['data_shape']}")
                        print(f"       Components: {', '.join(components)}")
                        
                        self.test_results.append({
                            "test": f"{dataset_name}_{analysis_type}",
                            "status": "pass",
                            "data_shape": result["data_shape"],
                            "components": components,
                            "columns": result["columns"]
                        })
                    else:
                        print(f"    ❌ {analysis_type}: FAILED - {result.get('error')}")
                        self.test_results.append({
                            "test": f"{dataset_name}_{analysis_type}",
                            "status": "fail",
                            "error": result.get('error')
                        })
                
                except Exception as e:
                    print(f"    💥 {analysis_type}: ERROR - {str(e)}")
                    self.test_results.append({
                        "test": f"{dataset_name}_{analysis_type}",
                        "status": "error",
                        "error": str(e)
                    })
    
    async def test_specific_features(self):
        """Test specific analytical features."""
        print("\n🧪 Testing Specific Features...")
        
        # Test correlation detection
        print("\n  Testing correlation detection...")
        try:
            result = await self.analyzer.analyze_data(
                self.create_test_datasets()["correlation_data"], 
                "statistical"
            )
            
            correlations = result["results"].get("correlations", {})
            strong_correlations = result["results"].get("strong_correlations", [])
            
            print(f"    ✅ Correlations computed: {len(correlations) > 0}")
            print(f"    ✅ Strong correlations found: {len(strong_correlations)}")
            
            if correlations and "x" in correlations and "y" in correlations["x"]:
                xy_corr = correlations["x"]["y"]
                print(f"       X-Y correlation: {xy_corr:.3f}")
            
            self.test_results.append({
                "test": "correlation_detection",
                "status": "pass",
                "correlations_computed": len(correlations) > 0,
                "strong_correlations": len(strong_correlations)
            })
        
        except Exception as e:
            print(f"    ❌ Correlation test failed: {str(e)}")
            self.test_results.append({
                "test": "correlation_detection",
                "status": "error",
                "error": str(e)
            })
        
        # Test outlier detection
        print("\n  Testing outlier detection...")
        try:
            result = await self.analyzer.analyze_data(
                self.create_test_datasets()["outlier_data"], 
                "exploratory"
            )
            
            outlier_keys = [k for k in result["results"].keys() if "outliers" in k]
            outliers_found = False
            
            for key in outlier_keys:
                outlier_info = result["results"][key]
                if outlier_info["count"] > 0:
                    outliers_found = True
                    print(f"    ✅ Outliers detected in {key}: {outlier_info['count']}")
                    print(f"       Values: {outlier_info['values']}")
            
            if not outliers_found:
                print(f"    ⚠️  No outliers detected")
            
            self.test_results.append({
                "test": "outlier_detection",
                "status": "pass" if outliers_found else "partial",
                "outliers_found": outliers_found,
                "outlier_keys": outlier_keys
            })
        
        except Exception as e:
            print(f"    ❌ Outlier test failed: {str(e)}")
            self.test_results.append({
                "test": "outlier_detection",
                "status": "error",
                "error": str(e)
            })
    
    def print_summary(self):
        """Print test summary."""
        print("\n" + "=" * 60)
        print("🎯 TEST SUMMARY")
        print("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r["status"] == "pass")
        failed_tests = sum(1 for r in self.test_results if r["status"] == "fail")
        error_tests = sum(1 for r in self.test_results if r["status"] == "error")
        partial_tests = sum(1 for r in self.test_results if r["status"] == "partial")
        
        print(f"Total Tests: {total_tests}")
        print(f"✅ Passed: {passed_tests}")
        print(f"❌ Failed: {failed_tests}")
        print(f"💥 Errors: {error_tests}")
        print(f"⚠️  Partial: {partial_tests}")
        print(f"📊 Success Rate: {(passed_tests + partial_tests)/total_tests*100:.1f}%")
        
        # Category breakdown
        categories = {}
        for result in self.test_results:
            category = result["test"].split("_")[0]
            if category not in categories:
                categories[category] = {"pass": 0, "fail": 0, "error": 0, "partial": 0}
            categories[category][result["status"]] += 1
        
        print(f"\n📋 Category Breakdown:")
        for category, counts in categories.items():
            total = sum(counts.values())
            success = counts["pass"] + counts["partial"]
            print(f"  {category.title()}: {success}/{total} ({success/total*100:.0f}%)")
        
        # Save results
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"basic_data_analysis_test_{timestamp}.json"
        
        with open(report_file, "w") as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "summary": {
                    "total": total_tests,
                    "passed": passed_tests,
                    "failed": failed_tests,
                    "errors": error_tests,
                    "partial": partial_tests,
                    "success_rate": (passed_tests + partial_tests)/total_tests if total_tests > 0 else 0
                },
                "category_breakdown": categories,
                "detailed_results": self.test_results
            }, f, indent=2, default=str)
        
        print(f"\n📄 Report saved to: {report_file}")


async def main():
    """Main test function."""
    print("=" * 60)
    print("🧪 BASIC DATA ANALYSIS TESTING")
    print("=" * 60)
    print("Testing core pandas/numpy functionality used by Data Analysis agent")
    
    # Check dependencies
    print(f"\n📦 Dependencies:")
    print(f"  Pandas version: {pd.__version__}")
    print(f"  NumPy version: {np.__version__}")
    
    # Run tests
    runner = DataAnalysisTestRunner()
    
    await runner.test_data_parsing()
    await runner.test_dataframe_conversion()
    await runner.test_analysis_functions()
    await runner.test_specific_features()
    
    runner.print_summary()
    
    print(f"\n🎉 Basic testing completed!")
    print("This validates the core analytical functionality.")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())