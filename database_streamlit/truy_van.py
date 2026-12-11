import pandas as pd
import sqlite3

# Đọc dữ liệu từ CSV
df = pd.read_csv("dataset_hoa_lan.csv")

# Kết nối SQLite (in-memory database)
conn = sqlite3.connect(":memory:")
cursor = conn.cursor()

# Ghi dữ liệu vào SQL
df.to_sql("hoa_lan", conn, index=False, if_exists="replace")

# ------------------------------
# 1. TRUY VẤN SQL CƠ BẢN
# ------------------------------

print("\n1. Lấy ra 10 dòng đầu tiên:")
q1 = cursor.execute("SELECT * FROM hoa_lan LIMIT 10").fetchall()
print(q1)

print("\n2. Tìm các loài Lan Hồ Điệp có giá bán > 1.000.000 VND:")
q2 = cursor.execute("""
    SELECT * FROM hoa_lan
    WHERE Loai = 'Lan Hồ Điệp' AND Gia > 1000000
""").fetchall()
print(q2)

print("\n3. Đếm số lượng mẫu theo từng Loai:")
q3 = cursor.execute("SELECT Loai, COUNT(*) FROM hoa_lan GROUP BY Loai").fetchall()
print(q3)

print("\n4. Tính giá trung bình theo từng NguonGoc:")
q4 = cursor.execute("SELECT NguonGoc, AVG(Gia) FROM hoa_lan GROUP BY NguonGoc").fetchall()
print(q4)

# ------------------------------
# 2. TRUY VẤN SQL NÂNG CAO
# ------------------------------

print("\n5. Loại lan có đường kính hoa trung bình lớn nhất:")
q5 = cursor.execute("""
    SELECT Loai, AVG(DuongKinhHoa) as avg_size
    FROM hoa_lan
    GROUP BY Loai
    ORDER BY avg_size DESC
    LIMIT 1
""").fetchall()
print(q5)

print("\n6. Các mẫu có DoHiem = 'Rất hiếm' và HuongThom = 'Đậm':")
q6 = cursor.execute("""
    SELECT * FROM hoa_lan
    WHERE DoHiem = 'Rất hiếm' AND HuongThom = 'Đậm'
""").fetchall()
print(q6)

print("\n7. Top 5 mẫu đắt nhất:")
q7 = cursor.execute("""
    SELECT * FROM hoa_lan
    ORDER BY Gia DESC
    LIMIT 5
""").fetchall()
print(q7)

print("\n8. Trung bình AnhSang_Lux và DoAmThichHop_% theo từng Loai:")
q8 = cursor.execute("""
    SELECT Loai, AVG(AnhSang_Lux), AVG(DoAmThichHop_%)
    FROM hoa_lan
    GROUP BY Loai
""").fetchall()
print(q8)

# Đóng kết nối
conn.close()
