import React, { useEffect, useState } from 'react';
import { Layout } from './components/layout/Layout';
import { PageId } from './components/layout/Sidebar';
import { api } from './api/client';
import { ScenarioItem, AuthUser } from './types';

import { LoginPage } from './pages/LoginPage';
import { DashboardPage } from './pages/DashboardPage';
import { BatteryHealthPage } from './pages/BatteryHealthPage';
import { DegradationAnalysisPage } from './pages/DegradationAnalysisPage';
import { ThermalOperatingPage } from './pages/ThermalOperatingPage';
import { AlertsSafetyPage } from './pages/AlertsSafetyPage';
import { HistoricalAnalyticsPage } from './pages/HistoricalAnalyticsPage';
import { ReportsPage } from './pages/ReportsPage';
import { ImportPage } from './pages/ImportPage';
import { SettingsModelPage } from './pages/SettingsModelPage';

export function App() {
  const [user, setUser] = useState<AuthUser | null>(() => {
    try {
      const saved = localStorage.getItem('ev_batsafe_user');
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });

  const [activePage, setActivePage] = useState<PageId>('dashboard');
  const [scenarios, setScenarios] = useState<ScenarioItem[]>([]);
  const [activeScenarioId, setActiveScenarioId] = useState<string>('normal_aging');
  const [isLoadingScenario, setIsLoadingScenario] = useState(false);

  useEffect(() => {
    if (user) {
      loadScenarios();
    }
  }, [user]);

  const loadScenarios = async () => {
    try {
      const res = await api.getScenarios();
      setScenarios(res.data);
    } catch (err) {
      console.error('Failed to load scenarios', err);
    }
  };

  const handleSelectScenario = async (scenarioId: string) => {
    try {
      setIsLoadingScenario(true);
      await api.switchScenario(scenarioId);
      setActiveScenarioId(scenarioId);
    } catch (err) {
      console.error('Failed to switch scenario', err);
    } finally {
      setIsLoadingScenario(false);
    }
  };

  const renderPage = () => {
    switch (activePage) {
      case 'dashboard':
        return <DashboardPage scenarioId={activeScenarioId} onNavigate={setActivePage} />;
      case 'health':
        return <BatteryHealthPage scenarioId={activeScenarioId} />;
      case 'degradation':
        return <DegradationAnalysisPage scenarioId={activeScenarioId} />;
      case 'thermal':
        return <ThermalOperatingPage scenarioId={activeScenarioId} />;
      case 'alerts':
        return <AlertsSafetyPage scenarioId={activeScenarioId} />;
      case 'analytics':
        return <HistoricalAnalyticsPage scenarioId={activeScenarioId} />;
      case 'reports':
        return <ReportsPage scenarioId={activeScenarioId} />;
      case 'import':
        return (
          <ImportPage
            onImportComplete={(scenarioId) => {
              setActiveScenarioId(scenarioId || 'imported_custom');
              loadScenarios();
            }}
          />
        );
      case 'settings':
        return <SettingsModelPage />;
      default:
        return <DashboardPage scenarioId={activeScenarioId} onNavigate={setActivePage} />;
    }
  };

  const handleLogout = () => {
    try {
      localStorage.removeItem('ev_batsafe_user');
    } catch {
      // ignore
    }
    setUser(null);
  };

  if (!user) {
    return <LoginPage onLogin={(loggedUser) => setUser(loggedUser)} />;
  }

  return (
    <Layout
      activePage={activePage}
      onNavigate={setActivePage}
      scenarios={scenarios}
      activeScenarioId={activeScenarioId}
      onSelectScenario={handleSelectScenario}
      isLoading={isLoadingScenario}
      user={user}
      onLogout={handleLogout}
    >
      {renderPage()}
    </Layout>
  );
}

export default App;
