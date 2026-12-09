import {
  Activity,
  AlertTriangle,
  ChevronRight,
  LogOut,
  Radio,
  ShieldCheck,
  TableProperties,
  X,
} from 'lucide-react';
import type { ReactNode } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { useAlerts } from '../context/AlertsContext';
import { useAuth } from '../context/AuthContext';
import { formatRuleLabel } from '../utils/status';

export function AppShell({ children }: { children: ReactNode }) {
  const { user, logout } = useAuth();
  const { connectionState, toasts, dismissToast } = useAlerts();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login', { replace: true });
  };

  const wsBadge =
    connectionState === 'connected'
      ? {
          text: 'WS Live',
          cls: 'border-emerald-500/35 bg-emerald-500/10 text-emerald-300',
          dot: 'bg-emerald-400 animate-pulse',
        }
      : connectionState === 'reconnecting' || connectionState === 'connecting'
        ? {
            text: 'WS Reconnecting',
            cls: 'border-amber-500/35 bg-amber-500/10 text-amber-300',
            dot: 'bg-amber-400 animate-pulse',
          }
        : {
            text: 'WS Offline',
            cls: 'border-slate-600/40 bg-slate-800/60 text-slate-400',
            dot: 'bg-slate-500',
          };

  return (
    <div className="min-h-screen flex flex-col text-slate-100">
      <header className="sticky top-0 z-30 border-b border-slate-800/80 bg-[#0B1018]/90 backdrop-blur-md">
        <div className="mx-auto flex h-14 max-w-7xl items-center justify-between px-4 sm:px-6">
          <div className="flex items-center gap-6">
            <Link to="/dashboard" className="flex items-center gap-2.5 group">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-sky-500/30 bg-sky-500/10 text-sky-300 transition group-hover:border-sky-400/50">
                <ShieldCheck className="h-4 w-4" />
              </div>
              <div className="leading-tight">
                <div className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-200">
                  Aegis Campus
                </div>
                <div className="text-[11px] text-slate-400">
                  Potential Rule Violation Console
                </div>
              </div>
            </Link>

            <nav className="flex items-center gap-1" aria-label="Primary Navigation">
              <NavLink
                to="/dashboard"
                className={({ isActive }) =>
                  `inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition ${
                    isActive
                      ? 'bg-slate-800/90 text-slate-100 ring-1 ring-slate-700/80'
                      : 'text-slate-400 hover:bg-slate-900/70 hover:text-slate-200'
                  }`
                }
              >
                <Activity className="h-3.5 w-3.5" />
                Dashboard
              </NavLink>
              <NavLink
                to="/violations"
                className={({ isActive }) =>
                  `inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition ${
                    isActive
                      ? 'bg-slate-800/90 text-slate-100 ring-1 ring-slate-700/80'
                      : 'text-slate-400 hover:bg-slate-900/70 hover:text-slate-200'
                  }`
                }
              >
                <TableProperties className="h-3.5 w-3.5" />
                Violations
              </NavLink>
            </nav>
          </div>

          <div className="flex items-center gap-3">
            <span
              className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[11px] font-medium ${wsBadge.cls}`}
            >
              <Radio className="h-3 w-3" />
              <span className={`h-1.5 w-1.5 rounded-full ${wsBadge.dot}`} />
              {wsBadge.text}
            </span>

            {user && (
              <div className="hidden sm:flex items-center gap-2 rounded-md border border-slate-800 bg-[#101622] px-2.5 py-1 text-xs">
                <span className="text-slate-300 font-medium">{user.username}</span>
                <span className="rounded bg-slate-800 px-1.5 py-0.5 font-mono text-[10px] text-slate-400">
                  {user.role}
                </span>
              </div>
            )}

            <button
              type="button"
              onClick={handleLogout}
              className="inline-flex items-center gap-1.5 rounded-md border border-slate-800 bg-[#101622] px-2.5 py-1.5 text-xs text-slate-300 transition hover:border-slate-700 hover:bg-slate-800 hover:text-white"
            >
              <LogOut className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">Sign out</span>
            </button>
          </div>
        </div>
      </header>

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6">{children}</main>

      {toasts.length > 0 && (
        <aside
          aria-live="polite"
          className="fixed bottom-4 right-4 z-50 flex w-full max-w-sm flex-col gap-2.5 px-4 sm:px-0"
        >
          {toasts.map((toast) => (
            <div
              key={toast.id}
              className="rounded-lg border border-amber-500/40 bg-[#121824]/95 p-3.5 shadow-2xl shadow-black/60 backdrop-blur"
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-start gap-2.5">
                  <div className="mt-0.5 rounded-md bg-amber-500/15 p-1.5 text-amber-300">
                    <AlertTriangle className="h-4 w-4" />
                  </div>
                  <div>
                    <p className="text-xs font-semibold text-amber-200">{toast.title}</p>
                    <p className="mt-1 text-xs text-slate-300">
                      {formatRuleLabel(toast.ruleType)} · {toast.cameraName}
                    </p>
                    <div className="mt-2 flex items-center gap-2">
                      <Link
                        to={`/violations/${encodeURIComponent(toast.violationId)}`}
                        onClick={() => dismissToast(toast.id)}
                        className="inline-flex items-center gap-1 rounded bg-amber-500/15 px-2 py-1 text-[11px] font-medium text-amber-200 transition hover:bg-amber-500/25"
                      >
                        Review Evidence
                        <ChevronRight className="h-3 w-3" />
                      </Link>
                      <span className="font-mono text-[10px] text-slate-500">
                        {toast.severity}
                      </span>
                    </div>
                  </div>
                </div>
                <button
                  type="button"
                  onClick={() => dismissToast(toast.id)}
                  className="rounded p-1 text-slate-400 transition hover:bg-slate-800 hover:text-slate-200"
                  aria-label="Dismiss notification"
                >
                  <X className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>
          ))}
        </aside>
      )}
    </div>
  );
}
