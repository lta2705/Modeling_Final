# 📈 LOB Simulation & Strategy Recommendation System

Dự án cuối khóa môn **Mô hình hóa và Mô phỏng** (Modeling & Simulation). Đây là một hệ thống tính toán tài chính hiện đại, kết hợp giữa toán học ứng dụng và lập trình Python để mô phỏng diễn biến thị trường chứng khoán thông qua Sổ lệnh giới hạn (Limit Order Book - LOB).

---

## 🌟 Tổng quan dự án

Hệ thống này không chỉ đơn thuần là một website theo dõi giá chứng khoán; nó là một thực thể mô phỏng động lực học thị trường. Bằng cách tổng hợp các lý thuyết toán học phức tạp, ứng dụng cho phép người dùng dự đoán xu hướng giá và đánh giá rủi ro đầu tư dựa trên dữ liệu thực tế từ Yahoo Finance.

---

## 🔬 Nền tảng Toán học & Mô phỏng

Dự án được xây dựng dựa trên 4 trụ cột lý thuyết chính:

1.  **Hệ động lực & Phương trình vi phân (ODEs):**
    *   Sử dụng phương trình vi phân để mô hình hóa sự thay đổi của giá: $dP/dt = \alpha \times \text{imbalance}$.
    *   Giải phương trình bằng phương pháp **Runge-Kutta 45 (RK45)** thông qua thư viện SciPy để đảm bảo độ chính xác cao trong từng bước thời gian siêu nhỏ.

2.  **Giá trị ngẫu nhiên & Phân phối xác suất:**
    *   **Phân phối Exponential:** Mô phỏng quá trình người mua/bán gia nhập thị trường (Poisson Process).
    *   **Phân phối Normal:** Mô phỏng khối lượng (volume) của mỗi lệnh giao dịch, phản ánh tính thực tế của thị trường.

3.  **Lý thuyết Hàng đợi (Queueing Theory - FIFO):**
    *   Sổ lệnh (Order Book) được quản lý như các hàng đợi **First-In-First-Out (FIFO)**. Các lệnh đến sau sẽ đứng cuối hàng và các lệnh khớp (match) sẽ được lấy từ đầu hàng (service process).

4.  **Phương pháp mô phỏng Monte Carlo:**
    *   Chạy hàng trăm kịch bản (paths) khác nhau cho cùng một mã cổ phiếu để tính toán xác suất.
    *   Đo lường rủi ro thông qua chỉ số **Value at Risk (VaR 95%)**, giúp nhà đầu tư biết được "kịch bản xấu nhất" có thể xảy ra.

---

## 🛠️ Cấu trúc kỹ thuật

Dự án được module hóa chuyên nghiệp:

*   `core_engine.py`: "Trái tim" của hệ thống. Chứa logic thuần toán học, Class `OrderBook`, logic giải ODE và công cụ chạy mô phỏng Monte Carlo. Không phụ thuộc vào giao diện.
*   `app.py`: Giao diện Dashboard tương tác được xây dựng bằng **Streamlit**. Xử lý việc lấy dữ liệu từ `yfinance`, hiển thị biểu đồ Matplotlib và đưa ra khuyến nghị.
*   `requirements.txt`: Danh sách các thư viện cần thiết (`streamlit`, `numpy`, `scipy`, `pandas`, `matplotlib`, `yfinance`).

---

## 🚀 Hướng dẫn cài đặt & Sử dụng

### 1. Cài đặt môi trường
Yêu cầu Python 3.8+. Đầu tiên, hãy cài đặt các thư viện phụ thuộc:
```bash
pip install -r requirements.txt
```

### 2. Chạy ứng dụng
Khởi động giao diện web:
```bash
streamlit run app.py
```

### 3. Cách sử dụng trên Dashboard
1.  **Nhập mã chứng khoán:** Nhập mã (ví dụ: `FPT.VN`, `AAPL`, `MSFT`) vào thanh sidebar.
2.  **Lấy giá thực tế:** Nhấn "Fetch Last Close Price" để cập nhật giá đóng cửa gần nhất.
3.  **Cấu hình mô phỏng:** Chọn số lượng kịch bản (Paths) và thời gian dự báo (Days). Lưu ý: Nhiều kịch bản hơn sẽ cho kết quả chính xác hơn nhưng tốn thời gian tính toán hơn.
4.  **Chạy mô phỏng:** Nhấn nút "Run Simulation" và quan sát kết quả.

---

## 🤖 Cơ chế đưa ra tín hiệu (Strategy Engine)

Hệ thống cung cấp gợi ý giao dịch dựa trên logic nghiêm ngặt:

*   ✅ **Tín hiệu MUA (BUY):** Khi giá dự kiến trung bình (Mean Path) cao hơn giá hiện tại **VÀ** rủi ro sụt giảm (VaR 95%) không vượt quá 10% giá trị tài sản.
*   ⚠️ **Tín hiệu GIỮ/ĐỨNG NGOÀI (HOLD):** Khi thị trường có dấu hiệu đi xuống hoặc rủi ro sụt giảm quá lớn (vượt ngưỡng chịu đựng của mô hình).

---

## 📊 Minh họa kết quả
Sau khi chạy, bạn sẽ nhận được:
- Biểu đồ toàn bộ các đường giá mô phỏng (Visualizing Uncertainty).
- Biểu đồ phân phối giá ngày cuối cùng (Histogram).
- Các chỉ số tài chính: Expected Price, Value at Risk, và Chiến thuật khuyến nghị.

---
*Created as a Final Project for Modeling & Simulation Course.*
