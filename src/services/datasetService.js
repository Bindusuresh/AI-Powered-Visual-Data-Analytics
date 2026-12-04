
import { postFile, getJson, request } from './api';

// Upload a dataset with its selected business domain
export const uploadDataset = (file, domain = 'Retail') => {
  if (!file) {
    throw new Error('Please select a dataset file.');
  }

  return postFile('/api/upload', file, { domain });
};

// Retrieve all available datasets
export const getDatasets = () =>
  getJson('/api/datasets');

// Retrieve a specific dataset by ID
export const getDataset = (datasetId) => {
  if (!datasetId) {
    throw new Error('Dataset ID is required.');
  }

  return getJson(
    `/api/datasets/${encodeURIComponent(datasetId)}`
  );
};

// Delete a dataset by ID
export const deleteDataset = (datasetId) => {
  if (!datasetId) {
    throw new Error('Dataset ID is required.');
  }

  return request(
    `/api/datasets/${encodeURIComponent(datasetId)}`,
    { method: 'DELETE' }
  );
};
