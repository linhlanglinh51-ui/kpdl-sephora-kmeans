import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", None)

# 1. Doc du lieu
# File CSV KHONG co dong tieu de, nen dat ten cot thu cong
# (thu tu cot phai khop voi cau SELECT trong SSMS).
col_names = [
    'Product_Name',
    'Representative_Brand',
    'Cosmetics_Category',
    'Order_Line_Count',
    'Total_Quantity',
    'Total_Revenue_USD',
    'Total_Net_Sales_USD',
    'Total_Profit',
    'Avg_Price_USD',
    'Avg_Discount',
]

CSV_PATH = 'product_consumption.csv'
df = None
for enc in ['utf-8-sig', 'cp1252', 'latin1', 'utf-16']:
  try:
    # Doc thu dong dau de biet file co tieu de hay khong
    first_row = pd.read_csv(CSV_PATH, encoding=enc, header=None, nrows=1)
    has_header = pd.isna(pd.to_numeric(first_row.iloc[0, 3], errors='coerce'))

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
  raise ValueError('Khong doc duoc file CSV. Hay kiem tra lai file xuat tu SSMS.')

features = [
    'Order_Line_Count',
    'Total_Quantity',
    'Total_Revenue_USD',
    'Total_Profit',
    'Avg_Price_USD',
    'Avg_Discount',
]
df[features] = df[features].apply(pd.to_numeric, errors='coerce')
print('Kich thuoc du lieu:', df.shape)

# 2. Tien xu ly & chuan hoa
X_proc = df[features].copy()
for col in ['Order_Line_Count', 'Total_Quantity', 'Total_Revenue_USD']:
  X_proc[col] = np.log1p(X_proc[col].clip(lower=0))

X_scaled = StandardScaler().fit_transform(X_proc)


# 2b. Dat ten cum TU DONG theo dac diem cua cum.
# Chi so cum (0, 1, 2...) do KMeans tu danh so va co the doi giua cac lan chay
# hoac giua cac phien ban sklearn, nen KHONG nen gan ten co dinh theo chi so.
def name_clusters(means: pd.DataFrame, k: int) -> dict:
  """Tra ve dict {chi_so_cum: ten_cum} dua tren gia tri trung binh cua cum."""
  remaining = set(means.index)
  names = {}

  def pick(metric, label, highest=True):
    pool = means.loc[sorted(remaining), metric]
    idx = pool.idxmax() if highest else pool.idxmin()
    names[idx] = label
    remaining.discard(idx)

  if k == 3:
    pick('Total_Revenue_USD', 'High-Value Core Revenue')
    pick('Total_Quantity', 'High-Volume Mass Market')
    pick('Total_Quantity', 'Low-Consumption Slow Movers')
  elif k == 4:
    pick('Total_Revenue_USD', 'High-Value Core Revenue')
    pick('Total_Quantity', 'High-Volume Mass Market')
    pick('Avg_Discount', 'Low-Consumption High-Discount')
    pick('Avg_Discount', 'Low-Consumption Low-Discount')
  elif k == 5:
    pick('Total_Revenue_USD', 'Super-Star High-Value')
    pick('Total_Quantity', 'High-Volume Mass Market')
    pick('Avg_Price_USD', 'Premium Niche Low-Frequency')
    pick('Avg_Discount', 'Low-Consumption High-Discount')
    pick('Avg_Discount', 'Low-Consumption Low-Discount')
  else:
    for i in sorted(remaining):
      names[i] = f'Cluster {i}'
  return names


# 3. Chay K = 3, 4, 5, xuat CSV + bieu do + bang tong hop
for k in [3, 4, 5]:
  km = KMeans(n_clusters=k, random_state=42, n_init=20)
  labels = km.fit_predict(X_scaled)
  sil = silhouette_score(X_scaled, labels)

  out_df = df.copy()
  out_df['Cluster'] = labels

  cluster_means = out_df.groupby('Cluster')[features].mean()
  cluster_names = name_clusters(cluster_means, k)
  out_df['Cluster_Name'] = out_df['Cluster'].map(cluster_names)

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