import React from 'react';
import { Shield, AlertTriangle, Cpu, LogOut, User as UserIcon } from 'lucide-react';
import { ScenarioSelector } from '../common/ScenarioSelector';
import { ScenarioItem, AuthUser } from '../../types';

interface Props {
  scenarios: ScenarioItem[];
  activeScenarioId: string;
  onSelectScenario: (id: string) => void;
  isLoading?: boolean;
  user?: AuthUser | null;
  onLogout?: () => void;
}

export const Header: React.FC<Props> = ({
  scenarios,
  activeScenarioId,
  onSelectScenario,
  isLoading,
  user,
  onLogout
}) => {
  return (
    <header className="sticky top-0 z-30 bg-white border-b border-slate-200 shadow-sm">
      <div className="px-4 sm:px-6 py-3 flex items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-9 h-9 rounded-lg bg-blue-600 flex items-center justify-center text-white shadow-sm">
            <Shield className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-base font-bold tracking-tight text-slate-900 leading-none">
                EV-BATSAFE
              </h1>
              <span className="text-[10px] uppercase font-bold tracking-wider px-1.5 py-0.5 rounded bg-blue-50 text-blue-700 border border-blue-200">
                PROTOTYPE v1.0
              </span>
            </div>
            <p className="text-[11px] text-slate-600 font-medium">
              Battery Health, Aging & Safety Assessment Platform
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <div className="hidden lg:flex items-center gap-1.5 px-2.5 py-1 rounded bg-amber-50 border border-amber-200 text-amber-800 text-xs">
            <AlertTriangle className="w-3.5 h-3.5 text-amber-600 shrink-0" />
            <span>Configured Engineering References &bull; SIMULATED DATA</span>
          </div>

          <ScenarioSelector
            scenarios={scenarios}
            activeScenarioId={activeScenarioId}
            onSelect={onSelectScenario}
            isLoading={isLoading}
          />

          {user && (
            <div className="flex items-center gap-2 pl-2 border-l border-slate-200">
              <div className="hidden sm:flex flex-col text-right">
                <span className="text-xs font-bold text-slate-900 leading-none truncate max-w-[140px]">
                  {user.name}
                </span>
                <span className="text-[10px] text-slate-500 font-medium truncate max-w-[140px]">
                  {user.role}
                </span>
              </div>
              <button
                onClick={onLogout}
                title="Sign out of engineering workstation"
                className="p-1.5 rounded-lg text-slate-500 hover:text-rose-600 hover:bg-rose-50 border border-slate-200 hover:border-rose-200 transition-colors"
                aria-label="Sign Out"
              >
                <LogOut className="w-4 h-4" />
              </button>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
