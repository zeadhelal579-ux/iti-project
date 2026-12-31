# ITI • House Price Prediction • الأدوات

React · FastAPI · scikit-learn · Random Forest

يعيد GET /locations المدن. يتحقق PredictionRequest من الصفات قبل POST /predict، وتسترجع الخدمة predicted_price من خط معالجة Random Forest.

من repo ثبّت `python -m pip install -r backend/requirements-dev.txt` في بيئة Python 3.12. من backend شغّل `python -m uvicorn app.main:app --port 8000`، ومن frontend شغّل `npm ci && npm run dev`. يمرر Vite الطلبات من 5173 إلى 8000.

## العرض والفحص

Python 3.10 أو أحدث وNode.js 24.22 وnpm 11.19 واتصال لتثبيت الاعتماديات. Vite · npm run build · dist. يستخدم tests/demo.cjs مكتبة Playwright مع Chromium. يشير CHROME إلى متصفح بديل عند الحاجة.

## الحزم المباشرة ومواقعها

- [front-deploy/package-lock.json](<../front-deploy/package-lock.json>) · transitive dependency lock
- [front-deploy/package.json](<../front-deploy/package.json>) · dependencies · `react ^19.2.8`, `react-dom ^19.2.8`, `react-router-dom ^7.18.1`
- [front-deploy/package.json](<../front-deploy/package.json>) · devDependencies · `@types/react ^19.2.17`, `@types/react-dom ^19.2.3`, `@vitejs/plugin-react ^6.0.4`, `typescript ~6.0.2`, `vite ^8.1.1`
- [repo/requirements.txt](<../repo/requirements.txt>) · `fastapi==0.165.0`, `uvicorn[standard]==0.55.0`, `pydantic==2.14.4`, `pydantic-settings==2.16.3`, `pandas==3.1.2`, `scikit-learn==1.9.1`, `numpy==2.5.5`, `joblib==1.6.0`
- [repo/backend/requirements-dev.txt](<../repo/backend/requirements-dev.txt>) · `pytest`, `httpx`
- [repo/frontend/package-lock.json](<../repo/frontend/package-lock.json>) · transitive dependency lock
- [repo/frontend/package.json](<../repo/frontend/package.json>) · dependencies · `react ^19.2.8`, `react-dom ^19.2.8`, `react-router-dom ^7.18.1`
- [repo/frontend/package.json](<../repo/frontend/package.json>) · devDependencies · `@types/react ^19.2.17`, `@types/react-dom ^19.2.3`, `@vitejs/plugin-react ^6.0.4`, `typescript ~6.0.2`, `vite ^8.1.1`
- [repo/training/requirements.txt](<../repo/training/requirements.txt>) · `matplotlib==3.11.2`, `reportlab==4.4.9`

## Environment names

`CHROME`, `VITE_API_BASE_URL`
