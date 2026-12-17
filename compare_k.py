import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# Hiển thị đủ cột khi in bảng
pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

# 1. Đọc lại dữ liệu từ file CSV gốc đã xuất từ SQL Server
# File CSV KHÔNG có dòng tiêu đề, nên đặt tên cột thủ công
# (thứ tự cột phải khớp với câu SELECT trong SSMS).
col_names = [
    "Product_Name",
    "Representative_Brand",
    "Cosmetics_Category",
    "Order_Line_Count",
    "Total_Quantity",
    "Total_Revenue_USD",
    "Total_Net_Sales_USD",
    "Total_Profit",
    "Avg_Price_USD",
    "Avg_Discount",
]

CSV_PATH = "product_consumption.csv"
encodings_to_try = ["utf-8-sig", "cp1252", "latin1", "utf-16"]
df = None
for enc in encodings_to_try:
  try:
    # Đọc thử dòng đầu để biết file có tiêu đề hay không
    first_row = pd.read_csv(CSV_PATH, encoding=enc, header=None, nrows=1)
    has_header = pd.isna(pd.to_numeric(first_row.iloc[0, 3], errors="coerce"))

    df = pd.read_csv(
        CSV_PATH,
        encoding=enc,
        header=None,
        names=col_names,
        skiprows=1 if has_header else 0,
    )
    break
  except UnicodeError:
    continue

if df is None:
  raise ValueError("Không đọc được file CSV. Hãy kiểm tra lại file xuất từ SSMS.")

features = [
    "Order_Line_Count",
    "Total_Quantity",
    "Total_Revenue_USD",
    "Total_Profit",
    "Avg_Price_USD",
    "Avg_Discount",
]

# Ép kiểu số cho các cột đặc trưng
df[features] = df[features].apply(pd.to_numeric, errors="coerce")
print("Kích thước dữ liệu:", df.shape)

# 2. Tiền xử lý đúng như Bước 2.3 (log1p cho biến dương lệch phải + StandardScaler)
X_processed = df[features].copy()
for col in ["Order_Line_Count", "Total_Quantity", "Total_Revenue_USD"]:
  X_processed[col] = np.log1p(X_processed[col].clip(lower=0))

X_scaled = StandardScaler().fit_transform(X_processed)

# 3. Chạy thử lần lượt các K = 2, 3, 4, 5 để so sánh
for k in [2, 3, 4, 5]:
  model = KMeans(n_clusters=k, random_state=42, n_init=20)
  labels = model.fit_predict(X_scaled)
  temp = df.copy()
  temp["Cluster"] = labels

  counts = temp["Cluster"].value_counts().sort_index()
  pcts = (counts / len(temp) * 100).round(2)
  summary_cnt = pd.DataFrame({"Count": counts, "Pct (%)": pcts})

  means = temp.groupby("Cluster")[features].mean().round(2)

  print(f"\n==================== K = {k} ====================")
  print(summary_cnt)
  print("\nTrung bình (Mean) từng cụm:")
  print(means)