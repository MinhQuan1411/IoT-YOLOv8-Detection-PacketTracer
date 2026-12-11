# IoT Projects – YOLOv8 phát hiện người, ESP32 + Blynk 4 relay, Streamlit + MySQL, Cisco Packet Tracer

Tổng hợp bài tập và bài tập lớn môn **Công nghệ IoT**, gồm 4 mảng:

| Thư mục | Nội dung |
|---|---|
| `human_detection/` | **Camera an ninh thông minh**: Streamlit + YOLOv8n phát hiện người theo thời gian thực, cảnh báo âm thanh, tự chụp ảnh lưu bằng chứng |
| `arduino/4Replay/` | **ESP32 điều khiển 4 relay/LED** bằng app **Blynk** và 4 nút nhấn vật lý, đồng bộ trạng thái hai chiều |
| `database_streamlit/` | Hiển thị cơ sở dữ liệu (MySQL, SQLite) lên web Streamlit: dữ liệu Robot–Sensor và bộ dữ liệu hoa lan |
| `packet_tracer/` | Các bài mô phỏng mạng IoT trên **Cisco Packet Tracer** (`.pkt`) |

![Mô hình BTL3 trong Packet Tracer](docs/btl3_topology.png)

---

## 1. `human_detection/main.py` – Smart Human Detection (YOLOv8)

```
 Webcam (cv2.VideoCapture 0) ──► YOLOv8n (COCO, 80 lớp) ──► vẽ khung ──► hiển thị trên Streamlit
                                        │
                                        └─ đếm số đối tượng "person"
                                              ├─ = 0 → hộp trạng thái xanh "Không có người"
                                              └─ > 0 → hộp đỏ nhấp nháy "Phát hiện N người"
                                                        + mỗi 5 giây: lưu ảnh person_YYYYmmdd_HHMMSS.jpg
                                                        + còi báo (winsound 1200 Hz / 800 Hz)
```
- Model `yolov8n.pt` (~6.5 MB) được **Ultralytics tự tải** ở lần chạy đầu và cache bằng `@st.cache_resource`.
- Khoảng cách 5 giây giữa hai lần chụp giúp không lưu hàng trăm ảnh giống nhau.

```bash
pip install -r requirements.txt
streamlit run human_detection/main.py
```

## 2. `arduino/4Replay/4Replay.ino` – ESP32 + Blynk điều khiển 4 kênh

| Kênh | Nút nhấn (INPUT_PULLUP) | Ngõ ra relay/LED | Virtual pin Blynk |
|---|---|---|---|
| 1 | GPIO 13 | GPIO 26 | V1 |
| 2 | GPIO 12 | GPIO 25 | V2 |
| 3 | GPIO 14 | GPIO 33 | V3 |
| 4 | GPIO 27 | GPIO 32 | V4 |

- **Từ app sang thiết bị**: `BLYNK_WRITE(Vx)` ghi trạng thái ra chân tương ứng.
- **Từ nút nhấn lên app**: `BlynkTimer` quét nút mỗi 200 ms. Khi nhấn (mức LOW) thì đảo trạng thái và gửi `virtualWrite` để app cập nhật.
- Gửi thời gian hoạt động (uptime, giây) lên **V0** mỗi 1 giây. Khi khởi động, đồng bộ trạng thái cả 4 kênh lên app.
- Trước khi nạp: điền `BLYNK_TEMPLATE_ID`, `BLYNK_AUTH_TOKEN`, SSID và mật khẩu Wi-Fi. **Trong repo các giá trị này đã được thay bằng placeholder.**

## 3. `database_streamlit/`
| File | Chức năng |
|---|---|
| `MySQL.py` | Kết nối MySQL `sodoquanhe`, hiển thị 4 tab: bảng `Robot`, `Sensor`, `Sensor_Data` và bảng **JOIN** Robot → Sensor → Sensor_Data |
| `2fileCSV.py` | Đọc bảng `hoa_lan` từ MySQL `my_data` bằng cursor, chuyển sang DataFrame và hiển thị |
| `hoa_lan_app.py` | Hiển thị 10 dòng × 9 cột đầu của `dataset_hoa_lan.csv` |
| `truy_van.py` | Nạp CSV hoa lan vào SQLite trong bộ nhớ và chạy 8 truy vấn: lọc, đếm, `GROUP BY`, `AVG`, top 5 đắt nhất… |

```bash
streamlit run database_streamlit/MySQL.py      # sửa host/user/password trong get_connection()
python database_streamlit/truy_van.py          # cần dataset_hoa_lan.csv cùng thư mục chạy
```

## 4. `packet_tracer/` (mở bằng Cisco Packet Tracer 8.x)
| File | Nội dung (theo tên bài) |
|---|---|
| `BTL3.pkt` | **BTL3 – Thiết lập an toàn mạng IoT**: PC người dùng, PC_attacker, Server0 (IoT Server, web `http://192.168.1.30/home.html`), Switch 2960, Home Gateway DLC100, đèn IoT kết nối không dây. Dùng Simulation Mode để so sánh gói **HTTP (bản rõ)** với **HTTPS (đã mã hoá)** |
| `Cấu hình DHCP DNS EMAIL WEB FTP Server.pkt` | Cấu hình các dịch vụ DHCP, DNS, Email, Web và FTP trên Server-PT |
| `ChuongBaoChuyenDong.pkt` | Chuông báo khi cảm biến phát hiện chuyển động |
| `Bai1.pkt`, `bt11.pkt`, `t11.pkt`, `BTLBC.pkt` | Các bài thực hành và bài tập lớn trên lớp |

