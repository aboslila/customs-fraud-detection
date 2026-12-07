import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
import joblib

# 1. توليد بيانات اصطناعية (Synthetic Data)
# سنفترض أن لدينا 1000 فاتورة طبيعية، و 50 فاتورة مزورة
np.random.seed(42)

# البيانات الطبيعية (الأسعار حول 1000$، الأوزان حول 20000 كجم)
normal_prices = np.random.normal(loc=1000, scale=100, size=1000)
normal_weights = np.random.normal(loc=20000, scale=1000, size=1000)

# البيانات الشاذة (أسعار خرافية، أو أوزان تشير لحاويات فارغة)
anomalous_prices = np.random.uniform(low=5000, high=15000, size=50)
anomalous_weights = np.random.uniform(low=100, high=2000, size=50)

# دمج البيانات
prices = np.concatenate([normal_prices, anomalous_prices])
weights = np.concatenate([normal_weights, anomalous_weights])

# إنشاء DataFrame
df = pd.DataFrame({
    'Invoice_Price': prices,
    'Container_Weight': weights
})

# حفظ البيانات في مجلد data
df.to_csv('data/synthetic_invoices.csv', index=False)
print("✅ تم توليد البيانات الاصطناعية وحفظها في data/synthetic_invoices.csv")

# 2. تدريب خوارزمية Isolation Forest
print("⏳ جاري تدريب خوارزمية اكتشاف الشواذ (Isolation Forest)...")

# نحدد نسبة التلوث (contamination) بـ 5% (لأن الشواذ قليلة مقارنة بالبيانات الطبيعية)
model = IsolationForest(contamination=0.05, random_state=42)
model.fit(df[['Invoice_Price', 'Container_Weight']])

# حفظ النموذج المدرب في مجلد models
joblib.dump(model, 'models/isolation_forest_model.pkl')
print("✅ تم حفظ النموذج المدرب بنجاح في models/isolation_forest_model.pkl")

# 3. اختبار النموذج على بيانات جديدة (تجربة سريعة)
print("\n🔍 اختبار النموذج على حالتين:")
# الحالة الأولى: فاتورة طبيعية (سعر 1050، وزن 20500)
test_normal = pd.DataFrame({'Invoice_Price': [1050], 'Container_Weight': [20500]})
pred_normal = model.predict(test_normal)
print(f"فاتورة طبيعية -> النتيجة: {pred_normal[0]} (1 تعني طبيعي)")

# الحالة الثانية: فاتورة احتيالية (سعر 10000، وزن 500)
test_fraud = pd.DataFrame({'Invoice_Price': [10000], 'Container_Weight': [500]})
pred_fraud = model.predict(test_fraud)
print(f"فاتورة احتيالية -> النتيجة: {pred_fraud[0]} (-1 تعني شاذ/مشبوه)")
