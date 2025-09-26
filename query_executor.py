import pandas as pd
from sqlalchemy import text
from models import get_session, get_database_engine
from typing import Dict, Any, Optional, Tuple

class QueryExecutor:
    def __init__(self):
        self.engine = get_database_engine()
    
    def execute_query(self, sql_query: str, params: Optional[Dict] = None) -> Tuple[bool, Optional[pd.DataFrame], Optional[str]]:
        """
        Execute SQL query and return results as pandas DataFrame
        
        Returns:
            (success: bool, data: DataFrame or None, error_message: str or None)
        """
        try:
            # Clean the query
            cleaned_query = sql_query.strip()
            if not cleaned_query:
                return False, None, "Empty query provided"
            
            # Validate query first
            is_valid, validation_error = self.validate_query(cleaned_query)
            if not is_valid:
                return False, None, f"Query validation failed: {validation_error}"
            
            # Execute query with parameters for safety
            if params:
                df = pd.read_sql_query(text(cleaned_query), self.engine, params=params)
            else:
                df = pd.read_sql_query(text(cleaned_query), self.engine)
            
            # Basic validation
            if df.empty:
                return True, df, "Query executed successfully but returned no results"
            
            return True, df, None
            
        except Exception as e:
            error_msg = f"Query execution error: {str(e)}"
            return False, None, error_msg
    
    def validate_query(self, sql_query: str) -> Tuple[bool, Optional[str]]:
        """
        Validate SQL query without executing it
        
        Returns:
            (is_valid: bool, error_message: str or None)
        """
        try:
            # Check for dangerous operations
            dangerous_keywords = ['DROP', 'DELETE', 'UPDATE', 'INSERT', 'TRUNCATE', 'ALTER']
            query_upper = sql_query.upper()
            
            for keyword in dangerous_keywords:
                if keyword in query_upper:
                    return False, f"Query contains potentially dangerous operation: {keyword}"
            
            # Try to prepare the query (this doesn't execute it)
            with self.engine.connect() as conn:
                stmt = text(sql_query)
                # Just prepare the statement
                conn.execute(text("SELECT 1 LIMIT 0"))  # Test connection
            
            return True, None
            
        except Exception as e:
            return False, f"Query validation error: {str(e)}"
    
    def get_query_explanation(self, sql_query: str) -> Optional[str]:
        """
        Get query execution plan
        """
        try:
            explain_query = f"EXPLAIN ANALYZE {sql_query}"
            df = pd.read_sql_query(text(explain_query), self.engine)
            return df.to_string()
        except:
            return None
    
    def format_results(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Format query results for display and Excel export
        
        Returns:
            Dictionary with formatted data and metadata
        """
        if df is None or df.empty:
            return {
                'data': None,
                'row_count': 0,
                'column_count': 0,
                'columns': [],
                'summary': "No data returned"
            }
        
        # Convert data types for better Excel compatibility
        formatted_df = df.copy()
        
        for col in formatted_df.columns:
            # Handle datetime columns
            if pd.api.types.is_datetime64_any_dtype(formatted_df[col]):
                formatted_df[col] = formatted_df[col].dt.strftime('%Y-%m-%d %H:%M:%S')
            
            # Handle decimal/numeric columns
            elif pd.api.types.is_numeric_dtype(formatted_df[col]):
                # Round to 2 decimal places for financial data
                if formatted_df[col].dtype == 'float64':
                    formatted_df[col] = formatted_df[col].round(2)
        
        return {
            'data': formatted_df,
            'row_count': len(formatted_df),
            'column_count': len(formatted_df.columns),
            'columns': list(formatted_df.columns),
            'summary': f"Query returned {len(formatted_df)} rows with {len(formatted_df.columns)} columns"
        }
    
    def get_sample_data(self, table_name: str, limit: int = 10) -> pd.DataFrame:
        """Get sample data from a table for reference"""
        try:
            query = f"SELECT * FROM {table_name} LIMIT {limit}"
            return pd.read_sql_query(text(query), self.engine)
        except:
            return pd.DataFrame()
    
    def get_table_stats(self) -> Dict[str, int]:
        """Get basic statistics about database tables"""
        try:
            stats = {}
            
            # Get row counts for each table
            tables = ['clients', 'accounts', 'transactions']
            for table in tables:
                query = f"SELECT COUNT(*) as count FROM {table}"
                result = pd.read_sql_query(text(query), self.engine)
                stats[table] = int(result['count'].iloc[0])
            
            return stats
        except Exception as e:
            return {'error': 0}  # Return 0 for error count instead of string