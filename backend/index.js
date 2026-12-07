import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import axios from 'axios';

dotenv.config();

const app = express();
const PORT = process.env.PORT || 5000;
const AI_SERVICE_URL = process.env.AI_SERVICE_URL || 'http://localhost:8000';

app.use(cors());
app.use(express.json());

// 1. مسار اختباري للتأكد من عمل الخادم
app.get('/', (req, res) => {
  res.json({ message: "Customs Fraud Detection Backend is Running! 🚀" });
});

// 2. المسار الجديد: استقبال البيانات وتمريرها لبايثون
app.post('/api/check-fraud', async (req, res) => {
  try {
    const { invoice_price, container_weight } = req.body;

    // التحقق من وجود البيانات
    if (!invoice_price || !container_weight) {
      return res.status(400).json({ error: "الرجاء إرسال السعر والوزن" });
    }

    // إرسال البيانات إلى خادم بايثون (FastAPI)
    const aiResponse = await axios.post(`${AI_SERVICE_URL}/api/v1/detect-anomaly`, {
      invoice_price: Number(invoice_price),
      container_weight: Number(container_weight)
    });

    // إعادة النتيجة القادمة من الذكاء الاصطناعي إلى المستخدم
    res.json({
      message: "تم التحليل بنجاح",
      data: aiResponse.data
    });

  } catch (error) {
    console.error("خطأ في الاتصال بخدمة الذكاء الاصطناعي:", error.message);
    res.status(500).json({ 
      error: "حدث خطأ أثناء الاتصال بمحرك الذكاء الاصطناعي. تأكد من تشغيله." 
    });
  }
});

app.listen(PORT, () => {
  console.log(`Server is running on http://localhost:${PORT}`);
});
