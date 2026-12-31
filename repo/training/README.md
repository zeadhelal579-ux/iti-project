# تجهيز البيانات • ITI • House Price Prediction

يعيد GET /locations المدن. يتحقق PredictionRequest من الصفات قبل POST /predict، وتسترجع الخدمة predicted_price من خط معالجة Random Forest.

من repo ثبّت `python -m pip install -r backend/requirements-dev.txt` في بيئة Python 3.12. من backend شغّل `python -m uvicorn app.main:app --port 8000`، ومن frontend شغّل `npm ci && npm run dev`. يمرر Vite الطلبات من 5173 إلى 8000.

صحّح المساحة أو رقم الطابق عند ظهور خطأ إدخال. عند تعطل التحميل راجع backend/models وإصدارات الحزم المثبتة.

[ملفات التنفيذ](../../docs/architecture/training.md) · [الاختبارات](../../CHECK-REPORT.md)

<!-- end-check -->
