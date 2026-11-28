import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { ThermalStats, TelemetryReading } from '../types';
import { MetricCard } from '../components/common/MetricCard';
import { StatusBadge } from '../components/common/StatusBadge';
import { ViewCalculationPanel } from '../components/common/ViewCalculationPanel';
import { AccessibleTable } from '../components/common/AccessibleTable';
import { Flame, Thermometer, Zap, ShieldAlert } from 'lucide-react';
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, Legend
} from 'recharts';

interface Props {
  scenarioId: string;
}

export const ThermalOperatingPage: React.FC<Props> = ({ scenarioId }) => {
  const [stats, setStats] = useState<ThermalStats | null>(null);
  const [telemetry, setTelemetry] = useState<TelemetryReading[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, [scenarioId]);

  const loadData = async () => {
    try {
      setLoading(true);
      const [stRes, telRes] = await Promise.all([
        api.getThermalStats(scenarioId),
        api.queryTelemetry({ scenario_id: scenarioId, page_size: 150 })
      ]);
      setStats(stRes.data);
      setTelemetry(telRes.data.items);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading || !stats) {
    return <div className="p-8 text-center text-xs text-slate-500 font-semibold">Loading Thermal Telemetry...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="border-b border-slate-200 pb-4">
        <h1 className="text-lg font-bold text-slate-900 flex items-center gap-2">
          <Flame className="w-5 h-5 text-rose-500" /> Thermal & Operating Conditions
        </h1>
        <p className="text-xs text-slate-600 mt-1">
          Detailed thermal differential (ΔT), Joule dissipation (P_heat = I²*R), and load C-rate analysis.
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3.5">
        <MetricCard
          label="Pack Core Temp"
          value={stats.current_temp_c.toFixed(1)}
          unit="°C"
          provenance="MEASURED"
          subtext={`Avg: ${stats.avg_temp_c.toFixed(1)}°C | Max: ${stats.max_temp_c.toFixed(1)}°C`}
          status={stats.current_temp_c > 45 ? 'attention' : stats.current_temp_c > 35 ? 'warning' : 'normal'}
        />
        <MetricCard
          label="Ambient Temperature"
          value={stats.current_ambient_c.toFixed(1)}
          unit="°C"
          provenance="MEASURED"
          subtext="Boundary air temperature"
        />
        <MetricCard
          label="Thermal Delta (ΔT)"
          value={stats.current_delta_t_c.toFixed(1)}
          unit="°C"
          provenance="DERIVED"
          subtext="T_batt - T_ambient"
          status={stats.current_delta_t_c > 10 ? 'warning' : 'normal'}
        />
        <MetricCard
          label="Joule Heating (P_heat)"
          value={(stats.current_joule_heating_kw * 1000).toFixed(1)}
          unit="W"
          provenance="DERIVED"
          subtext="P_heat = I² * R"
          icon={<Zap className="w-4 h-4 text-amber-500" />}
        />
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Temperature vs Ambient */}
        <div className="p-4 rounded-lg border border-slate-200 bg-white shadow-sm space-y-2">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
            Battery vs Ambient Temperature Profile (°C)
          </h3>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={telemetry}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="timestamp" tickFormatter={(t) => t.split('T')[1]?.substring(0, 5) || t} stroke="#94a3b8" fontSize={10} />
                <YAxis domain={['auto', 'auto']} stroke="#94a3b8" fontSize={10} />
                <Tooltip contentStyle={{ backgroundColor: '#fff', borderColor: '#cbd5e1', fontSize: '11px' }} />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Line type="monotone" dataKey="temperature_batt_c" name="Battery Temp (°C)" stroke="#e11d48" strokeWidth={2} dot={false} />
                <Line type="monotone" dataKey="temperature_ambient_c" name="Ambient Temp (°C)" stroke="#64748b" strokeWidth={1.5} strokeDasharray="4 4" dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Joule Heating vs Electrical Power */}
        <div className="p-4 rounded-lg border border-slate-200 bg-white shadow-sm space-y-2">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
            Joule Heating (kW) vs Electrical Power (kW)
          </h3>
          <div className="h-60 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={telemetry}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="timestamp" tickFormatter={(t) => t.split('T')[1]?.substring(0, 5) || t} stroke="#94a3b8" fontSize={10} />
                <YAxis stroke="#94a3b8" fontSize={10} />
                <Tooltip contentStyle={{ backgroundColor: '#fff', borderColor: '#cbd5e1', fontSize: '11px' }} />
                <Legend wrapperStyle={{ fontSize: '11px' }} />
                <Line type="monotone" dataKey="power_kw" name="Electrical Power P=V*I (kW)" stroke="#2563eb" strokeWidth={1.5} dot={false} />
                <Line type="monotone" dataKey="joule_heating_kw" name="Joule Heating P=I²*R (kW)" stroke="#f59e0b" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Thermal Events Log Table */}
      <div className="space-y-2">
        <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
          Detected Thermal Event Logs ({stats.recent_events.length})
        </h3>
        <AccessibleTable
          caption="Thermal events table"
          data={stats.recent_events}
          keyExtractor={(e) => e.event_id}
          emptyMessage="Zero thermal excursions detected in active telemetry."
          columns={[
            { header: 'Event ID', accessor: (e) => <span className="font-mono font-bold text-slate-800">{e.event_id}</span> },
            { header: 'Severity', accessor: (e) => <StatusBadge severity={e.severity} /> },
            { header: 'Peak Temp', accessor: (e) => <span className="font-mono font-bold text-rose-700">{e.peak_temperature_c.toFixed(1)} °C</span> },
            { header: 'Peak ΔT', accessor: (e) => <span className="font-mono font-semibold text-slate-800">{e.peak_delta_t_c.toFixed(1)} °C</span> },
            { header: 'Peak Joule (kW)', accessor: (e) => <span className="font-mono">{e.peak_joule_heating_kw.toFixed(3)} kW</span> },
            { header: 'Start Time', accessor: (e) => <span className="font-mono text-slate-600">{new Date(e.start_time).toLocaleTimeString()}</span> },
            { header: 'Notes / Observations', accessor: (e) => <span className="text-slate-600">{e.notes}</span> }
          ]}
        />
      </div>

      {/* Calculation Disclosure */}
      <ViewCalculationPanel
        title="Thermal Delta & Joule Heating Distinction"
        formula="ΔT = T_batt - T_ambient  |  P_heat = (I² * R) / 1000  [Distinct from electrical load P = (V * I) / 1000]"
        inputs={{
          "T_batt_c": stats.current_temp_c,
          "T_amb_c": stats.current_ambient_c,
          "I_current_a": telemetry[telemetry.length - 1]?.current_a || 0,
          "R_internal_ohm": 0.025
        }}
        unit="°C / kW"
        provenance="DERIVED"
        assumptions="Ohmic Joule dissipation dissipated internally within the 96S pack core."
      />
    </div>
  );
};
