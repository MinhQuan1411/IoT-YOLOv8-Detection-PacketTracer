import streamlit as st
import mysql.connector
import pandas as pd

# Kết nối MySQL
def get_connection():
    return mysql.connector.connect(
        host="localhost",   # sửa nếu cần
        user="root",        # thay user MySQL của bạn
        password="",        # nhập mật khẩu MySQL của bạn
        database="sodoquanhe"
    )

# Hàm lấy dữ liệu từ bảng
def load_data(table_name):
    conn = get_connection()
    query = f"SELECT * FROM {table_name}"
    df = pd.read_sql(query, conn)
    conn.close()
    return df

# Giao diện Streamlit
st.set_page_config(page_title="Quản lý Robot - Sensor", layout="wide")
st.title("📊 Hiển thị Cơ sở dữ liệu Robot - Sensor - Sensor_Data")

# Tabs cho từng bảng
tab1, tab2, tab3, tab4 = st.tabs(["Robot", "Sensor", "Sensor_Data", "Robot + Sensor + Data (JOIN)"])

with tab1:
    st.subheader("Bảng Robot")
    st.dataframe(load_data("Robot"))

with tab2:
    st.subheader("Bảng Sensor")
    st.dataframe(load_data("Sensor"))

with tab3:
    st.subheader("Bảng Sensor_Data")
    st.dataframe(load_data("Sensor_Data"))

with tab4:
    st.subheader("Robot + Sensor + Sensor_Data (JOIN)")
    conn = get_connection()
    query = """
        SELECT r.RobotID, r.Name AS RobotName, r.Type AS RobotType, r.Status,
               s.SensorID, s.Type AS SensorType, s.Unit,
               d.DataID, d.Value, d.Timestamp
        FROM Robot r
        JOIN Sensor s ON r.RobotID = s.RobotID
        JOIN Sensor_Data d ON s.SensorID = d.SensorID
        ORDER BY r.RobotID, s.SensorID, d.Timestamp;
    """
    df = pd.read_sql(query, conn)
    conn.close()
    st.dataframe(df)
