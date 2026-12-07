import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

# 1. قراءة البيانات
df = pd.read_csv('data/synthetic_invoices.csv')

# 2. تحديد البيانات الطبيعية والشاذة بناءً على القيم (لأغراض الرسم فقط)
# البيانات الطبيعية: السعر بين 500 و 1500، والوزن بين 15000 و 25000
normal_data = df[(df['Invoice_Price'] < 2000) & (df['Container_Weight'] > 10000)]
# البيانات الشاذة: أي شيء خارج هذا النطاق
anomaly_data = df[~((df['Invoice_Price'] < 2000) & (df['Container_Weight'] > 10000))]

# 3. رسم البيانات
plt.figure(figsize=(10, 6))
plt.scatter(normal_data['Invoice_Price'], normal_data['Container_Weight'], color='blue', label='طبيعي (Normal)')
plt.scatter(anomaly_data['Invoice_Price'], anomaly_data['Container_Weight'], color='red', label='شاذ (Anomaly)')

plt.title('كيف ترى خوارزمية Isolation Forest البيانات؟')
plt.xlabel('سعر الفاتورة ($)')
plt.ylabel('وزن الحاوية (كجم)')
plt.legend()
plt.grid(True)
plt.savefig('data/anomaly_plot.png', dpi=300, bbox_inches='tight')
print("✅ تم حفظ الرسم البياني بنجاح في data/anomaly_plot.png")
