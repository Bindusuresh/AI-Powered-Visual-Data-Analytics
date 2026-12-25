import { getJson, postFile } from './api';

// The whole dashboard payload (summary, KPIs, insights, chart series, filters)
// arrives in one request, so a page load is a single round trip.
export const getSampleDatasets = () => getJson('/api/dashboard/datasets');

export const getDashboardForSample = (datasetId) =>
  getJson(`/api/dashboard/sample/${encodeURIComponent(datasetId)}`);

export const getDashboardForUpload = (file) =>
  postFile('/api/dashboard/overview', file);
