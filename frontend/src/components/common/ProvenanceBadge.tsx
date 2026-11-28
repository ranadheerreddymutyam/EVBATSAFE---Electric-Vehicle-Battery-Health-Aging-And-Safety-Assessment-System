import React from 'react';
import { ProvenanceType } from '../../types';

interface Props {
  provenance: ProvenanceType | string;
  className?: string;
}

export const ProvenanceBadge: React.FC<Props> = ({ provenance, className = '' }) => {
  const getStyle = () => {
    switch (provenance) {
      case 'MEASURED':
        return 'bg-emerald-50 text-emerald-800 border-emerald-300';
      case 'SIMULATED':
        return 'bg-blue-50 text-blue-800 border-blue-300';
      case 'ESTIMATED':
        return 'bg-indigo-50 text-indigo-800 border-indigo-300';
      case 'DERIVED':
        return 'bg-purple-50 text-purple-800 border-purple-300';
      case 'PROJECT_DEFINED':
        return 'bg-amber-50 text-amber-800 border-amber-300';
      default:
        return 'bg-slate-50 text-slate-700 border-slate-300';
    }
  };

  return (
    <span
      className={`inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-semibold tracking-wide border uppercase ${getStyle()} ${className}`}
      title={`Data Provenance: ${provenance}`}
    >
      {provenance}
    </span>
  );
};
