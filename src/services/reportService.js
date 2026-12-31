import { API_BASE, getJson, getToken, postFile, request } from './api';

export const getReportCatalog = () => getJson('/api/reports/catalog');

// Build the dataset report the Reports page renders
export const buildReport = (file) => postFile('/api/reports/build', file);

// Download the same report as a CSV file
export async function downloadReportCsv(file) {
  const form = new FormData();
  form.append('file', file);

const token = getToken();

const response = await fetch(`${API_BASE}/api/reports/export.csv`, {
  method: 'POST',
  headers: token ? { Authorization: `Bearer ${token}` } : {},
  body: form,
});
  if (!response.ok) {
    let detail = `Request failed (${response.status})`;
    try {
      const body = await response.json();
      detail = body.detail || detail;
    } catch (error) {
      // response had no JSON body; keep the status message
    }
    throw new Error(detail);
  }

  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = 'dataset_report.csv';
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

export { request };
