import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { TelemetryReading } from '../types';
import { AccessibleTable } from '../components/common/AccessibleTable';
import { LineChart as LineChartIcon, Download, SlidersHorizontal, CheckSquare, Square } from 'lucide-react';
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, Legend
} from 'recharts';

interface Props {
  scenarioId: string;
}

type SignalKey =
  | 'voltage_v'
  | 'current_a'
  | 'temperature_batt_c'
  | 'temperature_ambient_c'
  | 'soc_percent'
  | 'power_kw'
  | 'c_rate'
  | 'joule_heating_kw'
  | 'delta_t_c';

interface SignalMeta {
  key: SignalKey;
  label: string;
  unit: string;
  color: string;
}

const AVAILABLE_SIGNALS: SignalMeta[] = [
  { key: 'voltage_v', label: 'Pack Voltage', unit: 'V', color: '#0284c7' },
  { key: 'current_a', label: 'Pack Current', unit: 'A', color: '#16a34a' },
  { key: 'temperature_batt_c', label: 'Battery Temp', unit: '°C', color: '#dc2626' },
  { key: 'temperature_ambient_c', label: 'Ambient Temp', unit: '°C', color: '#64748b' },
  { key: 'soc_percent', label: 'State of Charge', unit: '%', color: '#d97706' },
  { key: 'power_kw', label: 'Power Demand', unit: 'kW', color: '#7c3aed' },
  { key: 'c_rate', label: 'Operating C-Rate', unit: 'C', color: '#0891b2' },
  { key: 'joule_heating_kw', label: 'Joule Dissipation', unit: 'kW', color: '#ea580c' },
  { key: 'delta_t_c', label: 'Thermal Delta (ΔT)', unit: '°C', color: '#db2777' },
];

export const HistoricalAnalyticsPage: React.FC<Props> = ({ scenarioId }) => {
  const [readings, setReadings] = useState<TelemetryReading[]>([]);
  const [selectedSignals, setSelectedSignals] = useState<SignalKey[]>([
    'voltage_v', 'current_a', 'temperature_batt_c', 'soc_percent'
  ]);
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadTelemetry();
  }, [scenarioId, page]);

  const loadTelemetry = async () => {
    try {
      setLoading(true);
      const res = await api.queryTelemetry({ scenario_id: scenarioId, page, page_size: 200 });
      setReadings(res.data.items);
      setTotal(res.data.total);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const toggleSignal = (key: SignalKey) => {
    if (selectedSignals.includes(key)) {
      if (selectedSignals.length > 1) {
        setSelectedSignals(selectedSignals.filter((k) => k !== key));
      }
    } else {
      setSelectedSignals([...selectedSignals, key]);
    }
  };

  const handleExportCSV = () => {
    window.location.href = `/api/analytics/export/csv?scenario_id=${scenarioId}`;
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 pb-4">
        <div>
          <h1 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <LineChartIcon className="w-5 h-5 text-blue-600" /> Historical Multi-Signal Analytics
          </h1>
          <p className="text-xs text-slate-600 mt-1">
            Server-side filtered timeseries telemetry with independent multi-channel overlay.
          </p>
        </div>

        <button
          onClick={handleExportCSV}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-white border border-slate-300 text-xs font-semibold text-slate-700 hover:bg-slate-50 shadow-sm"
        >
          <Download className="w-3.5 h-3.5 text-blue-600" /> Download Full CSV ({total} Records)
        </button>
      </div>

      {/* Signal Selection Bar */}
      <div className="p-3.5 bg-slate-50 border border-slate-200 rounded-lg space-y-2">
        <div className="flex items-center gap-1.5 text-xs font-bold text-slate-700">
          <SlidersHorizontal className="w-4 h-4 text-blue-600" />
          <span>Active Chart Signals ({selectedSignals.length} Selected):</span>
        </div>
        <div className="flex flex-wrap gap-2">
          {AVAILABLE_SIGNALS.map((sig) => {
            const isSelected = selectedSignals.includes(sig.key);
            return (
              <button
                key={sig.key}
                onClick={() => toggleSignal(sig.key)}
                className={`flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-semibold border transition-all ${
                  isSelected
                    ? 'bg-white border-blue-400 text-slate-900 shadow-sm ring-1 ring-blue-400'
                    : 'bg-slate-100/80 border-slate-200 text-slate-500 hover:bg-white hover:text-slate-800'
                }`}
              >
                <span
                  className="w-2.5 h-2.5 rounded-full shrink-0"
                  style={{ backgroundColor: sig.color }}
                />
                <span>{sig.label} ({sig.unit})</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Interactive Multi-Signal Chart */}
      <div className="p-4 rounded-lg border border-slate-200 bg-white shadow-sm space-y-2">
        <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
          Synchronized Timeseries Telemetry
        </h3>
        <div className="h-80 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={readings}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="timestamp" tickFormatter={(t) => t.split('T')[1]?.substring(0, 5) || t} stroke="#94a3b8" fontSize={10} />
              <YAxis stroke="#94a3b8" fontSize={10} domain={['auto', 'auto']} />
              <Tooltip contentStyle={{ backgroundColor: '#fff', borderColor: '#cbd5e1', fontSize: '11px' }} />
              <Legend wrapperStyle={{ fontSize: '11px' }} />

              {selectedSignals.map((key) => {
                const meta = AVAILABLE_SIGNALS.find((s) => s.key === key);
                return (
                  <Line
                    key={key}
                    type="monotone"
                    dataKey={key}
                    name={`${meta?.label} (${meta?.unit})`}
                    stroke={meta?.color || '#000'}
                    strokeWidth={1.75}
                    dot={false}
                  />
                );
              })}
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Paginated Telemetry Table */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
            Raw Telemetry Table View (Page {page})
          </h3>
        </div>
        <AccessibleTable
          caption="Historical Telemetry Table"
          data={readings.slice(0, 20)}
          keyExtractor={(r) => r.id}
          columns={[
            { header: 'Timestamp', accessor: (r) => <span className="font-mono text-slate-600">{r.timestamp.replace('T', ' ')}</span> },
            { header: 'Voltage (V)', accessor: (r) => <span className="font-mono font-bold text-slate-900">{r.voltage_v.toFixed(1)}</span> },
            { header: 'Current (A)', accessor: (r) => <span className="font-mono font-semibold">{r.current_a.toFixed(1)}</span> },
            { header: 'Temp (°C)', accessor: (r) => <span className="font-mono text-rose-700">{r.temperature_batt_c.toFixed(1)}</span> },
            { header: 'SOC (%)', accessor: (r) => <span className="font-mono text-amber-700">{r.soc_percent.toFixed(1)}%</span> },
            { header: 'Power (kW)', accessor: (r) => <span className="font-mono">{r.power_kw.toFixed(2)}</span> },
            { header: 'P_heat (W)', accessor: (r) => <span className="font-mono">{(r.joule_heating_kw * 1000).toFixed(1)}</span> },
            { header: 'C-Rate', accessor: (r) => <span className="font-mono">{r.c_rate.toFixed(2)} C</span> }
          ]}
        />
      </div>
    </div>
  );
};
