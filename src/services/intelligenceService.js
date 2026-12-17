
import { getJson, postFile, request } from './api';

// AI Agent status
export const getAgentStatus = () =>
  getJson('/api/agent/status');

// Ask a question about an uploaded dataset
export const askAgent = (file, question, maxSteps = 6) =>
  postFile('/api/agent/chat', file, {
    question,
    max_steps: maxSteps,
  });

// Intelligence and SHAP availability
export const getIntelligenceStatus = () =>
  getJson('/api/intelligence/status');

// Anomaly detection
export const detectAnomalies = (
  file,
  { method = 'isolation_forest', contamination = 0.05 } = {}
) =>
  postFile('/api/intelligence/anomalies', file, {
    method,
    contamination,
  });

// Compare anomaly detection methods
export const compareAnomalyMethods = (file, contamination = 0.05) =>
  postFile('/api/intelligence/anomalies/compare', file, {
    contamination,
  });

// Global SHAP feature importance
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

// Individual prediction explanation
export const explainPrediction = (modelId, record) => {
  const form = new FormData();

  form.append('model_id', modelId);
  form.append('record', JSON.stringify(record));

  return request('/api/intelligence/explain/prediction', {
    method: 'POST',
    body: form,
  });
};
