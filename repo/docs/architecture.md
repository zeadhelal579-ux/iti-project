# Architecture

The project has one offline training workflow and one online prediction workflow. Both use the feature names and deterministic transformations defined in `backend/app/features.py`.

```mermaid
flowchart LR
    A["Raw CSV"] --> B["Phase 2 · clean, deduplicate, assign groups"]
    B --> T["Training rows and five validation folds"]
    B --> H["Held-out listings"]
    T --> C["Phase 3 · compare and refit"]
    C --> D["Candidate pipeline"]
    D --> E["Phase 4 · evaluate frozen candidate"]
    H --> E
    E --> R["PDF, charts and metrics"]
    E --> P["Local release artifacts"]
    U["React form"] --> F["FastAPI request and feature adapter"]
    P --> F
    F --> S["Price in INR"]
```

## Project layout

| Path | Responsibility |
| --- | --- |
| `backend/app/` | HTTP schemas, shared feature functions, inference service and model lifecycle |
| `backend/models/` | Fitted pipeline, release metrics with checksum and reference request, city list |
| `frontend/src/` | Property form, validation, API client and result page |
| `training/` | Data preparation, model selection, holdout evaluation and tests |
| `data/` | Local raw data, prepared splits and candidate files |
| `output/pdf/` | Results report, charts and machine-readable metrics |
| `api/index.py` | Serverless entry point for the FastAPI application |

## Offline training

1. Phase 2 parses asking price and area, removes exact copies, and groups likely reposts using normalized listing details. The group assignment determines the holdout and the validation folds. The manifest records file hashes and feature sets.
2. Phase 3 reads the training file. Every fold fits preprocessing independently. It compares Ridge, Random Forest and histogram gradient boosting across six feature stages and two target scales. Pooled validation MAE selects the configuration.
3. Phase 4 checks the partition and candidate hashes, scores the frozen holdout and publishes the results. The optional local release step installs the exact evaluated pipeline and synchronizes the location list.

## Prediction request

FastAPI validates units, ranges and categories and adapts the request to a single input row. The shared feature code calculates the area band, balcony-missing indicator and top-floor flag. The inference service selects the fitted input columns and returns a nonnegative INR estimate. The startup path checks that the artifact and release metadata agree on the input schema.

The frontend can provide carpet or super area, bedrooms, total floors and a known or unknown balcony count. The encoder handles unfamiliar locations through its pooled category. Contract tests verify the model checksum, fitted columns, allowed categories, synchronized location lists and a reference prediction from the installed model.

The app uses static React assets and a stateless API. The local commands in the README exercise that flow. Docker and Vercel configuration are included for deployment.
