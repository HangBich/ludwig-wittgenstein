+ Viết 1: py publisher show 

• phần trăm CPU đang sử dụng;

• phần trăm RAM đang sử dụng;

• dung lượng ổ đĩa đang sử dụng;

• thời gian hiện tại;

• hostname hoặc device ID.


+ Topic: system/info

+ file: app.py thỏa mãn 

1. Kết nối đến MQTT broker đang chạy trong container mqtt-broker.

2. Publish dữ liệu lên một topic riêng, ví dụ system/info.

3. Dữ liệu gửi đi phải ở dạng JSON.

4. Mỗi message nên có tối thiểu các trường:

    • device_id;
    • cpu_percent;
    • ram_percent;
    • timestamp.

5. Chu kỳ gửi dữ liệu nên cấu hình được bằng biến môi trường, ví dụ PUBLISH_INTERVAL.

6. Các thông số như địa chỉ broker, port, topic và device ID phải được đọc từ biến môi trường, không hard-code cố định trong chương trình.



------
Quy trình docker 1 app

# 1.Chuẩn bị source:
    + system_monitor_app.py 
    + requirements.txt

# 2.Viết Dockerfile 

>1. Chọn hệ điều hành nền có cài sẵn Python phiên bản tinh gọn

FROM python:3.11-slim

> 2. Tạo một thư mục làm việc tên là /app bên trong môi trường ảo

WORKDIR /app

> 3. Copy file danh sách thư viện từ máy thật vào trong môi trường ảo

COPY requirements.txt .

> 4. Chạy lệnh cài đặt các thư viện đó trực tiếp vào môi trường ảo

RUN pip install --no-cache-dir -r requirements.txt

> 5. Copy toàn bộ mã nguồn (file app.py) vào thư mục làm việc

COPY system_monitor_app.py .

> 6. Thiết lập câu lệnh mặc định sẽ tự động kích hoạt khi container khởi chạy

CMD ["python", "system_monitor_app.py"]

# 3.Build image 

> docker build -t system_monitor_app:1.0 .

+ -t iot-sensor-simulator:1.0: Đặt tên cho Image (Repository) là iot-sensor-simulator kèm nhãn phiên bản (Tag) là 1.0 để dễ quản lý.  

+ Dấu chấm . ở cuối cùng: Cực kỳ quan trọng, đây là "Context" chỉ thị cho Docker biết hãy tìm file Dockerfile và các file mã nguồn ngay tại thư mục hiện tại mà bạn đang đứng.

# 4. Sinh Container động
docker run -it --rm --name mqtt-broker --network iot-net -p 1883:1883 -v "$PWD/mosquitto/config:/mosquitto/config:ro" eclipse-mosquitto:2

docker run -it --rm \
  --name sys-monitor-01 \
  --network iot-net \
  -e MQTT_BROKER=mqtt-broker \
  -e MQTT_PORT=1883 \
  -e MQTT_TOPIC=system/info \
  -e DEVICE_ID=monitor-01 \
  system_monitor_app:1.0


  -it --rm: Chạy dưới dạng tương tác trực tiếp hiển thị log ra màn hình và tự động xóa sạch các file rác của container ngay sau khi bạn bấm dừng ứng dụng.  
  
  --network iot-net: Ném container này vào chung một không gian mạng ảo với hệ thống mạng nội bộ để các ứng dụng có thể tìm thấy nhau.  
  
  -e KHÁI_NIỆM=giá_trị: Đây chính là cách bạn truyền các tham số đầu vào (Biến môi trường) cho Object. Nhờ các dòng -e này, bạn có thể tạo ra sensor-02, sensor-03 chỉ từ duy nhất một Image gốc mà không cần phải can thiệp hay sửa đổi bất kỳ dòng code Python nào.