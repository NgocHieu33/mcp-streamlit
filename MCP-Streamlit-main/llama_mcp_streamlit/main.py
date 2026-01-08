import asyncio
import streamlit as st
import logging
from ui.sidebar import sidebar
from ui.chat_ui import chat_ui
from utils.mcp_client import MCPClient
from utils.mcp_server import server_params

# Cấu hình logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def initialize_mcp_client():
    """Khởi tạo MCP client với error handling cải thiện"""
    mcp_client = None
    try:
        logger.info("Initializing MCP client...")
        logger.info(f"Server params command: {server_params.command}")
        logger.info(f"Server params args: {server_params.args}")
        
        # Khởi tạo client
        mcp_client = MCPClient(server_params)
        
        # Thử kết nối với timeout
        await asyncio.wait_for(mcp_client.connect(), timeout=30.0)
        
        logger.info("MCP client connected successfully")
        return mcp_client
        
    except asyncio.TimeoutError:
        logger.error("MCP client initialization timeout")
        if mcp_client:
            await mcp_client.close()
        return None
    except Exception as e:
        logger.error(f"Failed to initialize MCP client: {e}")
        logger.error(f"Error type: {type(e).__name__}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        
        if mcp_client:
            await mcp_client.close()
        return None

async def get_mcp_tools(mcp_client):
    """Lấy danh sách tools - ĐĂNG KÝ CUSTOM SQL_QUERY TOOL"""
    try:
        tools = {}
        
        # ===== THÊM CUSTOM SQL_QUERY TOOL =====
        from utils.sql_tool import sql_query_handler
        
        tools["sql_query"] = {
            "name": "sql_query",
            "callable": sql_query_handler,
            "schema": {
                "type": "function",
                "function": {
                    "name": "sql_query",
                    "description": "Execute SQL queries on PostgreSQL database. Use this to query student data (sinhvien_doan table) and well data (wellinfo table). Always use this tool for any data questions.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "The SQL query to execute (e.g., SELECT * FROM sinhvien_doan)"
                            }
                        },
                        "required": ["query"]
                    }
                }
            }
        }
        logger.info("✓ Added custom sql_query tool")
        
        # ===== THÊM TOOLS TỪ MCP SERVER (NẾU CÓ) =====
        if mcp_client is not None and mcp_client.is_connected:
            try:
                logger.info("Getting tools from MCP server...")
                mcp_tools = await mcp_client.get_available_tools()
                
                for tool in mcp_tools:
                    try:
                        # Skip system tools và tools trùng
                        tool_name = tool.name if hasattr(tool, 'name') else str(tool)
                        
                        if tool_name in ["list_tables", "sql_query"]:
                            logger.info(f"Skipping tool: {tool_name}")
                            continue
                        
                        tool_desc = tool.description if hasattr(tool, 'description') else f"Tool: {tool_name}"
                        tool_schema = tool.inputSchema if hasattr(tool, 'inputSchema') else {}
                        
                        tools[tool_name] = {
                            "name": tool_name,
                            "callable": mcp_client.call_tool(tool_name),
                            "schema": {
                                "type": "function",
                                "function": {
                                    "name": tool_name,
                                    "description": tool_desc,
                                    "parameters": tool_schema,
                                },
                            },
                        }
                        logger.info(f"✓ Added MCP tool: {tool_name}")
                        
                    except Exception as e:
                        logger.error(f"Error processing tool {tool}: {e}")
                        continue
                        
            except Exception as e:
                logger.warning(f"Could not get MCP tools: {e}")
        
        logger.info(f"✓ Total available tools: {list(tools.keys())}")
        return tools
        
    except Exception as e:
        logger.error(f"Failed to get tools: {e}")
        
        # Fallback: Trả về ít nhất sql_query tool
        try:
            from utils.sql_tool import sql_query_handler
            logger.warning("Using fallback: sql_query tool only")
            
            return {
                "sql_query": {
                    "name": "sql_query",
                    "callable": sql_query_handler,
                    "schema": {
                        "type": "function",
                        "function": {
                            "name": "sql_query",
                            "description": "Execute SQL queries on PostgreSQL database",
                            "parameters": {
                                "type": "object",
                                "properties": {
                                    "query": {
                                        "type": "string",
                                        "description": "SQL query to execute"
                                    }
                                },
                                "required": ["query"]
                            }
                        }
                    }
                }
            }
        except Exception as fallback_error:
            logger.error(f"Fallback failed: {fallback_error}")
            return {}

