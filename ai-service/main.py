from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import pandas as pd
import os

# 1. تهيئة التطبيق
app = FastAPI(
    title="Customs Fraud Detection AI API",
    description="API لكشف الشواذ في أسعار وأوزان الشحنات",
    version="1.0"
)

# 2. تحميل النموذج المدرب مسبقاً
MODEL_PATH = 'models/isolation_forest_model.pkl'
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError("لم يتم العثور على النموذج، يرجى تشغيل train_anomaly.py أولاً")

model = joblib.load(MODEL_PATH)

# 3. تعريف شكل البيانات التي ستأتي من Node.js
class ShipmentData(BaseModel):
    invoice_price: float
    container_weight: float

# 4. إنشاء نقطة اتصال (Endpoint) لاستقبال البيانات
@app.post("/api/v1/detect-anomaly")
def detect_anomaly(data: ShipmentData):
    try:
        # تحويل البيانات القادمة إلى DataFrame (لأن النموذج يتوقع DataFrame)
        df = pd.DataFrame([{
            'Invoice_Price': data.invoice_price,
            'Container_Weight': data.container_weight
        }])
        
        # توقع النتيجة (1 طبيعي، -1 شاذ)
        prediction = model.predict(df)[0]
        
        # حساب درجة الخطورة بناءً على مسافة النموذج (Anomaly Score)
        # كلما كانت القيمة سالبة أكثر، كلما زادت الخطورة
        anomaly_score = model.decision_function(df)[0]
        
        # تحويل النتيجة إلى صيغة يفهمها النظام
        is_anomaly = bool(prediction == -1)
        
        return {
            "is_anomaly": is_anomaly,
            "status": "مشبوه (High Risk)" if is_anomaly else "طبيعي (Normal)",
            "risk_score": float(abs(anomaly_score) * 100) # تحويلها إلى نسبة مئوية تقريبية
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# لتشغيل الخادم مباشرة عبر python main.py
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
