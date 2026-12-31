# ITI • House Price Prediction · دليل التشغيل

من جذر المشروع نفّذ `python3 ops/local.py --with-demo` ثم افتح [http://127.0.0.1:5173/](http://127.0.0.1:5173/) بعد ظهور `READY`. راجع [المتطلبات وطريقة الدخول](main.md). بعد ظهور `DEMO ready` افتح [العرض المعزول](http://127.0.0.1:4862/) وجرب نموذج العقار مباشرة. أمر `RUN.txt` يشغّل الخدمتين. لتشغيل التطبيق المتصل وحده استخدم `python3 ops/local.py`، وللعرض وحده استخدم `python3 front-deploy/run.py`. لا تشغّل العرض مرتين.

يستكشف الباحث عن شقة أثر موقعها ومساحتها في سعر العرض بالروبية الهندية. يجمع النموذج تفاصيل العقار ويعرض التقدير مع المدخلات للمقارنة.

[التشغيل والوثائق](main.md) · [PDF](docs/Project-Overview.pdf) · [نتائج الاختبار](CHECK-REPORT.md)

[وثائق التطبيق الأصلي](repo/README.md)

<!-- end-check -->

## Checkout layout

Combine the [frontend](../../tree/frontend) branch inside `repo/frontend/` and the [frontend-deploy](../../tree/frontend-deploy) branch inside `front-deploy/`. The original model is packaged byte-for-byte in `repo/backend/models/parts/`; the API restores it automatically when needed. Original dataset and intermediate data remain local.
