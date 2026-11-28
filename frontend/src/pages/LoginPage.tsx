import React, { useState } from 'react';
import {
  Shield,
  Lock,
  User,
  Eye,
  EyeOff,
  AlertTriangle,
  CheckCircle2,
  Cpu,
  ArrowRight,
  LineChart
} from 'lucide-react';
import { AuthUser } from '../types';

interface Props {
  onLogin: (user: AuthUser) => void;
}

const ROLES = [
  { id: 'ev_owner', name: 'EV Owner/ Driver', desc: 'Battery health & state of charge' },
  { id: 'ev_oem', name: 'EV Manufacturer', desc: 'Pack telemetry & fleet reliability' },
  { id: 'battery_mfr', name: 'Battery Manufacturer', desc: 'Cell aging & resistance growth' },
  { id: 'cpo', name: 'Charging Station Operator', desc: 'Fast charging stress & thermal monitoring' },
  { id: 'service_tech', name: 'Service Technician', desc: 'Diagnostics, safety alerts & inspection' },
  { id: 'govt_regulatory', name: 'Government Bodies (MoRTH,ARAI)', desc: 'Safety compliance & standard assessment' },
  { id: 'rd_researchers', name: 'R&D Researchers', desc: 'Degradation modelling & simulation testing' }
];

