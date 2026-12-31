# ITI House Price Prediction — Full Browser Deployment

Original React property estimator, with the complete original location list and property inputs. Uses all 120 trees from the trained Random Forest, fitted imputation and scaling, one-hot encoders and the inverse log-target transform. No backend or API key is required.

Choose from 17 fictional properties, enter details manually, view real model estimates and access the original evaluation report.

Vercel: production branch `frontend-deploy`, root `.`, framework Vite, build `npm run build`, output `dist`.

```bash
npm ci
npm run build
npm run preview -- --host 127.0.0.1 --port 4862
```

Regenerate the portable inference model with `python scripts/export_browser_model.py ../repo/backend/models/house_price.pkl`.
