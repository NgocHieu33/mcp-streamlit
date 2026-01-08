import streamlit as st
from openai import AsyncOpenAI
from config import AVAILABLE_MODELS
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

def sidebar():
    with st.sidebar:
        st.title("Configuration")
        
        # 0. KHỞI TẠO KHO LƯU TRỮ
        if "chat_history_log" not in st.session_state:
            st.session_state.chat_history_log = []

        # ==================================================================
        # 🎨 CSS TÙY CHỈNH (LÀM ĐẸP DANH SÁCH)
        # ==================================================================
        st.markdown("""
            <style>
            /* 1. Nút 'Cuộc trò chuyện mới' (Màu trắng, có viền) */
            section[data-testid="stSidebar"] button[kind="primary"] {
                background-color: white !important;
                color: #31333F !important;
                border: 1px solid #d6d6d6 !important;
                width: 100%;
                text-align: left !important;
                display: flex !important;
                justify-content: flex-start !important;
                padding-left: 15px !important;
            }
            section[data-testid="stSidebar"] button[kind="primary"]:hover {
                border-color: #ff4b4b !important;
                color: #ff4b4b !important;
                background-color: #f0f2f6 !important;
            }

            /* 2. Style cho danh sách lịch sử (Làm phẳng nút, bỏ viền) */
            div[data-testid="stVerticalBlock"] div.stButton > button[kind="secondary"] {
                border: none !important;
                background: transparent !important;
                text-align: left !important;
                box-shadow: none !important;
                padding-left: 0px !important;
            }
            div[data-testid="stVerticalBlock"] div.stButton > button[kind="secondary"]:hover {
                color: #ff4b4b !important;
                background-color: #f9f9f9 !important;
            }

            /* 3. Style cho nút 3 chấm (⋮) */
            div[data-testid="stPopover"] > button {
                border: none !important;
                background: transparent !important;
                padding: 0px !important;
                color: #555 !important;
            }
            div[data-testid="stPopover"] > button:hover {
                color: #ff4b4b !important;
                background-color: #f0f2f6 !important;
            }
            </style>
        """, unsafe_allow_html=True)
        
        # ==================================================================
        # ✨ NÚT TẠO CUỘC TRÒ CHUYỆN MỚI
        # ==================================================================
        if st.button("Cuộc trò chuyện mới", use_container_width=True, type="primary"):
            if "messages" in st.session_state and len(st.session_state.messages) > 0:
                first_question = "Đoạn chat không tên"
                for msg in st.session_state.messages:
                    if msg["role"] == "user":
                        raw_content = msg.get("content")
                        content_str = str(raw_content) if raw_content is not None else ""
                        if len(content_str) > 0:
                            # Lấy 30 ký tự đầu làm tiêu đề
                            first_question = content_str[:30] + "..." if len(content_str) > 30 else content_str
                            break
                
                st.session_state.chat_history_log.insert(0, {
                    "title": first_question,
                    "messages": list(st.session_state.messages)
                })
            
            st.session_state.messages = []
            st.rerun()
            
        # ==================================================================
        # 📜 DANH SÁCH LỊCH SỬ (GIAO DIỆN 3 CHẤM)
        # ==================================================================
        if st.session_state.chat_history_log:
            st.markdown("### 🕒 Lịch sử truy vấn")
            
            # Lặp qua từng mục
            for i, chat in enumerate(st.session_state.chat_history_log):
                
                # Chia cột: 85% cho Tên chat, 15% cho nút 3 chấm
                col1, col2 = st.columns([0.85, 0.15])
                
                with col1:
                    # Nút tiêu đề: Bấm vào là MỞ LẠI ngay
                    if st.button(f"💬 {chat['title']}", key=f"load_{i}", use_container_width=True):
                        st.session_state.messages = list(chat['messages'])
                        st.rerun()
                
                with col2:
                    # Nút 3 chấm (Popover)
                    with st.popover("⋮", use_container_width=True):
                        st.markdown("Tùy chọn:")
                        
                        # Nút Mở lại (trong menu)
                        if st.button("📂 Mở lại", key=f"pop_load_{i}", use_container_width=True):
                            st.session_state.messages = list(chat['messages'])
                            st.rerun()
                            
                        # Nút Xóa (trong menu)
                        if st.button("🗑️ Xóa", key=f"pop_del_{i}", use_container_width=True):
                            st.session_state.chat_history_log.pop(i)
                            st.rerun()

        st.markdown("---")

        # ==================================================================
        # PHẦN CẤU HÌNH (GIỮ NGUYÊN)
        # ==================================================================
        model_provider = st.radio(
            "Bạn muốn hỏi về gì?",
            ("NVIDIA / Ollama (Truy vấn CSDL)", "Google Gemini (Hỏi đáp chung)"),
            key="model_provider_selection"
        )
        
        client = None
        selected_model = None
        
        st.markdown("---")

        if model_provider == "NVIDIA / Ollama (Truy vấn CSDL)":
            st.subheader("Cấu hình Model CSDL")
            if "tools" in st.session_state and st.session_state.tools:
                with st.expander("Tool List", expanded=False):
                    for tool_name, tool_details in st.session_state.tools.items():
                        st.markdown(f"- **{tool_name}**: {tool_details['schema']['function']['description']}")
            else:
                st.write("Tools loading...")

            selected_model = st.selectbox("Select Model", AVAILABLE_MODELS)
            
            # Phần Add Model (Hiển thị bình thường)
            new_model = st.text_input("Add New Model")
            if st.button("Add Model"):
                if new_model not in AVAILABLE_MODELS and new_model.strip():
                    AVAILABLE_MODELS.append(new_model)
                    st.rerun()

            st.subheader("API Configuration")
            api_endpoint = st.text_input("API Endpoint", os.getenv("API_ENDPOINT", "https://integrate.api.nvidia.com/v1"))
            api_key = st.text_input("API Key", os.getenv("API_KEY", ""), type="password")

            if api_key:
                client = AsyncOpenAI(base_url=api_endpoint, api_key=api_key)

        elif model_provider == "Google Gemini (Hỏi đáp chung)":
            st.subheader("Cấu hình Google Gemini")
            st.info("Model này sẽ trả lời các câu hỏi kiến thức chung.")
            default_gemini_key = os.getenv("GEMINI_API_KEY", "")
            gemini_key = st.text_input("Nhập API Key:", value=default_gemini_key, type="password", key="gemini_api_key_input")
            if gemini_key:
                st.session_state.gemini_api_key = gemini_key

    return client, selected_model, model_provider