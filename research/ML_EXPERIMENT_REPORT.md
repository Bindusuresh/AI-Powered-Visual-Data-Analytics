# INSIGHT 360 — Milestone 3
## Member 4: Machine Learning and Predictive Analytics

### Objective
Implement a reusable machine learning module supporting regression, classification, clustering and time-series forecasting across multiple business domains.

### Implementation
- Dynamic dataset, feature and target selection.
- Missing value imputation and duplicate removal.
- One-hot encoding and feature scaling.
- 80:20 training and testing separation.
- Automated algorithm comparison and selection.
- Model persistence using Joblib.
- Prediction execution time measurement.
- FastAPI integration.
- Streamlit frontend integration.
- Built-in and custom dataset support.

### Experimental Results

| Technique | Best Algorithm | Performance |
|---|---|---|
| Regression | Linear Regression | MAE: 2.2084, RMSE: 2.6438, R²: 0.0812 |
| Classification | Random Forest | Accuracy: 90.25%, Macro F1: 0.5592 |
| Clustering | K-Means (K=2) | Silhouette: 0.6072 |
| Forecasting | Naive Forecasting | MAE: 241.6364, RMSE: 474.7428, MAPE: 5.53% |

### Algorithm Comparison
- Linear Regression vs Random Forest Regressor.
- Logistic Regression vs Random Forest Classifier.
- K-Means with K values from 2 to 6.
- Naive Forecasting vs Moving Average.

A total of 11 algorithm configurations were evaluated.

### Custom Dataset Validation
The module was additionally tested using synthetic datasets representing house price prediction, student performance classification, customer segmentation and monthly revenue forecasting. These tests demonstrated the flexibility of the implementation beyond the built-in business datasets.

### API Endpoints
- GET /api/ml/tasks
- POST /api/ml/train
- POST /api/ml/predict
- GET /api/ml/models
- GET /api/ml/evaluate/{model_id}

### Reproduction
Run the ML experiments from the repository root:

`python -m research.ml_experiments`

Start the backend:

`python -m uvicorn backend.app.main:app --reload`

Start the frontend:

`python -m streamlit run app.py`

### Limitations
Regression has limited explanatory power. Classification accuracy must be interpreted alongside macro F1. Model selection uses the held-out evaluation split rather than an independent validation set. Forecasting metrics represent rolling one-step-ahead evaluation. Custom dataset testing demonstrates algorithm adaptability rather than true cross-domain model generalization.

### Conclusion
The machine learning module supports all four required ML techniques, algorithm comparison, evaluation, model persistence, API-based predictions and interactive Streamlit integration.