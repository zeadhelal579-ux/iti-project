# ITI • House Price Prediction • المعمارية

React · FastAPI · scikit-learn · Random Forest

```mermaid
flowchart LR
    A["listing"] --> B["schema"]
    B["schema"] --> C["forest"]
    C["forest"] --> D["INR"]
```

يعيد GET /locations المدن. يتحقق PredictionRequest من الصفات قبل POST /predict، وتسترجع الخدمة predicted_price من خط معالجة Random Forest.

## حدود التشغيل

يقدّم خادم Python ملفات العرض عبر HTTP على 127.0.0.1 فقط. تسجيل الدخول التجريبي محاكاة داخل المتصفح ولا يمنح صلاحيات في التطبيق المتصل. يستخدم العرض سعرًا ثابتًا للقدم حسب المدينة. النموذج الفعلي يستخدم خصائص أكثر، والنتيجة ليست تقييمًا رسميًا للعقار.

صحّح المساحة أو رقم الطابق عند ظهور خطأ إدخال. عند تعطل التحميل راجع backend/models وإصدارات الحزم المثبتة.

- [نموذج العقار](architecture/frontend.md) · `repo/frontend/`
- [خدمة التقدير](architecture/backend.md) · `repo/backend/`
- [تجهيز البيانات](architecture/training.md) · `repo/training/`
- [العرض المستقل](architecture/front-deploy.md) · `front-deploy/`

[التدفق](FLOW.md) · [الملفات والتصريحات](audit/SOURCE-MAP.md)
