import React from 'react';
import {
  LayoutDashboard,
  HeartPulse,
  TrendingDown,
  Flame,
  AlertOctagon,
  LineChart,
  FileText,
  UploadCloud,
  Sliders,
  Menu,
  X
} from 'lucide-react';

export type PageId =
  | 'dashboard'
  | 'health'
  | 'degradation'
  | 'thermal'
  | 'alerts'
  | 'analytics'
  | 'reports'
  | 'import'
  | 'settings';

interface Props {
  activePage: PageId;
  onNavigate: (page: PageId) => void;
  isOpenMobile: boolean;
  onToggleMobile: () => void;
}

interface NavItem {
  id: PageId;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  description: string;
}

const navItems: NavItem[] = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard, description: 'Overview & status' },
  { id: 'health', label: 'Battery Health', icon: HeartPulse, description: 'SOH & Coulomb counting' },
  { id: 'degradation', label: 'Degradation Analysis', icon: TrendingDown, description: 'Fade & R-growth trends' },
  { id: 'thermal', label: 'Thermal & Operating', icon: Flame, description: 'Joule heating & ΔT' },
  { id: 'alerts', label: 'Alerts & Safety', icon: AlertOctagon, description: 'Debounced event log' },
  { id: 'analytics', label: 'Historical Analytics', icon: LineChart, description: 'Multi-signal viewer' },
  { id: 'reports', label: 'Reports', icon: FileText, description: 'Engineering assessments' },
  { id: 'import', label: 'Import', icon: UploadCloud, description: 'Dataset & telemetry ingestion' },
  { id: 'settings', label: 'Settings & Model', icon: Sliders, description: 'Config & reference thresholds' },
];

export const Sidebar: React.FC<Props> = ({
  activePage,
  onNavigate,
  isOpenMobile,
  onToggleMobile
}) => {
  return (
    <>
      {/* Mobile Backdrop */}
      {isOpenMobile && (
        <div
          onClick={onToggleMobile}
          className="fixed inset-0 bg-slate-900/40 z-40 lg:hidden"
        />
      )}

      {/* Sidebar container */}
      <aside
        className={`fixed top-0 bottom-0 left-0 z-40 w-64 bg-slate-50 border-r border-slate-200 flex flex-col justify-between transition-transform duration-200 ease-in-out lg:translate-x-0 ${
          isOpenMobile ? 'translate-x-0' : '-translate-x-full'
        } lg:static lg:h-[calc(100vh-57px)]`}
      >
        <div className="p-4 border-b border-slate-200 lg:hidden flex justify-between items-center bg-white">
          <span className="font-bold text-slate-800">Navigation Menu</span>
          <button onClick={onToggleMobile} className="p-1 rounded text-slate-500 hover:bg-slate-100">
            <X className="w-5 h-5" />
          </button>
        </div>

        <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activePage === item.id;
            return (
              <button
                key={item.id}
                onClick={() => {
                  onNavigate(item.id);
                  if (isOpenMobile) onToggleMobile();
                }}
                className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-xs font-semibold transition-colors text-left ${
                  isActive
                    ? 'bg-blue-600 text-white shadow-sm'
                    : 'text-slate-700 hover:bg-slate-200/60 hover:text-slate-900'
                }`}
                aria-current={isActive ? 'page' : undefined}
              >
                <Icon className={`w-4 h-4 shrink-0 ${isActive ? 'text-white' : 'text-slate-500'}`} />
                <div className="truncate">
                  <div className="leading-tight">{item.label}</div>
                  <div className={`text-[10px] font-normal truncate ${isActive ? 'text-blue-100' : 'text-slate-400'}`}>
                    {item.description}
                  </div>
                </div>
              </button>
            );
          })}
        </nav>

        {/* Footer info in sidebar */}
        <div className="p-3.5 border-t border-slate-200 bg-slate-100/50 text-[11px] text-slate-600 space-y-1 font-sans">
          <div className="flex justify-between font-medium">
            <span>Chemistry:</span>
            <span className="font-mono text-slate-800">96S1P NMC</span>
          </div>
          <div className="flex justify-between font-medium">
            <span>Capacity:</span>
            <span className="font-mono text-slate-800">100 Ah</span>
          </div>
          <div className="flex justify-between font-medium">
            <span>Sign Convention:</span>
            <span className="font-mono text-blue-700 font-semibold">I &gt; 0 Disch</span>
          </div>
        </div>
      </aside>
    </>
  );
};
