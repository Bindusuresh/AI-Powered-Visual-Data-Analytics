
import { postFile } from './api';

// Dataset profiling
export const profileDataset = (file) =>
  postFile('/api/analytics/profile', file);

// Descriptive statistics
export const getStatistics = (file) =>
  postFile('/api/analytics/statistics', file);

// Business insights
export const getInsights = (file) =>
  postFile('/api/analytics/insights', file);

// Correlation analysis
export const getCorrelation = (
  file,
  method = 'pearson',
  threshold = 0.7
) =>
  postFile(
    `/api/analytics/correlation?method=${encodeURIComponent(method)}&threshold=${threshold}`,
    file
  );

// Chart recommendations
export const recommendCharts = (file) =>
  postFile('/api/visualization/recommend', file);

// Dashboard filter options
export const getFilterOptions = (file) =>
  postFile('/api/visualization/filters', file);

// Generate a chart
// chartOptions: { chart: 'bar', x: 'Category', y: 'Sales', color: null }
export const buildChart = (file, chartOptions, filters = {}) =>
  postFile('/api/visualization/chart', file, {
    chart: chartOptions.chart,
    x: chartOptions.x,
    y: chartOptions.y,
    color: chartOptions.color,
    filters,
  });
