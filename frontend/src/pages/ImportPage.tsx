import React, { useState, useEffect } from 'react';
import { api } from '../api/client';
import { ImportValidationResult, ImportRun } from '../types';
import {
  UploadCloud,
  FileCode,
  CheckCircle2,
  AlertCircle,
  Download,
  FileSpreadsheet,
  History,
  Info,
  Check,
  ChevronDown,
  ChevronUp,
  RefreshCw,
  Cpu
} from 'lucide-react';
import { AccessibleTable } from '../components/common/AccessibleTable';
import { ProvenanceBadge } from '../components/common/ProvenanceBadge';

interface Props {
  onImportComplete?: (scenarioId?: string) => void;
}

export const ImportPage: React.FC<Props> = ({ onImportComplete }) => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [targetScenarioId, setTargetScenarioId] = useState<string>('imported_custom');
  const [validation, setValidation] = useState<ImportValidationResult | null>(null);
  const [runs, setRuns] = useState<ImportRun[]>([]);
  const [isValidating, setIsValidating] = useState(false);
  const [isExecuting, setIsExecuting] = useState(false);
  const [isLoadingRuns, setIsLoadingRuns] = useState(false);
  const [statusMsg, setStatusMsg] = useState<{ type: 'success' | 'error' | 'info'; text: string } | null>(null);
  const [showSpecDetails, setShowSpecDetails] = useState(false);

  useEffect(() => {
    loadImportRuns();
  }, []);

  const loadImportRuns = async () => {
    try {
      setIsLoadingRuns(true);
      const res = await api.getImportRuns();
      if (res && res.data) {
        setRuns(res.data);
      }
    } catch (err: any) {
      console.warn('Could not load import runs:', err.message);
    } finally {
      setIsLoadingRuns(false);
    }
  };

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setSelectedFile(file);
    setValidation(null);
    setStatusMsg(null);

    try {
      setIsValidating(true);
      const res = await api.previewImport(file);
      if (res && res.data) {
        setValidation(res.data);
      } else {
        setStatusMsg({ type: 'error', text: 'Failed to parse file preview from server.' });
      }
    } catch (err: any) {
      setStatusMsg({ type: 'error', text: `File validation failed: ${err.message}` });
    } finally {
      setIsValidating(false);
    }
  };

  const handleExecuteImport = async () => {
    if (!selectedFile) return;
    const scenario = targetScenarioId.trim() || 'imported_custom';

    try {
      setIsExecuting(true);
      setStatusMsg(null);
      const res = await api.executeImport(selectedFile, scenario);
      if (res.status === 'success') {
        setStatusMsg({
          type: 'success',
          text: `Successfully imported ${res.data?.record_count ?? 'all'} telemetry records into scenario '${scenario}'. Calculations and alerts have been updated.`
        });
        await loadImportRuns();
        if (onImportComplete) {
          onImportComplete(scenario);
        }
      } else {
        setStatusMsg({
          type: 'error',
          text: `Import execution failed: ${res.message || 'Unknown server error.'}`
        });
      }
    } catch (err: any) {
      setStatusMsg({ type: 'error', text: `Execution failed: ${err.message}` });
    } finally {
      setIsExecuting(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="border-b border-slate-200 pb-4 flex flex-col md:flex-row md:items-center justify-between gap-3">
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-xl font-bold text-slate-900 flex items-center gap-2">
              <UploadCloud className="w-6 h-6 text-blue-600" /> Data Import Pipeline
            </h1>
            <span className="px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-blue-100 text-blue-800 border border-blue-200 uppercase tracking-wide">
              Pack Telemetry Ingestion
            </span>
          </div>
          <p className="text-xs text-slate-600 mt-1">
            Ingest pack-level CSV or JSON telemetry recorded from vehicle test drives, battery cyclers, laboratory test benches, or numerical simulations.
          </p>
        </div>

        <div className="flex items-center gap-2 text-xs">
          <span className="text-slate-500 font-medium">Standard Sign Convention:</span>
          <span className="font-mono bg-blue-50 text-blue-800 border border-blue-200 px-2 py-0.5 rounded text-[11px] font-bold">
            I &gt; 0: Discharge &nbsp;|&nbsp; I &lt; 0: Charge
          </span>
        </div>
      </div>

      {/* Templates & Schema Download Bar */}
      <div className="p-4 rounded-xl bg-blue-50/60 border border-blue-200 flex flex-col md:flex-row md:items-center justify-between gap-4 text-xs">
        <div className="space-y-1">
          <span className="font-bold text-blue-950 flex items-center gap-1.5 text-sm">
            <FileCode className="w-4 h-4 text-blue-700" /> Standard Ingestion Schemas & Template Downloads
          </span>
          <p className="text-blue-900 text-xs leading-relaxed">
            Ensure your telemetry columns match standard units: <span className="font-mono font-semibold">voltage (V)</span>, <span className="font-mono font-semibold">current (A)</span>, <span className="font-mono font-semibold">temperature_batt (°C)</span>, <span className="font-mono font-semibold">temperature_ambient (°C)</span>, <span className="font-mono font-semibold">timestamp (ISO 8601)</span>.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2 shrink-0">
          <a
            href="/api/import/template/csv"
            download="sample_ev_batsafe_telemetry.csv"
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white border border-blue-300 text-blue-800 font-semibold hover:bg-blue-100 shadow-sm transition-colors"
          >
            <Download className="w-3.5 h-3.5 text-blue-600" /> Download Sample CSV
          </a>
          <a
            href="/api/import/template/schema"
            download="ev_batsafe_schema_definition.json"
            className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white border border-blue-300 text-blue-800 font-semibold hover:bg-blue-100 shadow-sm transition-colors"
          >
            <Download className="w-3.5 h-3.5 text-blue-600" /> Download Schema JSON
          </a>
          <button
            onClick={() => setShowSpecDetails(!showSpecDetails)}
            className="flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-blue-100/70 text-blue-900 font-medium hover:bg-blue-200/70 transition-colors"
          >
            <Info className="w-3.5 h-3.5" />
            <span>Format Spec</span>
            {showSpecDetails ? <ChevronUp className="w-3.5 h-3.5" /> : <ChevronDown className="w-3.5 h-3.5" />}
          </button>
        </div>
      </div>

      {/* Expandable Format Specification Details */}
      {showSpecDetails && (
        <div className="p-4 rounded-xl border border-slate-200 bg-white shadow-sm space-y-3 text-xs">
          <h4 className="font-bold text-slate-800 uppercase tracking-wider text-[11px]">
            Telemetry Ingestion Schema Specification (v1.0.0)
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="border border-slate-100 rounded-lg p-3 bg-slate-50/70 space-y-2">
              <span className="font-bold text-slate-900 text-[11px] block text-blue-700">Required Headers (Case-insensitive):</span>
              <ul className="space-y-1.5 text-slate-700 font-mono text-[11px]">
                <li><span className="font-bold text-slate-900">timestamp</span>: ISO 8601 string (e.g. 2026-09-21T10:00:00)</li>
                <li><span className="font-bold text-slate-900">voltage</span> / <span className="font-bold text-slate-900">voltage_v</span>: Pack terminal voltage [V]</li>
                <li><span className="font-bold text-slate-900">current</span> / <span className="font-bold text-slate-900">current_a</span>: Signed current [A] (I &gt; 0 discharge, I &lt; 0 charge)</li>
                <li><span className="font-bold text-slate-900">temperature_batt</span>: Pack core/case temperature [°C]</li>
                <li><span className="font-bold text-slate-900">temperature_ambient</span>: Ambient environmental temperature [°C]</li>
              </ul>
            </div>
            <div className="border border-slate-100 rounded-lg p-3 bg-slate-50/70 space-y-2">
              <span className="font-bold text-slate-900 text-[11px] block text-slate-700">Optional Headers:</span>
              <ul className="space-y-1.5 text-slate-700 font-mono text-[11px]">
                <li><span className="font-bold text-slate-900">soc</span> / <span className="font-bold text-slate-900">soc_percent</span>: State of charge [0–100%]. If missing, estimated via Coulomb counting.</li>
                <li><span className="font-bold text-slate-900">cycle_number</span>: Cycle index sequence number. Defaults to 1.</li>
                <li><span className="font-bold text-slate-900">config_version</span>: Associated battery configuration version.</li>
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Upload & Scenario Configuration Box */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left 2 Cols: File Upload Dropzone */}
        <div className="lg:col-span-2 p-6 border-2 border-dashed border-slate-300 rounded-xl bg-white text-center space-y-4 hover:border-blue-400 transition-colors shadow-sm">
          <UploadCloud className="w-12 h-12 text-blue-500 mx-auto" />
          <div className="space-y-1">
            <label htmlFor="file-upload" className="cursor-pointer font-bold text-blue-600 hover:text-blue-800 text-sm block">
              {selectedFile ? 'Choose a different CSV or JSON file' : 'Select a pack telemetry file to ingest'}
            </label>
            <input
              id="file-upload"
              type="file"
              accept=".csv,.json"
              onChange={handleFileSelect}
              className="sr-only"
            />
            <p className="text-xs text-slate-500">
              Accepts UTF-8 encoded <span className="font-mono font-medium">.csv</span> or <span className="font-mono font-medium">.json</span> files conforming to the pack telemetry schema.
            </p>
          </div>

          {isValidating && (
            <div className="flex items-center justify-center gap-2 text-xs font-semibold text-blue-600">
              <RefreshCw className="w-4 h-4 animate-spin" /> Validating file headers and records...
            </div>
          )}

          {selectedFile && !isValidating && (
            <div className="inline-flex items-center gap-3 px-4 py-2 bg-slate-50 border border-slate-200 rounded-lg text-xs font-mono font-semibold text-slate-800 shadow-sm">
              <FileSpreadsheet className="w-4 h-4 text-emerald-600" />
              <span>{selectedFile.name}</span>
              <span className="text-slate-400 font-sans font-normal">({(selectedFile.size / 1024).toFixed(1)} KB)</span>
              <Check className="w-4 h-4 text-emerald-600 ml-1" />
            </div>
          )}
        </div>

        {/* Right Col: Scenario Naming & Execution */}
        <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-sm flex flex-col justify-between space-y-4">
          <div className="space-y-3">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 flex items-center gap-1.5">
              <Cpu className="w-4 h-4 text-blue-600" /> Ingestion Destination
            </h3>
            <div>
              <label htmlFor="scenario-id-input" className="block text-xs font-semibold text-slate-700 mb-1">
                Target Scenario Identifier:
              </label>
              <input
                id="scenario-id-input"
                type="text"
                value={targetScenarioId}
                onChange={(e) => setTargetScenarioId(e.target.value.toLowerCase().replace(/[^a-z0-9_-]/g, '_'))}
                placeholder="e.g. imported_custom"
                className="w-full px-3 py-2 text-xs font-mono rounded-lg border border-slate-300 focus:outline-none focus:ring-2 focus:ring-blue-500 bg-slate-50/50"
              />
              <p className="text-[11px] text-slate-500 mt-1">
                Tagged scenario name for switching and querying in historical analytics.
              </p>
            </div>
          </div>

          <div>
            <button
              onClick={handleExecuteImport}
              disabled={!selectedFile || !validation?.is_valid || isExecuting || isValidating}
              className={`w-full py-2.5 px-4 rounded-lg text-xs font-bold flex items-center justify-center gap-2 shadow-sm transition-all ${
                !selectedFile || !validation?.is_valid || isExecuting || isValidating
                  ? 'bg-slate-100 text-slate-400 border border-slate-200 cursor-not-allowed'
                  : 'bg-emerald-600 text-white hover:bg-emerald-700 active:scale-[0.99]'
              }`}
            >
              {isExecuting ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" /> Ingesting & Cascading Calculations...
                </>
              ) : (
                <>
                  <CheckCircle2 className="w-4 h-4" /> Execute Ingestion Pipeline
                </>
              )}
            </button>
            {!selectedFile && (
              <p className="text-[11px] text-slate-400 text-center mt-2">
                Select a file above to begin validation
              </p>
            )}
          </div>
        </div>
      </div>

      {/* Status Notice */}
      {statusMsg && (
        <div
          className={`p-4 rounded-xl border text-xs font-semibold flex items-center gap-2 ${
            statusMsg.type === 'success'
              ? 'bg-emerald-50 border-emerald-200 text-emerald-900'
              : statusMsg.type === 'error'
              ? 'bg-rose-50 border-rose-200 text-rose-900'
              : 'bg-blue-50 border-blue-200 text-blue-900'
          }`}
        >
          {statusMsg.type === 'success' && <CheckCircle2 className="w-5 h-5 text-emerald-600 shrink-0" />}
          {statusMsg.type === 'error' && <AlertCircle className="w-5 h-5 text-rose-600 shrink-0" />}
          {statusMsg.type === 'info' && <Info className="w-5 h-5 text-blue-600 shrink-0" />}
          <span>{statusMsg.text}</span>
        </div>
      )}

      {/* Validation & Preview Card */}
      {validation && (
        <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-sm space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-slate-100 pb-3 gap-2">
            <div className="flex items-center gap-2">
              {validation.is_valid ? (
                <div className="p-1 rounded bg-emerald-100 text-emerald-700">
                  <CheckCircle2 className="w-5 h-5" />
                </div>
              ) : (
                <div className="p-1 rounded bg-rose-100 text-rose-700">
                  <AlertCircle className="w-5 h-5" />
                </div>
              )}
              <div>
                <h3 className="text-sm font-bold text-slate-900">
                  {validation.is_valid ? 'Schema Validation Passed' : 'Schema Validation Incomplete'}
                </h3>
                <span className="text-[11px] text-slate-500">
                  Schema version: <strong className="font-mono text-slate-700">{validation.schema_version}</strong>
                </span>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <span className="text-xs font-mono text-slate-700 bg-slate-100 px-2.5 py-1 rounded border border-slate-200">
                <strong>{validation.record_count.toLocaleString()}</strong> records detected
              </span>
              <ProvenanceBadge provenance={validation.provenance || 'SIMULATED'} />
            </div>
          </div>

          {/* Validation Errors */}
          {validation.errors.length > 0 && (
            <div className="p-4 bg-rose-50 border border-rose-200 rounded-lg text-xs text-rose-900 space-y-1">
              <span className="font-bold flex items-center gap-1.5 text-rose-950">
                <AlertCircle className="w-4 h-4 text-rose-600" /> Critical Schema Errors ({validation.errors.length}):
              </span>
              <ul className="list-disc pl-5 space-y-1 font-mono text-[11px]">
                {validation.errors.map((e, idx) => (
                  <li key={idx}>{e}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Validation Warnings */}
          {validation.warnings.length > 0 && (
            <div className="p-4 bg-amber-50 border border-amber-200 rounded-lg text-xs text-amber-900 space-y-1">
              <span className="font-bold flex items-center gap-1.5 text-amber-950">
                <AlertCircle className="w-4 h-4 text-amber-600" /> Warnings & Notices ({validation.warnings.length}):
              </span>
              <ul className="list-disc pl-5 space-y-1 font-mono text-[11px]">
                {validation.warnings.map((w, idx) => (
                  <li key={idx}>{w}</li>
                ))}
              </ul>
            </div>
          )}

          {/* Sample Preview Table */}
          {validation.sample_preview && validation.sample_preview.length > 0 && (
            <div className="space-y-2 pt-2">
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-700">
                Parsed Sample Preview (First {validation.sample_preview.length} Rows)
              </h4>
              <AccessibleTable
                caption="Parsed Telemetry Sample Preview"
                data={validation.sample_preview}
                keyExtractor={(_, idx) => idx}
                columns={[
                  {
                    header: 'Timestamp',
                    accessor: (r) => <span className="font-mono text-xs">{r.timestamp}</span>
                  },
                  {
                    header: 'Voltage (V)',
                    accessor: (r) => <span className="font-mono text-xs font-semibold">{r.voltage_v ?? r.voltage}</span>
                  },
                  {
                    header: 'Current (A)',
                    accessor: (r) => (
                      <span className={`font-mono text-xs font-semibold ${(r.current_a ?? r.current) > 0 ? 'text-blue-700' : (r.current_a ?? r.current) < 0 ? 'text-emerald-700' : 'text-slate-500'}`}>
                        {r.current_a ?? r.current}
                      </span>
                    )
                  },
                  {
                    header: 'Batt Temp (°C)',
                    accessor: (r) => <span className="font-mono text-xs">{r.temperature_batt_c ?? r.temperature_batt}</span>
                  },
                  {
                    header: 'Amb Temp (°C)',
                    accessor: (r) => <span className="font-mono text-xs">{r.temperature_ambient_c ?? r.temperature_ambient}</span>
                  },
                  {
                    header: 'SOC (%)',
                    accessor: (r) => (
                      <span className="font-mono text-xs">
                        {r.soc_percent !== null && r.soc_percent !== undefined
                          ? `${r.soc_percent}%`
                          : r.soc !== null && r.soc !== undefined
                          ? `${r.soc}%`
                          : 'Calculated via Coulomb'}
                      </span>
                    )
                  }
                ]}
              />
            </div>
          )}
        </div>
      )}

      {/* Previous Import Runs & Ingestion Audit Log */}
      <div className="p-5 rounded-xl border border-slate-200 bg-white shadow-sm space-y-4">
        <div className="flex items-center justify-between border-b border-slate-100 pb-3">
          <div className="flex items-center gap-2">
            <History className="w-5 h-5 text-blue-600" />
            <h3 className="text-sm font-bold text-slate-900">Ingestion History & Audit Trail</h3>
          </div>
          <button
            onClick={loadImportRuns}
            disabled={isLoadingRuns}
            className="flex items-center gap-1 px-2.5 py-1 rounded text-xs text-slate-600 hover:text-slate-900 hover:bg-slate-100 border border-slate-200"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isLoadingRuns ? 'animate-spin' : ''}`} />
            <span>Refresh</span>
          </button>
        </div>

        {runs.length === 0 ? (
          <div className="p-6 text-center text-xs text-slate-500 bg-slate-50/50 rounded-lg border border-slate-100">
            No dataset ingestion runs recorded yet in this session. Ingest a CSV or JSON file to see records listed here.
          </div>
        ) : (
          <AccessibleTable
            caption="Telemetry Ingestion Audit Log"
            data={runs}
            keyExtractor={(r) => r.import_id || r.id}
            columns={[
              {
                header: 'Import ID',
                accessor: (r) => <span className="font-mono text-xs text-blue-700 font-semibold">{r.import_id}</span>
              },
              {
                header: 'File Name',
                accessor: (r) => <span className="font-semibold text-slate-800 text-xs">{r.file_name}</span>
              },
              {
                header: 'Format',
                accessor: (r) => (
                  <span className="font-mono text-[11px] uppercase bg-slate-100 px-1.5 py-0.5 rounded border border-slate-200">
                    {r.file_type}
                  </span>
                )
              },
              {
                header: 'Records',
                accessor: (r) => <span className="font-mono text-xs font-semibold">{r.record_count.toLocaleString()}</span>
              },
              {
                header: 'Schema',
                accessor: (r) => <span className="text-slate-600 text-xs font-mono">{r.schema_version}</span>
              },
              {
                header: 'Status',
                accessor: (r) => (
                  <span
                    className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      r.status === 'SUCCESS'
                        ? 'bg-emerald-100 text-emerald-800 border border-emerald-200'
                        : 'bg-rose-100 text-rose-800 border border-rose-200'
                    }`}
                  >
                    {r.status}
                  </span>
                )
              },
              {
                header: 'Provenance',
                accessor: (r) => <ProvenanceBadge provenance={r.provenance || 'SIMULATED'} />
              },
              {
                header: 'Timestamp',
                accessor: (r) => <span className="text-slate-500 text-xs font-mono">{new Date(r.created_at).toLocaleString()}</span>
              }
            ]}
          />
        )}
      </div>
    </div>
  );
};

export default ImportPage;
