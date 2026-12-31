# ITI • House Price Prediction • العرض المستقل

نسخة Vite من الواجهة الأصلية، بكل المدن وكل خصائص العقار. تستخدم نموذج Random Forest المدرب داخل المتصفح.

- scripts/export_browser_model.py يحوّل الأشجار والترميز والتهيئة الرقمية إلى ملفات متصفح مضغوطة.
- src/model/predict.ts يشغّل التوقع الفعلي باستخدام 120 شجرة.
- public/model يحفظ أجزاء النموذج، وpublic/model-report يحفظ تقرير التقييم.
- src/model/samples.json يوفر 17 مثالًا لعقارات افتراضية.

التشغيل: python3 front-deploy/run.py. النشر على Vercel من فرع frontend-deploy، إطار Vite، build npm run build، الناتج dist. لا يحتاج العرض إعدادات API.
