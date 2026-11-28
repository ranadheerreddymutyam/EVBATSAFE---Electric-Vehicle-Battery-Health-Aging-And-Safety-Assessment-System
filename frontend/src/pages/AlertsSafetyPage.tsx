import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { AlertEvent } from '../types';
import { StatusBadge } from '../components/common/StatusBadge';
import { AccessibleTable } from '../components/common/AccessibleTable';
import { AlertOctagon, CheckCircle2, ShieldCheck, Filter, AlertTriangle } from 'lucide-react';

interface Props {
  scenarioId: string;
}

export const AlertsSafetyPage: React.FC<Props> = ({ scenarioId }) => {
  const [alerts, setAlerts] = useState<AlertEvent[]>([]);
  const [statusFilter, setStatusFilter] = useState<string>('ALL');
  const [severityFilter, setSeverityFilter] = useState<string>('ALL');
  const [loading, setLoading] = useState(true);
  const [actionLoading, setActionLoading] = useState<string | null>(null);

  useEffect(() => {
    loadAlerts();
  }, [scenarioId, statusFilter, severityFilter]);

  const loadAlerts = async () => {
    try {
      setLoading(true);
      const params: any = { scenario_id: scenarioId };
      if (statusFilter !== 'ALL') params.status = statusFilter;
      if (severityFilter !== 'ALL') params.severity = severityFilter;
      const res = await api.getAlerts(params);
      setAlerts(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleAction = async (eventId: string, action: 'ACKNOWLEDGED' | 'RESOLVED') => {
    try {
      setActionLoading(eventId);
      await api.takeAlertAction(eventId, action, 'Updated from Alerts Dashboard');
      await loadAlerts();
    } catch (err) {
      console.error(err);
    } finally {
      setActionLoading(null);
    }
  };

  return (
    <div className="space-y-6">
      <div className="border-b border-slate-200 pb-4">
        <h1 className="text-lg font-bold text-slate-900 flex items-center gap-2">
          <AlertOctagon className="w-5 h-5 text-amber-600" /> Alerts & Configured Engineering References
        </h1>
        <p className="text-xs text-slate-600 mt-1">
          Deterministic rule-based alert events evaluated with 3-sample debounce and 5-sample hysteresis flood prevention.
        </p>
      </div>

      {/* Mandatory Non-Binding Advisory Banner */}
      <div className="p-4 rounded-lg bg-amber-50 border border-amber-200 text-amber-900 text-xs flex items-start gap-3">
        <AlertTriangle className="w-4 h-4 text-amber-700 shrink-0 mt-0.5" />
        <div className="space-y-1">
          <p className="font-bold">NON-BINDING PROTOTYPE ENGINEERING ADVISORY</p>
          <p className="text-amber-800 leading-relaxed">
            All alert thresholds represent <em>Configured Engineering References</em> for demonstration and offline engineering analysis. This system is not certified, does not replace on-board vehicle BMS safety mechanisms, and does not claim automated life extension.
          </p>
        </div>
      </div>

      {/* Filter Controls */}
      <div className="flex flex-wrap items-center justify-between gap-3 p-3 bg-slate-50 border border-slate-200 rounded-lg text-xs">
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-slate-500" />
          <span className="font-semibold text-slate-700">Filter Status:</span>
          {['ALL', 'ACTIVE', 'ACKNOWLEDGED', 'RESOLVED'].map((st) => (
            <button
              key={st}
              onClick={() => setStatusFilter(st)}
              className={`px-2 py-1 rounded font-semibold transition-colors ${
                statusFilter === st ? 'bg-blue-600 text-white shadow-sm' : 'bg-white border border-slate-300 text-slate-700 hover:bg-slate-100'
              }`}
            >
              {st}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-2">
          <span className="font-semibold text-slate-700">Severity:</span>
          {['ALL', 'ATTENTION', 'WARNING', 'MONITOR'].map((sev) => (
            <button
              key={sev}
              onClick={() => setSeverityFilter(sev)}
              className={`px-2 py-1 rounded font-semibold transition-colors ${
                severityFilter === sev ? 'bg-blue-600 text-white shadow-sm' : 'bg-white border border-slate-300 text-slate-700 hover:bg-slate-100'
              }`}
            >
              {sev}
            </button>
          ))}
        </div>
      </div>

      {/* Alert Event Table */}
      <div className="space-y-2">
        <AccessibleTable
          caption="Grouped Alert Events Table"
          data={alerts}
          keyExtractor={(a) => a.event_id}
          emptyMessage="No alert events match the current filter criteria."
          columns={[
            { header: 'Event ID', accessor: (a) => <span className="font-mono font-bold text-slate-800">{a.event_id}</span> },
            { header: 'Parameter', accessor: (a) => <span className="font-semibold text-slate-900">{a.parameter}</span> },
            { header: 'Severity', accessor: (a) => <StatusBadge severity={a.severity} /> },
            { header: 'Status', accessor: (a) => <StatusBadge status={a.status} /> },
            { header: 'Observed Range', accessor: (a) => <span className="font-mono text-slate-800">{a.min_observed_value.toFixed(1)} - {a.max_observed_value.toFixed(1)} {a.unit}</span> },
            { header: 'Ref Threshold', accessor: (a) => <span className="font-mono text-slate-500">{a.threshold_value.toFixed(1)} {a.unit}</span> },
            { header: 'Occurrences', accessor: (a) => <span className="font-mono font-semibold">{a.occurrence_count} samples</span> },
            { header: 'Engineering Explanation', accessor: (a) => <span className="text-[11px] text-slate-700 max-w-xs block">{a.engineering_explanation}</span> },
            { header: 'Actions', accessor: (a) => (
              <div className="flex items-center gap-1.5">
                {a.status === 'ACTIVE' && (
                  <button
                    onClick={() => handleAction(a.event_id, 'ACKNOWLEDGED')}
                    disabled={actionLoading === a.event_id}
                    className="px-2 py-1 rounded bg-amber-50 border border-amber-200 text-amber-800 text-[11px] font-semibold hover:bg-amber-100"
                  >
                    Acknowledge
                  </button>
                )}
                {a.status !== 'RESOLVED' && (
                  <button
                    onClick={() => handleAction(a.event_id, 'RESOLVED')}
                    disabled={actionLoading === a.event_id}
                    className="px-2 py-1 rounded bg-emerald-50 border border-emerald-200 text-emerald-800 text-[11px] font-semibold hover:bg-emerald-100"
                  >
                    Resolve
                  </button>
                )}
                {a.status === 'RESOLVED' && (
                  <span className="text-slate-400 text-[11px] italic">Closed</span>
                )}
              </div>
            )}
          ]}
        />
      </div>
    </div>
  );
};
