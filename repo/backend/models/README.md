The original trained model is preserved byte-for-byte in parts/. Restore it from the repository root:

```bash
cat repo/backend/models/parts/house_price.pkl.part* > repo/backend/models/house_price.pkl
sha256sum repo/backend/models/house_price.pkl
```

Expected SHA-256: 53fbc8582692218ec481207cceb89d2b441c07a7ebcf0a76a4d018ecfaab7894

The backend automatically restores the model when it is missing. The Phase 3 candidate was identical to the installed model. The raw Kaggle dataset and intermediate data remain local; download and regenerate with the original training scripts.
