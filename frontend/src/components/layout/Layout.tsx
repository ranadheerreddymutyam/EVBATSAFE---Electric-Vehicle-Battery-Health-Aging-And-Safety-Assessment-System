import React, { useState } from 'react';
import { Header } from './Header';
import { Sidebar, PageId } from './Sidebar';
import { ScenarioItem, AuthUser } from '../../types';
import { Menu } from 'lucide-react';

interface Props {
  activePage: PageId;
  onNavigate: (page: PageId) => void;
  scenarios: ScenarioItem[];
  activeScenarioId: string;
  onSelectScenario: (id: string) => void;
  isLoading?: boolean;
  user?: AuthUser | null;
  onLogout?: () => void;
  children: React.ReactNode;
}

export const Layout: React.FC<Props> = ({
  activePage,
  onNavigate,
  scenarios,
  activeScenarioId,
  onSelectScenario,
  isLoading,
  user,
  onLogout,
  children
}) => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <div className="min-h-screen bg-white flex flex-col font-sans text-slate-900">
      <Header
        scenarios={scenarios}
        activeScenarioId={activeScenarioId}
        onSelectScenario={onSelectScenario}
        isLoading={isLoading}
        user={user}
        onLogout={onLogout}
      />

      <div className="flex-1 flex flex-col lg:flex-row overflow-hidden">
        {/* Mobile toggle bar */}
        <div className="lg:hidden flex items-center justify-between px-4 py-2 bg-slate-50 border-b border-slate-200">
          <button
            onClick={() => setMobileMenuOpen(true)}
            className="flex items-center gap-2 px-2.5 py-1.5 text-xs font-semibold text-slate-700 bg-white border border-slate-300 rounded shadow-sm"
          >
            <Menu className="w-4 h-4" />
            <span>Open Menu</span>
          </button>
          <span className="text-xs font-bold text-slate-800 uppercase tracking-wider capitalize">
            {activePage.replace('-', ' ')}
          </span>
        </div>

        <Sidebar
          activePage={activePage}
          onNavigate={onNavigate}
          isOpenMobile={mobileMenuOpen}
          onToggleMobile={() => setMobileMenuOpen(!mobileMenuOpen)}
        />

        <main className="flex-1 p-4 sm:p-6 lg:p-8 bg-white overflow-y-auto max-w-7xl mx-auto w-full">
          {children}
        </main>
      </div>
    </div>
  );
};