export const LoginPage: React.FC<Props> = ({ onLogin }) => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [selectedRole, setSelectedRole] = useState(ROLES[0].name);
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!username.trim()) {
      setError('Please provide a valid USERID or EMAIL.');
      return;
    }
    if (!password.trim()) {
      setError('Please enter your Password.');
      return;
    }

    setIsSubmitting(true);
    setError(null);

    setTimeout(() => {
      const user: AuthUser = {
        username: username.trim(),
        name: username.includes('@')
          ? username.split('@')[0].replace('.', ' ').replace(/\b\w/g, (c) => c.toUpperCase())
          : username.trim(),
        role: selectedRole,
        organization: selectedRole === 'Government Bodies (MoRTH,ARAI)'
          ? 'Regulatory & Certification Authority'
          : 'EV Health & Safety System',
        loggedInAt: new Date().toISOString()
      };

      if (rememberMe) {
        try {
          localStorage.setItem('ev_batsafe_user', JSON.stringify(user));
        } catch {
          // ignore storage error
        }
      }

      setIsSubmitting(false);
      onLogin(user);
    }, 300);
  };

  return (
    <div className="min-h-screen bg-slate-50 flex flex-col justify-center py-12 sm:px-6 lg:px-8 font-sans text-slate-900">
      <div className="sm:mx-auto sm:w-full sm:max-w-md">
        {/* Brand Header */}
        <div className="flex justify-center items-center gap-3 mb-2">
          <div className="w-12 h-12 rounded-xl bg-blue-600 flex items-center justify-center text-white shadow-md">
            <Shield className="w-7 h-7" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-2xl font-black tracking-tight text-slate-900">EV-BATSAFE</span>
              <span className="text-[10px] uppercase font-bold tracking-wider px-2 py-0.5 rounded bg-blue-100 text-blue-800 border border-blue-200">
                PROTOTYPE v1.0
              </span>
            </div>
            <p className="text-xs text-slate-600 font-medium">
              Electric Vehicle Battery Health, Aging & Safety Assessment
            </p>
          </div>
        </div>

        {/* Security & Boundary Notice */}
        <div className="mt-3 mx-4 sm:mx-0 p-2.5 rounded-lg bg-amber-50 border border-amber-200 text-amber-900 text-[11px] flex items-center gap-2 shadow-xs">
          <AlertTriangle className="w-4 h-4 text-amber-600 shrink-0" />
          <span>Configured Engineering References &bull; SIMULATED / LAB DATA ONLY</span>
        </div>
      </div>

      <div className="mt-6 sm:mx-auto sm:w-full sm:max-w-md px-4 sm:px-0">
        <div className="bg-white py-8 px-6 sm:px-10 shadow-lg rounded-2xl border border-slate-200">
          <div className="mb-6">
            <h2 className="text-lg font-bold text-slate-900">Engineering Workstation Login</h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Sign in to access battery degradation models, thermal monitoring, and telemetry ingestion.
            </p>
          </div>

          {error && (
            <div className="mb-4 p-3 rounded-lg bg-rose-50 border border-rose-200 text-xs text-rose-800 flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 text-rose-600 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            {/* USERID or EMAIL */}
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1" htmlFor="username">
                USERID or EMAIL
              </label>
              <div className="relative rounded-lg shadow-xs">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400">
                  <User className="w-4 h-4" />
                </div>
                <input
                  id="username"
                  type="text"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  placeholder="Enter your USERID or EMAIL"
                  className="block w-full pl-9 pr-3 py-2 text-xs border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-slate-50/50"
                  required
                />
              </div>
            </div>

            {/* Password */}
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1" htmlFor="password">
                Password
              </label>
              <div className="relative rounded-lg shadow-xs">
                <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-slate-400">
                  <Lock className="w-4 h-4" />
                </div>
                <input
                  id="password"
                  type={showPassword ? 'text' : 'password'}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter your Password"
                  className="block w-full pl-9 pr-10 py-2 text-xs border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-slate-50/50 font-mono"
                  required
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(!showPassword)}
                  className="absolute inset-y-0 right-0 pr-3 flex items-center text-slate-400 hover:text-slate-600"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>
            </div>

            {/* Active Role */}
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1" htmlFor="role-select">
                Active Role
              </label>
              <select
                id="role-select"
                value={selectedRole}
                onChange={(e) => setSelectedRole(e.target.value)}
                className="block w-full px-3 py-2 text-xs border border-slate-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white"
              >
                {ROLES.map((role) => (
                  <option key={role.id} value={role.name}>
                    {role.name} — {role.desc}
                  </option>
                ))}
              </select>
            </div>

            {/* Remember Me */}
            <div className="flex items-center justify-between pt-1">
              <label className="flex items-center gap-2 cursor-pointer text-xs text-slate-600 select-none">
                <input
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(e) => setRememberMe(e.target.checked)}
                  className="w-3.5 h-3.5 text-blue-600 border-slate-300 rounded focus:ring-blue-500"
                />
                <span>Keep session active on this device</span>
              </label>
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full mt-2 py-2.5 px-4 bg-blue-600 text-white rounded-lg text-xs font-bold hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 shadow-sm transition-all flex items-center justify-center gap-2 disabled:opacity-60"
            >
              {isSubmitting ? (
                <span>Authenticating Credentials...</span>
              ) : (
                <>
                  <span>Sign In to Platform</span>
                  <ArrowRight className="w-4 h-4" />
                </>
              )}
            </button>
          </form>
        </div>

        {/* Engineering System Pillars Footnote */}
        {/* <div className="mt-6 grid grid-cols-3 gap-2 text-center text-[10px] text-slate-500">
          <div className="bg-white/80 p-2 rounded-lg border border-slate-200 shadow-2xs">
            <Cpu className="w-3.5 h-3.5 text-blue-600 mx-auto mb-1" />
            <span className="font-semibold block text-slate-700">Non-AI Physics</span>
            Coulomb & Joule
          </div>
          <div className="bg-white/80 p-2 rounded-lg border border-slate-200 shadow-2xs">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 mx-auto mb-1" />
            <span className="font-semibold block text-slate-700">96S1P NMC Pack</span>
            100 Ah Nominal
          </div>
          <div className="bg-white/80 p-2 rounded-lg border border-slate-200 shadow-2xs">
            <LineChart className="w-3.5 h-3.5 text-blue-600 mx-auto mb-1" />
            <span className="font-semibold block text-slate-700">7 Scenarios</span>
            Deterministic Seeds
          </div>
        </div> */}
      </div>
    </div>
  );
};

export default LoginPage;
