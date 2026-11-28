import React from 'react';
import { ProvenanceType } from '../../types';
import { ProvenanceBadge } from './ProvenanceBadge';
import { HelpCircle } from 'lucide-react';

interface Props {
  label: string;
  value: string | number;
  unit?: string;
  provenance: ProvenanceType | string;
  subtext?: string;
  status?: 'normal' | 'warning' | 'attention' | 'neutral';
  icon?: React.ReactNode;
  onViewCalc?: () => void;
}

export const MetricCard: React.FC<Props> = ({
  label,
  value,
  unit,
  provenance,
  subtext,
  status = 'neutral',
  icon,
  onViewCalc
}) => {
  const getBorderColor = () => {
    switch (status) {
      case 'attention':
        return 'border-rose-300 bg-rose-50/20';
      case 'warning':
        return 'border-amber-300 bg-amber-50/20';
      case 'normal':
        return 'border-emerald-300 bg-emerald-50/10';
      default:
        return 'border-slate-200 bg-white';
    }
  };

  return (
    <div className={`p-4 rounded-lg border shadow-sm transition-all hover:shadow flex flex-col justify-between ${getBorderColor()}`}>
      <div className="flex items-start justify-between gap-2 mb-2">
        <div className="flex items-center gap-2">
          {icon && <span className="text-slate-600">{icon}</span>}
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-600">{label}</span>
        </div>
        <div className="flex items-center gap-1.5">
          <ProvenanceBadge provenance={provenance} />
          {onViewCalc && (
            <button
              onClick={onViewCalc}
              className="p-1 text-slate-400 hover:text-blue-600 rounded hover:bg-slate-100 transition-colors"
              title="View formula & inputs calculation details"
              aria-label={`View calculation details for ${label}`}
            >
              <HelpCircle className="w-3.5 h-3.5" />
            </button>
          )}
        </div>
      </div>

      <div className="flex items-baseline gap-1.5 mt-1">
        <span className="text-2xl font-bold tracking-tight text-slate-900 font-mono">{value}</span>
        {unit && <span className="text-sm font-semibold text-slate-500 font-sans">{unit}</span>}
      </div>

      {subtext && (
        <div className="mt-2 pt-2 border-t border-slate-100 text-xs text-slate-600 flex items-center justify-between">
          <span>{subtext}</span>
        </div>
      )}
    </div>
  );
};
