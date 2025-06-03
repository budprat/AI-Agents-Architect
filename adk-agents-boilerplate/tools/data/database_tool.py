import asyncpg
import aiomysql
import motor.motor_asyncio
from typing import Dict, Any, List, Optional
from ..base_tool import BaseTool, ToolResponse
from ..tool_registry import ToolRegistry
import logging
import json

logger = logging.getLogger(__name__)


class DatabaseTool(BaseTool):
    """Universal database tool supporting multiple database types."""
    
    def __init__(self):
        super().__init__(
            name="database",
            description="Connect and query various database systems",
            parameters={
                "db_type": {"type": "string", "enum": ["postgresql", "mysql", "mongodb"]},
                "operation": {"type": "string", "enum": ["query", "insert", "update", "delete", "schema"]},
                "connection_string": {"type": "string", "description": "Database connection string"},
                "query": {"type": "string", "description": "Query to execute"},
                "collection": {"type": "string", "description": "Collection/Table name"},
                "data": {"type": "object", "description": "Data for insert/update operations"},
                "filter": {"type": "object", "description": "Filter for update/delete operations"}
            }
        )
        self.capabilities = ["database", "sql", "nosql", "data_retrieval", "data_storage"]
        self.connections = {}
    
    def validate_parameters(self, **kwargs) -> bool:
        """Validate input parameters."""
        if "db_type" not in kwargs or "operation" not in kwargs:
            return False
        
        if "connection_string" not in kwargs:
            return False
        
        operation = kwargs["operation"]
        if operation == "query" and "query" not in kwargs:
            return False
        
        if operation in ["insert", "update", "delete"] and "collection" not in kwargs:
            return False
        
        return True
    
    async def execute(self, **kwargs) -> ToolResponse:
        """Execute database operation."""
        db_type = kwargs["db_type"]
        operation = kwargs["operation"]
        connection_string = kwargs["connection_string"]
        
        try:
            # Get or create connection
            conn = await self._get_connection(db_type, connection_string)
            
            if db_type == "postgresql":
                return await self._execute_postgresql(conn, operation, kwargs)
            elif db_type == "mysql":
                return await self._execute_mysql(conn, operation, kwargs)
            elif db_type == "mongodb":
                return await self._execute_mongodb(conn, operation, kwargs)
            else:
                return ToolResponse(
                    success=False,
                    data=None,
                    error=f"Unsupported database type: {db_type}"
                )
                
        except Exception as e:
            logger.error(f"Database operation failed: {str(e)}")
            return ToolResponse(
                success=False,
                data=None,
                error=str(e)
            )
    
    async def _get_connection(self, db_type: str, connection_string: str):
        """Get or create database connection."""
        conn_key = f"{db_type}:{connection_string}"
        
        if conn_key in self.connections:
            return self.connections[conn_key]
        
        if db_type == "postgresql":
            conn = await asyncpg.connect(connection_string)
        elif db_type == "mysql":
            # Parse connection string for aiomysql
            # This is simplified - in production, use proper parsing
            parts = connection_string.replace("mysql://", "").split("@")
            user_pass = parts[0].split(":")
            host_db = parts[1].split("/")
            
            conn = await aiomysql.create_pool(
                host=host_db[0].split(":")[0],
                port=int(host_db[0].split(":")[1]) if ":" in host_db[0] else 3306,
                user=user_pass[0],
                password=user_pass[1],
                db=host_db[1]
            )
        elif db_type == "mongodb":
            client = motor.motor_asyncio.AsyncIOMotorClient(connection_string)
            conn = client.get_default_database()
        
        self.connections[conn_key] = conn
        return conn
    
    async def _execute_postgresql(self, conn, operation: str, params: Dict[str, Any]) -> ToolResponse:
        """Execute PostgreSQL operations."""
        try:
            if operation == "query":
                query = params["query"]
                rows = await conn.fetch(query)
                
                # Convert to list of dicts
                results = [dict(row) for row in rows]
                
                artifacts = []
                if len(results) > 100:
                    artifacts.append({
                        "type": "json",
                        "name": "query_results.json",
                        "content": json.dumps(results, default=str),
                        "rows": len(results)
                    })
                
                return ToolResponse(
                    success=True,
                    data={
                        "query": query,
                        "rows": results[:100],
                        "total_rows": len(results)
                    },
                    artifacts=artifacts
                )
                
            elif operation == "insert":
                table = params["collection"]
                data = params["data"]
                
                # Build insert query
                columns = list(data.keys())
                values = list(data.values())
                placeholders = [f"${i+1}" for i in range(len(values))]
                
                query = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join(placeholders)}) RETURNING *"
                result = await conn.fetchrow(query, *values)
                
                return ToolResponse(
                    success=True,
                    data={
                        "operation": "insert",
                        "table": table,
                        "inserted": dict(result) if result else None
                    }
                )
                
            elif operation == "schema":
                # Get table schema
                query = """
                SELECT column_name, data_type, is_nullable, column_default
                FROM information_schema.columns
                WHERE table_schema = 'public'
                ORDER BY table_name, ordinal_position
                """
                rows = await conn.fetch(query)
                
                schema_info = [dict(row) for row in rows]
                
                return ToolResponse(
                    success=True,
                    data={
                        "schema": schema_info
                    }
                )
                
        except Exception as e:
            return ToolResponse(
                success=False,
                data=None,
                error=f"PostgreSQL operation failed: {str(e)}"
            )
    
    async def _execute_mysql(self, pool, operation: str, params: Dict[str, Any]) -> ToolResponse:
        """Execute MySQL operations."""
        async with pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                try:
                    if operation == "query":
                        query = params["query"]
                        await cursor.execute(query)
                        results = await cursor.fetchall()
                        
                        return ToolResponse(
                            success=True,
                            data={
                                "query": query,
                                "rows": results[:100],
                                "total_rows": len(results)
                            }
                        )
                        
                    elif operation == "insert":
                        table = params["collection"]
                        data = params["data"]
                        
                        columns = list(data.keys())
                        values = list(data.values())
                        placeholders = ["%s"] * len(values)
                        
                        query = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join(placeholders)})"
                        await cursor.execute(query, values)
                        await conn.commit()
                        
                        return ToolResponse(
                            success=True,
                            data={
                                "operation": "insert",
                                "table": table,
                                "affected_rows": cursor.rowcount
                            }
                        )
                        
                except Exception as e:
                    return ToolResponse(
                        success=False,
                        data=None,
                        error=f"MySQL operation failed: {str(e)}"
                    )
    
    async def _execute_mongodb(self, db, operation: str, params: Dict[str, Any]) -> ToolResponse:
        """Execute MongoDB operations."""
        try:
            collection_name = params.get("collection")
            
            if operation == "query":
                collection = db[collection_name]
                filter_doc = params.get("filter", {})
                
                cursor = collection.find(filter_doc).limit(100)
                results = []
                async for doc in cursor:
                    doc["_id"] = str(doc["_id"])  # Convert ObjectId to string
                    results.append(doc)
                
                return ToolResponse(
                    success=True,
                    data={
                        "collection": collection_name,
                        "filter": filter_doc,
                        "documents": results,
                        "count": len(results)
                    }
                )
                
            elif operation == "insert":
                collection = db[collection_name]
                data = params["data"]
                
                if isinstance(data, list):
                    result = await collection.insert_many(data)
                    inserted_ids = [str(id) for id in result.inserted_ids]
                else:
                    result = await collection.insert_one(data)
                    inserted_ids = [str(result.inserted_id)]
                
                return ToolResponse(
                    success=True,
                    data={
                        "operation": "insert",
                        "collection": collection_name,
                        "inserted_ids": inserted_ids
                    }
                )
                
            elif operation == "schema":
                # Get collection stats and sample document
                collections = await db.list_collection_names()
                schema_info = []
                
                for coll_name in collections[:10]:  # Limit to first 10 collections
                    collection = db[coll_name]
                    stats = await collection.count_documents({})
                    sample = await collection.find_one()
                    
                    schema_info.append({
                        "collection": coll_name,
                        "document_count": stats,
                        "sample_keys": list(sample.keys()) if sample else []
                    })
                
                return ToolResponse(
                    success=True,
                    data={
                        "database": db.name,
                        "collections": schema_info
                    }
                )
                
        except Exception as e:
            return ToolResponse(
                success=False,
                data=None,
                error=f"MongoDB operation failed: {str(e)}"
            )


# Register the tool
ToolRegistry.register("database", DatabaseTool)