import pandas as pd
import numpy as np
from typing import Dict, Any, List, Optional
import json
from ..base_tool import BaseTool, ToolResponse
from ..tool_registry import ToolRegistry
import logging

logger = logging.getLogger(__name__)


class DataProcessorTool(BaseTool):
    """Data processing and analysis tool for product data enhancement."""
    
    def __init__(self):
        super().__init__(
            name="data_processor",
            description="Process and enhance data for search optimization",
            parameters={
                "operation": {"type": "string", "enum": ["analyze", "enhance", "generate_keywords", "clean", "transform"]},
                "data": {"type": "array", "description": "Input data to process"},
                "options": {"type": "object", "description": "Processing options"},
                "target_field": {"type": "string", "description": "Field to process or enhance"}
            }
        )
        self.capabilities = ["data_processing", "keyword_generation", "data_enhancement", "analytics"]
    
    def validate_parameters(self, **kwargs) -> bool:
        """Validate input parameters."""
        if "operation" not in kwargs:
            return False
        
        if "data" not in kwargs:
            return False
        
        return True
    
    async def execute(self, **kwargs) -> ToolResponse:
        """Execute data processing operation."""
        operation = kwargs["operation"]
        data = kwargs["data"]
        options = kwargs.get("options", {})
        
        try:
            # Convert to DataFrame for processing
            df = pd.DataFrame(data)
            
            if operation == "analyze":
                return await self._analyze_data(df, options)
            elif operation == "enhance":
                return await self._enhance_data(df, kwargs.get("target_field"), options)
            elif operation == "generate_keywords":
                return await self._generate_keywords(df, kwargs.get("target_field"), options)
            elif operation == "clean":
                return await self._clean_data(df, options)
            elif operation == "transform":
                return await self._transform_data(df, options)
            else:
                return ToolResponse(
                    success=False,
                    data=None,
                    error=f"Unknown operation: {operation}"
                )
                
        except Exception as e:
            logger.error(f"Data processing failed: {str(e)}")
            return ToolResponse(
                success=False,
                data=None,
                error=str(e)
            )
    
    async def _analyze_data(self, df: pd.DataFrame, options: Dict[str, Any]) -> ToolResponse:
        """Analyze data for insights."""
        analysis = {
            "shape": df.shape,
            "columns": list(df.columns),
            "dtypes": df.dtypes.to_dict(),
            "missing_values": df.isnull().sum().to_dict(),
            "summary_stats": {}
        }
        
        # Numeric column statistics
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            analysis["summary_stats"]["numeric"] = df[numeric_cols].describe().to_dict()
        
        # Categorical column statistics
        categorical_cols = df.select_dtypes(include=['object']).columns
        if len(categorical_cols) > 0:
            cat_stats = {}
            for col in categorical_cols:
                cat_stats[col] = {
                    "unique_values": df[col].nunique(),
                    "top_values": df[col].value_counts().head(5).to_dict()
                }
            analysis["summary_stats"]["categorical"] = cat_stats
        
        # Data quality metrics
        analysis["data_quality"] = {
            "completeness": 1 - (df.isnull().sum().sum() / (df.shape[0] * df.shape[1])),
            "duplicate_rows": df.duplicated().sum(),
            "empty_strings": sum((df[col] == "").sum() for col in categorical_cols)
        }
        
        return ToolResponse(
            success=True,
            data=analysis,
            metadata={
                "rows_analyzed": len(df),
                "columns_analyzed": len(df.columns)
            }
        )
    
    async def _enhance_data(self, df: pd.DataFrame, target_field: str, options: Dict[str, Any]) -> ToolResponse:
        """Enhance data quality and completeness."""
        if not target_field or target_field not in df.columns:
            return ToolResponse(
                success=False,
                data=None,
                error=f"Target field '{target_field}' not found in data"
            )
        
        enhanced_df = df.copy()
        enhancements = []
        
        # Fill missing values
        if options.get("fill_missing", True):
            missing_count = enhanced_df[target_field].isnull().sum()
            if missing_count > 0:
                fill_method = options.get("fill_method", "mode")
                if fill_method == "mode":
                    fill_value = enhanced_df[target_field].mode()[0] if not enhanced_df[target_field].mode().empty else ""
                elif fill_method == "mean":
                    fill_value = enhanced_df[target_field].mean()
                else:
                    fill_value = options.get("fill_value", "")
                
                enhanced_df[target_field].fillna(fill_value, inplace=True)
                enhancements.append(f"Filled {missing_count} missing values with {fill_method}")
        
        # Standardize text
        if options.get("standardize_text", True) and enhanced_df[target_field].dtype == 'object':
            enhanced_df[target_field] = enhanced_df[target_field].str.strip()
            enhanced_df[target_field] = enhanced_df[target_field].str.replace(r'\s+', ' ', regex=True)
            enhancements.append("Standardized text formatting")
        
        # Add derived fields
        if options.get("add_derived_fields", False):
            if enhanced_df[target_field].dtype == 'object':
                enhanced_df[f"{target_field}_length"] = enhanced_df[target_field].str.len()
                enhanced_df[f"{target_field}_word_count"] = enhanced_df[target_field].str.split().str.len()
                enhancements.append("Added text length and word count fields")
        
        # Convert back to list of dicts
        enhanced_data = enhanced_df.to_dict('records')
        
        artifacts = []
        if len(enhanced_data) > 100:
            artifacts.append({
                "type": "json",
                "name": "enhanced_data.json",
                "content": json.dumps(enhanced_data, default=str),
                "rows": len(enhanced_data)
            })
        
        return ToolResponse(
            success=True,
            data={
                "enhanced_data": enhanced_data[:100],  # Limit response size
                "total_rows": len(enhanced_data),
                "enhancements": enhancements
            },
            metadata={
                "original_rows": len(df),
                "enhanced_rows": len(enhanced_df),
                "enhancements_applied": len(enhancements)
            },
            artifacts=artifacts
        )
    
    async def _generate_keywords(self, df: pd.DataFrame, target_field: str, options: Dict[str, Any]) -> ToolResponse:
        """Generate keywords for search optimization."""
        if not target_field or target_field not in df.columns:
            return ToolResponse(
                success=False,
                data=None,
                error=f"Target field '{target_field}' not found in data"
            )
        
        # Extract text data
        texts = df[target_field].dropna().astype(str).tolist()
        
        # Simple keyword extraction (in production, use NLP libraries)
        all_keywords = []
        keyword_freq = {}
        
        for text in texts:
            # Simple tokenization and cleaning
            words = text.lower().split()
            words = [w.strip('.,!?;:"') for w in words]
            words = [w for w in words if len(w) > 3]  # Filter short words
            
            # Count frequencies
            for word in words:
                keyword_freq[word] = keyword_freq.get(word, 0) + 1
            
            all_keywords.extend(words)
        
        # Get top keywords
        top_keywords = sorted(keyword_freq.items(), key=lambda x: x[1], reverse=True)
        
        # Generate keyword suggestions per row
        suggestions = []
        for idx, row in df.iterrows():
            text = str(row.get(target_field, ""))
            if text:
                text_words = set(text.lower().split())
                # Find related keywords not in the text
                related = [kw for kw, freq in top_keywords[:20] if kw not in text_words][:5]
                suggestions.append({
                    "index": idx,
                    "original_text": text[:100],
                    "suggested_keywords": related
                })
        
        return ToolResponse(
            success=True,
            data={
                "top_keywords": dict(top_keywords[:50]),
                "keyword_suggestions": suggestions[:20],
                "total_unique_keywords": len(keyword_freq),
                "total_texts_processed": len(texts)
            },
            metadata={
                "field_processed": target_field,
                "min_keyword_length": 3
            }
        )
    
    async def _clean_data(self, df: pd.DataFrame, options: Dict[str, Any]) -> ToolResponse:
        """Clean data by removing duplicates and fixing issues."""
        cleaned_df = df.copy()
        cleaning_steps = []
        
        # Remove duplicates
        if options.get("remove_duplicates", True):
            before_count = len(cleaned_df)
            cleaned_df.drop_duplicates(inplace=True)
            after_count = len(cleaned_df)
            if before_count > after_count:
                cleaning_steps.append(f"Removed {before_count - after_count} duplicate rows")
        
        # Handle missing values
        if options.get("handle_missing", True):
            for col in cleaned_df.columns:
                missing_count = cleaned_df[col].isnull().sum()
                if missing_count > 0:
                    if cleaned_df[col].dtype in ['float64', 'int64']:
                        cleaned_df[col].fillna(cleaned_df[col].mean(), inplace=True)
                    else:
                        cleaned_df[col].fillna("", inplace=True)
                    cleaning_steps.append(f"Filled {missing_count} missing values in {col}")
        
        # Standardize column names
        if options.get("standardize_columns", True):
            cleaned_df.columns = cleaned_df.columns.str.lower().str.replace(' ', '_')
            cleaning_steps.append("Standardized column names")
        
        # Convert to consistent types
        if options.get("fix_types", True):
            for col in cleaned_df.columns:
                if cleaned_df[col].dtype == 'object':
                    # Try to convert to numeric if possible
                    try:
                        cleaned_df[col] = pd.to_numeric(cleaned_df[col])
                        cleaning_steps.append(f"Converted {col} to numeric type")
                    except:
                        pass
        
        cleaned_data = cleaned_df.to_dict('records')
        
        return ToolResponse(
            success=True,
            data={
                "cleaned_data": cleaned_data[:100],
                "total_rows": len(cleaned_data),
                "cleaning_steps": cleaning_steps
            },
            metadata={
                "original_rows": len(df),
                "cleaned_rows": len(cleaned_df),
                "steps_applied": len(cleaning_steps)
            }
        )
    
    async def _transform_data(self, df: pd.DataFrame, options: Dict[str, Any]) -> ToolResponse:
        """Transform data structure based on options."""
        transformed_df = df.copy()
        transformations = []
        
        # Pivot operation
        if "pivot" in options:
            pivot_config = options["pivot"]
            try:
                transformed_df = transformed_df.pivot(
                    index=pivot_config.get("index"),
                    columns=pivot_config.get("columns"),
                    values=pivot_config.get("values")
                )
                transformations.append("Applied pivot transformation")
            except Exception as e:
                logger.warning(f"Pivot failed: {str(e)}")
        
        # Aggregation
        if "aggregate" in options:
            agg_config = options["aggregate"]
            group_by = agg_config.get("group_by", [])
            agg_funcs = agg_config.get("functions", {})
            
            if group_by and agg_funcs:
                transformed_df = transformed_df.groupby(group_by).agg(agg_funcs).reset_index()
                transformations.append(f"Aggregated by {group_by}")
        
        # Add calculated fields
        if "calculations" in options:
            for calc in options["calculations"]:
                field_name = calc.get("name")
                expression = calc.get("expression")
                if field_name and expression:
                    try:
                        transformed_df[field_name] = eval(expression, {"df": transformed_df, "np": np})
                        transformations.append(f"Added calculated field: {field_name}")
                    except Exception as e:
                        logger.warning(f"Calculation failed for {field_name}: {str(e)}")
        
        transformed_data = transformed_df.to_dict('records')
        
        return ToolResponse(
            success=True,
            data={
                "transformed_data": transformed_data[:100],
                "total_rows": len(transformed_data),
                "transformations": transformations,
                "new_shape": transformed_df.shape
            },
            metadata={
                "original_shape": df.shape,
                "transformed_shape": transformed_df.shape,
                "transformations_applied": len(transformations)
            }
        )


# Register the tool
ToolRegistry.register("data_processor", DataProcessorTool)