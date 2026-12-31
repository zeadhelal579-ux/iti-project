# تقدير سعر شقة

يستكشف الباحث عن شقة أثر موقعها ومساحتها في سعر العرض بالروبية الهندية. يجمع النموذج تفاصيل العقار ويعرض التقدير مع المدخلات للمقارنة.

## الدور والواجهة

زائر ← نموذج العقار

اختر Bangalore ومساحة 1000 قدم مربعة، واترك باقي القيم كما هي واضغط Predict. تفتح صفحة النتيجة ويبلغ تقدير المحاكاة 65 لاك. جرّب مساحة أخرى لمقارنة التقدير.

## الكيانات والعلاقات

يعيد GET /locations المدن. يتحقق PredictionRequest من الصفات قبل POST /predict، وتسترجع الخدمة predicted_price من خط معالجة Random Forest.

يستخدم العرض سعرًا ثابتًا للقدم حسب المدينة. النموذج الفعلي يستخدم خصائص أكثر، والنتيجة ليست تقييمًا رسميًا للعقار.

## نقاط الدخول

- [`repo/frontend/src/App.tsx`](<../repo/frontend/src/App.tsx>)
- [`repo/backend/app/api/routes/prediction.py`](<../repo/backend/app/api/routes/prediction.py>)
- [`repo/backend/app/services/inference.py`](<../repo/backend/app/services/inference.py>)
- [`repo/training/phase2.py`](<../repo/training/phase2.py>)
- [`front-deploy/src/api/predictionClient.ts`](<../front-deploy/src/api/predictionClient.ts>)

[تفصيل المكوّنات](ARCHITECTURE.md)
