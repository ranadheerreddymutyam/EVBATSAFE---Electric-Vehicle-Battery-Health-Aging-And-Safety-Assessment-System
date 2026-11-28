import React from 'react';
import { ScenarioItem } from '../../types';
import { Layers, RefreshCw } from 'lucide-react';

interface Props {
  scenarios: ScenarioItem[];
  activeScenarioId: string;
  onSelect: (scenarioId: string) => void;
  isLoading?: boolean;
}

export const ScenarioSelector: React.FC<Props> = ({
  scenarios,
  activeScenarioId,
  onSelect,
  isLoading = false
}) => {
  return (
    <div className="flex items-center gap-2">
      <div className="flex items-center gap-1.5 text-xs font-semibold text-slate-700">
        <Layers className="w-4 h-4 text-blue-600" />
        <span className="hidden sm:inline">Scenario:</span>
      </div>
      <div className="relative">
        <select
          value={activeScenarioId}
          onChange={(e) => onSelect(e.target.value)}
          disabled={isLoading}
          className="text-xs font-semibold bg-white border border-slate-300 rounded px-2.5 py-1.5 pr-8 text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50 cursor-pointer shadow-sm"
          aria-label="Select Deterministic Synthetic Scenario"
        >
          {scenarios.map((s) => (
            <option key={s.scenario_id} value={s.scenario_id}>
              {s.name} ({s.total_cycles} cyc, {s.ambient_temp_c}°C)
            </option>
          ))}
        </select>
        {isLoading && (
          <RefreshCw className="w-3.5 h-3.5 text-blue-600 animate-spin absolute right-2 top-2 pointer-events-none" />
        )}
      </div>
    </div>
  );
};
