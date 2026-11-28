import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { BatteryOverview, DegradationAnalysis, ThermalStats, AlertEvent } from '../types';
import { MetricCard } from '../components/common/MetricCard';
import { StatusBadge } from '../components/common/StatusBadge';
import { ViewCalculationPanel } from '../components/common/ViewCalculationPanel';
import { AccessibleTable } from '../components/common/AccessibleTable';
import {
  Activity, Zap, Gauge, Flame, AlertOctagon, RotateCcw,
  Clock, ShieldAlert, Cpu, Sparkles, ArrowRight
} from 'lucide-react';
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid
} from 'recharts';

interface Props {
  scenarioId: string;
  onNavigate: (page: any) => void;
}

export const DashboardPage: React.FC<Props> = ({ scenarioId, onNavigate }) => {
  const [overview, setOverview] = useState<BatteryOverview | null>(null);
  const [degradation, setDegradation] = useState<DegradationAnalysis | null>(null);
  const [alerts, setAlerts] = useState<AlertEvent[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadData();
  }, [scenarioId]);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);
      const [ovRes, degRes, altRes] = await Promise.all([
        api.getOverview(scenarioId),
        api.getDegradationAnalysis(scenarioId),
        api.getAlerts({ scenario_id: scenarioId, status: 'ACTIVE' })
      ]);
      setOverview(ovRes.data);
      setDegradation(degRes.data);
      setAlerts(altRes.data);
    } catch (err: any) {
      setError(err.message || 'Failed to load dashboard telemetry.');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="text-center space-y-2">
          <div className="w-8 h-8 border-4 border-blue-600 border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-xs font-semibold text-slate-600">Evaluating Pack Telemetry & Physics Models...</p>
        </div>
      </div>
    );
  }

  if (error || !overview) {
    return (
      <div className="p-6 bg-rose-50 border border-rose-200 rounded-lg text-rose-800 space-y-3">
        <h2 className="text-base font-bold flex items-center gap-2">
          <ShieldAlert className="w-5 h-5" /> Data Load Error
        </h2>
        <p className="text-xs">{error || 'No overview data returned.'}</p>
        <button
          onClick={loadData}
          className="px-3 py-1.5 bg-rose-600 text-white rounded text-xs font-semibold hover:bg-rose-700"
        >
          Retry Connection
        </button>
      </div>
    );
  }

  const { latest_reading, health_estimate, battery_config } = overview;

  return (
    <div className="space-y-6">
      {/* 1. Headline Assessment Card */}
      <div className="p-5 rounded-xl border border-blue-100 bg-gradient-to-r from-blue-50/70 via-white to-sky-50/50 shadow-sm">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="space-y-1.5">
            <div className="flex items-center gap-2">
              <span className="text-xs font-bold uppercase tracking-wider text-blue-700">
                Live Condition Assessment
              </span>
              <span className="text-[10px] px-2 py-0.5 rounded-full font-bold bg-blue-100 text-blue-800">
                SIMULATED DATA
              </span>
            </div>
            <p className="text-base font-semibold text-slate-900 leading-snug">
              {overview.headline_condition}
            </p>
            <p className="text-xs text-slate-500 font-sans">
              Pack: <strong className="text-slate-700">{battery_config.pack_name}</strong> ({battery_config.chemistry}) &bull; Configuration: <span className="font-mono text-slate-800">{battery_config.series_cells}S{battery_config.parallel_strings}P</span>
            </p>
          </div>

          <div className="flex items-center gap-3 shrink-0">
            <StatusBadge
              severity={overview.active_alerts_count > 0 ? 'WARNING' : 'NORMAL'}
              label={overview.active_alerts_count > 0 ? `${overview.active_alerts_count} Active Advisory` : 'Healthy State'}
            />
            <div className="px-3 py-2 rounded-lg bg-white border border-slate-200 text-right">
              <span className="text-[10px] uppercase font-bold text-slate-600 block">Operating State</span>
              <span className="text-xs font-bold text-blue-700 font-mono">{overview.operating_state}</span>
            </div>
          </div>
        </div>
      </div>

      {/* 2. Key Indicator Metrics Grid */}
      <div>
        <div className="flex items-center justify-between mb-3">
          <h2 className="text-sm font-bold uppercase tracking-wider text-slate-800 flex items-center gap-2">
            <Gauge className="w-4 h-4 text-blue-600" /> Core Engineering Indicators
          </h2>
          <span className="text-xs text-slate-600 font-medium">Updated every sample window</span>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3.5">
          <MetricCard
            label="State of Charge (SOC)"
            value={latest_reading.soc_percent.toFixed(1)}
            unit="%"
            provenance={latest_reading.provenance}
            subtext="Coulomb count discrete integral"
            status={latest_reading.soc_percent < 20 ? 'warning' : 'normal'}
            icon={<Zap className="w-4 h-4 text-amber-500" />}
          />
          <MetricCard
            label="Capacity-based SOH"
            value={health_estimate.capacity_soh_percent.toFixed(1)}
            unit="%"
            provenance={health_estimate.provenance}
            subtext="Q_usable / Q_rated * 100"
            status={health_estimate.capacity_soh_percent < 80 ? 'attention' : 'normal'}
            icon={<Activity className="w-4 h-4 text-blue-600" />}
          />
          <MetricCard
            label="Usable Capacity"
            value={health_estimate.usable_capacity_ah.toFixed(1)}
            unit="Ah"
            provenance={health_estimate.provenance}
            subtext={`Rated: ${battery_config.rated_capacity_ah} Ah`}
          />
          <MetricCard
            label="Capacity Fade"
            value={health_estimate.capacity_fade_percent.toFixed(2)}
            unit="%"
            provenance="DERIVED"
            subtext="Cumulative loss from baseline"
            status={health_estimate.capacity_fade_percent > 15 ? 'warning' : 'neutral'}
          />
          <MetricCard
            label="Internal Resistance (R)"
            value={(health_estimate.current_resistance_ohm * 1000).toFixed(1)}
            unit="mΩ"
            provenance={health_estimate.provenance}
            subtext={`Baseline: ${(battery_config.baseline_resistance_ohm * 1000).toFixed(1)} mΩ`}
          />
          <MetricCard
            label="Resistance Growth"
            value={`+${health_estimate.resistance_growth_percent.toFixed(1)}`}
            unit="%"
            provenance="DERIVED"
            subtext="(R_curr - R_base) / R_base"
            status={health_estimate.resistance_growth_percent > 30 ? 'warning' : 'neutral'}
          />
          <MetricCard
            label="Terminal Voltage"
            value={latest_reading.voltage_v.toFixed(1)}
            unit="V"
            provenance="MEASURED"
            subtext={`Avg Cell: ${(latest_reading.voltage_v / battery_config.series_cells).toFixed(2)} V`}
          />
          <MetricCard
            label="Pack Current"
            value={latest_reading.current_a.toFixed(1)}
            unit="A"
            provenance="MEASURED"
            subtext={latest_reading.current_a > 0 ? 'Discharging (I > 0)' : latest_reading.current_a < 0 ? 'Charging (I < 0)' : 'Rest'}
          />
          <MetricCard
            label="Battery Temperature"
            value={latest_reading.temperature_batt_c.toFixed(1)}
            unit="°C"
            provenance="MEASURED"
            subtext={`Ambient: ${latest_reading.temperature_ambient_c.toFixed(1)}°C (ΔT=${latest_reading.delta_t_c.toFixed(1)}°C)`}
            status={latest_reading.temperature_batt_c > 45 ? 'attention' : latest_reading.temperature_batt_c > 35 ? 'warning' : 'normal'}
            icon={<Flame className="w-4 h-4 text-rose-500" />}
          />
          <MetricCard
            label="Operating C-Rate"
            value={latest_reading.c_rate.toFixed(2)}
            unit="C"
            provenance="DERIVED"
            subtext="|I| / Q_rated"
          />
          <MetricCard
            label="Electrical Power (P)"
            value={latest_reading.power_kw.toFixed(2)}
            unit="kW"
            provenance="DERIVED"
            subtext="P = (V * I) / 1000"
          />
          <MetricCard
            label="Joule Heating (P_heat)"
            value={(latest_reading.joule_heating_kw * 1000).toFixed(1)}
            unit="W"
            provenance="DERIVED"
            subtext="P_heat = I² * R (Distinct from V*I)"
          />
        </div>
      </div>

      {/* 3. Supporting Sparklines & Trends */}
      {degradation && degradation.cycles.length > 0 && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          <div className="p-4 rounded-lg border border-slate-200 bg-white shadow-sm space-y-2">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                SOH Degradation Trajectory (Cycles 1 to {degradation.cycles.length})
              </h3>
              <button
                onClick={() => onNavigate('degradation')}
                className="text-xs font-semibold text-blue-600 hover:text-blue-800 flex items-center gap-1"
              >
                Full Analysis <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
            <div className="h-44 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={degradation.cycles.filter((_, idx) => idx % Math.max(1, Math.floor(degradation.cycles.length / 40)) === 0)}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="cycle_number" stroke="#94a3b8" fontSize={10} tickLine={false} />
                  <YAxis domain={['dataMin - 2', 100]} stroke="#94a3b8" fontSize={10} tickLine={false} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#fff', borderColor: '#e2e8f0', fontSize: '11px' }}
                    formatter={(v: any) => [`${Number(v).toFixed(2)} %`, 'SOH']}
                  />
                  <Line type="monotone" dataKey="soh_capacity_percent" stroke="#2563eb" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>

          <div className="p-4 rounded-lg border border-slate-200 bg-white shadow-sm space-y-2">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                Internal Resistance Growth Profile
              </h3>
              <button
                onClick={() => onNavigate('health')}
                className="text-xs font-semibold text-blue-600 hover:text-blue-800 flex items-center gap-1"
              >
                Health Breakdown <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
            <div className="h-44 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={degradation.cycles.filter((_, idx) => idx % Math.max(1, Math.floor(degradation.cycles.length / 40)) === 0)}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                  <XAxis dataKey="cycle_number" stroke="#94a3b8" fontSize={10} tickLine={false} />
                  <YAxis stroke="#94a3b8" fontSize={10} tickLine={false} />
                  <Tooltip
                    contentStyle={{ backgroundColor: '#fff', borderColor: '#e2e8f0', fontSize: '11px' }}
                    formatter={(v: any) => [`+${Number(v).toFixed(2)} %`, 'R Growth']}
                  />
                  <Line type="monotone" dataKey="resistance_growth_percent" stroke="#8b5cf6" strokeWidth={2} dot={false} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}

      {/* 4. Active Advisory Summary */}
      <div className="p-4 rounded-lg border border-slate-200 bg-white shadow-sm space-y-3">
        <div className="flex items-center justify-between">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800 flex items-center gap-1.5">
            <AlertOctagon className="w-4 h-4 text-amber-600" />
            Active Configured Reference Advisories ({alerts.length})
          </h3>
          <button
            onClick={() => onNavigate('alerts')}
            className="text-xs font-semibold text-blue-600 hover:text-blue-800 flex items-center gap-1"
          >
            Manage All Alerts <ArrowRight className="w-3.5 h-3.5" />
          </button>
        </div>

        {alerts.length === 0 ? (
          <div className="p-4 bg-emerald-50/50 border border-emerald-100 rounded-lg text-xs text-emerald-800 flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-emerald-500 shrink-0" />
            <span>All monitored telemetry parameters are operating within configured reference threshold limits.</span>
          </div>
        ) : (
          <div className="space-y-2">
            {alerts.slice(0, 3).map((alt) => (
              <div key={alt.event_id} className="p-3 bg-slate-50 border border-slate-200 rounded-lg text-xs space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-slate-900">{alt.parameter}</span>
                  <StatusBadge severity={alt.severity} />
                </div>
                <p className="text-slate-600">{alt.engineering_explanation}</p>
                <p className="text-[11px] text-slate-500 italic">{alt.recommended_consideration}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* 5. Progressive Disclosure: Transparent Physics Calculation Panel */}
      <ViewCalculationPanel
        title="Coulomb Counting & Capacity SOH"
        formula="SOC(t) = SOC(t0) - ∫ I dt / (Q_rated * 3600) * 100%  |  SOH = (Q_usable / Q_rated) * 100%"
        inputs={{
          "Q_rated_ah": battery_config.rated_capacity_ah,
          "Q_usable_ah": health_estimate.usable_capacity_ah,
          "current_a": latest_reading.current_a,
          "sign_convention": "I > 0 discharge, I < 0 charge"
        }}
        unit="%"
        provenance="ESTIMATED"
        assumptions="1D Coulomb discrete integration, 1-state lumped thermal approximation, load-step impedance."
      />
    </div>
  );
};
