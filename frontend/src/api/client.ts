import {
  APIResponse, BatteryOverview, BatteryConfig, HealthEstimate,
  DegradationAnalysis, ThermalStats, AlertEvent, ThresholdConfig,
  ModelConfig, ScenarioItem, ReportItem, ImportValidationResult,
  ImportRun, PaginatedData, TelemetryReading, CycleData
} from '../types';

const BASE_URL = '/api';

async function fetchAPI<T>(endpoint: string, options?: RequestInit): Promise<APIResponse<T>> {
  const res = await fetch(`${BASE_URL}${endpoint}`, {
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
    ...options,
  });

  if (!res.ok) {
    let errorDetail = 'API request failed';
    try {
      const errJson = await res.json();
      errorDetail = errJson.message || errJson.detail || JSON.stringify(errJson);
    } catch {
      errorDetail = `HTTP ${res.status}: ${res.statusText}`;
    }
    throw new Error(errorDetail);
  }

  return res.json();
}

export const api = {
  // Config
  getConfig: () => fetchAPI<BatteryConfig>('/config'),
  updateConfig: (data: Partial<BatteryConfig>) =>
    fetchAPI<BatteryConfig>('/config', { method: 'PUT', body: JSON.stringify(data) }),

  // Health & Overview
  getOverview: (scenarioId?: string) =>
    fetchAPI<BatteryOverview>(`/health/overview${scenarioId ? `?scenario_id=${scenarioId}` : ''}`),
  getHealthEstimate: (scenarioId?: string) =>
    fetchAPI<HealthEstimate>(`/health/estimate${scenarioId ? `?scenario_id=${scenarioId}` : ''}`),

  // Degradation
  getDegradationAnalysis: (scenarioId?: string) =>
    fetchAPI<DegradationAnalysis>(`/degradation/analysis${scenarioId ? `?scenario_id=${scenarioId}` : ''}`),

  // Thermal
  getThermalStats: (scenarioId?: string) =>
    fetchAPI<ThermalStats>(`/thermal/stats${scenarioId ? `?scenario_id=${scenarioId}` : ''}`),

  // Alerts
  getAlerts: (params?: { scenario_id?: string; status?: string; severity?: string; parameter?: string }) => {
    const q = new URLSearchParams();
    if (params?.scenario_id) q.set('scenario_id', params.scenario_id);
    if (params?.status) q.set('status', params.status);
    if (params?.severity) q.set('severity', params.severity);
    if (params?.parameter) q.set('parameter', params.parameter);
    return fetchAPI<AlertEvent[]>(`/alerts?${q.toString()}`);
  },
  takeAlertAction: (eventId: string, status: 'ACKNOWLEDGED' | 'RESOLVED', notes?: string) =>
    fetchAPI<AlertEvent>(`/alerts/${eventId}/action`, {
      method: 'POST',
      body: JSON.stringify({ status, notes }),
    }),

  // Historical Analytics
  queryTelemetry: (params?: { scenario_id?: string; cycle_number?: number; page?: number; page_size?: number }) => {
    const q = new URLSearchParams();
    if (params?.scenario_id) q.set('scenario_id', params.scenario_id);
    if (params?.cycle_number) q.set('cycle_number', String(params.cycle_number));
    if (params?.page) q.set('page', String(params.page));
    if (params?.page_size) q.set('page_size', String(params.page_size));
    return fetchAPI<PaginatedData<TelemetryReading>>(`/analytics/query?${q.toString()}`);
  },
  getTelemetryCycles: (scenarioId?: string) =>
    fetchAPI<CycleData[]>(`/telemetry/cycles${scenarioId ? `?scenario_id=${scenarioId}` : ''}`),

  // Scenarios
  getScenarios: () => fetchAPI<ScenarioItem[]>('/scenarios'),
  switchScenario: (scenarioId: string) =>
    fetchAPI<{ scenario_id: string; name: string }>('/scenarios/switch', {
      method: 'POST',
      body: JSON.stringify({ scenario_id: scenarioId }),
    }),

  // Reports
  generateReport: (scenarioId?: string) =>
    fetchAPI<ReportItem>(`/reports/generate${scenarioId ? `?scenario_id=${scenarioId}` : ''}`, { method: 'POST' }),
  listReports: (scenarioId?: string) =>
    fetchAPI<ReportItem[]>(`/reports${scenarioId ? `?scenario_id=${scenarioId}` : ''}`),
  getReport: (reportId: string) => fetchAPI<ReportItem>(`/reports/${reportId}`),

  // Settings
  getThresholds: () => fetchAPI<ThresholdConfig[]>('/settings/thresholds'),
  updateThreshold: (paramName: string, data: Partial<ThresholdConfig>) =>
    fetchAPI<ThresholdConfig>(`/settings/thresholds/${paramName}`, {
      method: 'PUT',
      body: JSON.stringify(data),
    }),
  getModelConfig: () => fetchAPI<ModelConfig>('/settings/model'),
  updateModelConfig: (data: Partial<ModelConfig>) =>
    fetchAPI<ModelConfig>('/settings/model', {
      method: 'PUT',
      body: JSON.stringify(data),
    }),

  // Import
  previewImport: async (file: File) => {
    const fd = new FormData();
    fd.append('file', file);
    const res = await fetch(`${BASE_URL}/import/preview`, { method: 'POST', body: fd });
    return res.json() as Promise<APIResponse<ImportValidationResult>>;
  },
  executeImport: async (file: File, targetScenarioId: string = 'imported_custom') => {
    const fd = new FormData();
    fd.append('file', file);
    fd.append('target_scenario_id', targetScenarioId);
    const res = await fetch(`${BASE_URL}/import/execute`, { method: 'POST', body: fd });
    return res.json();
  },
  getImportRuns: () => fetchAPI<ImportRun[]>('/import/runs')
};
