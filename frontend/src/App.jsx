import { useState } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [price, setPrice] = useState('');
  const [weight, setWeight] = useState('');
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setResult(null);

    try {
      // إرسال البيانات إلى خادم Node.js
      const response = await axios.post('http://localhost:5000/api/check-fraud', {
        invoice_price: Number(price),
        container_weight: Number(weight)
      });
      
      setResult(response.data.data);
    } catch (error) {
      console.error(error);
      alert('حدث خطأ في الاتصال بالخادم. تأكد من تشغيل Node.js و Python');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <h1>نظام كشف الاحتيال الجمركي 🛃</h1>
      <p>أدخل بيانات الشحنة للتحقق من مدى خطورتها</p>

      <form onSubmit={handleSubmit} className="form">
        <div className="input-group">
          <label>سعر الفاتورة ($):</label>
          <input 
            type="number" 
            value={price} 
            onChange={(e) => setPrice(e.target.value)} 
            placeholder="مثال: 15000"
            required 
          />
        </div>
        <div className="input-group">
          <label>وزن الحاوية (كجم):</label>
          <input 
            type="number" 
            value={weight} 
            onChange={(e) => setWeight(e.target.value)} 
            placeholder="مثال: 500"
            required 
          />
        </div>
        <button type="submit" disabled={loading}>
          {loading ? 'جاري التحليل...' : 'تحليل الشحنة'}
        </button>
      </form>

      {result && (
        <div className={`result ${result.is_anomaly ? 'danger' : 'safe'}`}>
          <h2>النتيجة: {result.status}</h2>
          <p>درجة الخطورة: {result.risk_score.toFixed(2)}%</p>
        </div>
      )}
    </div>
  );
}

export default App;
