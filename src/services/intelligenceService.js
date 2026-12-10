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
