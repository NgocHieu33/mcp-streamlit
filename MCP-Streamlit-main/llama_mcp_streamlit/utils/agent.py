import json
from typing import List
from openai import AsyncOpenAI
from config import DEFAULT_MODEL_ID, SYSTEM_PROMPT
import logging

# ==================
# IMPORTS MỚI
# ==================
import streamlit as st
import google.generativeai as genai
from datetime import datetime  # <-- THÊM MỚI ĐỂ SỬA LỖI NGÀY
import pytz                  # <-- THÊM MỚI ĐỂ SỬA LỖI NGÀY

logger = logging.getLogger(__name__)

# ==================
# CHỮ KÝ HÀM ĐÃ ĐƯỢC CẬP NHẬT
# ==================
async def agent_loop(query: str, tools: dict, client: AsyncOpenAI, model_provider: str, messages: List[dict] = None, model: str = DEFAULT_MODEL_ID):

    # =============================================================
    # PATH 1: LOGIC MỚI CHO GOOGLE GEMINI (Hỏi đáp chung)
    # =============================================================
    if model_provider == "Google Gemini (Hỏi đáp chung)":
        logger.info("🤖 Đang chạy luồng Google Gemini (Hỏi đáp chung)")
        
        # Lấy API key từ session state (do sidebar.py lưu)
        gemini_key = st.session_state.get("gemini_api_key")
        if not gemini_key:
            logger.error("❌ Không tìm thấy API Key của Google Gemini trong session state")
            return "Lỗi: Không tìm thấy API Key của Google Gemini. Vui lòng nhập ở thanh bên.", messages or []

        try:
            genai.configure(api_key=gemini_key)

            # ==================================================
            # ### BẮT ĐẦU SỬA LỖI NGÀY THÁNG ###
            
            # 1. Lấy ngày giờ hiện tại của Việt Nam (GMT+7)
            vn_tz = pytz.timezone('Asia/Ho_Chi_Minh') 
            now_vn = datetime.now(vn_tz).strftime('%A, ngày %d tháng %m năm %Y, %H:%M:%S %Z') 

            # 2. Tạo một chỉ dẫn hệ thống để "báo" cho AI biết ngày giờ
            system_instruction = f"Bạn là một trợ lý AI hữu ích. Hôm nay là: {now_vn}. Hãy sử dụng thông tin này để trả lời bất kỳ câu hỏi nào liên quan đến thời gian (ví dụ: 'hôm nay', 'ngày mai', 'bao nhiêu ngày nữa')."

            # 3. Khởi tạo model VỚI chỉ dẫn hệ thống
            model = genai.GenerativeModel(
                'gemini-2.5-flash', # <-- Sửa lại model name cho đúng
                system_instruction=system_instruction 
            )
            
            # ### KẾT THÚC SỬA LỖI NGÀY THÁNG ###
            # ==================================================
            
            # Xây dựng lịch sử chat cho Gemini (lọc bỏ tool calls)
            gemini_history = []
            if messages: # `messages` là lịch sử TRƯỚC câu hỏi mới
                for msg in messages:
                    if msg["role"] in ("user", "assistant"):
                        if msg.get("tool_calls"): continue # Bỏ qua tin nhắn gọi tool
                        if msg.get("content") is None: continue # Bỏ qua tin nhắn rỗng
                        gemini_history.append({
                            "role": "model" if msg["role"] == "assistant" else "user",
                            "parts": [msg["content"]]
                        })
            
            # Bắt đầu chat session VỚI lịch sử
            chat_session = model.start_chat(history=gemini_history)
            
            # Gửi câu hỏi MỚI
            response = await chat_session.send_message_async(query)
            response_text = response.text
            
            # Cập nhật lại danh sách messages đầy đủ để trả về
            if messages is None:
                messages = []
            messages.append({"role": "user", "content": query})
            messages.append({"role": "assistant", "content": response_text})
            
            logger.info(f"✅ Gemini trả lời: {response_text[:100]}...")
            return response_text, messages

        except Exception as e:
            logger.error(f"❌ Lỗi khi gọi Google Gemini: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            return f"Lỗi khi gọi Google Gemini: {e}", messages or []

    # =============================================================
    # PATH 2: CODE GỐC CỦA BẠN CHO NVIDIA / OLLAMA (Truy vấn CSDL)
    # =============================================================
    elif model_provider == "NVIDIA / Ollama (Truy vấn CSDL)":
        logger.info("🗃️ Đang chạy luồng NVIDIA/Ollama (Truy vấn CSDL)")
        
        if client is None:
             logger.error("❌ Client (AsyncOpenAI) là None cho luồng NVIDIA/Ollama")
             return "Lỗi: Client chưa được khởi tạo. Vui lòng kiểm tra API Endpoint và Key.", messages or []

        # --- BẮT ĐẦU CODE GỐC CỦA BẠN ---
        
        # messages (param) là lịch sử. query (param) là câu hỏi mới.
        # Ta cần xây dựng danh sách message đầy đủ để gửi đi.
        messages_for_call = (
            [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT.format(
                        tools="\n- ".join(
                            [
                                f"{t['name']}: {t['schema']['function']['description']}"
                                for t in tools.values()
                            ]
                        )
                    ),
                },
                {"role": "user", "content": query},
            ]
            if messages is None
            else messages + [{"role": "user", "content": query}] # <-- Sửa logic: Nối lịch sử với câu hỏi mới
        )
        
        # Log để debug
        logger.info(f"📝 User query: {query}")
        logger.info(f"🛠️ Available tools: {list(tools.keys())}")

        # Detect if query is about database data
        data_keywords = [
            "bao nhiêu", "bao nhieu", "how many", "count", "số lượng", "so luong",
            "hiển thị", "hien thi", "show", "display", "liệt kê", "list",
            "bảng", "bang", "table", "sinh viên", "sinh vien", "sinhvien", "student", 
            "well", "wellinfo", "có mấy", "co may", "query", "select", 
            "dữ liệu", "du lieu", "data", "cho tôi", "cho toi", "give me", 
            "xem", "view", "giếng", "gieng", "doan", "đồ án", "do an",
            "đơn hàng", "don hang", "order", "sales", "bán hàng", "ban hang",
            "nhân viên", "nhan vien", "employee", "staff", "lương", "luong", "salary"
        ]
        
        is_data_query = any(keyword in query.lower() for keyword in data_keywords)
        logger.info(f"📊 Is data query: {is_data_query}")

        first_response = await client.chat.completions.create(
            model=model,
            messages=messages_for_call, # Sử dụng danh sách đã xây dựng
            tools=([t["schema"] for t in tools.values()] if len(tools) > 0 else None),
            max_tokens=4096,
            temperature=0,
        )

        stop_reason = (
            "tool_calls"
            if first_response.choices[0].message.tool_calls is not None
            else first_response.choices[0].finish_reason
        )
        
        logger.info(f"🎯 Stop reason: {stop_reason}")
        if first_response.choices[0].message.tool_calls:
            logger.info(f"✅ AI called tools: {[tc.function.name for tc in first_response.choices[0].message.tool_calls]}")
        else:
            logger.warning(f"⚠️ AI did NOT call any tool")

        # ===== FORCE TOOL CALLING IF AI SKIPPED =====
        if stop_reason == "stop" and is_data_query and "sql_query" in tools:
            logger.warning("🔴 AI didn't call tool for data query - FORCING sql_query call")
            
            # Auto-generate SQL query based on user question
            auto_query = None
            query_lower = query.lower()
            
            if ("bảng" in query_lower or "bang" in query_lower or "table" in query_lower) and ("mấy" in query_lower or "may" in query_lower or "có" in query_lower or "co" in query_lower or "list" in query_lower):
                auto_query = "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY tablename;"
                logger.info("📋 Auto-detected: LIST TABLES query")
            elif ("sinh viên" in query_lower or "sinh vien" in query_lower or "sinhvien" in query_lower or "student" in query_lower) and ("bao nhiêu" in query_lower or "bao nhieu" in query_lower or "count" in query_lower or "mấy" in query_lower or "may" in query_lower):
                auto_query = 'SELECT COUNT(*) as total FROM sinhvien_doan;'
                logger.info("🔢 Auto-detected: COUNT STUDENTS query")
            elif ("sinh viên" in query_lower or "sinh vien" in query_lower or "sinhvien" in query_lower or "student" in query_lower) and ("hiển thị" in query_lower or "hien thi" in query_lower or "show" in query_lower or "tất cả" in query_lower or "tat ca" in query_lower or "all" in query_lower):
                auto_query = 'SELECT * FROM sinhvien_doan LIMIT 10;'
                logger.info("👥 Auto-detected: SHOW STUDENTS query")
            elif ("well" in query_lower or "wellinfo" in query_lower or "giếng" in query_lower or "gieng" in query_lower) and ("bao nhiêu" in query_lower or "bao nhieu" in query_lower or "count" in query_lower or "mấy" in query_lower or "may" in query_lower):
                auto_query = "SELECT COUNT(*) as total FROM wellinfo;"
                logger.info("🔢 Auto-detected: COUNT WELLS query")
            elif ("well" in query_lower or "wellinfo" in query_lower or "giếng" in query_lower or "gieng" in query_lower) and ("hiển thị" in query_lower or "hien thi" in query_lower or "show" in query_lower or "tất cả" in query_lower or "tat ca" in query_lower or "all" in query_lower or "select" in query_lower):
                auto_query = "SELECT * FROM wellinfo LIMIT 10;"
                logger.info("🛢️ Auto-detected: SHOW WELLS query")
            elif ("đơn hàng" in query_lower or "don hang" in query_lower or "order" in query_lower or "sales" in query_lower) and ("bao nhiêu" in query_lower or "bao nhieu" in query_lower or "count" in query_lower or "mấy" in query_lower or "may" in query_lower):
                auto_query = "SELECT COUNT(*) as total FROM sales;"
                logger.info("🛒 Auto-detected: COUNT ORDERS query")
            elif ("đơn hàng" in query_lower or "don hang" in query_lower or "order" in query_lower or "sales" in query_lower) and ("hiển thị" in query_lower or "hien thi" in query_lower or "show" in query_lower or "tất cả" in query_lower or "tat ca" in query_lower or "all" in query_lower):
                auto_query = "SELECT * FROM sales ORDER BY ngaydathang DESC LIMIT 10;"
                logger.info("🛒 Auto-detected: SHOW ORDERS query")
            elif ("nhân viên" in query_lower or "nhan vien" in query_lower or "employee" in query_lower) and ("bao nhiêu" in query_lower or "bao nhieu" in query_lower or "count" in query_lower or "mấy" in query_lower or "may" in query_lower):
                auto_query = "SELECT COUNT(*) as total FROM employees;"
                logger.info("👔 Auto-detected: COUNT EMPLOYEES query")
            elif ("nhân viên" in query_lower or "nhan vien" in query_lower or "employee" in query_lower) and ("hiển thị" in query_lower or "hien thi" in query_lower or "show" in query_lower or "tất cả" in query_lower or "tat ca" in query_lower or "all" in query_lower):
                auto_query = "SELECT * FROM employees ORDER BY hoten LIMIT 10;"
                logger.info("👔 Auto-detected: SHOW EMPLOYEES query")
            
            if auto_query:
                logger.info(f"🚀 Auto-generated SQL: {auto_query}")
                
                try:
                    import asyncio
                    callable_tool = tools["sql_query"]["callable"]
                    
                    if asyncio.iscoroutinefunction(callable_tool):
                        tool_result = await callable_tool(query=auto_query)
                    else:
                        tool_result = callable_tool(query=auto_query)
                    
                    logger.info(f"✅ Tool result (first 200 chars): {str(tool_result)[:200]}...")
                    
                    # Parse and enhance tool result
                    enhanced_content = tool_result if isinstance(tool_result, str) else json.dumps(tool_result)
                    
                    try:
                        result_data = json.loads(enhanced_content) if isinstance(enhanced_content, str) else enhanced_content
                        
                        if result_data.get("status") == "success" and "data" in result_data:
                            data_array = result_data.get("data", [])
                            row_count = result_data.get("row_count", len(data_array))
                            
                            if "table_name" in str(data_array) or "tablename" in str(data_array):
                                tables = [item.get('table_name') or item.get('tablename') for item in data_array if isinstance(item, dict)]
                                enhanced_content += f"\n\n[AI HINT: Found {len(tables)} tables: {', '.join(tables)}. Answer: 'Có {len(tables)} bảng: {', '.join(tables)}']"
                                logger.info(f"💡 Added table summary: {len(tables)} tables")
                            
                            elif row_count == 1 and ("count" in str(data_array[0]) or "total" in str(data_array[0])):
                                count_value = data_array[0].get("count") or data_array[0].get("total")
                                enhanced_content += f"\n\n[AI HINT: Count is {count_value}. Answer directly with the number]"
                                logger.info(f"💡 Added count summary: {count_value}")
                            
                            elif "masinhvien" in str(data_array):
                                enhanced_content += f"\n\n[AI HINT: {row_count} students found. Format nicely, NOT raw JSON!]"
                                logger.info(f"💡 Added student data hint: {row_count} records")
                            
                            elif "well_name" in str(data_array):
                                enhanced_content += f"\n\n[AI HINT: {row_count} wells found. Format nicely, NOT raw JSON!]"
                                logger.info(f"💡 Added well data hint: {row_count} records")
                    
                    except Exception as e:
                        logger.warning(f"Could not enhance forced tool result: {e}")
                    
                    # Create a fake tool call ID
                    fake_tool_call_id = "forced_call_001"
                    
                    # Add assistant message with tool call
                    messages_for_call.append({
                        "role": "assistant",
                        "content": None,
                        "tool_calls": [{
                            "id": fake_tool_call_id,
                            "type": "function",
                            "function": {
                                "name": "sql_query",
                                "arguments": json.dumps({"query": auto_query})
                            }
                        }]
                    })
                    
                    # Add tool result with enhancement
                    messages_for_call.append({
                        "role": "tool",
                        "tool_call_id": fake_tool_call_id,
                        "name": "sql_query",
                        "content": enhanced_content
                    })
                    
                    # Get new response with tool result
                    new_response = await client.chat.completions.create(
                        model=model,
                        messages=messages_for_call,
                    )
                    
                    logger.info("✅ Got response after forced tool call")
                    
                    messages_for_call.append({
                        "role": "assistant",
                        "content": new_response.choices[0].message.content
                    })
                    
                    return new_response.choices[0].message.content, messages_for_call
                    
                except Exception as e:
                    logger.error(f"❌ Failed to force tool call: {e}")
                    import traceback
                    logger.error(f"Traceback: {traceback.format_exc()}")
                    # Fall through to normal response

        # ===== NORMAL TOOL CALLING =====
        if stop_reason == "tool_calls":
            # Thêm tin nhắn gọi tool của AI vào lịch sử
            messages_for_call.append(first_response.choices[0].message.model_dump()) # <-- ĐÂY LÀ BẢN SỬA LỖI TỪ TRƯỚC
            
            for tool_call in first_response.choices[0].message.tool_calls:
                logger.info(f"🔧 Tool called: {tool_call.function.name}")
                logger.info(f"📄 Arguments: {tool_call.function.arguments}")
                
                arguments = (
                    json.loads(tool_call.function.arguments)
                    if isinstance(tool_call.function.arguments, str)
                    else tool_call.function.arguments
                )
                
                import asyncio
                callable_tool = tools[tool_call.function.name]["callable"]
                
                if asyncio.iscoroutinefunction(callable_tool):
                    tool_result = await callable_tool(**arguments)
                else:
                    tool_result = callable_tool(**arguments)
                
                logger.info(f"✅ Tool result (first 200 chars): {str(tool_result)[:200]}...")

                # Parse and enhance tool result for better AI understanding
                enhanced_content = tool_result if isinstance(tool_result, str) else json.dumps(tool_result)
                
                # Add human-readable summary for AI
                try:
                    result_data = json.loads(enhanced_content) if isinstance(enhanced_content, str) else enhanced_content
                    
                    if result_data.get("status") == "success" and "data" in result_data:
                        data_array = result_data.get("data", [])
                        row_count = result_data.get("row_count", len(data_array))
                        
                        # Add summary based on query type
                        if "table_name" in str(data_array) or "tablename" in str(data_array):
                            # List tables query
                            tables = [item.get('table_name') or item.get('tablename') for item in data_array if isinstance(item, dict)]
                            enhanced_content += f"\n\n[AI HINT: Found {len(tables)} tables: {', '.join(tables)}. Answer user in Vietnamese: 'Có {len(tables)} bảng: {', '.join(tables)}']"
                            logger.info(f"💡 Added table summary: {len(tables)} tables")
                        
                        elif row_count == 1 and ("count" in str(data_array[0]) or "total" in str(data_array[0])):
                            # Count query
                            count_value = data_array[0].get("count") or data_array[0].get("total") or data_array[0].get("COUNT(*)")
                            enhanced_content += f"\n\n[AI HINT: Count result is {count_value}. Answer directly: 'Có {count_value} [entity]']"
                            logger.info(f"💡 Added count summary: {count_value}")
                        
                        elif "masinhvien" in str(data_array):
                            # Student data query
                            enhanced_content += f"\n\n[AI HINT: Found {row_count} students. Format as numbered list with details, NOT raw JSON!]"
                            logger.info(f"💡 Added student data hint: {row_count} records")
                        
                        elif "well_name" in str(data_array):
                            # Well data query
                            enhanced_content += f"\n\n[AI HINT: Found {row_count} wells. Format as numbered list with details, NOT raw JSON!]"
                            logger.info(f"💡 Added well data hint: {row_count} records")
                        
                        elif "madonhang" in str(data_array) or "tensanpham" in str(data_array) or "order_id" in str(data_array):
                            # Sales data query
                            enhanced_content += f"\n\n[AI CRITICAL INSTRUCTION: You found {row_count} orders. You MUST format them as a numbered list. NEVER show this JSON! Parse it and create a beautiful formatted list with order details for each item. Example format: '1. [Order ID] - [Customer]\\n   • Product: [name]\\n   • Total: [amount] VND']"
                            logger.info(f"💡 Added sales data hint: {row_count} records")
                        
                        elif "hoten" in str(data_array) and "chucvu" in str(data_array) or "employee_id" in str(data_array) or "name" in str(data_array) and "position" in str(data_array):
                            # Employee data query
                            enhanced_content += f"\n\n[AI CRITICAL INSTRUCTION: You found {row_count} employees. You MUST format them as a numbered list. NEVER show this JSON! Parse it and create a beautiful formatted list. Example: '1. [Name] ([Gender])\\n   • Position: [title]\\n   • Department: [dept]\\n   • Salary: [amount] VND']"
                            logger.info(f"💡 Added employee data hint: {row_count} records")
                        
                        elif "madonhang" in str(data_array) or "tensanpham" in str(data_array):
                            # Sales data query
                            enhanced_content += f"\n\n[AI HINT: Found {row_count} orders. Format nicely with order details, NOT raw JSON!]"
                            logger.info(f"💡 Added sales data hint: {row_count} records")
                        
                        elif "hoten" in str(data_array) and "chucvu" in str(data_array):
                            # Employee data query
                            enhanced_content += f"\n\n[AI HINT: Found {row_count} employees. Format nicely with employee details, NOT raw JSON!]"
                            logger.info(f"💡 Added employee data hint: {row_count} records")
                        
                except Exception as e:
                    logger.warning(f"Could not enhance tool result: {e}")
                
                messages_for_call.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_call.function.name,
                    "content": enhanced_content
                })

            new_response = await client.chat.completions.create(
                model=model,
                messages=messages_for_call,
            )

        elif stop_reason == "stop":
            new_response = first_response

        else:
            raise ValueError(f"Unknown stop reason: {stop_reason}")

        messages_for_call.append(
            {"role": "assistant", "content": new_response.choices[0].message.content}
        )

        return new_response.choices[0].message.content, messages_for_call
    
    # =============================================================
    # TRƯỜNG HỢP LỖI KHÔNG XÁC ĐỊNH
    # =============================================================
    else:
        logger.error(f"❌ Nhà cung cấp model không xác định: {model_provider}")
        return "Lỗi: Nhà cung cấp model không xác định. Vui lòng kiểm tra file agent.py.", messages or []