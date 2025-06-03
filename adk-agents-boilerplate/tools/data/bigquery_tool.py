from google.cloud import bigquery
from typing import Dict, Any, List, Optional
import pandas as pd
from ..base_tool import BaseTool, ToolResponse
from ..tool_registry import ToolRegistry
import logging
import json

logger = logging.getLogger(__name__)


class BigQueryTool(BaseTool):
    """BigQuery integration tool inspired by Google's brand search agent."""
    
    def __init__(self):
        super().__init__(
            name="bigquery",
            description="Execute queries and manage data in Google BigQuery",
            parameters={
                "operation": {"type": "string", "enum": ["query", "insert", "create_table", "get_schema"]},
                "query": {"type": "string", "description": "SQL query to execute"},
                "dataset_id": {"type": "string", "description": "BigQuery dataset ID"},
                "table_id": {"type": "string", "description": "BigQuery table ID"},
                "data": {"type": "array", "description": "Data to insert"},
                "schema": {"type": "array", "description": "Table schema for creation"}
            }
        )
        self.capabilities = ["bigquery", "data_retrieval", "data_storage", "sql_query"]
        self.client = None
    
    def validate_parameters(self, **kwargs) -> bool:
        """Validate input parameters."""
        operation = kwargs.get("operation")
        if not operation:
            return False
        
        if operation == "query" and "query" not in kwargs:
            return False
        
        if operation in ["insert", "create_table", "get_schema"]:
            if "dataset_id" not in kwargs or "table_id" not in kwargs:
                return False
        
        return True
    
    async def execute(self, **kwargs) -> ToolResponse:
        """Execute BigQuery operation."""
        operation = kwargs["operation"]
        
        try:
            # Initialize BigQuery client
            if not self.client:
                self.client = bigquery.Client()
            
            if operation == "query":
                return await self._execute_query(kwargs)
            elif operation == "insert":
                return await self._insert_data(kwargs)
            elif operation == "create_table":
                return await self._create_table(kwargs)
            elif operation == "get_schema":
                return await self._get_schema(kwargs)
            else:
                return ToolResponse(
                    success=False,
                    data=None,
                    error=f"Unknown operation: {operation}"
                )
                
        except Exception as e:
            logger.error(f"BigQuery operation failed: {str(e)}")
            return ToolResponse(
                success=False,
                data=None,
                error=str(e)
            )
    
    async def _execute_query(self, params: Dict[str, Any]) -> ToolResponse:
        """Execute a BigQuery query."""
        query = params["query"]
        
        try:
            # Run query
            query_job = self.client.query(query)
            results = query_job.result()
            
            # Convert to list of dicts
            rows = []
            for row in results:
                rows.append(dict(row))
            
            # Create DataFrame for analysis
            df = pd.DataFrame(rows) if rows else pd.DataFrame()
            
            # Generate artifacts for large results
            artifacts = []
            if len(rows) > 100:
                artifacts.append({
                    "type": "csv",
                    "name": "query_results.csv",
                    "content": df.to_csv(index=False),
                    "rows": len(rows)
                })
            
            return ToolResponse(
                success=True,
                data={
                    "query": query,
                    "rows": rows[:100],  # Limit to first 100 rows in response
                    "total_rows": len(rows),
                    "columns": list(df.columns) if not df.empty else []
                },
                metadata={
                    "bytes_processed": query_job.total_bytes_processed,
                    "query_time_ms": query_job.slot_millis
                },
                artifacts=artifacts
            )
            
        except Exception as e:
            return ToolResponse(
                success=False,
                data=None,
                error=f"Query failed: {str(e)}"
            )
    
    async def _insert_data(self, params: Dict[str, Any]) -> ToolResponse:
        """Insert data into BigQuery table."""
        dataset_id = params["dataset_id"]
        table_id = params["table_id"]
        data = params["data"]
        
        try:
            table_ref = self.client.dataset(dataset_id).table(table_id)
            table = self.client.get_table(table_ref)
            
            # Insert rows
            errors = self.client.insert_rows_json(table, data)
            
            if errors:
                return ToolResponse(
                    success=False,
                    data=None,
                    error=f"Insert failed: {errors}"
                )
            
            return ToolResponse(
                success=True,
                data={
                    "dataset_id": dataset_id,
                    "table_id": table_id,
                    "rows_inserted": len(data)
                },
                metadata={
                    "table_location": table.location,
                    "table_size_bytes": table.num_bytes
                }
            )
            
        except Exception as e:
            return ToolResponse(
                success=False,
                data=None,
                error=f"Insert failed: {str(e)}"
            )
    
    async def _create_table(self, params: Dict[str, Any]) -> ToolResponse:
        """Create a new BigQuery table."""
        dataset_id = params["dataset_id"]
        table_id = params["table_id"]
        schema = params["schema"]
        
        try:
            # Convert schema to BigQuery format
            bq_schema = []
            for field in schema:
                bq_field = bigquery.SchemaField(
                    field["name"],
                    field["type"],
                    mode=field.get("mode", "NULLABLE"),
                    description=field.get("description", "")
                )
                bq_schema.append(bq_field)
            
            # Create table
            table_ref = self.client.dataset(dataset_id).table(table_id)
            table = bigquery.Table(table_ref, schema=bq_schema)
            table = self.client.create_table(table)
            
            return ToolResponse(
                success=True,
                data={
                    "dataset_id": dataset_id,
                    "table_id": table_id,
                    "table_path": table.path,
                    "created": True
                },
                metadata={
                    "location": table.location,
                    "creation_time": table.created.isoformat()
                }
            )
            
        except Exception as e:
            return ToolResponse(
                success=False,
                data=None,
                error=f"Table creation failed: {str(e)}"
            )
    
    async def _get_schema(self, params: Dict[str, Any]) -> ToolResponse:
        """Get schema of a BigQuery table."""
        dataset_id = params["dataset_id"]
        table_id = params["table_id"]
        
        try:
            table_ref = self.client.dataset(dataset_id).table(table_id)
            table = self.client.get_table(table_ref)
            
            # Extract schema information
            schema_info = []
            for field in table.schema:
                schema_info.append({
                    "name": field.name,
                    "type": field.field_type,
                    "mode": field.mode,
                    "description": field.description
                })
            
            return ToolResponse(
                success=True,
                data={
                    "dataset_id": dataset_id,
                    "table_id": table_id,
                    "schema": schema_info,
                    "num_rows": table.num_rows,
                    "num_bytes": table.num_bytes
                },
                metadata={
                    "location": table.location,
                    "created": table.created.isoformat(),
                    "modified": table.modified.isoformat()
                }
            )
            
        except Exception as e:
            return ToolResponse(
                success=False,
                data=None,
                error=f"Schema retrieval failed: {str(e)}"
            )


# Register the tool
ToolRegistry.register("bigquery", BigQueryTool)