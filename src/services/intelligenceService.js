import { getJson, postFile } from './api';

// AI agent status: which provider and model, and whether a key is configured
export const getAgentStatus = () => getJson('/api/agent/status');

// Ask a natural-language question about an uploaded dataset
export const askAgent = (file, question, maxSteps = 6) =>
  postFile('/api/agent/chat', file, { question, max_steps: maxSteps });

// Anomaly detection status: available methods and whether SHAP is installed
export const getIntelligenceStatus = () => getJson('/api/intelligence/status');

// Flag anomalous rows in an uploaded dataset
export const detectAnomalies = (file, { method = 'isolation_forest', contamination = 0.05 } = {}) =>
  postFile('/api/intelligence/anomalies', file, { method, contamination });

// Compare Isolation Forest with Local Outlier Factor on the same dataset
export const compareAnomalyMethods = (file, contamination = 0.05) =>
  postFile('/api/intelligence/anomalies/compare', file, { contamination });

import { getJson, postFile, request } from './api';

// Existing functions remain unchanged.

// Get saved ML models
export const getExplainableModels = () =>
  getJson('/api/ml/models');

// Get global feature importance
export const explainGlobal = (modelId, file = null) => {
  const form = new FormData();

  form.append('model_id', modelId);
  form.append('max_rows', '200');

  if (file) {
    form.append('file', file);
  }

  return request('/api/intelligence/explain/global', {
    method: 'POST',
    body: form,
  });
};

// Explain one individual prediction
export const explainPrediction = (modelId, record) => {
  const form = new FormData();

  form.append('model_id', modelId);
  form.append('record', JSON.stringify(record));

  return request('/api/intelligence/explain/prediction', {
    method: 'POST',
    body: form,
  });
};
