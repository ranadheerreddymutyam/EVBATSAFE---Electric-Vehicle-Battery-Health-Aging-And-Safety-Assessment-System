import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { BatteryOverview, HealthEstimate, BatteryConfig, ModelConfig } from '../types';
import { MetricCard } from '../components/common/MetricCard';
import { ViewCalculationPanel } from '../components/common/ViewCalculationPanel';
import { AccessibleTable } from '../components/common/AccessibleTable';
import { HeartPulse, CheckCircle2, ShieldAlert, Cpu, Award } from 'lucide-react';

interface Props {
  scenarioId: string;
}

export const BatteryHealthPage: React.FC<Props> = ({ scenarioId }) => {
  const [overview, setOverview] = useState<BatteryOverview | null>(null);
  const [modelCfg, setModelCfg] = useState<ModelConfig | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, [scenarioId]);

  const loadData = async () => {
    try {
      setLoading(true);
      const [ovRes, modelRes] = await Promise.all([
        api.getOverview(scenarioId),
        api.getModelConfig()
      ]);
      setOverview(ovRes.data);
      setModelCfg(modelRes.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading || !overview) {
    return <div className="p-8 text-center text-xs text-slate-500 font-semibold">Loading Health Models...</div>;
  }

  const { health_estimate, battery_config } = overview;

  const comparisonData = [
    { metric: 'Rated Capacity', baseline: `${battery_config.rated_capacity_ah.toFixed(1)} Ah`, current: `${health_estimate.usable_capacity_ah.toFixed(1)} Ah`, change: `-${health_estimate.capacity_fade_percent.toFixed(1)}% fade`, status: health_estimate.capacity_fade_percent > 15 ? 'warning' : 'normal' },
    { metric: 'Capacity-based SOH', baseline: '100.0 %', current: `${health_estimate.capacity_soh_percent.toFixed(1)} %`, change: `-${(100 - health_estimate.capacity_soh_percent).toFixed(1)}%`, status: health_estimate.capacity_soh_percent < 80 ? 'attention' : 'normal' },
    { metric: 'Internal Resistance (R)', baseline: `${(battery_config.baseline_resistance_ohm * 1000).toFixed(1)} mΩ`, current: `${(health_estimate.current_resistance_ohm * 1000).toFixed(1)} mΩ`, change: `+${health_estimate.resistance_growth_percent.toFixed(1)}% growth`, status: health_estimate.resistance_growth_percent > 40 ? 'warning' : 'normal' },
    { metric: 'Resistance Increase (ΔR)', baseline: '0.000 mΩ', current: `${(health_estimate.resistance_increase_ohm * 1000).toFixed(2)} mΩ`, change: `+${(health_estimate.resistance_increase_ohm * 1000).toFixed(2)} mΩ`, status: 'neutral' },
  ];

  return (
    <div className="space-y-6">
      <div className="border-b border-slate-200 pb-4">
        <h1 className="text-lg font-bold text-slate-900 flex items-center gap-2">
          <HeartPulse className="w-5 h-5 text-blue-600" /> Battery Health & State-of-Health (SOH)
        </h1>
        <p className="text-xs text-slate-600 mt-1">
          Quantitative capacity fade and internal impedance progression calculated via transparent battery-engineering formulations.
        </p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3.5">
        <MetricCard
          label="Capacity SOH"
          value={health_estimate.capacity_soh_percent.toFixed(1)}
          unit="%"
          provenance={health_estimate.provenance}
          subtext="Usable / Rated Capacity"
          status={health_estimate.capacity_soh_percent < 80 ? 'attention' : 'normal'}
        />
        <MetricCard
          label="Capacity Fade"
          value={health_estimate.capacity_fade_percent.toFixed(2)}
          unit="%"
          provenance="DERIVED"
          subtext="(Q_init - Q_curr) / Q_init"
          status={health_estimate.capacity_fade_percent > 15 ? 'warning' : 'normal'}
        />
        <MetricCard
          label="Current Resistance"
          value={(health_estimate.current_resistance_ohm * 1000).toFixed(1)}
          unit="mΩ"
          provenance={health_estimate.provenance}
          subtext="Load-step transition |ΔV/ΔI|"
        />
        <MetricCard
          label="Resistance Growth"
          value={`+${health_estimate.resistance_growth_percent.toFixed(1)}`}
          unit="%"
          provenance="DERIVED"
          subtext="(R_curr - R_base) / R_base"
          status={health_estimate.resistance_growth_percent > 30 ? 'warning' : 'normal'}
        />
      </div>

      {/* Optional Composite Index Notice / Value */}
      {health_estimate.is_composite_enabled && health_estimate.composite_health_index !== null ? (
        <div className="p-4 rounded-lg bg-purple-50 border border-purple-200 space-y-1.5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold uppercase tracking-wider text-purple-900">
              PROJECT-DEFINED COMPOSITE BATTERY HEALTH INDEX
            </span>
            <span className="text-sm font-bold font-mono text-purple-900">
              {(health_estimate.composite_health_index ?? 0).toFixed(1)} / 100
            </span>
          </div>
          <p className="text-xs text-purple-800">
            Formula: <code>100 - [w1*CapacityFade + w2*(ResistanceGrowth*α)]</code> with w1={modelCfg?.composite_w1_capacity}, w2={modelCfg?.composite_w2_resistance}.
          </p>
          <p className="text-[10px] text-purple-700 italic">
            * CRITICAL NOTICE: This is a project-defined demonstration index and is NEVER to be confused with standard Capacity-based SOH.
          </p>
        </div>
      ) : (
        <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg text-xs text-slate-600 flex items-center justify-between">
          <span>Project-Defined Composite Health Index is <strong>OFF</strong> by default (standard practice).</span>
          <span className="text-[10px] text-slate-500">Can be enabled in Settings page</span>
        </div>
      )}

      {/* Baseline vs Current Table */}
      <div className="space-y-2">
        <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800">
          Baseline vs Current Degradation Envelope
        </h2>
        <AccessibleTable
          caption="Baseline vs Current Health Metrics"
          data={comparisonData}
          keyExtractor={(r) => r.metric}
          columns={[
            { header: 'Health Parameter', accessor: (r) => <span className="font-semibold text-slate-800">{r.metric}</span> },
            { header: 'Reference Baseline', accessor: (r) => <span className="font-mono">{r.baseline}</span> },
            { header: 'Current Observed', accessor: (r) => <span className="font-mono font-bold text-slate-900">{r.current}</span> },
            { header: 'Total Shift', accessor: (r) => <span className="font-mono font-semibold text-blue-700">{r.change}</span> }
          ]}
        />
      </div>

      {/* Full Calculation Disclosures */}
      <div className="space-y-2">
        <h2 className="text-xs font-bold uppercase tracking-wider text-slate-800">
          Full Formula & Parameter Disclosures
        </h2>
        <ViewCalculationPanel
          title="Capacity-based State of Health (SOH)"
          formula="SOH_capacity = (Q_usable / Q_rated) * 100"
          inputs={{
            "Q_usable_ah": health_estimate.usable_capacity_ah,
            "Q_rated_ah": battery_config.rated_capacity_ah
          }}
          unit="%"
          provenance="ESTIMATED"
          assumptions="Calculated from full discharge integration or calibrated capacity reference."
          defaultExpanded={true}
        />
        <ViewCalculationPanel
          title="Load-Step Internal Resistance Estimation"
          formula="R ≈ |ΔV / ΔI| at detected current step transitions (|ΔI| >= 0.5 A)"
          inputs={{
            "baseline_resistance_ohm": battery_config.baseline_resistance_ohm,
            "current_resistance_ohm": health_estimate.current_resistance_ohm,
            "sign_convention": "I > 0 discharge, I < 0 charge"
          }}
          unit="Ω"
          provenance="ESTIMATED"
          assumptions="Pure ohmic and short-transient impedance estimate under pulse step excitation."
        />
        <ViewCalculationPanel
          title="Resistance Growth % & Absolute Increase (ΔR)"
          formula="ResistanceGrowth = ((R_curr - R_base) / R_base) * 100  |  ΔR = R_curr - R_base"
          inputs={{
            "R_base_ohm": battery_config.baseline_resistance_ohm,
            "R_curr_ohm": health_estimate.current_resistance_ohm
          }}
          unit="%"
          provenance="DERIVED"
          assumptions="Linear comparison against configured engineering baseline reference."
        />
      </div>
    </div>
  );
};
