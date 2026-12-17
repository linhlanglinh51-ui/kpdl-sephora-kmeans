import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

# ==========================================
# BƯỚC 2.1 & 2.2: ĐỌC DỮ LIỆU & KIỂM TRA ĐẶC TRƯNG
# ==========================================
# File CSV xuất từ SSMS KHÔNG có dòng tiêu đề, nên đặt tên cột thủ công.
# Thứ tự cột phải khớp với câu SELECT trong SSMS.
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
    print(f"Đọc file thành công với encoding: {enc}")
    print("File có dòng tiêu đề:", "Có (đã bỏ qua)" if has_header else "Không")
    break
  except UnicodeError:
    continue

if df is None:
  raise ValueError(
      "Không đọc được file CSV bằng các encoding phổ biến. Hãy kiểm tra lại"
      " file khi xuất từ SSMS."
  )

features = [
    "Order_Line_Count",
    "Total_Quantity",
    "Total_Revenue_USD",
    "Total_Profit",
    "Avg_Price_USD",
    "Avg_Discount",
]

# Ép kiểu số cho các cột đặc trưng
numeric_cols = features + ["Total_Net_Sales_USD"]
df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, errors="coerce")

print("\nKích thước dữ liệu (số dòng, số cột):", df.shape)
print("\nKiểm tra NULL:")
print(df[features].isna().sum())

desc = df[features].describe(percentiles=[0.25, 0.5, 0.75, 0.95]).T
desc["skew"] = df[features].skew()
print("\nThống kê mô tả & độ lệch (skew):")
print(
    desc[["min", "25%", "50%", "75%", "95%", "max", "mean", "std", "skew"]].round(
        3
    )
)

print("\nMa trận tương quan (Pearson):")
print(df[features].corr().round(3))

# ==========================================
# BƯỚC 2.3: TIỀN XỬ LÝ (LOG1P + STANDARDSCALER)
# ==========================================
X_processed = df[features].copy()

# Không áp dụng log1p cho Total_Profit vì có giá trị âm
skewed_positive_cols = ["Order_Line_Count", "Total_Quantity", "Total_Revenue_USD"]
for col in skewed_positive_cols:
  X_processed[col] = np.log1p(X_processed[col].clip(lower=0))

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X_processed)

print("\nKiểm tra sau chuẩn hóa StandardScaler:")
print("Số NaN:", np.isnan(X_scaled).sum(), "| Số Inf:", np.isinf(X_scaled).sum())
print("Mean sau scale:", np.round(X_scaled.mean(axis=0), 4))
print("Std sau scale :", np.round(X_scaled.std(axis=0), 4))

# ==========================================
# BƯỚC 2.4: TÌM SỐ CỤM TỐI ƯU K (ELBOW & SILHOUETTE)
# ==========================================
k_range = list(range(2, 9))
inertias = []
silhouettes = []

print("\n--- Đánh giá K bằng Elbow (Inertia) & Silhouette Score ---")
for k in k_range:
  kmeans_tmp = KMeans(n_clusters=k, random_state=42, n_init=20)
  labels_tmp = kmeans_tmp.fit_predict(X_scaled)
  inertias.append(kmeans_tmp.inertia_)
  sil = silhouette_score(X_scaled, labels_tmp)
  silhouettes.append(sil)
  print(f"K = {k} | Inertia = {kmeans_tmp.inertia_:10.2f} | Silhouette = {sil:.4f}")

fig, axes = plt.subplots(1, 2, figsize=(12, 4))

axes[0].plot(k_range, inertias, marker="o")
axes[0].set_title("Elbow Method (Inertia theo K)")
axes[0].set_xlabel("Số cụm (K)")
axes[0].set_ylabel("Inertia (WCSS)")
axes[0].set_xticks(k_range)
axes[0].grid(True, linestyle="--", alpha=0.5)

axes[1].plot(k_range, silhouettes, marker="o", color="tab:green")
axes[1].set_title("Silhouette Score theo K")
axes[1].set_xlabel("Số cụm (K)")
axes[1].set_ylabel("Silhouette Score")
axes[1].set_xticks(k_range)
axes[1].grid(True, linestyle="--", alpha=0.5)

plt.tight_layout()
plt.savefig("k_selection_elbow_silhouette.png", dpi=150)
plt.show()

# ==========================================
# BƯỚC 2.5: HUẤN LUYỆN K-MEANS, PHÂN TÍCH & XUẤT KẾT QUẢ
# ==========================================
optimal_k = 3  # Có thể chỉnh thành 4 hoặc 5 nếu muốn so sánh thêm

kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=20)
df["Cluster"] = kmeans.fit_predict(X_scaled)

cluster_counts = df["Cluster"].value_counts().sort_index()
cluster_summary = pd.DataFrame({
    "Product_Count": cluster_counts,
    "Percentage (%)": (cluster_counts / len(df) * 100).round(2),
})
print("\n--- Số lượng sản phẩm theo cụm ---")
print(cluster_summary)

print("\n--- Trung bình (Mean) các chỉ số gốc theo cụm ---")
cluster_means = df.groupby("Cluster")[features].mean().round(2)
print(cluster_means)

print("\n--- Trung vị (Median) các chỉ số gốc theo cụm ---")
cluster_medians = df.groupby("Cluster")[features].median().round(2)
print(cluster_medians)

for extra_col in ["Representative_Brand", "Cosmetics_Category"]:
  if extra_col in df.columns:
    print(f"\n--- Top 3 {extra_col} theo từng cụm ---")
    for c in sorted(df["Cluster"].unique()):
      top_vals = (
          df[df["Cluster"] == c][extra_col].value_counts().head(3).to_dict()
      )
      print(f"Cụm {c}: {top_vals}")

output_csv = "product_consumption_clustered.csv"
df.to_csv(output_csv, index=False, encoding="utf-8-sig")
print(f"\nĐã xuất file kết quả phân cụm: {output_csv}")

# ==========================================
# BƯỚC 2.6: TRỰC QUAN HÓA KẾT QUẢ PHÂN CỤM
# ==========================================
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))

# 1. Số lượng sản phẩm theo cụm
axes[0].bar(
    cluster_counts.index.astype(str),
    cluster_counts.values,
    color="tab:blue",
)
axes[0].set_title("Số lượng sản phẩm theo cụm")
axes[0].set_xlabel("Cluster")
axes[0].set_ylabel("Số sản phẩm")
axes[0].grid(axis="y", linestyle="--", alpha=0.5)

# 2. Doanh thu trung bình theo cụm
axes[1].bar(
    cluster_means.index.astype(str),
    cluster_means["Total_Revenue_USD"].values,
    color="tab:orange",
)
axes[1].set_title("Doanh thu trung bình (USD) theo cụm")
axes[1].set_xlabel("Cluster")
axes[1].set_ylabel("Mean Total_Revenue_USD")
axes[1].grid(axis="y", linestyle="--", alpha=0.5)

# 3. Số lượng bán trung bình theo cụm
axes[2].bar(
    cluster_means.index.astype(str),
    cluster_means["Total_Quantity"].values,
    color="tab:purple",
)
axes[2].set_title("Sản lượng bán trung bình theo cụm")
axes[2].set_xlabel("Cluster")
axes[2].set_ylabel("Mean Total_Quantity")
axes[2].grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()
plt.savefig("cluster_profiles_summary.png", dpi=150)
plt.show()