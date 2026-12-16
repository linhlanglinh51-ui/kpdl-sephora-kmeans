import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

# 1. Doc du lieu
df = None
for enc in ['utf-8-sig', 'cp1252', 'latin1', 'utf-16']:
  try:
    df = pd.read_csv('product_consumption.csv', encoding=enc)
    break
  except UnicodeDecodeError:
    continue

df.columns = df.columns.str.strip()

features = [
    'Order_Line_Count',
    'Total_Quantity',
    'Total_Revenue_USD',
    'Total_Profit',
    'Avg_Price_USD',
    'Avg_Discount',
]

# 2. Tien xu ly & chuan hoa
X_proc = df[features].copy()
for col in ['Order_Line_Count', 'Total_Quantity', 'Total_Revenue_USD']:
  X_proc[col] = np.log1p(X_proc[col].clip(lower=0))

X_scaled = StandardScaler().fit_transform(X_proc)

cluster_names_map = {
    3: {
        0: 'High-Volume Mass Market',
        1: 'High-Value Core Revenue',
        2: 'Low-Consumption Slow Movers',
    },
    4: {
        0: 'Low-Consumption High-Discount',
        1: 'Low-Consumption Low-Discount',
        2: 'High-Volume Mass Market',
        3: 'High-Value Core Revenue',
    },
    5: {
        0: 'High-Volume Mass Market',
        1: 'Low-Consumption High-Discount',
        2: 'Premium Niche Low-Frequency',
        3: 'Low-Consumption Low-Discount',
        4: 'Super-Star High-Value',
    },
}

# 3. Chay K = 3, 4, 5, xuat CSV + bieu do + bang tong hop
for k in [3, 4, 5]:
  km = KMeans(n_clusters=k, random_state=42, n_init=20)
  labels = km.fit_predict(X_scaled)
  sil = silhouette_score(X_scaled, labels)

  out_df = df.copy()
  out_df['Cluster'] = labels
  out_df['Cluster_Name'] = out_df['Cluster'].map(cluster_names_map[k])

  csv_name = f'product_consumption_k{k}.csv'
  out_df.to_csv(csv_name, index=False, encoding='utf-8-sig')

  print(
      f'\n================ K = {k} (Inertia={km.inertia_:.2f},'
      f' Silhouette={sil:.4f}) ================'
  )
  summary = (
      out_df.groupby(['Cluster', 'Cluster_Name'])
      .agg(
          Product_Count=('Cluster', 'count'),
          Mean_Orders=('Order_Line_Count', 'mean'),
          Mean_Qty=('Total_Quantity', 'mean'),
          Mean_Revenue=('Total_Revenue_USD', 'mean'),
          Mean_Profit=('Total_Profit', 'mean'),
          Mean_Price=('Avg_Price_USD', 'mean'),
          Mean_Discount=('Avg_Discount', 'mean'),
      )
      .round(2)
  )
  print(summary.to_string())

  fig, axes = plt.subplots(1, 2, figsize=(13, 5))
  counts = out_df['Cluster'].value_counts().sort_index()
  axes[0].bar(
      [f'C{c}' for c in counts.index], counts.values, color='#4C72B0', width=0.55
  )
  axes[0].set_title(f'K={k}: So luong san pham moi cum')
  axes[0].set_ylabel('So san pham')
  for i, v in enumerate(counts.values):
    axes[0].text(i, v + 25, str(v), ha='center', fontsize=9)

  rev_means = out_df.groupby('Cluster')['Total_Revenue_USD'].mean().sort_index()
  axes[1].bar(
      [f'C{c}' for c in rev_means.index],
      rev_means.values,
      color='#DD8452',
      width=0.55,
  )
  axes[1].set_title(f'K={k}: Doanh thu trung binh (USD) moi cum')
  axes[1].set_ylabel('Mean Total_Revenue_USD')
  for i, v in enumerate(rev_means.values):
    axes[1].text(i, v + 120, f'{v:,.0f}', ha='center', fontsize=9)

  plt.tight_layout()
  png_name = f'cluster_summary_k{k}.png'
  plt.savefig(png_name, dpi=150)
  plt.close()
  print(f'Da luu: {csv_name} va {png_name}')