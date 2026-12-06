// Calls the analytics and visualization endpoints built in the FastAPI backend.
import { postFile } from './api';

export const profileDataset = (file) => postFile('/api/analytics/profile', file);
export const getStatistics = (file) => postFile('/api/analytics/statistics', file);
export const getInsights = (file) => postFile('/api/analytics/insights', file);

export const getCorrelation = (file, method = 'pearson', threshold = 0.7) =>
  postFile(`/api/analytics/correlation?method=${method}&threshold=${threshold}`, file);

export const recommendCharts = (file) => postFile('/api/visualization/recommend', file);
export const getFilterOptions = (file) => postFile('/api/visualization/filters', file);

// chart: { chart: 'bar', x: 'Category', y: 'Sales', color: null }
// filters: e.g. { Region: ['South'], Sales: { min: 100, max: 5000 } }
// Returns Plotly JSON: <Plot data={fig.data} layout={fig.layout} /> (react-plotly.js)
export const buildChart = (file, chart, filters) =>
  postFile('/api/visualization/chart', file, { ...chart, filters });
