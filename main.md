# ITI • House Price Prediction • تقدير سعر شقة

يستكشف الباحث عن شقة أثر موقعها ومساحتها في سعر العرض بالروبية الهندية. يجمع النموذج تفاصيل العقار ويعرض التقدير مع المدخلات للمقارنة.

## تشغيل المشروع محليًا

من جذر المشروع على Linux شغّل أمر [RUN.txt](RUN.txt) باستخدام Python 3 وNode.js وnpm وuv. قد يحتاج تثبيت الاعتماديات إلى اتصال بالإنترنت.

```sh
python3 ops/local.py --with-demo
```

بعد ظهور `DEMO ready` افتح [العرض المعزول](http://127.0.0.1:4862/) وجرب نموذج العقار مباشرة. أمر `RUN.txt` يشغّل الخدمتين. لتشغيل التطبيق المتصل وحده استخدم `python3 ops/local.py`، وللعرض وحده استخدم `python3 front-deploy/run.py`. لا تشغّل العرض مرتين.

انتظر ظهور `READY` ثم افتح [http://127.0.0.1:5173/](http://127.0.0.1:5173/). للإيقاف اضغط `Ctrl+C` مرة واحدة وانتظر عودة سطر الأوامر.

الخدمات المحلية تشمل FastAPI 8000.

اختر منطقة وأدخل مواصفات العقار ثم اطلب التوقع.

يجهز المشغّل نسخة مؤقتة من مصدر الواجهة. أعد التشغيل لرؤية تعديلات المصدر.

## عرض front-deploy المنفصل

الواجهة الأصلية تعمل مباشرة بكل المدن و17 مثالًا لعقارات افتراضية، باستخدام نفس نموذج Random Forest المدرب (120 شجرة) داخل المتصفح.

```sh
python3 front-deploy/run.py
```

افتح http://127.0.0.1:4862/، ثم اختر مثال New Delhi model reference واضغط Predict. التقدير يطابق قيمة النموذج الأصلية 14,993,247.52 روبية. لا يحتاج العرض API أو أسرارًا.

## التطبيق الأصلي

يعيد GET /locations المدن. يتحقق PredictionRequest من الصفات قبل POST /predict، وتسترجع الخدمة predicted_price من خط معالجة Random Forest.

من repo ثبّت `python -m pip install -r backend/requirements-dev.txt` في بيئة Python 3.12. من backend شغّل `python -m uvicorn app.main:app --port 8000`، ومن frontend شغّل `npm ci && npm run dev`. يمرر Vite الطلبات من 5173 إلى 8000.

نجحت طلبات POST /predict الفعلية من الواجهة الأصلية إلى النموذج عبر Vite على المقاسين. لم يُعَد التدريب.

## دليل الملفات

[PDF](docs/Project-Overview.pdf) · [المصدر](docs/Project-Overview.html) · [النطاق](docs/BLUEPRINT.md) · [التدفق](docs/FLOW.md) · [الأدوات](docs/TOOLS.md) · [المعمارية](docs/ARCHITECTURE.md) · [فهرس المصدر](docs/audit/SOURCE-MAP.md) · [العرض](front-deploy/README.md) · [التقرير](CHECK-REPORT.md)
