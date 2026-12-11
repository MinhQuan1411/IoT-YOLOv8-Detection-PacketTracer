import pandas as pd
import streamlit as st

# Đọc file CSV
df = pd.read_csv('dataset_hoa_lan.csv')

# Chọn 10 dòng đầu tiên và 9 cột đầu tiên
subset = df.head(10).iloc[:, :9]

# Hiển thị trên Streamlit
st.title('Hiển thị 10 dòng và 9 cột đầu tiên từ dataset_hoa_lan.csv')
st.dataframe(subset)