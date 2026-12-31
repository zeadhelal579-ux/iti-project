# ITI • House Price Prediction • خدمة التقدير

يعيد GET /locations المدن. يتحقق PredictionRequest من الصفات قبل POST /predict، وتسترجع الخدمة predicted_price من خط معالجة Random Forest.

## ملفات التنفيذ

- [`repo/backend/app/api/routes/prediction.py`](<../../repo/backend/app/api/routes/prediction.py>)
- [`repo/backend/app/services/inference.py`](<../../repo/backend/app/services/inference.py>)

## التشغيل والاعتماديات

React · FastAPI · scikit-learn · Random Forest

من repo ثبّت `python -m pip install -r backend/requirements-dev.txt` في بيئة Python 3.12. من backend شغّل `python -m uvicorn app.main:app --port 8000`، ومن frontend شغّل `npm ci && npm run dev`. يمرر Vite الطلبات من 5173 إلى 8000.

## التحقق

اختر Bangalore ومساحة 1000 قدم مربعة، واترك باقي القيم كما هي واضغط Predict. تفتح صفحة النتيجة ويبلغ تقدير المحاكاة 65 لاك. جرّب مساحة أخرى لمقارنة التقدير.

صحّح المساحة أو رقم الطابق عند ظهور خطأ إدخال. عند تعطل التحميل راجع backend/models وإصدارات الحزم المثبتة.

[تفاصيل المصدر](../audit/SOURCE-MAP.md) · [نتائج التحقق](../../CHECK-REPORT.md)
