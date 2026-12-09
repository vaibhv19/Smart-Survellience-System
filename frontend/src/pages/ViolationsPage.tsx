import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  ChevronLeft,
  ChevronRight,
  Filter,
  RotateCcw,
  SearchX,
} from 'lucide-react';
import { ApiClientError, apiClient, buildMediaUrl } from '../api/client';
import { StatusBadge } from '../components/StatusBadge';
import type {
  CameraOut,
  ReviewStatus,
  RuleType,
  ViolationFilters,
  ViolationListResponse,
} from '../types';
import { DEFAULT_VIOLATION_FILTERS, computeTotalPages } from '../utils/filters';
import { CLIP_STATUS_LABELS, SEVERITY_CLASSES, formatRuleLabel, formatUtcTimestamp } from '../utils/status';

export function ViolationsPage() {
  const [filters, setFilters] = useState<ViolationFilters>(DEFAULT_VIOLATION_FILTERS);
  const [cameras, setCameras] = useState<CameraOut[]>([]);
  const [data, setData] = useState<ViolationListResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    apiClient
      .listCameras()
      .then((list) => {
        if (!cancelled) setCameras(list);
      })
      .catch(() => {
        // Camera filter still functions with ALL if unavailable
      });
    return () => {
      cancelled = true;
    };
  }, []);

  const fetchViolations = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const resp = await apiClient.listViolations(filters);
      setData(resp);
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : 'Failed to load violations.');
    } finally {
      setLoading(false);
    }
  }, [filters]);

  useEffect(() => {
    void fetchViolations();
  }, [fetchViolations]);

  const updateFilter = <K extends keyof ViolationFilters>(key: K, value: ViolationFilters[K]) => {
    setFilters((prev) => ({
      ...prev,
      [key]: value,
      page: key === 'page' ? (value as number) : 1,
    }));
  };

  const totalCount = data?.total_count ?? 0;
  const totalPages = computeTotalPages(totalCount, filters.limit);

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-semibold tracking-tight text-slate-100">
            Potential Violations Queue
          </h1>
          <p className="mt-0.5 text-xs text-slate-400">
            Filterable log of incidents flagged for human verification ({totalCount} matching).
          </p>
        </div>
      </div>

      {/* Filters */}
      <section
        aria-label="Filter Violations"
        className="flex flex-wrap items-end gap-3 rounded-xl border border-slate-800/90 bg-[#0F141E] p-4"
      >
        <div className="flex items-center gap-1.5 self-center text-xs font-medium text-slate-400 mr-1">
          <Filter className="h-3.5 w-3.5 text-sky-400" />
          Filters
        </div>

        <div className="min-w-[170px] flex-1 sm:flex-none">
          <label htmlFor="filter-rule" className="block text-[11px] font-medium text-slate-400">
            Rule Type
          </label>
          <select
            id="filter-rule"
            value={filters.rule_type}
            onChange={(e) => updateFilter('rule_type', e.target.value as RuleType | 'ALL')}
            className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0A0E16] px-3 py-1.5 text-xs text-slate-200 outline-none focus:border-sky-500/60"
          >
            <option value="ALL">All Rules</option>
            <option value="RESTRICTED_AREA">Restricted Area</option>
            <option value="NO_PARKING">No Parking</option>
            <option value="HELMET_VIOLATION">Helmet Violation</option>
          </select>
        </div>

        <div className="min-w-[180px] flex-1 sm:flex-none">
          <label htmlFor="filter-status" className="block text-[11px] font-medium text-slate-400">
            Review Status
          </label>
          <select
            id="filter-status"
            value={filters.review_status}
            onChange={(e) => updateFilter('review_status', e.target.value as ReviewStatus | 'ALL')}
            className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0A0E16] px-3 py-1.5 text-xs text-slate-200 outline-none focus:border-sky-500/60"
          >
            <option value="ALL">All Statuses</option>
            <option value="PENDING_REVIEW">Pending Review</option>
            <option value="UNDER_INVESTIGATION">Under Investigation</option>
            <option value="CONFIRMED">Confirmed</option>
            <option value="DISMISSED">Dismissed</option>
          </select>
        </div>

        <div className="min-w-[200px] flex-1 sm:flex-none">
          <label htmlFor="filter-camera" className="block text-[11px] font-medium text-slate-400">
            Camera
          </label>
          <select
            id="filter-camera"
            value={filters.camera_id}
            onChange={(e) => updateFilter('camera_id', e.target.value)}
            className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0A0E16] px-3 py-1.5 text-xs text-slate-200 outline-none focus:border-sky-500/60"
          >
            <option value="ALL">All Cameras</option>
            {cameras.map((cam) => (
              <option key={cam.camera_id} value={cam.camera_id}>
                {cam.display_name} ({cam.camera_id})
              </option>
            ))}
          </select>
        </div>

        <div className="w-28">
          <label htmlFor="filter-limit" className="block text-[11px] font-medium text-slate-400">
            Per Page
          </label>
          <select
            id="filter-limit"
            value={filters.limit}
            onChange={(e) => updateFilter('limit', Number(e.target.value))}
            className="mt-1 w-full rounded-lg border border-slate-800 bg-[#0A0E16] px-3 py-1.5 text-xs text-slate-200 outline-none focus:border-sky-500/60"
          >
            <option value={10}>10</option>
            <option value={20}>20</option>
            <option value={50}>50</option>
          </select>
        </div>

        <button
          type="button"
          onClick={() => setFilters(DEFAULT_VIOLATION_FILTERS)}
          className="inline-flex items-center gap-1.5 rounded-lg border border-slate-800 bg-[#141B29] px-3 py-1.5 text-xs text-slate-300 transition hover:border-slate-700 hover:text-white"
        >
          <RotateCcw className="h-3.5 w-3.5" />
          Reset
        </button>
      </section>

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
            onClick={() => void fetchViolations()}
            className="rounded border border-red-400/40 px-2.5 py-1 text-[11px] font-medium hover:bg-red-500/20"
          >
            Retry
          </button>
        </div>
      )}

      {/* Table */}
      <div className="overflow-hidden rounded-xl border border-slate-800/90 bg-[#0F141E]">
        {loading ? (
          <div className="divide-y divide-slate-800/60 p-4 space-y-3">
            {[0, 1, 2, 3].map((rowIdx) => (
              <div key={rowIdx} className="h-14 animate-pulse rounded-lg bg-[#141B29]" />
            ))}
          </div>
        ) : !data || data.items.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-16 px-4 text-center">
            <SearchX className="h-7 w-7 text-slate-500" />
            <p className="mt-3 text-sm font-medium text-slate-300">
              No potential violations match the selected filters
            </p>
            <p className="mt-1 text-xs text-slate-500">
              Adjust filters above or start the pipeline to process recorded footage.
            </p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-slate-800/80 text-left text-xs">
              <thead className="bg-[#121824] text-[11px] uppercase tracking-wider text-slate-400">
                <tr>
                  <th className="px-4 py-3 font-medium">Keyframe</th>
                  <th className="px-4 py-3 font-medium">Incident ID</th>
                  <th className="px-4 py-3 font-medium">Camera</th>
                  <th className="px-4 py-3 font-medium">Rule & Severity</th>
                  <th className="px-4 py-3 font-medium">Confidence</th>
                  <th className="px-4 py-3 font-medium">Timestamp</th>
                  <th className="px-4 py-3 font-medium">Status</th>
                  <th className="px-4 py-3 font-medium text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {data.items.map((item) => {
                  const sevCls = SEVERITY_CLASSES[item.severity] ?? SEVERITY_CLASSES.LOW;
                  const clipMeta = CLIP_STATUS_LABELS[item.clip_status] ?? CLIP_STATUS_LABELS.PENDING;
                  return (
                    <tr key={item.violation_id} className="transition hover:bg-[#141B29]/70">
                      <td className="px-4 py-3">
                        <Link to={`/violations/${encodeURIComponent(item.violation_id)}`}>
                          <img
                            src={buildMediaUrl(item.keyframe_url)}
                            alt={`Keyframe ${item.violation_id}`}
                            className="h-12 w-20 rounded border border-slate-800 bg-slate-950 object-cover"
                          />
                        </Link>
                      </td>
                      <td className="px-4 py-3 font-mono text-[11px] text-slate-300">
                        <span title={item.violation_id}>
                          {item.violation_id.length > 20
                            ? `${item.violation_id.slice(0, 18)}…`
                            : item.violation_id}
                        </span>
                      </td>
                      <td className="px-4 py-3 text-slate-200">{item.camera_name}</td>
                      <td className="px-4 py-3">
                        <div className="flex flex-col items-start gap-1">
                          <span className="font-medium text-slate-200">
                            {formatRuleLabel(item.rule_type)}
                          </span>
                          <span className={`rounded border px-1.5 py-0.5 font-mono text-[10px] ${sevCls}`}>
                            {item.severity}
                          </span>
                        </div>
                      </td>
                      <td className="px-4 py-3 font-mono tabular-nums text-slate-300">
                        {(item.confidence_score * 100).toFixed(1)}%
                      </td>
                      <td className="px-4 py-3 font-mono text-[11px] text-slate-400">
                        {formatUtcTimestamp(item.trigger_timestamp)}
                      </td>
                      <td className="px-4 py-3">
                        <div className="flex flex-col items-start gap-1.5">
                          <StatusBadge status={item.review_status} compact />
                          <span
                            className={`rounded border px-1.5 py-0.5 text-[10px] ${clipMeta.className}`}
                          >
                            {clipMeta.label}
                          </span>
                        </div>
                      </td>
                      <td className="px-4 py-3 text-right">
                        <Link
                          to={`/violations/${encodeURIComponent(item.violation_id)}`}
                          className="inline-flex items-center rounded-md border border-slate-700 bg-slate-800/80 px-3 py-1.5 text-xs font-medium text-slate-200 transition hover:border-sky-500/50 hover:text-sky-200"
                        >
                          Review Evidence
                        </Link>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        {/* Pagination */}
        <div className="flex items-center justify-between border-t border-slate-800/80 bg-[#0C1018] px-4 py-3 text-xs text-slate-400">
          <span>
            Page <span className="font-mono text-slate-200">{filters.page}</span> of{' '}
            <span className="font-mono text-slate-200">{totalPages}</span> ({totalCount} total)
          </span>

          <div className="flex items-center gap-2">
            <button
              type="button"
              disabled={filters.page <= 1 || loading}
              onClick={() => updateFilter('page', filters.page - 1)}
              className="inline-flex items-center gap-1 rounded-md border border-slate-800 bg-[#141B29] px-2.5 py-1 text-xs text-slate-200 transition hover:border-slate-700 disabled:cursor-not-allowed disabled:opacity-40"
            >
              <ChevronLeft className="h-3.5 w-3.5" />
              Prev
            </button>
            <button
              type="button"
              disabled={filters.page >= totalPages || loading}
              onClick={() => updateFilter('page', filters.page + 1)}
              className="inline-flex items-center gap-1 rounded-md border border-slate-800 bg-[#141B29] px-2.5 py-1 text-xs text-slate-200 transition hover:border-slate-700 disabled:cursor-not-allowed disabled:opacity-40"
            >
              Next
              <ChevronRight className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
