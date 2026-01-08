import psycopg2
from psycopg2.extras import RealDictCursor
import json

db_params = {
    "host": "postgres",   # nếu chạy ngoài Docker, đổi thành "localhost" hoặc "127.0.0.1"
    "port": 5432,
    "database": "postgres",
    "user": "postgres",
    "password": "123456"
}

query = "SELECT * FROM wellinfo LIMIT 10;"  # hoặc bảng bạn muốn kiểm tra

try:
    conn = psycopg2.connect(**db_params, cursor_factory=RealDictCursor)
    cur = conn.cursor()
    cur.execute(query)
    rows = cur.fetchall()
    print(f"✅ Kết nối thành công, có {len(rows)} dòng dữ liệu:")
    print(json.dumps(rows, indent=2, ensure_ascii=False))
except Exception as e:
    print("❌ Lỗi kết nối hoặc truy vấn:", e)
finally:
    if 'cur' in locals(): cur.close()
    if 'conn' in locals(): conn.close()
