
import { postJson, getJson } from './api';

// Train an ML model.
// Requires backend ML endpoint implementation.
export const trainModel = (datasetId, configuration) =>
  postJson('/api/ml/train', {
    dataset_id: datasetId,
    ...configuration,
  });

// Generate predictions.
export const predict = (datasetId, modelId, inputData) =>
  postJson('/api/ml/predict', {
    dataset_id: datasetId,
    model_id: modelId,
    data: inputData,
  });

// Evaluate model performance.
export const evaluateModel = (modelId) =>
  getJson(`/api/ml/evaluate/${encodeURIComponent(modelId)}`);

// Retrieve available models.
export const getModels = () =>
  getJson('/api/ml/models');
