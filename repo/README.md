# House Price Prediction

An ITI graduation project that estimates Indian apartment listing prices from property details. A React form sends the details to FastAPI, which runs a fitted scikit-learn pipeline and returns a price in INR.

## Results

The selected pipeline is a **Random Forest trained on `log1p(price)`** with the full feature set. Prices are converted back to INR for scoring and serving.

| Evaluation | Listings | MAE | Median absolute error | RMSE | R² |
| --- | ---: | ---: | ---: | ---: | ---: |
| Five-fold validation | 52,073 | 31.60 lakh | — | 687.95 lakh | 0.034 |
| Final holdout | 13,016 | 26.70 lakh | 11.40 lakh | 98.39 lakh | 0.611 |

The figures are in INR. One lakh is 100,000 rupees. Validation used grouped folds after exact deduplication. A single training listing accounts for about 77% of the squared deviation in training prices, which helps explain the low validation R². Review the error by price band when using the estimate for expensive properties.

- [Results report](output/pdf/house-price-results.pdf)
- [Charts](output/pdf/figures)
- [Machine-readable metrics](output/pdf/metrics.json)
- [Architecture](docs/architecture.md)

## Run locally

Python 3.12 and Node.js 22.12+ are required. Run these commands from the directory containing this README.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn --app-dir backend app.main:app --port 8000
```

In a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open `http://localhost:5173` for the form or `http://localhost:8000/docs` for the API. The bundled model is ready to load locally.

### Prediction API

```bash
curl http://localhost:8000/predict \
  -H 'Content-Type: application/json' \
  -d '{"location":"new-delhi","area_sqft":1200,"area_type":"carpet","bedroom_count":3,"floor_num":5,"total_floors":10,"bathroom":2,"balcony":1,"furnishing":"Semi-Furnished","transaction":"Resale","ownership":"Freehold","facing":"East"}'
```

The response contains `predicted_price` in INR. `GET /locations` lists the available cities and `GET /health` checks the server. Use `null` for an unknown balcony count. Bedrooms and total floors are optional. The API also accepts the earlier `carpet_area_sqft` input with carpet area as the default type.

## Reproduce the model and report

Place `house_prices.csv` from the [Kaggle House Price dataset](https://www.kaggle.com/datasets/juhibhojani/house-price) in `data/`. The raw dataset and intermediate training files stay local.

```bash
python -m pip install -r training/requirements.txt
python -m training.phase2
python -m training.phase3
python -m training.phase4
```

Phase 2 prepares the data and assigns grouped partitions. Phase 3 compares 36 configurations using training folds and refits the selected pipeline. Phase 4 evaluates the frozen holdout and refreshes the PDF, charts and metrics. To install that evaluated pipeline for local API serving, run `python -m training.phase4 --install-model` and restart the API.

## Verify

```bash
python -m pip install -r backend/requirements-dev.txt
python -m pytest backend training/tests
cd frontend
npm ci
npm run build
```

The pipeline estimates advertised prices for the dataset's Indian markets. The data does not contain verified closing prices or sale dates.
