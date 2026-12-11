import streamlit as st
import cv2
import numpy as np
import os
import time
import platform
from datetime import datetime
from ultralytics import YOLO  # ✅ chính thức từ ultralytics

# ===============================
# 🌐 Cấu hình giao diện
# ===============================
st.set_page_config(page_title="TrannetV3 Smart Detection", layout="wide", page_icon="👁️")

st.markdown("""
    <style>
        body {background-color: #f9fafb;}
        .title {text-align:center;font-size:38px;color:#1e293b;font-weight:700;margin-bottom:5px;}
        .subtitle {text-align:center;font-size:18px;color:#475569;margin-bottom:25px;}
        .status-box {
            text-align:center;font-size:22px;font-weight:700;padding:15px;border-radius:12px;margin-top:10px;
        }
        .status-ok {background-color:#22c55e;color:white;}
        .status-detect {background-color:#ef4444;color:white;animation:blink 1s infinite;}
        @keyframes blink {50% {opacity:0.5;}}
    </style>
""", unsafe_allow_html=True)

st.markdown('<div class="title">🚀 TrannetV3 Smart Human Detection</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Nhận diện & cảnh báo tự động khi phát hiện người (YOLOv8)</div>', unsafe_allow_html=True)

# ===============================
# 🧠 Load YOLOv8 model
# ===============================
@st.cache_resource
def load_model():
    # model YOLOv8n có thể tải 1 lần, lần sau tự cache
    return YOLO("yolov8n.pt")  # dùng model nhỏ, nhanh, phù hợp realtime

try:
    model = load_model()
except Exception as e:
    st.error(f"❌ Lỗi tải model YOLOv8: {e}")
    st.stop()

# ===============================
# 📂 Thư mục lưu ảnh
# ===============================
SAVE_DIR = r"C:\IoT\Realtime"
os.makedirs(SAVE_DIR, exist_ok=True)

# ===============================
# 🔔 Hàm phát âm thanh
# ===============================
def beep_alert():
    if platform.system() == "Windows":
        import winsound
        winsound.Beep(1200, 300)
        winsound.Beep(800, 200)
    else:
        os.system('play -nq -t alsa synth 0.3 sine 1200')

# ===============================
# 🎛️ Nút điều khiển
# ===============================
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    start_button = st.button("▶️ Bật camera", use_container_width=True)
    stop_button = st.button("⏹️ Tắt camera", use_container_width=True)

FRAME_WINDOW = st.image([])
status_placeholder = st.empty()

# ===============================
# 🔁 Xử lý realtime
# ===============================
if "camera_running" not in st.session_state:
    st.session_state.camera_running = False

if start_button:
    st.session_state.camera_running = True
    cap = cv2.VideoCapture(0)
    st.success("✅ Camera đã bật. Hệ thống đang theo dõi...")

    last_capture_time = 0
    capture_interval = 5  # giãn cách giữa 2 lần chụp (giây)

    while st.session_state.camera_running:
        ret, frame = cap.read()
        if not ret:
            st.error("Không thể mở camera.")
            break

        # Dự đoán bằng YOLOv8
        results = model(frame, verbose=False)
        annotated_frame = results[0].plot()

        FRAME_WINDOW.image(annotated_frame, channels="BGR")

        # Kiểm tra xem có người (person) không
        classes = results[0].boxes.cls.cpu().numpy().astype(int)
        names = [model.names[c] for c in classes]
        num_persons = names.count("person")

        if num_persons > 0:
            status_placeholder.markdown(
                f'<div class="status-box status-detect">🚨 Phát hiện {num_persons} người! Đang chụp ảnh...</div>',
                unsafe_allow_html=True
            )

            current_time = time.time()
            if current_time - last_capture_time > capture_interval:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = os.path.join(SAVE_DIR, f"person_{timestamp}.jpg")
                cv2.imwrite(filename, frame)
                st.toast(f"📸 Ảnh đã lưu: {filename}", icon="✅")
                beep_alert()
                last_capture_time = current_time
        else:
            status_placeholder.markdown(
                '<div class="status-box status-ok">✅ Không có người trong khung hình</div>',
                unsafe_allow_html=True
            )

        if stop_button:
            st.session_state.camera_running = False
            break

    cap.release()
    FRAME_WINDOW.empty()
    st.info("📷 Camera đã tắt.")
