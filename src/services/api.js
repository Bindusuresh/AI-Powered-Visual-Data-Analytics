// Base API helper for the FastAPI backend (backend/app/main.py).
// Set VITE_API_URL in a .env file to change the backend address.
export const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function handle(res) {
  if (!res.ok) {
    let detail = res.statusText;
    try {
      detail = (await res.json()).detail || detail;
    } catch (_) {
      // response had no JSON body
    }
    throw new Error(detail);
  }
  return res.json();
}

// Send a dataset file (CSV) to an endpoint, with optional extra form fields.
export async function postFile(path, file, fields = {}) {
  const form = new FormData();
  form.append('file', file);
  Object.entries(fields).forEach(([key, value]) => {
    if (value !== undefined && value !== null) {
      form.append(key, typeof value === 'object' ? JSON.stringify(value) : value);
    }
  });
  return handle(await fetch(`${API_BASE}${path}`, { method: 'POST', body: form }));
}

export async function getJson(path) {
  return handle(await fetch(`${API_BASE}${path}`));
}
