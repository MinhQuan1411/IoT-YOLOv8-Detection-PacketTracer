import streamlit as st
import mysql.connector
import pandas as pd

# Kết nối MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",      # đổi nếu bạn đặt user khác
    password="",      # điền mật khẩu MySQL nếu có
    database="my_data"
)
cursor = conn.cursor()

# Lấy dữ liệu hoa_lan
cursor.execute("SELECT * FROM hoa_lan")
rows = cursor.fetchall()

# Lấy tên cột từ cursor
columns = [i[0] for i in cursor.description]

# Chuyển thành DataFrame
df = pd.DataFrame(rows, columns=columns)

# Hiển thị bằng Streamlit
st.title("🌸 Dữ liệu hoa lan")
st.dataframe(df)

cursor.close()
conn.close()
