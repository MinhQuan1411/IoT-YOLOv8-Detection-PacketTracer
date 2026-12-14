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

## 👥 Sinh viên thực hiện

| STT | Họ và tên | GitHub |
|:-:|---|---|
| 1 | Lại Đỗ Minh Quân | [@MinhQuan1411](https://github.com/MinhQuan1411) |
| 2 | Nguyễn Vũ Thanh | [@JustStarbon112](https://github.com/JustStarbon112) |
| 3 | Hồ Ấn Triệu | [@HoAnTrieu](https://github.com/HoAnTrieu) |
| 4 | Nguyễn Thị Thủy Tiên | [@ohgum998-max](https://github.com/ohgum998-max) |

## 📊 Dữ liệu & tiền xử lý

### Dữ liệu của từng phần

| Phần | Dữ liệu | Có trong repo? |
|---|---|---|
| `human_detection` | Khung hình **webcam** thời gian thực. Mô hình `yolov8n.pt` đã **huấn luyện sẵn trên COCO** (80 lớp, trong đó lớp 0 là `person`). Dự án **không huấn luyện lại** | Không (Ultralytics tự tải ~6,5 MB ở lần chạy đầu) |
| Ảnh bằng chứng | `person_YYYYmmdd_HHMMSS.jpg` lưu vào `C:\IoT\Realtime`, tối đa 1 ảnh / 5 giây | Không |
| `database_streamlit` | CSDL MySQL `sodoquanhe` (bảng `Robot`, `Sensor`, `Sensor_Data`), `my_data` (bảng `hoa_lan`) và file `dataset_hoa_lan.csv` | **Không** (thiếu cả CSV lẫn script tạo CSDL) |
| `4Replay.ino` | Trạng thái 4 nút nhấn và 4 relay, uptime gửi lên Blynk | — |

### Các bước tiền xử lý ảnh cho YOLOv8 (`human_detection/main.py`)

Code chỉ gọi `model(frame, verbose=False)`. Các bước dưới đây do **thư viện Ultralytics tự làm** bên trong lời gọi đó, với tham số mặc định.

```mermaid
flowchart LR
    F["📷 Khung webcam<br/>BGR · H × W × 3"]
    subgraph PRE["🧹 Tiền xử lý tự động của Ultralytics"]
        LB["📐 Letterbox 640<br/>giữ tỉ lệ · viền xám 114"] --> RGB["🎨 BGR → RGB<br/>HWC → CHW"] --> N["➗ ÷ 255<br/>tensor 1 × 3 × 640 × h"]
    end
    Y["🧠 YOLOv8n<br/>COCO 80 lớp"]
    subgraph POST["🔎 Hậu xử lý"]
        NMS["✂️ NMS<br/>conf ≥ 0,25 · IoU 0,7<br/>(mặc định)"] --> FB["📦 Hộp: xyxy · conf · cls"] --> P["🧍 Lọc lớp 'person'<br/>đếm N"]
    end
    O["🎯 N người<br/>→ cảnh báo · lưu ảnh mỗi 5 s"]
    F --> LB
    N --> Y --> NMS
    P --> O
    classDef input fill:#E3F2FD,stroke:#1E88E5,stroke-width:2px,color:#0D47A1
    classDef ctrl fill:#E8F5E9,stroke:#43A047,stroke-width:2px,color:#1B5E20
    classDef comm fill:#FFF8E1,stroke:#F9A825,stroke-width:2px,color:#E65100
    classDef proc fill:#EDE7F6,stroke:#5E35B1,stroke-width:2px,color:#311B92
    classDef store fill:#E0F7FA,stroke:#00ACC1,stroke-width:2px,color:#006064
    classDef out fill:#FFEBEE,stroke:#E53935,stroke-width:2px,color:#B71C1C
    class F input
    class LB,RGB,N comm
    class Y,NMS,FB,P proc
    class O out
    style PRE fill:#F8FAFC,stroke:#94A3B8,stroke-width:1px,stroke-dasharray:5 3,color:#334155
    style POST fill:#F8FAFC,stroke:#94A3B8,stroke-width:1px,stroke-dasharray:5 3,color:#334155
```

<sub>🟦 Dữ liệu vào · 🟨 Tiền xử lý · 🟪 Trích đặc trưng / mô hình · 🩵 Lưu trữ · 🟥 Đầu ra</sub>

| # | Việc làm | Ai làm | Lý do | Kết quả |
|:-:|---|---|---|---|
| 1 | Đọc khung webcam | `cv2.VideoCapture(0).read()` | Nguồn ảnh thời gian thực | Mảng BGR H × W × 3, uint8 |
| 2 | **Letterbox** về cạnh dài 640 | Ultralytics (`imgsz=640` mặc định) | Mạng nhận ảnh kích thước cố định, bội số 32; giữ tỉ lệ để người không bị méo | Ví dụ 640 × 480 → 640 × 480 (đã là bội số 32) |
| 3 | **Đổi BGR → RGB**, HWC → CHW | Ultralytics | YOLOv8 được huấn luyện trên ảnh RGB | Tensor 3 × H × W |
| 4 | **Chuẩn hoá ÷ 255** | Ultralytics | Đưa điểm ảnh về [0, 1] như lúc huấn luyện | float32 |
| 5 | **NMS** (loại hộp trùng) | Ultralytics: `conf = 0,25`, `iou = 0,7` | Mỗi người chỉ còn 1 hộp | Danh sách hộp `xyxy`, `conf`, `cls` |
| 6 | **Lọc lớp `person`** và đếm | Code: `names.count("person")` | Dự án chỉ quan tâm người | Số người N |

### 🎯 Đầu vào → đầu ra

| Thành phần | Mô tả |
|---|---|
| **Đầu vào mô hình** | 1 ảnh màu, cạnh dài 640 điểm ảnh, 3 kênh RGB, giá trị 0–1 |
| **Đầu ra mô hình** | Danh sách hộp: 4 toạ độ + độ tin cậy + 1 trong **80 lớp COCO** |
| **Đầu ra hệ thống** | **Số người N** → trạng thái xanh "Không có người" / đỏ "Phát hiện N người", còi, ảnh bằng chứng |

**Vì sao từ 80 lớp chỉ còn 1:** mô hình COCO có sẵn nhận diện 80 loại vật (người, xe, chó, ghế…). Bài toán giám sát an ninh chỉ cần biết **có người hay không**, nên code bỏ 79 lớp còn lại và chỉ đếm `person`. Dùng mô hình có sẵn thay vì tự huấn luyện vì COCO đã có hơn 250.000 người được gán nhãn, đủ tốt cho camera trong nhà.

## 1. `human_detection/main.py` – Smart Human Detection (YOLOv8)

```mermaid
flowchart LR
    CAM["📷 Webcam<br/>cv2.VideoCapture 0"] --> Y["🧠 YOLOv8n<br/>COCO · 80 lớp"] --> BOX["Vẽ khung"] --> ST["🖥️ Hiển thị Streamlit"]
    Y --> CNT{"Số đối tượng 'person'"}
    CNT -->|"= 0"| OK["🟩 'Không có người'"]
    CNT -->|"≥ 1"| AL["🟥 Hộp đỏ nhấp nháy<br/>'Phát hiện N người'"]
    AL --> SAVE["💾 Mỗi 5 giây lưu<br/>person_YYYYmmdd_HHMMSS.jpg"]
    AL --> BZ["🔊 Còi winsound<br/>1200 Hz / 800 Hz"]

    classDef input fill:#E3F2FD,stroke:#1E88E5,stroke-width:2px,color:#0D47A1
    classDef ctrl fill:#E8F5E9,stroke:#43A047,stroke-width:2px,color:#1B5E20
    classDef comm fill:#FFF8E1,stroke:#F9A825,stroke-width:2px,color:#E65100
    classDef proc fill:#EDE7F6,stroke:#5E35B1,stroke-width:2px,color:#311B92
    classDef store fill:#E0F7FA,stroke:#00ACC1,stroke-width:2px,color:#006064
    classDef out fill:#FFEBEE,stroke:#E53935,stroke-width:2px,color:#B71C1C
    class CAM input
    class Y,BOX,CNT proc
    class ST,OK,AL,BZ out
    class SAVE store
```

<sub>🟦 Đầu vào / cảm biến · 🟩 Vi điều khiển / bộ điều khiển · 🟨 Truyền thông · 🟪 Xử lý / AI · 🩵 Lưu trữ / Cloud · 🟥 Đầu ra / cơ cấu chấp hành</sub>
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
5. **Tiền xử lý / suy luận YOLO dùng toàn tham số mặc định**
   - Không đặt `conf`, nên mọi hộp có độ tin cậy ≥ 0,25 đều được đếm là người. Bóng, áo treo hay poster có thể gây **cảnh báo giả** và lưu ảnh thừa. Nên đặt `conf=0.5` và yêu cầu phát hiện trong vài khung liên tiếp.
   - Không truyền `classes=[0]`, nên mô hình vẫn xử lý đủ 80 lớp rồi code mới lọc `person`. Truyền `classes=[0]` giúp hậu xử lý nhẹ hơn và kết quả vẽ lên khung chỉ còn người.
   - Không giảm kích thước khung hay bỏ bớt khung trước khi suy luận, nên trên CPU tốc độ phụ thuộc hoàn toàn vào độ phân giải webcam.

## 7. Hướng khắc phục & tối ưu
- **Human detection**:
  - đưa đọc camera và suy luận ra **luồng riêng**, hoặc dùng `streamlit-webrtc`; giải phóng camera bằng `try/finally`;
  - chỉ suy luận mỗi N khung, `classes=[0]` (chỉ lớp person), `imgsz=320`; xuất **ONNX/OpenVINO** để tăng tốc trên CPU;
  - gửi cảnh báo kèm ảnh qua **Telegram/Blynk/MQTT**; lưu log sự kiện vào MySQL; tự xoá ảnh cũ; làm mờ khuôn mặt nếu cần;
  - đọc cấu hình (đường dẫn, ngưỡng confidence, giãn cách chụp) từ file `.env` hoặc thanh bên.
- **ESP32**: đổi sang `<WiFi.h>`; chuyển nút từ GPIO 12 sang GPIO 4, 16 hoặc 17; chống dội bằng phát hiện **cạnh nhấn** + `millis()` (hoặc thư viện Bounce2); dùng `Blynk.config()` + `Blynk.connect()` không chặn để **nút cứng vẫn chạy khi mất mạng**; lưu trạng thái vào `Preferences` để khôi phục sau khi mất điện.
- **CSDL**: sửa thành `AVG("DoAmThichHop_%")`; thêm file `schema.sql` + dữ liệu mẫu; dùng `st.secrets` cho mật khẩu và `@st.cache_resource` cho kết nối; dùng whitelist tên bảng.
- **Packet Tracer**: thêm ảnh chụp topology, bảng địa chỉ IP và hướng dẫn kiểm thử cho từng bài.

## 🔐 Lỗ hổng còn tồn tại & hướng khắc phục (dành cho người tải về sử dụng)

> Đánh giá tĩnh mã nguồn ngày 13/12/2026. Dự án phục vụ **học tập**, chưa được kiểm thử bảo mật để dùng trong môi trường thật. Nếu tải về sử dụng, hãy đọc bảng dưới và khắc phục các mục 🔴 trước khi triển khai.

| # | Lỗ hổng | Vị trí | Mức | Rủi ro | Cách khắc phục |
|:-:|---|---|:-:|---|---|
| 1 | MySQL dùng `root` với mật khẩu rỗng | `database_streamlit/MySQL.py`, `database_streamlit/2fileCSV.py` | 🔴 Cao | Ai truy cập được MySQL trên máy là có toàn quyền mọi CSDL | Đặt mật khẩu root, tạo user riêng chỉ có quyền đọc CSDL `sodoquanhe`; đọc thông tin đăng nhập từ biến môi trường/`st.secrets` |
| 2 | Lưu ảnh người bị phát hiện, không giới hạn | `human_detection/main.py` (`cv2.imwrite(person_*.jpg)`) | 🟠 Trung bình | Ảnh người qua lại bị lưu vĩnh viễn trên máy → vấn đề quyền riêng tư; ổ đĩa đầy dần | Thông báo khu vực có camera, mã hoá/giới hạn quyền thư mục, tự xoá ảnh cũ sau N ngày |
| 3 | ESP32 + Blynk: phụ thuộc cloud, `Blynk.begin()` chặn | `arduino/4Replay/4Replay.ino` | 🟠 Trung bình | Mất Wi-Fi/Internet lúc khởi động thì ESP32 kẹt ở `Blynk.begin()` → nút nhấn vật lý cũng không điều khiển được relay | Dùng `Blynk.config()` + `Blynk.connect(timeout)` để nút vật lý vẫn chạy khi mất mạng; relay tải lớn cần cầu chì/aptomat |
| 4 | Streamlit lắng nghe trên mọi địa chỉ mạng | `streamlit run …` (mặc định) | 🟠 Trung bình | Ai cùng mạng LAN mở được địa chỉ *Network URL* là dùng được giao diện, không cần đăng nhập | Chạy `streamlit run app.py --server.address 127.0.0.1`; nếu cần chia sẻ, đặt sau reverse proxy có đăng nhập |
| 5 | Ghép tên bảng vào câu SQL bằng f-string | `database_streamlit/MySQL.py` (`load_data`: `SELECT * FROM {table_name}`) | 🟡 Thấp | Hiện tại tên bảng là hằng số nên an toàn; nếu sau này lấy từ người dùng sẽ thành SQL injection | Chỉ cho phép tên bảng trong danh sách cố định (whitelist); giá trị dùng tham số `%s` |
| 6 | Tải mô hình `yolov8n.pt` tự động từ Internet | `human_detection/main.py` (`YOLO("yolov8n.pt")`) | 🟡 Thấp | File `.pt` là pickle — tải từ nguồn giả mạo có thể chạy mã độc | Tải mô hình một lần từ nguồn chính thức Ultralytics, kiểm tra SHA-256, sau đó dùng file cục bộ |
| 7 | Token Blynk / Wi-Fi để trong code | `4Replay.ino` (`BLYNK_AUTH_TOKEN`, `ssid`, `pass`) | 🟡 Thấp | Dễ vô tình commit token thật → người khác điều khiển relay của bạn | Giữ chỗ giữ chỗ trong repo; nếu lỡ lộ token thì tạo lại token trên Blynk Console |

### ✅ Checklist trước khi chạy

- [ ] Đặt mật khẩu MySQL và dùng user riêng.
- [ ] Điền token Blynk/Wi-Fi ở bản cục bộ, không commit.
- [ ] Relay 220 V phải có vỏ cách điện, cầu chì và chỉ thao tác khi đã ngắt điện.

---

**Không đưa lên repo:**
- ảnh người chụp từ camera (`Realtime/`), ảnh cá nhân;
- file `.rar` và thư mục nhóm khác (trùng nội dung);
- `yolov8n.pt` (tự tải), `.venv`, `.vscode`;
- báo cáo `BTL3.docx` (có thông tin sinh viên).

*Bài tập môn Công nghệ IoT · Python, Ultralytics YOLOv8, OpenCV, Streamlit, MySQL/SQLite, ESP32 + Blynk, Cisco Packet Tracer.*
