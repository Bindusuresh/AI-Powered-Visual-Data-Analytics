
import { postFile, getJson } from './api';

// Proposed upload endpoint.
// The backend upload router is currently a placeholder.
export const uploadDataset = (file, domain = 'Retail') =>
  postFile('/api/upload', file, { domain });

// Retrieve available datasets.
// Requires backend dataset endpoint implementation.
export const getDatasets = () =>
  getJson('/api/datasets');

// Retrieve a specific dataset.
// Requires backend dataset endpoint implementation.
export const getDataset = (datasetId) =>
  getJson(`/api/datasets/${encodeURIComponent(datasetId)}`);

// Delete a dataset.
// Requires backend dataset endpoint implementation.
export const deleteDataset = (datasetId) =>
  fetch(
    `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}/api/datasets/${encodeURIComponent(datasetId)}`,
    { method: 'DELETE' }
  ).then(async response => {
    if (!response.ok) {
      throw new Error('Unable to delete dataset.');
    }
    return response.status === 204 ? null : response.json();
  });
