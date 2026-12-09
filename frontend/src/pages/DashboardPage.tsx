import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  ArrowRight,
  Camera,
  CheckCircle2,
  Clock,
  RefreshCw,
  Search,
  ShieldAlert,
  XCircle,
} from 'lucide-react';
import { ApiClientError, apiClient, buildMediaUrl } from '../api/client';
import { StatusBadge } from '../components/StatusBadge';
import { useAlerts } from '../context/AlertsContext';
import type { StatisticsOverview } from '../types';
import { CLIP_STATUS_LABELS, SEVERITY_CLASSES, formatRuleLabel, formatUtcTimestamp } from '../utils/status';

export function DashboardPage() {
  const { connectionState, liveFeed, alertVersion, refreshPendingFeed } = useAlerts();
  const [stats, setStats] = useState<StatisticsOverview | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const loadStats = useCallback(async () => {
    setError(null);
    try {
      const overview = await apiClient.getStatisticsOverview();
      setStats(overview);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : 'Failed to load dashboard overview.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadStats();
  }, [loadStats, alertVersion]);

  const handleManualRefresh = async () => {
    setLoading(true);
    await Promise.all([loadStats(), refreshPendingFeed()]);
  };

  const kpiCards = [
    {
      label: 'Total Flagged Incidents',
      value: stats?.total_violations_recorded ?? 0,
      accent: 'border-slate-700/80 text-slate-100',
      icon: ShieldAlert,
      iconColor: 'text-slate-300',
      note: 'Cumulative recorded events',
    },
    {
      label: 'Pending Review',
      value: stats?.pending_review_count ?? 0,
      accent: 'border-amber-500/35 text-amber-300',
      icon: Clock,
      iconColor: 'text-amber-400',
      note: 'Awaiting human triage',
    },
    {
      label: 'Confirmed',
      value: stats?.confirmed_count ?? 0,
      accent: 'border-red-500/35 text-red-300',
      icon: XCircle,
      iconColor: 'text-red-400',
      note: 'Verified potential breaches',
    },
    {
      label: 'Dismissed',
      value: stats?.dismissed_count ?? 0,
      accent: 'border-emerald-500/35 text-emerald-300',
      icon: CheckCircle2,
      iconColor: 'text-emerald-400',
      note: 'Cleared false alarms',
    },
  ];

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-slate-100">
            Operations Overview & Live Alert Feed
          </h1>
          <p className="mt-0.5 text-xs text-slate-400">
            Events shown below are Potential Rule Violations flagged for human review.
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          <button
            type="button"
            onClick={() => void handleManualRefresh()}
            className="inline-flex items-center gap-1.5 rounded-lg border border-slate-800 bg-[#0F141E] px-3 py-1.5 text-xs font-medium text-slate-300 transition hover:border-slate-700 hover:bg-slate-800/80"
          >
            <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
            Refresh
          </button>
          <Link
            to="/violations"
            className="inline-flex items-center gap-1.5 rounded-lg bg-sky-500/15 px-3 py-1.5 text-xs font-medium text-sky-300 ring-1 ring-sky-500/35 transition hover:bg-sky-500/25"
          >
            Open Full Queue
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>
      </div>

      {error && (
        <div
          role="alert"
          className="flex items-center justify-between rounded-xl border border-red-500/40 bg-red-500/10 px-4 py-3 text-xs text-red-200"
        >
          <div className="flex items-center gap-2">
            <AlertCircle className="h-4 w-4 text-red-400" />
            <span>{error}</span>
          </div>
          <button
            type="button"
            onClick={() => void loadStats()}
            className="rounded border border-red-400/40 px-2.5 py-1 text-[11px] font-medium hover:bg-red-500/20"
          >
            Retry
          </button>
        </div>
      )}

      {/* KPI Strip */}
      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4" aria-label="KPI Summary">
        {kpiCards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.label}
              className={`rounded-xl border bg-[#0F141E] p-4 shadow-sm ${card.accent}`}
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-slate-400">{card.label}</span>
                <Icon className={`h-4 w-4 ${card.iconColor}`} />
              </div>
              {loading && !stats ? (
                <div className="mt-3 h-8 w-16 animate-pulse rounded bg-slate-800" />
              ) : (
                <div className="mt-2 font-mono text-3xl font-semibold tabular-nums">
                  {card.value}
                </div>
              )}
              <p className="mt-1.5 text-[11px] text-slate-500">{card.note}</p>
            </div>
          );
        })}
      </section>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Live Alert Feed */}
        <section className="lg:col-span-8 rounded-xl border border-slate-800/90 bg-[#0F141E] p-5">
          <div className="flex items-center justify-between border-b border-slate-800/80 pb-3.5">
            <div>
              <h2 className="text-sm font-semibold text-slate-100">
                Live Potential Violations Feed
              </h2>
              <p className="mt-0.5 text-[11px] text-slate-400">
                Streams via <code className="font-mono text-slate-300">/ws/alerts</code> · status{' '}
                <span className="text-slate-200">{connectionState}</span>
              </p>
            </div>
            <span className="rounded-md border border-sky-500/30 bg-sky-500/10 px-2 py-0.5 font-mono text-[11px] text-sky-300">
              Under Investigation: {stats?.under_investigation_count ?? 0}
            </span>
          </div>

          {loading && liveFeed.length === 0 ? (
            <div className="mt-4 space-y-3">
              {[0, 1, 2].map((idx) => (
                <div key={idx} className="h-20 animate-pulse rounded-lg bg-[#141B29]" />
              ))}
            </div>
          ) : liveFeed.length === 0 ? (
            <div className="mt-6 flex flex-col items-center justify-center rounded-lg border border-dashed border-slate-800 bg-[#0B1018] py-12 text-center">
              <Search className="h-6 w-6 text-slate-500" />
              <p className="mt-2.5 text-sm font-medium text-slate-300">
                No active pending alerts
              </p>
              <p className="mt-1 max-w-sm text-xs text-slate-500">
                Incoming events from the surveillance pipeline will appear here immediately as they
                are flagged for review.
              </p>
            </div>
          ) : (
            <ul className="mt-4 space-y-3">
              {liveFeed.map((item) => {
                const clipMeta = CLIP_STATUS_LABELS[item.clip_status] ?? CLIP_STATUS_LABELS.PENDING;
                const sevCls = SEVERITY_CLASSES[item.severity] ?? SEVERITY_CLASSES.LOW;
                return (
                  <li
                    key={item.violation_id}
                    className="flex flex-col gap-3 rounded-lg border border-slate-800/90 bg-[#141B29]/75 p-3.5 transition hover:border-slate-700 sm:flex-row sm:items-center sm:justify-between"
                  >
                    <div className="flex items-center gap-3.5">
                      <img
                        src={buildMediaUrl(item.keyframe_url)}
                        alt={`Keyframe preview for ${item.violation_id}`}
                        className="h-14 w-24 shrink-0 rounded-md border border-slate-800 bg-slate-950 object-cover"
                      />
                      <div className="min-w-0">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="text-sm font-medium text-slate-100">
                            {formatRuleLabel(item.rule_type)}
                          </span>
                          <span className={`rounded border px-1.5 py-0.5 font-mono text-[10px] ${sevCls}`}>
                            {item.severity}
                          </span>
                          <StatusBadge status={item.review_status} compact />
                        </div>
                        <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-slate-400">
                          <span className="inline-flex items-center gap-1">
                            <Camera className="h-3 w-3 text-slate-500" />
                            {item.camera_name}
                          </span>
                          <span className="font-mono text-[11px] text-slate-500">
                            {formatUtcTimestamp(item.trigger_timestamp)}
                          </span>
                        </div>
                      </div>
                    </div>

                    <div className="flex items-center justify-between gap-2.5 sm:justify-end">
                      <span
                        className={`rounded border px-2 py-0.5 text-[11px] font-medium ${clipMeta.className}`}
                      >
                        {clipMeta.label}
                      </span>
                      <Link
                        to={`/violations/${encodeURIComponent(item.violation_id)}`}
                        className="inline-flex items-center gap-1 rounded-md border border-slate-700 bg-slate-800/80 px-2.5 py-1.5 text-xs font-medium text-slate-200 transition hover:border-sky-500/50 hover:text-sky-200"
                      >
                        Inspect
                        <ArrowRight className="h-3 w-3" />
                      </Link>
                    </div>
                  </li>
                );
              })}
            </ul>
          )}
        </section>

        {/* Breakdown Sidebar */}
        <section className="lg:col-span-4 space-y-4">
          <div className="rounded-xl border border-slate-800/90 bg-[#0F141E] p-5">
            <h2 className="text-sm font-semibold text-slate-100">By Rule Category</h2>
            {!stats || Object.keys(stats.violations_by_rule_type).length === 0 ? (
              <p className="mt-3 text-xs text-slate-500">No rule activity recorded yet.</p>
            ) : (
              <div className="mt-3 space-y-2.5">
                {Object.entries(stats.violations_by_rule_type).map(([rule, count]) => (
                  <div
                    key={rule}
                    className="flex items-center justify-between rounded-lg border border-slate-800/70 bg-[#141B29]/70 px-3 py-2 text-xs"
                  >
                    <span className="text-slate-300">{formatRuleLabel(rule)}</span>
                    <span className="font-mono font-semibold text-slate-100 tabular-nums">{count}</span>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="rounded-xl border border-slate-800/90 bg-[#0F141E] p-5">
            <h2 className="text-sm font-semibold text-slate-100">By Camera Source</h2>
            {!stats || Object.keys(stats.violations_by_camera).length === 0 ? (
              <p className="mt-3 text-xs text-slate-500">No camera incidents recorded yet.</p>
            ) : (
              <div className="mt-3 space-y-2.5">
                {Object.entries(stats.violations_by_camera).map(([camId, count]) => (
                  <div
                    key={camId}
                    className="flex items-center justify-between rounded-lg border border-slate-800/70 bg-[#141B29]/70 px-3 py-2 text-xs"
                  >
                    <span className="font-mono text-slate-300">{camId}</span>
                    <span className="font-mono font-semibold text-slate-100 tabular-nums">{count}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </section>
      </div>
    </div>
  );
}