async def main():
    """Main application function với improved error handling"""
    # ===== QUAN TRỌNG: LƯU MCP CLIENT VÀO SESSION STATE =====
    # Không đóng MCP client trong finally block nữa!
    
    try:
        # Cấu hình Streamlit
        st.set_page_config(
            page_title="Llama MCP Streamlit",
            layout="wide",
            initial_sidebar_state="expanded"
        )

        # ==================================================================
        # THAY ĐỔI 1: Nhận 3 giá trị từ sidebar()
        # ==================================================================
        client, selected_model, model_provider = sidebar()
        
        # Initialize MCP connection ONCE và lưu vào session state
        if 'mcp_client' not in st.session_state or st.session_state.mcp_client is None:
            connection_status = st.empty()
            
            with connection_status:
                with st.spinner("🔄 Connecting to MCP server..."):
                    try:
                        # Khởi tạo MCP client
                        mcp_client = await initialize_mcp_client()
                        
                        # Lưu vào session state
                        st.session_state.mcp_client = mcp_client
                        
                        if mcp_client and mcp_client.is_connected:
                            st.success("✅ MCP server connected successfully!")
                            
                            # Lấy tools
                            with st.spinner("🔧 Loading tools..."):
                                tools = await get_mcp_tools(mcp_client)
                                
                            if tools:
                                st.info(f"🛠️ Loaded {len(tools)} tools: {', '.join(tools.keys())}")
                                # Lưu tools vào session state
                                st.session_state.tools = tools
                            else:
                                st.warning("⚠️ No tools available")
                                st.session_state.tools = {}
                        else:
                            st.warning("⚠️ MCP server not connected. Loading custom tools...")
                            tools = await get_mcp_tools(None)
                            st.session_state.tools = tools
                            if tools:
                                st.info(f"🛠️ Loaded {len(tools)} custom tools: {', '.join(tools.keys())}")
                            
                    except Exception as e:
                        st.warning(f"⚠️ MCP connection issue: {str(e)}. Loading custom tools...")
                        tools = await get_mcp_tools(None)
                        st.session_state.tools = tools
                        if tools:
                            st.info(f"🛠️ Loaded {len(tools)} custom tools: {', '.join(tools.keys())}")
                        logger.error(f"MCP connection error: {e}")
        
        # Lấy tools từ session state
        tools = st.session_state.get('tools', {})

        # ==================================================================
        # THAY ĐỔI 2: Truyền `model_provider` vào chat_ui()
        # ==================================================================
        try:
            await chat_ui(client, tools, selected_model, model_provider)
        except Exception as e:
            st.error(f"Chat UI error: {e}")
            logger.error(f"Chat UI error: {e}")
            
    except Exception as e:
        st.error(f"Application error: {e}")
        logger.error(f"Main application error: {e}")
        import traceback
        logger.error(f"Full traceback: {traceback.format_exc()}")

# ===== KHÔNG CLEANUP MCP CLIENT Ở ĐÂY NỮA =====
# MCP client sẽ tồn tại trong suốt session

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
        # Cleanup khi tắt app
        if 'mcp_client' in st.session_state and st.session_state.mcp_client:
            asyncio.run(st.session_state.mcp_client.close())
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        import traceback
        logger.error(f"Fatal traceback: {traceback.format_exc()}")