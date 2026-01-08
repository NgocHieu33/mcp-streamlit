# llama_mcp_streamlit/ui/chat_ui.py

import streamlit as st
from utils.agent import agent_loop
import logging # Thêm logging để xem lỗi (nếu có)

logger = logging.getLogger(__name__)

# ==================================================================
# THAY ĐỔI 1: Thêm `model_provider` vào chữ ký hàm
# ==================================================================
async def chat_ui(client, tools, selected_model, model_provider):
    st.markdown("<h2 style='text-align: center;'>💬 Model Context Protocol</h2>", unsafe_allow_html=True)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:
        role = message["role"]
        content = message["content"]

        avatar = "🧑‍💻" if role == "user" else "🤖"
        with st.chat_message(role, avatar=avatar):
            # Xử lý xuống dòng cho nội dung (giữ nguyên định dạng markdown)
            st.markdown(content, unsafe_allow_html=True)

    user_input = st.chat_input("✍️ Nhập câu hỏi hoặc yêu cầu dữ liệu...")
    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})

        with st.chat_message("user", avatar="🧑‍💻"):
            st.markdown(user_input)

        # ==================================================================
        # THAY ĐỔI 2: Luôn gọi agent_loop và truyền `model_provider`
        # `agent_loop` (đã sửa) sẽ tự biết phải làm gì
        # ==================================================================
        try:
            with st.spinner("🤖 AI đang suy nghĩ..."):
                response, messages = await agent_loop(
                    query=user_input, 
                    tools=tools, 
                    client=client, 
                    model_provider=model_provider, # <-- ĐÃ THÊM
                    messages=st.session_state.messages, 
                    model=selected_model
                )
            
            # Cập nhật lịch sử chat
            st.session_state.messages = messages
            
            # Hiển thị câu trả lời cuối cùng
            with st.chat_message("assistant", avatar="🤖"):
                st.markdown(response, unsafe_allow_html=True)

        except Exception as e:
            logger.error(f"❌ Lỗi nghiêm trọng trong chat_ui khi gọi agent_loop: {e}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            st.error(f"Đã xảy ra lỗi: {e}")