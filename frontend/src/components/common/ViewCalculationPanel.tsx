import React, { useState } from 'react';
import { ChevronDown, ChevronUp, Calculator, Info } from 'lucide-react';
import { ProvenanceBadge } from './ProvenanceBadge';

interface Props {
  title: string;
  formula: string;
  inputs: Record<string, any>;
  unit: string;
  provenance: string;
  assumptions?: string;
  defaultExpanded?: boolean;
}

export const ViewCalculationPanel: React.FC<Props> = ({
  title,
  formula,
  inputs,
  unit,
  provenance,
  assumptions,
  defaultExpanded = false
}) => {
  const [expanded, setExpanded] = useState(defaultExpanded);

  return (
    <div className="border border-slate-200 rounded-lg bg-slate-50/70 overflow-hidden my-3">
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full px-4 py-2.5 flex items-center justify-between text-left text-sm font-semibold text-slate-800 hover:bg-slate-100/80 transition-colors"
        aria-expanded={expanded}
      >
        <div className="flex items-center gap-2">
          <Calculator className="w-4 h-4 text-blue-600" />
          <span>Calculation Disclosure: {title}</span>
          <ProvenanceBadge provenance={provenance} />
        </div>
        <div className="flex items-center gap-1 text-xs text-slate-500 font-normal">
          <span>{expanded ? 'Hide Details' : 'View Formula & Inputs'}</span>
          {expanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        </div>
      </button>

      {expanded && (
        <div className="px-4 py-3 bg-white border-t border-slate-200 text-xs space-y-3 font-sans">
          <div>
            <span className="font-semibold text-slate-700 block mb-1">Standard Formula:</span>
            <div className="p-2 bg-slate-900 text-emerald-400 font-mono rounded text-xs overflow-x-auto">
              {formula}
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
            <div>
              <span className="font-semibold text-slate-700 block mb-1">Inputs & Parameters:</span>
              <div className="bg-slate-50 border border-slate-200 rounded p-2 font-mono text-[11px] space-y-1">
                {Object.entries(inputs).map(([k, v]) => (
                  <div key={k} className="flex justify-between border-b border-slate-100 last:border-0 pb-0.5">
                    <span className="text-slate-600">{k}:</span>
                    <span className="font-bold text-slate-900">{typeof v === 'number' ? v.toFixed(4) : String(v)}</span>
                  </div>
                ))}
              </div>
            </div>

            <div>
              <span className="font-semibold text-slate-700 block mb-1">Unit & Boundary Notice:</span>
              <div className="bg-blue-50/50 border border-blue-100 rounded p-2 text-slate-700 text-[11px] space-y-1">
                <p><strong>Result Unit:</strong> {unit}</p>
                <p><strong>Data Provenance:</strong> {provenance}</p>
                {assumptions && <p><strong>Engineering Assumptions:</strong> {assumptions}</p>}
                <p className="text-[10px] text-slate-500 italic mt-1">
                  * Computed strictly in centralized Python /engineering layer.
                </p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
