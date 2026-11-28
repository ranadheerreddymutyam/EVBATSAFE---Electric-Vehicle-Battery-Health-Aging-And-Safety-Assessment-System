import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { DegradationAnalysis, CycleData } from '../types';
import { AccessibleTable } from '../components/common/AccessibleTable';
import { TrendingDown, Download, Layers, ZoomIn } from 'lucide-react';
import {
  ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, Legend
} from 'recharts';

interface Props {
  scenarioId: string;
}

export const DegradationAnalysisPage: React.FC<Props> = ({ scenarioId }) => {
  const [data, setData] = useState<DegradationAnalysis | null>(null);
  const [viewMode, setViewMode] = useState<'ALL' | 'SOH' | 'CAPACITY' | 'RESISTANCE'>('ALL');
  const [cycleLimit, setCycleLimit] = useState<number>(500);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadData();
  }, [scenarioId]);

  const loadData = async () => {
    try {
      setLoading(true);
      const res = await api.getDegradationAnalysis(scenarioId);
      setData(res.data);
      if (res.data.cycles.length > 0) {
        setCycleLimit(res.data.cycles.length);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  if (loading || !data) {
    return <div className="p-8 text-center text-xs text-slate-500 font-semibold">Loading Degradation Cycles...</div>;
  }

  const filteredCycles = data.cycles.filter((c) => c.cycle_number <= cycleLimit);

  const exportCSV = () => {
    const headers = ["Cycle", "Usable_Capacity_Ah", "SOH_Percent", "Capacity_Fade_Percent", "Resistance_Ohm", "Resistance_Growth_Percent", "DoD_Percent", "Energy_Throughput_kWh", "Avg_Temp_C"].join(",");
    const rows = filteredCycles.map((c) =>
      [c.cycle_number, c.usable_capacity_ah, c.soh_capacity_percent, c.capacity_fade_percent, c.internal_resistance_ohm, c.resistance_growth_percent, c.dod_percent, c.energy_throughput_kwh, c.avg_temperature_c].join(",")
    );
    const blob = new Blob([[headers, ...rows].join("\n")], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `degradation_analysis_${scenarioId}.csv`;
    a.click();
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 pb-4">
        <div>
          <h1 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <TrendingDown className="w-5 h-5 text-blue-600" /> Degradation & Aging Analysis
          </h1>
          <p className="text-xs text-slate-600 mt-1">
            Cycle-by-cycle capacity loss, internal resistance growth, and throughput degradation metrics.
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={exportCSV}
            className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-white border border-slate-300 text-xs font-semibold text-slate-700 hover:bg-slate-50 shadow-sm"
          >
            <Download className="w-3.5 h-3.5 text-blue-600" /> Export CSV
          </button>
        </div>
      </div>

      {/* Summary KPI Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <div className="p-3.5 rounded-lg border border-slate-200 bg-white">
          <span className="text-[11px] font-semibold text-slate-600 uppercase">Cumulative Energy</span>
          <div className="text-xl font-bold text-slate-900 font-mono mt-1">{data.total_energy_throughput_kwh.toFixed(1)} <span className="text-xs font-normal text-slate-500">kWh</span></div>
        </div>
        <div className="p-3.5 rounded-lg border border-slate-200 bg-white">
          <span className="text-[11px] font-semibold text-slate-600 uppercase">Total Ah Throughput</span>
          <div className="text-xl font-bold text-slate-900 font-mono mt-1">{data.total_ah_throughput.toFixed(1)} <span className="text-xs font-normal text-slate-500">Ah</span></div>
        </div>
        <div className="p-3.5 rounded-lg border border-slate-200 bg-white">
          <span className="text-[11px] font-semibold text-slate-600 uppercase">Avg Capacity Loss / Cyc</span>
          <div className="text-xl font-bold text-blue-700 font-mono mt-1">{data.avg_capacity_loss_rate.toFixed(4)} <span className="text-xs font-normal text-slate-500">%/cyc</span></div>
        </div>
        <div className="p-3.5 rounded-lg border border-slate-200 bg-white">
          <span className="text-[11px] font-semibold text-slate-600 uppercase">Avg R Growth / Cyc</span>
          <div className="text-xl font-bold text-purple-700 font-mono mt-1">+{data.avg_resistance_growth_rate.toFixed(4)} <span className="text-xs font-normal text-slate-500">%/cyc</span></div>
        </div>
      </div>

      {/* View Toggles & Range Filters */}
      <div className="flex flex-wrap items-center justify-between gap-3 p-3 bg-slate-50 border border-slate-200 rounded-lg">
        <div className="flex items-center gap-1.5">
          <span className="text-xs font-semibold text-slate-700 mr-1">View Metric:</span>
          {(['ALL', 'SOH', 'CAPACITY', 'RESISTANCE'] as const).map((m) => (
            <button
              key={m}
              onClick={() => setViewMode(m)}
              className={`px-2.5 py-1 rounded text-xs font-bold transition-colors ${
                viewMode === m ? 'bg-blue-600 text-white shadow-sm' : 'bg-white border border-slate-300 text-slate-700 hover:bg-slate-100'
              }`}
            >
              {m}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xs font-semibold text-slate-700">Cycle Filter:</span>
          <input
            type="range"
            min="10"
            max={data.cycles.length || 100}
            value={cycleLimit}
            onChange={(e) => setCycleLimit(Number(e.target.value))}
            className="w-32 h-1.5 bg-slate-300 rounded-lg appearance-none cursor-pointer"
          />
          <span className="text-xs font-mono font-bold text-slate-800">1 - {cycleLimit}</span>
        </div>
      </div>

      {/* Interactive Charts */}
      <div className="p-4 rounded-lg border border-slate-200 bg-white shadow-sm space-y-2">
        <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
          Cycle Degradation Profiles (Showing {filteredCycles.length} Cycles)
        </h3>
        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={filteredCycles.filter((_, idx) => idx % Math.max(1, Math.floor(filteredCycles.length / 60)) === 0)}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
              <XAxis dataKey="cycle_number" stroke="#94a3b8" fontSize={11} />
              <YAxis stroke="#94a3b8" fontSize={11} />
              <Tooltip contentStyle={{ backgroundColor: '#fff', borderColor: '#cbd5e1', fontSize: '11px' }} />
              <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }} />

              {(viewMode === 'ALL' || viewMode === 'SOH') && (
                <Line type="monotone" dataKey="soh_capacity_percent" name="Capacity SOH (%)" stroke="#2563eb" strokeWidth={2} dot={false} />
              )}
              {(viewMode === 'ALL' || viewMode === 'CAPACITY') && (
                <Line type="monotone" dataKey="usable_capacity_ah" name="Usable Capacity (Ah)" stroke="#059669" strokeWidth={2} dot={false} />
              )}
              {(viewMode === 'ALL' || viewMode === 'RESISTANCE') && (
                <Line type="monotone" dataKey="resistance_growth_percent" name="Resistance Growth (%)" stroke="#7c3aed" strokeWidth={2} dot={false} />
              )}
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Accessible Cycle History Table */}
      <div className="space-y-2">
        <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
          Cycle Summary Data Records
        </h3>
        <AccessibleTable
          caption="Cycle summaries table"
          data={filteredCycles.slice(-15)}
          keyExtractor={(r) => r.cycle_number}
          columns={[
            { header: 'Cycle #', accessor: (r) => <span className="font-mono font-bold text-slate-900">{r.cycle_number}</span> },
            { header: 'Usable Cap (Ah)', accessor: (r) => <span className="font-mono">{r.usable_capacity_ah.toFixed(2)}</span> },
            { header: 'Capacity SOH (%)', accessor: (r) => <span className="font-mono font-semibold text-blue-700">{r.soh_capacity_percent.toFixed(2)}%</span> },
            { header: 'Fade (%)', accessor: (r) => <span className="font-mono">{r.capacity_fade_percent.toFixed(2)}%</span> },
            { header: 'Resistance (mΩ)', accessor: (r) => <span className="font-mono">{(r.internal_resistance_ohm * 1000).toFixed(2)}</span> },
            { header: 'R Growth (%)', accessor: (r) => <span className="font-mono text-purple-700">+{r.resistance_growth_percent.toFixed(2)}%</span> },
            { header: 'DoD (%)', accessor: (r) => <span className="font-mono">{r.dod_percent.toFixed(1)}%</span> },
            { header: 'Cum. kWh', accessor: (r) => <span className="font-mono">{r.energy_throughput_kwh.toFixed(1)}</span> }
          ]}
        />
      </div>
    </div>
  );
};
