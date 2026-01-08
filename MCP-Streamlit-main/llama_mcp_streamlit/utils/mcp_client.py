import json
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from typing import Any, List
import logging

logger = logging.getLogger(__name__)

class MCPClient:
    def __init__(self, server_params: StdioServerParameters):
        self.server_params = server_params
        self.session = None
        self._client = None
        self.read = None
        self.write = None
        self._connected = False

    async def __aenter__(self):
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()

    async def connect(self):
        """Kết nối đến MCP server với error handling tốt hơn"""
        try:
            logger.info(f"Connecting to MCP server with params: {self.server_params}")
            
            # Tạo stdio client
            self._client = stdio_client(self.server_params)
            
            # Kết nối với timeout
            try:
                self.read, self.write = await asyncio.wait_for(
                    self._client.__aenter__(), 
                    timeout=10.0
                )
            except asyncio.TimeoutError:
                logger.error("Timeout khi kết nối đến MCP server")
                raise ConnectionError("MCP server connection timeout")
            
            # Tạo session
            session = ClientSession(self.read, self.write)
            self.session = await session.__aenter__()
            
            # Initialize session với timeout
            try:
                await asyncio.wait_for(self.session.initialize(), timeout=10.0)
                self._connected = True
                logger.info("MCP client connected successfully")
            except asyncio.TimeoutError:
                logger.error("Timeout khi initialize MCP session")
                raise ConnectionError("MCP session initialization timeout")
                
        except Exception as e:
            logger.error(f"Failed to connect to MCP server: {e}")
            await self.close()  # Cleanup nếu có lỗi
            raise

    async def close(self):
        """Đóng kết nối MCP client an toàn"""
        try:
            self._connected = False
            
            if self.session:
                try:
                    await self.session.__aexit__(None, None, None)
                except Exception as e:
                    logger.warning(f"Error closing session: {e}")
                finally:
                    self.session = None
            
            if self._client:
                try:
                    await self._client.__aexit__(None, None, None)
                except Exception as e:
                    logger.warning(f"Error closing client: {e}")
                finally:
                    self._client = None
                    
            self.read = None
            self.write = None
            logger.info("MCP client closed successfully")
            
        except Exception as e:
            logger.error(f"Error during MCP client cleanup: {e}")

    async def get_available_tools(self) -> List[Any]:
        """Lấy danh sách tools với error handling"""
        if not self.session or not self._connected:
            raise RuntimeError("Not connected to MCP server")

        try:
            tools_response = await asyncio.wait_for(
                self.session.list_tools(), 
                timeout=5.0
            )
            
            # Parse response đúng cách
            if hasattr(tools_response, 'tools'):
                return tools_response.tools
            elif isinstance(tools_response, tuple) and len(tools_response) >= 2:
                return tools_response[1]
            else:
                logger.warning(f"Unexpected tools response format: {tools_response}")
                return []
                
        except asyncio.TimeoutError:
            logger.error("Timeout khi lấy danh sách tools")
            return []
        except Exception as e:
            logger.error(f"Error getting tools: {e}")
            return []

    def call_tool(self, tool_name: str) -> Any:
        """Tạo callable function cho tool"""
        if not self.session or not self._connected:
            raise RuntimeError("Not connected to MCP server")

        async def callable_func(*args, **kwargs):
            try:
                logger.info(f"Calling tool {tool_name} with args: {kwargs}")
                
                response = await asyncio.wait_for(
                    self.session.call_tool(tool_name, arguments=kwargs),
                    timeout=30.0
                )
                
                if response and response.content and len(response.content) > 0:
                    return response.content[0].text
                else:
                    logger.warning(f"Empty response from tool {tool_name}")
                    return "No response from tool"
                    
            except asyncio.TimeoutError:
                logger.error(f"Timeout khi gọi tool {tool_name}")
                return f"Tool {tool_name} timeout"
            except Exception as e:
                logger.error(f"Error calling tool {tool_name}: {e}")
                return f"Error: {str(e)}"

        return callable_func

    @property
    def is_connected(self) -> bool:
        """Kiểm tra trạng thái kết nối"""
        return self._connected and self.session is not None
