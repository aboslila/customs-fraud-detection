import os
import pandas as pd
import comtradeapicall
from dotenv import load_dotenv

# تحميل المتغيرات من ملف .env
load_dotenv()
SUBSCRIPTION_KEY = os.getenv("COMTRADE_KEY")

def fetch_and_filter_comtrade(hs_code: str, year: str, reporter_code: str = "818"):
    """
    يجلب بيانات UN Comtrade ويطبق الفلاتر.
    reporter_code: 818 هو رمز مصر.
    """
    if not SUBSCRIPTION_KEY:
        print("❌ خطأ: لم يتم العثور على المفتاح في ملف .env. تأكد من إضافة COMTRADE_KEY.")
        return None

    print(f"⏳ جاري جلب بيانات UN Comtrade لرمز HS: {hs_code} لسنة {year}...")
    
    try:
        # استدعاء API: نوع البيانات (C = سلع)، التكرار (A = سنوي)، التصنيف (HS)
        # flowCode="M" يعني واردات (Imports)
        df = comtradeapicall.getFinalData(
            subscription_key=SUBSCRIPTION_KEY,
            typeCode="C",
            freqCode="A",
            clCode="HS",
            period=year,
            reporterCode=reporter_code,
            cmdCode=hs_code,
            flowCode="M",
            partnerCode=None, 
            partner2Code=None,
            customsCode=None,
            motCode=None,
            maxRecords=500
        )
        
        if df is None or df.empty:
            print("⚠️ لم يتم العثور على بيانات. قد يكون رمز HS أو الدولة غير متاحين لهذه السنة.")
            return None

        print(f"✅ تم جلب {len(df)} صفاً من البيانات.")
        
        # 1. تصفية الصفوف التي ليس لها وزن صافي أو قيمة
        df = df[(df['netWgt'] > 0) & (df['primaryValue'] > 0)].copy()
        
        # 2. حساب سعر الوحدة (Unit Value) = القيمة / الوزن الصافي
        df['unit_value'] = df['primaryValue'] / df['netWgt']
        
        # 3. فلترة الكميات الصغيرة (تجاهل الشحنات التي وزنها أقل من 1000 كجم)
        df_filtered = df[df['netWgt'] >= 1000].copy()
        print(f"📉 بعد تجاهل الكميات الصغيرة (< 1000 كجم)، تبقى {len(df_filtered)} صفاً.")
        
        if df_filtered.empty:
            print("⚠️ كل الصفوف كانت كميات صغيرة. سنستخدم البيانات الأصلية بدون فلتر الكمية.")
            df_filtered = df.copy()
        
        # 4. حساب الوسيط (Median) بدلاً من المتوسط
        median_unit_value = df_filtered['unit_value'].median()
        
        # 5. إزالة الشواذ الإحصائية (Outliers) باستخدام IQR
        Q1 = df_filtered['unit_value'].quantile(0.25)
        Q3 = df_filtered['unit_value'].quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        df_clean = df_filtered[(df_filtered['unit_value'] >= lower_bound) & 
                               (df_filtered['unit_value'] <= upper_bound)]
        
        print(f"🧹 بعد إزالة الشواذ الإحصائية، تبقى {len(df_clean)} صفاً نظيفاً.")
        
        # إعادة حساب الوسيط بعد التنظيف
        clean_median = df_clean['unit_value'].median()
        print(f"✅ السعر المرجعي النهائي (الوسيط النظيف) = {clean_median:.2f} دولار/كجم")
        
        # عرض عينة من البيانات النظيفة
        print("\n📋 عينة من البيانات النظيفة (أول 5 صفوف):")
        print(df_clean[['reporterDesc', 'partnerDesc', 'netWgt', 'primaryValue', 'unit_value']].head())
        
        return clean_median

    except Exception as e:
        print(f"❌ حدث خطأ أثناء جلب البيانات: {e}")
        return None

# --- تشغيل الاختبار ---
if __name__ == "__main__":
    # جلب سعر القهوة (HS 0901) في مصر (818) لسنة 2022
    reference_price = fetch_and_filter_comtrade(hs_code="0901", year="2022", reporter_code="818")
    
    if reference_price:
        # مثال على حساب نسبة الانحراف لفاتورة بسعر 15 دولار/كجم
        invoice_price_per_kg = 15.0
        deviation_ratio = invoice_price_per_kg / reference_price
        print(f"\n🔍 فاتورة بسعر {invoice_price_per_kg} دولار/كجم:")
        print(f"نسبة الانحراف عن السعر العالمي = {deviation_ratio:.2f} (إذا كانت > 1.5 فهي مشبوهة)")
