# utils/sql_tool.py
import asyncio
import psycopg2
from psycopg2.extras import RealDictCursor
import logging
import json
from datetime import datetime, date
from decimal import Decimal

logger = logging.getLogger(__name__)

# Database connection parameters
db_params = {
    "host": "postgres",
    "port": 5432,
    "database": "postgres",
    "user": "postgres",
    "password": "123456"
}
def json_serial(obj):
    """JSON serializer cho các object không serialize được mặc định"""
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError(f"Type {type(obj)} not serializable")
async def sql_query_handler(query: str, **kwargs):
    """
    Hàm xử lý yêu cầu truy vấn SQL từ AI.
    Args:
        query: SQL query string
        **kwargs: Additional parameters (for future use)
    Returns:
        JSON string với kết quả query
    """
    logger.info(f"Executing SQL query: {query[:200]}...")
    def execute_query():
        """Thực thi query trong thread pool"""
        try:
            # Kết nối database
            with psycopg2.connect(**db_params, cursor_factory=RealDictCursor) as conn:
                with conn.cursor() as cur:
                    # Thực thi query
                    cur.execute(query)
                    # Kiểm tra query có trả về kết quả không
                    if cur.description:
                        # SELECT query - có kết quả
                        results = cur.fetchall()
                        # Convert RealDictRow to dict
                        results = [dict(row) for row in results]
                        logger.info(f"✓ Query returned {len(results)} rows")
                        return {
                            "status": "success",
                            "row_count": len(results),
                            "data": results
                        }
                    else:
                        # INSERT, UPDATE, DELETE - không có kết quả trả về
                        conn.commit()
                        affected = cur.rowcount                     
                        logger.info(f"✓ Query affected {affected} rows")                     
                        return {
                            "status": "success",
                            "affected_rows": affected,
                            "message": f"Query executed successfully. {affected} rows affected."
                        }                    
        except psycopg2.Error as db_error:
            # Database errors
            logger.error(f"❌ Database error: {db_error}")
            logger.error(f"Query: {query}")           
            return {
                "status": "error",
                "error_type": "database_error",
                "error": str(db_error),
                "query": query
            }           
        except Exception as e:
            # Other errors
            logger.error(f"❌ Unexpected error: {e}")
            logger.error(f"Query: {query}")          
            return {
                "status": "error",
                "error_type": "unexpected_error",
                "error": str(e),
                "query": query
            }
    # Chạy query trong thread pool để không block async
    result = await asyncio.to_thread(execute_query)
    # Convert to JSON string cho AI
    json_result = json.dumps(result, ensure_ascii=False, default=json_serial, indent=2)
    logger.info(f"Returning result: {json_result[:500]}...")
    return json_result