## 5. Ưu điểm
- **YOLOv8n** nhẹ, chạy được trên CPU. Giao diện trực quan (trạng thái đổi màu, nhấp nháy), có **cảnh báo âm thanh và lưu ảnh bằng chứng**, có giãn cách chụp để không tràn ổ đĩa.
- Sketch ESP32 **đồng bộ hai chiều** giữa app và nút cứng. Dùng `BlynkTimer` thay cho `delay` trong `loop()`, nên kết nối Blynk ổn định.
- Phần CSDL minh hoạ đủ các thao tác MySQL/SQLite → pandas → Streamlit, kể cả JOIN 3 bảng.
- Bài Packet Tracer BTL3 minh hoạ trực quan **rủi ro nghe lén khi truyền dữ liệu IoT không mã hoá**.

## 6. Nhược điểm / hạn chế
1. **`human_detection`**
   - Vòng `while` chạy bên trong một lần chạy script của Streamlit. Bấm "Tắt camera" thực chất làm Streamlit **chạy lại script và ngắt vòng lặp**, nên `cap.release()` **không được gọi**: camera có thể vẫn bị giữ.
   - Chạy YOLO trên **mọi khung hình**, không giới hạn FPS. `st.image` mỗi khung khá chậm.
   - Đường dẫn lưu ảnh tuyệt đối `C:\IoT\Realtime`. Ảnh chụp người **lưu không mã hoá, không tự xoá**, là vấn đề quyền riêng tư.
   - Chỉ cảnh báo tại máy (còi), chưa gửi thông báo từ xa. Trên Linux cần cài `sox` cho lệnh `play`.
2. **`4Replay.ino`**
   - Include `<ESP8266WiFi.h>` nhưng dùng thư viện `BlynkSimpleEsp32.h`. Trên ESP32 phải dùng `<WiFi.h>`, nếu không sẽ **lỗi biên dịch**.
   - **GPIO 12 là chân strapping** của ESP32 (chọn điện áp flash). Bật `INPUT_PULLUP` hoặc giữ nút khi khởi động có thể làm **ESP32 không boot được**.
   - Chống dội nút bằng `delay(200)` bên trong hàm timer, làm chặn Blynk. Giữ nút lâu thì trạng thái **đảo liên tục**, vì không phát hiện cạnh nhấn.
   - Serial 921600 baud là tốc độ không phổ biến. Mất Wi-Fi thì `Blynk.begin` chặn luôn, **nút cứng cũng không dùng được khi offline**.
3. **`database_streamlit`**
   - `truy_van.py` truy vấn 8 có cột `DoAmThichHop_%` **không đặt trong dấu ngoặc kép**, nên SQLite báo `syntax error`.
   - Thiếu file `dataset_hoa_lan.csv` và **script tạo CSDL** (`sodoquanhe`, `my_data`).
   - `load_data(table_name)` ghép chuỗi `f"SELECT * FROM {table_name}"`. Hiện an toàn vì tên bảng cố định, nhưng là mẫu dễ bị **SQL injection** khi mở rộng. Thông tin kết nối viết thẳng trong code, mỗi lần chạy lại mở kết nối mới.
4. **Packet Tracer**: các file `.pkt` cần đúng phiên bản Packet Tracer để mở. Ngoài BTL3, repo chưa có mô tả chi tiết cấu hình (bảng IP, ảnh chụp).

## 7. Hướng khắc phục & tối ưu
- **Human detection**:
  - đưa đọc camera và suy luận ra **luồng riêng**, hoặc dùng `streamlit-webrtc`; giải phóng camera bằng `try/finally`;
  - chỉ suy luận mỗi N khung, `classes=[0]` (chỉ lớp person), `imgsz=320`; xuất **ONNX/OpenVINO** để tăng tốc trên CPU;
  - gửi cảnh báo kèm ảnh qua **Telegram/Blynk/MQTT**; lưu log sự kiện vào MySQL; tự xoá ảnh cũ; làm mờ khuôn mặt nếu cần;
  - đọc cấu hình (đường dẫn, ngưỡng confidence, giãn cách chụp) từ file `.env` hoặc thanh bên.
- **ESP32**: đổi sang `<WiFi.h>`; chuyển nút từ GPIO 12 sang GPIO 4, 16 hoặc 17; chống dội bằng phát hiện **cạnh nhấn** + `millis()` (hoặc thư viện Bounce2); dùng `Blynk.config()` + `Blynk.connect()` không chặn để **nút cứng vẫn chạy khi mất mạng**; lưu trạng thái vào `Preferences` để khôi phục sau khi mất điện.
- **CSDL**: sửa thành `AVG("DoAmThichHop_%")`; thêm file `schema.sql` + dữ liệu mẫu; dùng `st.secrets` cho mật khẩu và `@st.cache_resource` cho kết nối; dùng whitelist tên bảng.
- **Packet Tracer**: thêm ảnh chụp topology, bảng địa chỉ IP và hướng dẫn kiểm thử cho từng bài.

---

**Không đưa lên repo:**
- ảnh người chụp từ camera (`Realtime/`), ảnh cá nhân;
- file `.rar` và thư mục nhóm khác (trùng nội dung);
- `yolov8n.pt` (tự tải), `.venv`, `.vscode`;
- báo cáo `BTL3.docx` (có thông tin sinh viên).

*Bài tập môn Công nghệ IoT · Python, Ultralytics YOLOv8, OpenCV, Streamlit, MySQL/SQLite, ESP32 + Blynk, Cisco Packet Tracer.*
