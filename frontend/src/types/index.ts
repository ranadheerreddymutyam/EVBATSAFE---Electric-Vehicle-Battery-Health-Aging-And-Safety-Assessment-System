export type ProvenanceType = "MEASURED" | "SIMULATED" | "ESTIMATED" | "DERIVED" | "PROJECT_DEFINED";
export type SeverityType = "NORMAL" | "MONITOR" | "WARNING" | "ATTENTION";
export type AlertStatusType = "ACTIVE" | "ACKNOWLEDGED" | "RESOLVED";

export interface ResponseMeta {
  timestamp: string;
  model_version: string;
  config_version: string;
  scenario_id: string;
  data_classification: string;
  legal_notice: string;
}

export interface APIResponse<T> {
  status: string;
  data: T;
  meta: ResponseMeta;
  message?: string;
}

export interface PaginatedData<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface BatteryConfig {
  id: number;
  config_version: string;
  pack_name: string;
  chemistry: string;
  series_cells: number;
  parallel_strings: number;
  rated_capacity_ah: number;
  nominal_cell_voltage_v: number;
  min_cell_voltage_v: number;
  max_cell_voltage_v: number;
  nominal_pack_voltage_v: number;
  baseline_resistance_ohm: number;
  model_assumptions: string;
  provenance: ProvenanceType;
  is_active: boolean;
}

export interface TelemetryReading {
  id: number;
  timestamp: string;
  voltage_v: number;
  current_a: number;
  temperature_batt_c: number;
  temperature_ambient_c: number;
  soc_percent: number;
  power_kw: number;
  c_rate: number;
  joule_heating_kw: number;
  delta_t_c: number;
  cycle_number: number;
  scenario_id: string;
  provenance: ProvenanceType;
  config_version: string;
}

export interface CycleData {
  id: number;
  cycle_number: number;
  scenario_id: string;
  timestamp_start: string;
  timestamp_end: string;
  usable_capacity_ah: number;
  soh_capacity_percent: number;
  capacity_fade_percent: number;
  internal_resistance_ohm: number;
  resistance_growth_percent: number;
  resistance_increase_ohm: number;
  dod_percent: number;
  energy_throughput_kwh: number;
  ah_throughput: number;
  avg_temperature_c: number;
  max_temperature_c: number;
  max_c_rate: number;
  provenance: ProvenanceType;
  config_version: string;
}

export interface HealthEstimate {
  id: number;
  timestamp: string;
  cycle_number: number;
  scenario_id: string;
  usable_capacity_ah: number;
  rated_capacity_ah: number;
  capacity_soh_percent: number;
  capacity_fade_percent: number;
  current_resistance_ohm: number;
  baseline_resistance_ohm: number;
  resistance_growth_percent: number;
  resistance_increase_ohm: number;
  composite_health_index?: number | null;
  is_composite_enabled: boolean;
  provenance: ProvenanceType;
  config_version: string;
  model_version: string;
}

export interface BatteryOverview {
  headline_condition: string;
  latest_reading: TelemetryReading;
  health_estimate: HealthEstimate;
  battery_config: BatteryConfig;
  active_alerts_count: number;
  total_cycles: number;
  operating_state: "DISCHARGING" | "CHARGING" | "STANDBY";
  electrical_power_kw: number;
  joule_heating_kw: number;
  c_rate: number;
  temperature_delta_c: number;
  cell_level_status: string;
  rul_status: string;
  soe_sop_status: string;
  sei_plating_status: string;
  safety_score_status: string;
}

export interface DegradationMetric {
  id: number;
  cycle_number: number;
  scenario_id: string;
  capacity_loss_rate_per_cycle: number;
  resistance_growth_rate_per_cycle: number;
  cumulative_capacity_loss_ah: number;
  cumulative_energy_throughput_kwh: number;
  provenance: ProvenanceType;
}

export interface DegradationAnalysis {
  cycles: CycleData[];
  metrics: DegradationMetric[];
  current_capacity_fade_percent: number;
  current_resistance_growth_percent: number;
  total_energy_throughput_kwh: number;
  total_ah_throughput: number;
  avg_capacity_loss_rate: number;
  avg_resistance_growth_rate: number;
}

export interface ThermalEvent {
  id: number;
  event_id: string;
  event_type: string;
  severity: SeverityType;
  start_time: string;
  end_time?: string | null;
  peak_temperature_c: number;
  peak_delta_t_c: number;
  peak_joule_heating_kw: number;
  cycle_number: number;
  scenario_id: string;
  notes: string;
  provenance: ProvenanceType;
}

export interface ThermalStats {
  current_temp_c: number;
  min_temp_c: number;
  avg_temp_c: number;
  max_temp_c: number;
  current_ambient_c: number;
  current_delta_t_c: number;
  max_delta_t_c: number;
  current_joule_heating_kw: number;
  max_joule_heating_kw: number;
  current_power_kw: number;
  current_c_rate: number;
  avg_c_rate: number;
  current_dod_percent: number;
  operating_state: string;
  recent_events: ThermalEvent[];
}

export interface AlertEvent {
  id: number;
  event_id: string;
  parameter: string;
  severity: SeverityType;
  status: AlertStatusType;
  start_time: string;
  end_time?: string | null;
  duration_seconds: number;
  occurrence_count: number;
  min_observed_value: number;
  max_observed_value: number;
  unit: string;
  threshold_reference: string;
  threshold_value: number;
  deviation: number;
  engineering_explanation: string;
  recommended_consideration: string;
  scenario_id: string;
  provenance: ProvenanceType;
  created_at: string;
  updated_at?: string | null;
}

export interface ThresholdConfig {
  id: number;
  parameter_name: string;
  display_name: string;
  unit: string;
  normal_min?: number | null;
  normal_max?: number | null;
  monitor_min?: number | null;
  monitor_max?: number | null;
  warning_min?: number | null;
  warning_max?: number | null;
  attention_min?: number | null;
  attention_max?: number | null;
  description: string;
  provenance: ProvenanceType;
  is_editable: boolean;
}

export interface ModelConfig {
  model_key: string;
  model_version: string;
  debounce_samples: number;
  hysteresis_samples: number;
  composite_index_enabled: boolean;
  composite_w1_capacity: number;
  composite_w2_resistance: number;
  composite_alpha_scaling: number;
  provenance: ProvenanceType;
}

export interface ScenarioItem {
  scenario_id: string;
  name: string;
  description: string;
  total_cycles: number;
  ambient_temp_c: number;
  seed: number;
}

export interface ReportItem {
  id: number;
  report_id: string;
  title: string;
  header_notice: string;
  scenario_id: string;
  config_version: string;
  summary_data: any;
  observations_json: string[];
  recommendations_json: string[];
  methodology_text: string;
  limitations_text: string;
  provenance: ProvenanceType;
  created_at: string;
}

export interface ImportValidationResult {
  is_valid: boolean;
  record_count: number;
  schema_version: string;
  detected_columns: string[];
  missing_required_columns: string[];
  sample_preview: any[];
  warnings: string[];
  errors: string[];
  provenance: ProvenanceType;
}

export interface ImportRun {
  id: number;
  import_id: string;
  file_name: string;
  file_type: string;
  record_count: number;
  schema_version: string;
  warnings_json: string[];
  errors_json: string[];
  status: string;
  provenance: ProvenanceType;
  created_at: string;
}

export interface AuthUser {
  username: string;
  name: string;
  role: string;
  organization?: string;
  loggedInAt?: string;
}

