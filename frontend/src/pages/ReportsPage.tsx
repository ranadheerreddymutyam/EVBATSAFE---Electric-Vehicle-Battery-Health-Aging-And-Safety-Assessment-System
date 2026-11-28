import React, { useEffect, useState } from 'react';
import { api } from '../api/client';
import { ReportItem } from '../types';
import { FileText, Plus, Download, Printer, ShieldCheck, Eye, ExternalLink } from 'lucide-react';
import { AccessibleTable } from '../components/common/AccessibleTable';

interface Props {
  scenarioId: string;
}

export const ReportsPage: React.FC<Props> = ({ scenarioId }) => {
  const [reports, setReports] = useState<ReportItem[]>([]);
  const [activeReport, setActiveReport] = useState<ReportItem | null>(null);
  const [generating, setGenerating] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadReports();
  }, [scenarioId]);

  const loadReports = async () => {
    try {
      setLoading(true);
      const res = await api.listReports(scenarioId);
      setReports(res.data);
      if (res.data.length > 0) {
        setActiveReport(res.data[0]);
      } else {
        setActiveReport(null);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleGenerate = async () => {
    try {
      setGenerating(true);
      const res = await api.generateReport(scenarioId);
      await loadReports();
      setActiveReport(res.data);
    } catch (err) {
      console.error(err);
    } finally {
      setGenerating(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 pb-4">
        <div>
          <h1 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <FileText className="w-5 h-5 text-blue-600" /> Technical Assessment Reports
          </h1>
          <p className="text-xs text-slate-600 mt-1">
            Formal engineering technical assessments generated strictly from live database values and physics estimations.
          </p>
        </div>

        <button
          onClick={handleGenerate}
          disabled={generating}
          className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-blue-600 text-white text-xs font-bold hover:bg-blue-700 shadow-sm transition-all disabled:opacity-50"
        >
          <Plus className="w-4 h-4" />
          {generating ? 'Compiling Live DB Models...' : 'Generate New Assessment'}
        </button>
      </div>

      {reports.length === 0 ? (
        <div className="p-12 text-center border-2 border-dashed border-slate-200 rounded-xl space-y-3 bg-slate-50/50">
          <FileText className="w-10 h-10 text-slate-400 mx-auto" />
          <p className="text-sm font-semibold text-slate-700">No Assessment Reports Generated Yet</p>
          <p className="text-xs text-slate-500 max-w-sm mx-auto">
            Click the button above to synthesize a complete technical assessment based on the active scenario telemetry.
          </p>
          <button
            onClick={handleGenerate}
            disabled={generating}
            className="px-4 py-2 bg-blue-600 text-white text-xs font-bold rounded-lg hover:bg-blue-700 shadow"
          >
            Generate First Assessment
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Reports List */}
          <div className="space-y-3">
            <h2 className="text-xs font-bold uppercase tracking-wider text-slate-700">
              Generated Reports ({reports.length})
            </h2>
            <div className="space-y-2">
              {reports.map((r) => {
                const isSelected = activeReport?.report_id === r.report_id;
                return (
                  <button
                    key={r.report_id}
                    onClick={() => setActiveReport(r)}
                    className={`w-full p-3 rounded-lg border text-left transition-all ${
                      isSelected
                        ? 'bg-blue-50/60 border-blue-400 shadow-sm ring-1 ring-blue-400'
                        : 'bg-white border-slate-200 hover:border-slate-300'
                    }`}
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-mono text-xs font-bold text-slate-900">{r.report_id}</span>
                      <span className="text-[10px] px-1.5 py-0.5 rounded bg-blue-100 text-blue-800 font-bold">
                        {r.header_notice}
                      </span>
                    </div>
                    <p className="text-xs font-semibold text-slate-800 mt-1 truncate">{r.title}</p>
                    <p className="text-[10px] text-slate-500 mt-0.5 font-mono">
                      {new Date(r.created_at).toLocaleString()} &bull; {r.scenario_id}
                    </p>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Active Report Viewer */}
          {activeReport && (
            <div className="lg:col-span-2 border border-slate-200 rounded-xl p-6 bg-white shadow-sm space-y-6">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-200 pb-4">
                <div>
                  <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-amber-50 text-amber-800 border border-amber-200">
                    {activeReport.header_notice}
                  </span>
                  <h2 className="text-lg font-bold text-slate-900 mt-2">{activeReport.title}</h2>
                  <p className="text-xs text-slate-500 font-mono">
                    ID: {activeReport.report_id} &bull; Scenario: {activeReport.scenario_id} &bull; Pack: {activeReport.config_version}
                  </p>
                </div>

                <div className="flex items-center gap-2">
                  <a
                    href={`/api/reports/${activeReport.report_id}/export/html`}
                    target="_blank"
                    rel="noreferrer"
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-blue-50 border border-blue-200 text-blue-700 text-xs font-bold hover:bg-blue-100"
                  >
                    <Printer className="w-3.5 h-3.5" /> Printable View
                  </a>
                  <a
                    href={`/api/reports/${activeReport.report_id}/export/csv`}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded bg-white border border-slate-300 text-slate-700 text-xs font-semibold hover:bg-slate-50"
                  >
                    <Download className="w-3.5 h-3.5" /> CSV
                  </a>
                </div>
              </div>

              {/* Summary Table */}
              <div className="space-y-2">
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                  1. Live Pack Configuration & Assessment Metrics
                </h3>
                <AccessibleTable
                  caption="Assessment Summary Table"
                  data={activeReport.summary_data.key_metrics_table || []}
                  keyExtractor={(m: any) => m.metric}
                  columns={[
                    { header: 'Metric Parameter', accessor: (m: any) => <span className="font-semibold text-slate-900">{m.metric}</span> },
                    { header: 'Observed Value', accessor: (m: any) => <span className="font-mono font-bold">{m.value} {m.unit}</span> },
                    { header: 'Configured Reference', accessor: (m: any) => <span className="font-mono text-slate-600">{m.reference}</span> },
                    { header: 'Provenance', accessor: (m: any) => <span className="text-[10px] px-1.5 py-0.5 rounded bg-slate-100 font-semibold">{m.provenance}</span> }
                  ]}
                />
              </div>

              {/* Engineering Observations */}
              <div className="space-y-2">
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                  2. Engineering Observations
                </h3>
                <ul className="space-y-1.5 text-xs text-slate-700 list-disc pl-5">
                  {(activeReport.observations_json || []).map((o, idx) => (
                    <li key={idx}>{o}</li>
                  ))}
                </ul>
              </div>

              {/* Recommendations */}
              <div className="space-y-2">
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-800">
                  3. Recommended Monitoring Considerations
                </h3>
                <ul className="space-y-1.5 text-xs text-slate-700 list-disc pl-5">
                  {(activeReport.recommendations_json || []).map((r, idx) => (
                    <li key={idx}>{r}</li>
                  ))}
                </ul>
              </div>

              {/* Methodology & Boundaries */}
              <div className="p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-xs text-slate-600 space-y-2">
                <span className="font-bold text-slate-800 block">4. Engineering Methodology & Scope Boundaries:</span>
                <p className="whitespace-pre-line font-sans leading-relaxed">{activeReport.methodology_text}</p>
                <p className="whitespace-pre-line text-[11px] text-slate-500 italic mt-2">{activeReport.limitations_text}</p>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
