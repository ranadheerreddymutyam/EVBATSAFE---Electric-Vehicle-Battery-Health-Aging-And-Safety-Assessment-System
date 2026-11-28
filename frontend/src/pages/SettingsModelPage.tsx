import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { BatteryConfig, ThresholdConfig, ModelConfig } from '../types';
import { Sliders, Save, RefreshCw, AlertTriangle, ShieldCheck } from 'lucide-react';
import { AccessibleTable } from '../components/common/AccessibleTable';

export const SettingsModelPage: React.FC = () => {
  const [config, setConfig] = useState<BatteryConfig | null>(null);
  const [thresholds, setThresholds] = useState<ThresholdConfig[]>([]);
  const [modelCfg, setModelCfg] = useState<ModelConfig | null>(null);
  const [saving, setSaving] = useState(false);
  const [saveMsg, setSaveMsg] = useState<string | null>(null);

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    try {
      const [cfgRes, thRes, mRes] = await Promise.all([
        api.getConfig(),
        api.getThresholds(),
        api.getModelConfig()
      ]);
      setConfig(cfgRes.data);
      setThresholds(thRes.data);
      setModelCfg(mRes.data);
    } catch (err) {
      console.error(err);
    }
  };

  const handleSaveConfig = async () => {
    if (!config) return;
    try {
      setSaving(true);
      setSaveMsg(null);
      await api.updateConfig({
        pack_name: config.pack_name,
        chemistry: config.chemistry,
        series_cells: config.series_cells,
        parallel_strings: config.parallel_strings,
        rated_capacity_ah: config.rated_capacity_ah,
        baseline_resistance_ohm: config.baseline_resistance_ohm
      });
      if (modelCfg) {
        await api.updateModelConfig({
          debounce_samples: modelCfg.debounce_samples,
          hysteresis_samples: modelCfg.hysteresis_samples,
          composite_index_enabled: modelCfg.composite_index_enabled,
          composite_w1_capacity: modelCfg.composite_w1_capacity,
          composite_w2_resistance: modelCfg.composite_w2_resistance
        });
      }
      setSaveMsg('Configuration and model parameters updated successfully.');
    } catch (err: any) {
      setSaveMsg(`Update error: ${err.message}`);
    } finally {
      setSaving(false);
    }
  };

  if (!config || !modelCfg) {
    return <div className="p-8 text-center text-xs text-slate-500 font-semibold">Loading Configuration Settings...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 pb-4">
        <div>
          <h1 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <Sliders className="w-5 h-5 text-blue-600" /> Settings & Model Information
          </h1>
          <p className="text-xs text-slate-600 mt-1">
            Editable demonstration battery pack configuration, reference thresholds, and physics engine parameters.
          </p>
        </div>

        <button
          onClick={handleSaveConfig}
          disabled={saving}
          className="flex items-center gap-1.5 px-4 py-2 rounded-lg bg-blue-600 text-white text-xs font-bold hover:bg-blue-700 shadow-sm disabled:opacity-50"
        >
          <Save className="w-4 h-4" />
          {saving ? 'Saving...' : 'Save Configuration'}
        </button>
      </div>

      {saveMsg && (
        <div className="p-3 bg-emerald-50 border border-emerald-200 text-xs font-semibold text-emerald-800 rounded-lg">
          {saveMsg}
        </div>
      )}

      {/* Battery Pack Configuration */}
      <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-sm space-y-4">
        <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800">
          1. Demonstration Battery Pack Configuration
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs font-sans">
          <div>
            <label className="font-semibold text-slate-700 block mb-1">Pack Name</label>
            <input
              type="text"
              value={config.pack_name}
              onChange={(e) => setConfig({ ...config, pack_name: e.target.value })}
              className="w-full border border-slate-300 rounded px-2.5 py-1.5 bg-white text-slate-900 font-medium"
            />
          </div>
          <div>
            <label className="font-semibold text-slate-700 block mb-1">Chemistry</label>
            <input
              type="text"
              value={config.chemistry}
              onChange={(e) => setConfig({ ...config, chemistry: e.target.value })}
              className="w-full border border-slate-300 rounded px-2.5 py-1.5 bg-white text-slate-900 font-medium"
            />
          </div>
          <div>
            <label className="font-semibold text-slate-700 block mb-1">Rated Capacity (Ah)</label>
            <input
              type="number"
              value={config.rated_capacity_ah}
              onChange={(e) => setConfig({ ...config, rated_capacity_ah: Number(e.target.value) })}
              className="w-full border border-slate-300 rounded px-2.5 py-1.5 bg-white text-slate-900 font-mono"
            />
          </div>
          <div>
            <label className="font-semibold text-slate-700 block mb-1">Series Count (Cells)</label>
            <input
              type="number"
              value={config.series_cells}
              onChange={(e) => setConfig({ ...config, series_cells: Number(e.target.value) })}
              className="w-full border border-slate-300 rounded px-2.5 py-1.5 bg-white text-slate-900 font-mono"
            />
          </div>
          <div>
            <label className="font-semibold text-slate-700 block mb-1">Nominal Pack Voltage (V)</label>
            <input
              type="number"
              disabled
              value={config.nominal_pack_voltage_v}
              className="w-full border border-slate-200 rounded px-2.5 py-1.5 bg-slate-50 text-slate-600 font-mono"
            />
          </div>
          <div>
            <label className="font-semibold text-slate-700 block mb-1">Baseline Internal Resistance (Ω)</label>
            <input
              type="number"
              step="0.001"
              value={config.baseline_resistance_ohm}
              onChange={(e) => setConfig({ ...config, baseline_resistance_ohm: Number(e.target.value) })}
              className="w-full border border-slate-300 rounded px-2.5 py-1.5 bg-white text-slate-900 font-mono"
            />
          </div>
        </div>
      </div>

      {/* Model & Alert Engine Settings */}
      <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-sm space-y-4">
        <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800">
          2. Alert Engine Debounce & Composite Health Index
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs font-sans">
          <div>
            <label className="font-semibold text-slate-700 block mb-1">Debounce Samples (Consecutive Violations to Open)</label>
            <input
              type="number"
              value={modelCfg.debounce_samples}
              onChange={(e) => setModelCfg({ ...modelCfg, debounce_samples: Number(e.target.value) })}
              className="w-full border border-slate-300 rounded px-2.5 py-1.5 bg-white text-slate-900 font-mono"
            />
            <span className="text-[10px] text-slate-500">Requires 3 consecutive qualifying samples to prevent transient false alerts.</span>
          </div>

          <div>
            <label className="font-semibold text-slate-700 block mb-1">Hysteresis Samples (Consecutive Normals to Close)</label>
            <input
              type="number"
              value={modelCfg.hysteresis_samples}
              onChange={(e) => setModelCfg({ ...modelCfg, hysteresis_samples: Number(e.target.value) })}
              className="w-full border border-slate-300 rounded px-2.5 py-1.5 bg-white text-slate-900 font-mono"
            />
            <span className="text-[10px] text-slate-500">Maintains 5-sample hysteresis window before closing active event.</span>
          </div>

          <div className="md:col-span-2 pt-2 border-t border-slate-100 flex items-center gap-3">
            <input
              type="checkbox"
              id="composite-toggle"
              checked={modelCfg.composite_index_enabled}
              onChange={(e) => setModelCfg({ ...modelCfg, composite_index_enabled: e.target.checked })}
              className="w-4 h-4 text-blue-600 rounded border-slate-300 focus:ring-blue-500"
            />
            <label htmlFor="composite-toggle" className="font-semibold text-slate-800 cursor-pointer">
              Enable Optional Project-Defined Composite Battery Health Index (Disabled by default)
            </label>
          </div>
        </div>
      </div>

      {/* Reference Thresholds Table */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800">
            3. Configured Engineering Reference Thresholds
          </h2>
          <span className="text-xs text-slate-500 font-medium">All thresholds represent prototype reference points</span>
        </div>
        <AccessibleTable
          caption="Threshold parameters"
          data={thresholds}
          keyExtractor={(t) => t.parameter_name}
          columns={[
            { header: 'Parameter', accessor: (t) => <span className="font-semibold text-slate-900">{t.display_name}</span> },
            { header: 'Unit', accessor: (t) => <span className="font-mono text-slate-600">{t.unit}</span> },
            { header: 'Normal Bounds', accessor: (t) => <span className="font-mono text-emerald-700">{t.normal_min !== null ? t.normal_min : '-'} to {t.normal_max !== null ? t.normal_max : '-'}</span> },
            { header: 'Monitor Limit', accessor: (t) => <span className="font-mono text-sky-700">{t.monitor_max || '-'}</span> },
            { header: 'Warning Limit', accessor: (t) => <span className="font-mono text-amber-700">{t.warning_max || '-'}</span> },
            { header: 'Attention Limit', accessor: (t) => <span className="font-mono text-rose-700">{t.attention_max || '-'}</span> }
          ]}
        />
      </div>
    </div>
  );
};
