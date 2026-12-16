# Đề Tài: Phân Nhóm Mỹ Phẩm Theo Mức Tiêu Dùng Sử Dụng Thuật Toán K-Means

## 1. Giới thiệu đề tài

* **Tên đề tài:** Phân nhóm mỹ phẩm theo mức tiêu dùng của chuỗi bán lẻ mỹ phẩm sử dụng thuật toán K-Means.
* **Mục tiêu:** Xây dựng kho dữ liệu bán lẻ mỹ phẩm (`CosmeticsDW`) trên SQL Server, tổng hợp các chỉ số tiêu dùng theo từng sản phẩm (3.576 sản phẩm duy nhất) và áp dụng thuật toán phân cụm **K-Means** trên Python để phân nhóm mức tiêu dùng theo các kịch bản $K = 3, 4, 5$.
* **Dữ liệu sử dụng:** `cosmetics_insights_dataset.csv` (51.290 dòng giao dịch, 40 thuộc tính).

## 2. Danh sách các file trong dự án

### 2.1. Nhóm file SQL Server (Xây dựng kho dữ liệu `CosmeticsDW`)
chạy lại ssms trên databse cũ, chạy theo thứ tự các file sql, chạy xong file 6 Nhấp chuột phải vào vùng kết quả $\rightarrow$ Save Results As... $\rightarrow$ lưu với tên product_consumption.csv (nên lưu cùng thư mục với file code Python của bạn).
## tải 
Cài đặt các thư viện cần thiết (nếu chưa có):
Mở terminal / command prompt / VS Code terminal và chạy:

Bash
pip install pandas numpy scikit-learn matplotlib pyodbc

### 2.2. Nhóm file Dữ liệu & Mã nguồn Python (Phân cụm K-Means)

* `product_consumption.csv`: Dữ liệu 3.576 sản phẩm xuất ra từ View `dbo.vw_ProductConsumption`.
* `kmeans_product_consumption.py`: Tiền xử lý (`log1p` + `StandardScaler`), khảo sát $K = 2 \dots 8$ bằng Elbow & Silhouette Score, chạy K-Means mặc định và vẽ biểu đồ đánh giá.
* `compare_k.py`: So sánh nhanh phân bố cụm và giá trị trung bình các đặc trưng qua các mức $K = 2, 3, 4, 5$.
* `run_k345.py`: Huấn luyện K-Means cho cả 3 kịch bản $K = 3, 4, 5$, gán nhãn tên nhóm nghiệp vụ, xuất file CSV và biểu đồ tóm tắt từng kịch bản.

### 2.3. Nhóm file Kết quả & Biểu đồ đầu ra

* `product_consumption_k3.csv`, `product_consumption_k4.csv`, `product_consumption_k5.csv`: Dữ liệu sản phẩm đã gán mã cụm (`Cluster`) và tên nhóm (`Cluster_Name`) tương ứng với $K = 3, 4, 5$.
* `k_selection_elbow_silhouette.png`: Biểu đồ đường cong Elbow (Inertia) và Silhouette Score qua các mức $K$.
* `cluster_summary_k3.png`, `cluster_summary_k4.png`, `cluster_summary_k5.png`: Biểu đồ trực quan số lượng sản phẩm và doanh thu trung bình từng cụm cho $K = 3, 4, 5$.

## 3. Hướng dẫn cài đặt và chạy chương trình

### Bước 1: Chuẩn bị dữ liệu trên SQL Server (SSMS)

1. Mở SQL Server Management Studio (SSMS) và chạy lần lượt các file SQL theo thứ tự từ `01` đến `05` (cập nhật đúng đường dẫn tới `cosmetics_insights_dataset.csv` trong file `02`).
2. Truy vấn `SELECT * FROM dbo.vw_ProductConsumption;` và xuất kết quả ra file `product_consumption.csv` đặt cùng thư mục với các file Python.

### Bước 2: Cài đặt thư viện Python

Mở Terminal tại thư mục dự án (`E:\Duong\java\hu\kpdl`) và chạy lệnh:

```bash
py -m pip install pandas numpy scikit-learn matplotlib
```

### Bước 3: Chạy các script phân cụm K-Means

1. **Khảo sát chỉ số $K = 2 \dots 8$ và xuất biểu đồ Elbow / Silhouette:**

   ```bash
   py kmeans_product_consumption.py
   ```

2. **So sánh nhanh số liệu trung bình của $K = 2, 3, 4, 5$:**

   ```bash
   py compare_k.py
   ```

3. **Xuất đầy đủ file CSV kết quả và biểu đồ cho 3 kịch bản $K = 3, 4, 5$:**

   ```bash
   py run_k345.py
   ```
