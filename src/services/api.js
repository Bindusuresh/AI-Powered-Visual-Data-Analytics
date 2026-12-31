export const API_BASE =
  import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Where the session token is kept between page loads.
const TOKEN_KEY = 'insight360.token';

function storage() {
  try {
    return window.localStorage;
  } catch (error) {
    return null;
  }
}

function readStoredToken() {
  const store = storage();
  return store ? store.getItem(TOKEN_KEY) : null;
}

let authToken = readStoredToken();
let unauthorizedHandler = null;

export function getToken() {
  return authToken;
}

export function setToken(token) {
  authToken = token || null;
  const store = storage();

  if (!store) return;

  if (authToken) {
    store.setItem(TOKEN_KEY, authToken);
  } else {
    store.removeItem(TOKEN_KEY);
  }
}

export function clearToken() {
  setToken(null);
}

// AuthContext registers here so a 401 anywhere signs the app out.
export function setUnauthorizedHandler(handler) {
  unauthorizedHandler = handler;
}

async function handleResponse(response) {
  if (response.status === 204) return null;

  const contentType = response.headers.get('content-type') || '';
  const data = contentType.includes('application/json')
    ? await response.json()
    : await response.text();

  if (response.status === 401) {
    clearToken();
    if (unauthorizedHandler) unauthorizedHandler();
  }

  if (!response.ok) {
    const message =
      typeof data === 'object' && data !== null
        ? data.detail || data.message
        : data;

    throw new Error(message || `Request failed (${response.status})`);
  }

  return data;
}

export async function request(path, options = {}) {
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 30000);

  try {
    const response = await fetch(`${API_BASE}${path}`, {
      ...options,
      headers: {
        ...(authToken ? { Authorization: `Bearer ${authToken}` } : {}),
        ...(options.headers || {}),
      },
      signal: controller.signal,
    });

    return await handleResponse(response);
  } catch (error) {
    if (error.name === 'AbortError') {
      throw new Error('Request timed out. Please try again.');
    }

    if (error instanceof TypeError) {
      throw new Error('Cannot connect to the backend. Please check the API server.');
    }

    throw error;
  } finally {
    clearTimeout(timeout);
  }
}

export async function postFile(path, file, fields = {}) {
  const form = new FormData();
  form.append('file', file);

  Object.entries(fields).forEach(([key, value]) => {
    if (value !== undefined && value !== null) {
      form.append(
        key,
        typeof value === 'object' ? JSON.stringify(value) : String(value)
      );
    }
  });

  return request(path, {
    method: 'POST',
    body: form,
  });
}

export async function getJson(path) {
  return request(path);
}

export async function postJson(path, data) {
  return request(path, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  });
}
