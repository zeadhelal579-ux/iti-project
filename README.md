# ITI | House Price Prediction

A complete machine-learning graduation project for estimating Indian apartment listing prices from property characteristics.

## Features

- Apartment price prediction in INR using all original property attributes.
- Full location catalog, input validation, sample listings and prediction results.
- FastAPI inference API with trained scikit-learn pipeline.
- Data cleaning, feature engineering, grouped cross-validation, model comparison and holdout evaluation.
- Public showcase running the same fitted Random Forest directly in the browser.

## Technology

| Component | Stack |
| --- | --- |
| Frontend | React, TypeScript, Vite, React Router |
| Backend | Python, FastAPI, Pydantic |
| Machine learning | scikit-learn, pandas, NumPy, joblib |
| Model | 120-tree Random Forest, log-target transformation |
| Deployment | Vercel, portable browser inference |

## Model evaluation

| Evaluation | MAE | RMSE | R² |
| --- | ---: | ---: | ---: |
| Cross-validation | ₹ 31.60 lakh | ₹ 687.95 lakh | 0.034 |
| Held-out data | ₹ 26.70 lakh | ₹ 98.39 lakh | 0.611 |

The model was trained on 52,073 listings and evaluated on 13,016 holdout listings. The original report documents the effects of extreme prices and the limitations of advertised listing prices.

## Repository branches

| Branch | Contents |
| --- | --- |
| [main](../../tree/main) | Project overview |
| [frontend](../../tree/frontend) | Original React source |
| [backend](../../tree/backend) | FastAPI service, tests, documentation and original trained model artifact |
| [ai](../../tree/ai) | Dataset preparation, feature engineering, training, evaluation and fitted model |
| [frontend-deploy](../../tree/frontend-deploy) | Full real-model browser demo with sample properties and evaluation report |

## Try the public demo

The browser deployment includes the actual fitted forest, all property fields, the location list and 17 sample properties. Compare the New Delhi reference estimate with the saved model metrics. No API key or server is required for the showcase.

Vercel settings: branch `frontend-deploy`, root `.`, framework Vite, build `npm run build`, output `dist`.

## Run the complete application

Combine the backend branch's workspace layout with the frontend branch under `repo/frontend/` and the deployment branch under `front-deploy/`. The backend will reconstruct the original trained weights from the model chunks if necessary. The original model checksum is provided with the parts.

The raw Kaggle dataset and intermediate training data remain local. The AI branch includes training scripts, manifests and evaluation results for reproduction.

## العربية

مشروع ITI لتقدير سعر الشقق في الهند باستخدام نموذج Random Forest، مع واجهة إدخال وتوقع، وواجهة FastAPI، ومراحل تنظيف البيانات وتدريب وتقييم النموذج. نسخة العرض تشغّل النموذج المدرب نفسه داخل المتصفح.
