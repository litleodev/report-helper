 # Report Helper

 Công cụ xử lý tác vụ báo cáo chạy nền, giao tiếp qua hàng đợi Redis và có thể chạy bằng Docker/Docker Compose.

 ## Giới thiệu

 Ứng dụng lắng nghe các task từ hàng đợi Redis (`task_queue`), sau đó định tuyến (route) tới các handler tương ứng trong thư mục `handlers/`:

 - `convert_excel_to_pdf.py`: chuyển đổi Excel sang PDF (dùng LibreOffice – bạn cần tự bổ sung logic).
 - `convert_pdf_to_image.py`: chuyển đổi PDF sang ảnh.
 - `add_value_to_excel.py`: thêm dữ liệu/giá trị vào file Excel.
 - `add_image_to_excel.py`: chèn hình ảnh vào file Excel.

 Toàn bộ luồng chạy được đóng gói trong Docker image Python 3.11 (Alpine) và có `docker-compose.yml` để khởi chạy kèm Redis.

 ## Kiến trúc tổng quan

 - `app.py`:
   - Kết nối tới Redis (host lấy từ biến môi trường `REDIS_HOST`, mặc định `localhost`).
   - Lắng nghe queue `task_queue` bằng lệnh `BLPOP`.
   - Parse dữ liệu JSON nhận được, đọc trường `action` và `data`.
   - Dùng `match/case` (Python 3.10+) để gọi tới `execute(data)` của từng handler.
 - Thư mục `handlers/`:
   - Mỗi file cung cấp hàm `execute(data)` để xử lý logic riêng.
   - Hiện tại mới in log demo, bạn có thể triển khai thao tác thật với Excel/PDF/ảnh.
 - `Dockerfile`:
   - Dùng `python:3.11-alpine`.
   - Cài `libreoffice` và `fontconfig`.
   - Cài thư viện Python `redis`.
   - Copy toàn bộ mã nguồn vào container và chạy `python -u app.py`.
 - `docker-compose.yml`:
   - Service `redis`: container Redis.
   - Service `app`: build từ Dockerfile, set `REDIS_HOST=redis`, phụ thuộc vào `redis`.

 ## Yêu cầu hệ thống

 Nếu chạy **không dùng Docker**:

 - Python 3.11 (tối thiểu 3.10 vì dùng `match/case`).
 - Thư viện Python:
   - `redis`
 - Redis server (có thể cài local hoặc chạy qua Docker).
 - Nếu triển khai logic chuyển đổi tài liệu:
   - LibreOffice (hoặc bộ công cụ phù hợp với cách bạn triển khai).

 Nếu chạy **bằng Docker/Docker Compose**:

 - Docker Engine.
 - Docker Compose v2 trở lên.

 ## Cách chạy bằng Docker Compose (khuyến nghị)

 Trong thư mục dự án `report-helper`:

 ```bash
 # Khởi chạy cả Redis và app
 docker compose up --build
 ```

 Sau khi chạy:

 - Container Redis lắng nghe ở cổng `6379`.
 - Container app sẽ in log: `[*] Waiting for tasks from Redis queue: 'task_queue'...`.

 Để dừng:

 ```bash
 docker compose down
 ```

 ## Gửi tác vụ vào hàng đợi Redis

 Ứng dụng chờ dữ liệu dạng JSON trong queue `task_queue`. Cấu trúc chung:

 ```json
 {
   "action": "<tên_hành_động>",
   "data": { ... payload ... }
 }
 ```

 Các `action` hiện được hỗ trợ:

 - `conv_excel` → `handlers/convert_excel_to_pdf.py`
 - `conv_pdf` → `handlers/convert_pdf_to_image.py`
 - `add_value` → `handlers/add_value_to_excel.py`
 - `add_image` → `handlers/add_image_to_excel.py`

 Ví dụ: đẩy một task thử nghiệm bằng `redis-cli`:

 ```bash
 redis-cli LPUSH task_queue \
   '{"action": "conv_excel", "data": {"input_path": "input.xlsx", "output_path": "output.pdf"}}'
 ```

 Trong log của container app, bạn sẽ thấy:

 - Giá trị raw nhận được.
 - Thông tin `[EXECUTING] ...` từ handler tương ứng.

 ## Chạy trực tiếp trên máy (không Docker)

 1. Cài Python (>= 3.10, khuyến nghị 3.11).
 2. Tạo môi trường ảo (tùy chọn nhưng nên dùng):

 ```bash
 python -m venv .venv
 .venv\Scripts\activate  # Windows
 # hoặc: source .venv/bin/activate  # Linux/macOS
 ```

 3. Cài dependency:

 ```bash
 pip install redis
 ```

 4. Đảm bảo đã có Redis server chạy, ví dụ:

 ```bash
 docker run -p 6379:6379 --name local-redis redis:alpine
 ```

 5. Chạy ứng dụng:

 ```bash
 python app.py
 ```

 Ứng dụng sẽ in log đang chờ task và xử lý tương tự như trong container.

 ## Mở rộng & Tùy chỉnh

 - Thêm handler mới:
   1. Tạo file mới trong `handlers/`, ví dụ `handlers/my_custom_task.py`.
   2. Định nghĩa hàm:
      ```python
      def execute(data):
          # xử lý logic tại đây
          ...
      ```
   3. Import vào `app.py` và thêm case mới trong `match action`.
 - Bổ sung thư viện xử lý Excel/PDF/ảnh:
   - `openpyxl`, `pandas`, `reportlab`, `Pillow`, v.v. tùy nhu cầu.
 - Thêm cơ chế retry, log ra file, giám sát, v.v.

 ## Ghi chú triển khai

 - `Dockerfile` đang cài LibreOffice để phục vụ nhu cầu chuyển đổi tài liệu, nhưng logic thực tế trong các handler vẫn cần bạn triển khai.
 - Khi chỉnh sửa `Dockerfile` hoặc thêm dependency Python mới, đừng quên chạy lại:
   ```bash
   docker compose build
   ```

