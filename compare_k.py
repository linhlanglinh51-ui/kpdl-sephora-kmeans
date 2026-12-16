import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

# 1. Đọc lại dữ liệu từ file CSV gốc đã xuất từ SQL Server
encodings_to_try = ["utf-8-sig", "cp1252", "latin1", "utf-16"]
df = None
for enc in encodings_to_try:
  try:
    df = pd.read_csv("product_consumption.csv", encoding=enc)
    break
  except UnicodeDecodeError:
    continue

df.columns = df.columns.str.strip()

features = [
    "Order_Line_Count",
    "Total_Quantity",
    "Total_Revenue_USD",
    "Total_Profit",
    "Avg_Price_USD",
    "Avg_Discount",
]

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

  means = (
      temp.groupby("Cluster")[
          [
              "Order_Line_Count",
              "Total_Quantity",
              "Total_Revenue_USD",
              "Total_Profit",
              "Avg_Price_USD",
              "Avg_Discount",
          ]
      ]
      .mean()
      .round(2)
  )

  print(f"\n==================== K = {k} ====================")
  print(summary_cnt)
  print("\nTrung bình (Mean) từng cụm:")
  print(means)