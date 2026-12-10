import { getJson } from './api';

// Platform configuration state: domains, datasets, AI provider, roles
export const getPlatformStatus = () => getJson('/api/settings/status');

// The role catalogue the API enforces
export const getRoles = () => getJson('/api/auth/roles');
