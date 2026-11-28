import React from 'react';
import { SeverityType, AlertStatusType } from '../../types';
import { AlertCircle, AlertTriangle, CheckCircle, Info } from 'lucide-react';

interface Props {
  severity?: SeverityType | string;
  status?: AlertStatusType | string;
  label?: string;
  className?: string;
}

export const StatusBadge: React.FC<Props> = ({ severity, status, label, className = '' }) => {
  if (status) {
    const getStatusStyle = () => {
      switch (status) {
        case 'ACTIVE':
          return 'bg-rose-50 text-rose-700 border-rose-300';
        case 'ACKNOWLEDGED':
          return 'bg-amber-50 text-amber-700 border-amber-300';
        case 'RESOLVED':
          return 'bg-emerald-50 text-emerald-700 border-emerald-300';
        default:
          return 'bg-slate-50 text-slate-700 border-slate-300';
      }
    };
    return (
      <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-xs font-medium border ${getStatusStyle()} ${className}`}>
        {status === 'ACTIVE' && <AlertCircle className="w-3 h-3 text-rose-600" />}
        {status === 'ACKNOWLEDGED' && <AlertTriangle className="w-3 h-3 text-amber-600" />}
        {status === 'RESOLVED' && <CheckCircle className="w-3 h-3 text-emerald-600" />}
        <span>{label || status}</span>
      </span>
    );
  }

  const getSeverityStyle = () => {
    switch (severity) {
      case 'ATTENTION':
        return 'bg-rose-100 text-rose-800 border-rose-300';
      case 'WARNING':
        return 'bg-amber-100 text-amber-800 border-amber-300';
      case 'MONITOR':
        return 'bg-sky-100 text-sky-800 border-sky-300';
      case 'NORMAL':
        return 'bg-emerald-100 text-emerald-800 border-emerald-300';
      default:
        return 'bg-slate-100 text-slate-800 border-slate-300';
    }
  };

  const getIcon = () => {
    switch (severity) {
      case 'ATTENTION':
        return <AlertCircle className="w-3.5 h-3.5 text-rose-700" />;
      case 'WARNING':
        return <AlertTriangle className="w-3.5 h-3.5 text-amber-700" />;
      case 'MONITOR':
        return <Info className="w-3.5 h-3.5 text-sky-700" />;
      default:
        return <CheckCircle className="w-3.5 h-3.5 text-emerald-700" />;
    }
  };

  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded text-xs font-semibold border ${getSeverityStyle()} ${className}`}>
      {getIcon()}
      <span>{label || severity}</span>
    </span>
  );
};
