"""Execute database queries"""

import os
import logging


logger = logging.getLogger(__name__)


class DatabaseTool:
    """Database operations tool."""
    
    def __init__(self):
        self.connection_string = os.getenv("DATABASE_URL")
        self._connection = None
    
    def connect(self):
        """Establish database connection."""
        
        import psycopg2
        self._connection = psycopg2.connect(self.connection_string)
        
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """Execute a database query.
        
        Args:
            query: SQL query
            params: Query parameters
            
        Returns:
            Query results as list of dictionaries
        """
        try:
            if not self._connection:
                self.connect()
                
            cursor = self._connection.cursor()
            cursor.execute(query, params or ())
            
            # Fetch column names
            columns = [desc[0] for desc in cursor.description] if cursor.description else []
            
            # Fetch results
            results = []
            for row in cursor.fetchall():
                results.append(dict(zip(columns, row)))
                
            return results
        except Exception as e:
            logger.error(f"Database query error: {str(e)}")
            return []
    
    def close(self):
        """Close database connection."""
        if self._connection:
            self._connection.close()
            self._connection = None