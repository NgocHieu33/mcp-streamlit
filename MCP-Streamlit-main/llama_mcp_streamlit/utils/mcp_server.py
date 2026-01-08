from mcp import StdioServerParameters
from utils.sql_tool import sql_query_handler
import os 
import logging

logger = logging.getLogger(__name__)

# Cấu hình database dựa trên môi trường
def get_db_config():
    """Lấy cấu hình database dựa trên môi trường"""
    if os.getenv('DOCKER_ENV'):
        # Chạy trong Docker
        return {
            "host": "postgres",  # Tên service trong docker-compose
            "port": 5432,
            "database": "postgres",
            "user": "postgres",
            "password": "123456"
        }
    else:
        # Chạy local
        return {
            "host": "localhost",
            "port": 5433,
            "database": "postgres", 
            "user": "postgres",
            "password": "123456"
        }

db_params = get_db_config()

# Tạo URL kết nối PostgreSQL
db_url = "postgresql://postgres:123456@postgres:5432/postgres"

logger.info(f"Database URL: {db_url}")

# Cấu hình NPX server - sử dụng npx có sẵn trong container
def get_server_params():
    """Lấy server parameters dựa trên môi trường"""
    
    # Thử các đường dẫn npx có thể có
    npx_paths = ["/usr/bin/npx", "/usr/local/bin/npx", "npx"]
    
    for npx_path in npx_paths:
        try:
            # Kiểm tra xem npx có tồn tại không
            if os.path.exists(npx_path) or npx_path == "npx":
                logger.info(f"Using npx at: {npx_path}")
                return StdioServerParameters(
                    command=npx_path,
                    args=[
                        "-y",
                        "@modelcontextprotocol/server-postgres",
                        db_url
                    ],
                    env={
                        "NODE_PATH": "/usr/lib/node_modules:/usr/local/lib/node_modules",
                        "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
                        "NODE_ENV": "production"
                    }
                )
        except Exception as e:
            logger.warning(f"Cannot use npx at {npx_path}: {e}")
            continue
    
    # Fallback: sử dụng node trực tiếp nếu có
    logger.warning("NPX not found, trying alternative approaches...")
    
    # Thử với node trực tiếp
    return StdioServerParameters(
        command="node",
        args=[
            "-e",
            f"""
            const {{ spawn }} = require('child_process');
            const proc = spawn('npx', ['-y', '@modelcontextprotocol/server-postgres', '{db_url}'], {{
                stdio: ['inherit', 'inherit', 'inherit']
            }});
            proc.on('exit', process.exit);
            """
        ],
        env={
            "NODE_PATH": "/usr/lib/node_modules:/usr/local/lib/node_modules",
            "PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
        }
    )

# Lấy server parameters
server_params = get_server_params()

# Đăng ký các tools có sẵn
registered_tools = {
    "sql_query": {
        "description": "Thực hiện truy vấn SQL trên cơ sở dữ liệu PostgreSQL",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Câu truy vấn SQL cần thực hiện"
                },
                "params": {
                    "type": "object",
                    "description": "Các tham số cho câu truy vấn",
                    "default": {}
                }
            },
            "required": ["query"],
        },
        "handler": sql_query_handler,
    },
}

logger.info(f"MCP Server configured with {len(registered_tools)} tools")
