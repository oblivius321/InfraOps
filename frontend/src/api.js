/**
 * InfraOps API Client
 * Funções helper para comunicação com o backend FastAPI.
 */

const BASE = '';  // Proxy via Vite em dev

async function request(url, options = {}) {
  const res = await fetch(`${BASE}${url}`, {
    headers: { 'Content-Type': 'application/json', ...options.headers },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `HTTP ${res.status}`);
  }
  return res.json();
}

// ── Alerts ──
export const processAlert = (payload) =>
  request('/process', { method: 'POST', body: JSON.stringify(payload) });

export const fetchAlerts = (severity, search) => {
  const params = new URLSearchParams();
  if (severity && severity !== 'all') params.set('severity', severity);
  if (search) params.set('search', search);
  const qs = params.toString();
  return request(`/api/alerts${qs ? '?' + qs : ''}`);
};

export const fetchAlertById = (id) => request(`/api/alerts/${id}`);
export const fetchAlertStats = () => request('/api/alerts/stats');

// ── Incidents ──
export const fetchIncidents = (status) => {
  const params = status && status !== 'all' ? `?status=${status}` : '';
  return request(`/api/incidents${params}`);
};

export const acknowledgeIncident = (id) =>
  request(`/api/incidents/${id}/acknowledge`, { method: 'POST' });

// ── Policies ──
export const fetchPolicies = () => request('/api/policies');

// ── Pipeline / Automation ──
export const fetchPipelineLogs = () => request('/api/pipeline/logs');

// ── Integrations ──
export const fetchIntegrations = () => request('/api/integrations');

// ── Analytics ──
export const fetchAnalytics = () => request('/api/analytics');

// ── Settings ──
export const fetchSettings = () => request('/api/settings');
export const updateSettings = (settings) =>
  request('/api/settings', { method: 'PUT', body: JSON.stringify(settings) });

export const clearSystemData = () =>
  request('/api/system/clear', { method: 'POST' });

export const resetSystemSettings = () =>
  request('/api/system/reset-settings', { method: 'POST' });

// ── Health ──
export const fetchHealth = () => request('/health');
