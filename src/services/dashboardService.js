import { getJson, postFile } from './api';

// The whole dashboard payload (summary, KPIs, insights, chart series, filter
// controls) arrives in one request, so a page load is a single round trip.
// The anomaly scan is its own request because it fits a model: the page keeps
// its filter controls responsive and refits only when the rows change.
function toQuery(params) {
  const query = new URLSearchParams();
  Object.entries(params).forEach(([key, value]) => {
    if (value === undefined || value === null || value === '') return;
    if (typeof value === 'object') {
      if (!Object.keys(value).length) return;
      query.set(key, JSON.stringify(value));
    } else {
      query.set(key, String(value));
    }
  });
  const text = query.toString();
  return text ? `?${text}` : '';
}

export const getSampleDatasets = () => getJson('/api/dashboard/datasets');

export const getDashboardForSample = (datasetId, filters = {}, options = {}) =>
  getJson(
    `/api/dashboard/sample/${encodeURIComponent(datasetId)}${toQuery({
      filters,
      ...options,
    })}`
  );

export const getAnomaliesForSample = (datasetId, filters = {}, method = 'isolation_forest') =>
  getJson(
    `/api/dashboard/sample/${encodeURIComponent(datasetId)}/anomalies${toQuery({
      filters,
      method,
    })}`
  );

export const getDashboardForUpload = (file, filters = {}) =>
  postFile('/api/dashboard/overview', file, { filters });

export const getAnomaliesForUpload = (file, filters = {}, method = 'isolation_forest') =>
  postFile('/api/dashboard/anomalies', file, { filters, method });
