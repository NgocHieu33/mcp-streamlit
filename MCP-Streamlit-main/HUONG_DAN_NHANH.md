# HƯỚNG DẪN NHANH - MCP-Streamlit

## 🚨 ĐÃ SỬA LỖI DATABASE CONNECTION

Các thay đổi đã được thực hiện:
1. ✅ Sửa DATABASE_PORT từ 5433 → 5432 trong docker-compose.yml
2. ✅ Sửa port trong mcp_server.py từ 5433 → 5432 cho Docker environment
3. ✅ Tạo script khởi động tự động

## 🚀 CÁCH CHẠY

### Phương pháp 1: Sử dụng script tự động
```bash
# Windows
start.bat

# Hoặc Linux/Mac
chmod +x start.sh && ./start.sh
```

### Phương pháp 2: Chạy thủ công
```bash
# 1. Dọn dẹp
docker-compose down -v

# 2. Build lại
docker-compose build --no-cache

# 3. Khởi động
docker-compose up -d

# 4. Xem logs
docker-compose logs -f
```

## 🔍 DEBUG & KIỂM TRA

Chạy script debug:
```bash
debug.bat
```

Hoặc kiểm tra thủ công:
```bash
# Trạng thái containers
docker-compose ps

# Health check database
docker-compose exec postgres pg_isready -U postgres -d postgres

# Test kết nối
docker-compose exec llama-mcp-streamlit nc -zv postgres 5432

# Logs
docker-compose logs llama-mcp-streamlit
```

## 🌐 TRUY CẬP

- **Streamlit App**: http://localhost:8501
- **PostgreSQL**: localhost:5433 (từ máy host)
- **pgAdmin**: http://localhost:5050 (username: admin@example.com, password: admin123)

## 📊 DỮ LIỆU MẪU

Database có sẵn bảng `wellinfo` với dữ liệu mẫu về các giếng dầu khí.

Ví dụ câu hỏi có thể test:
- "Hiển thị tất cả thông tin giếng dầu"
- "Tìm các giếng có độ sâu > 3000m"
- "Liệt kê giếng theo trạng thái Active"

## ⚠️ TROUBLESHOOTING

1. **Nếu vẫn lỗi ECONNREFUSED**: Kiểm tra logs và chạy debug.bat
2. **Nếu container không start**: Chạy `docker-compose build --no-cache`
3. **Nếu database chưa ready**: Đợi thêm 30s rồi restart Streamlit service

## 📝 NOTES

- Port mapping: Container PostgreSQL (5432) → Host (5433)
- Network: Containers giao tiếp qua Docker network với port 5432
- Environment: DOCKER_ENV=1 được set trong container
