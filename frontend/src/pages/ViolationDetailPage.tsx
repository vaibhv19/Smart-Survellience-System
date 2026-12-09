import { useCallback, useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  AlertCircle,
  ArrowLeft,
  Check,
  Clock,
  Film,
  History,
  Image as ImageIcon,
  Loader2,
  Search,
  X,
} from 'lucide-react';
import { ApiClientError, apiClient, buildMediaUrl } from '../api/client';
import { StatusBadge } from '../components/StatusBadge';
import { useAlerts } from '../context/AlertsContext';
import type { ReviewRequest, ViolationDetail } from '../types';
import { SEVERITY_CLASSES, formatRuleLabel, formatUtcTimestamp } from '../utils/status';

type MediaTab = 'clip' | 'keyframe';

export function ViolationDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { clipReadyMap } = useAlerts();

  const [detail, setDetail] = useState<ViolationDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [activeTab, setActiveTab] = useState<MediaTab>('clip');
  const [notes, setNotes] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [reviewError, setReviewError] = useState<string | null>(null);

  const loadDetail = useCallback(async () => {
    if (!id) return;
    setError(null);
    try {
      const resp = await apiClient.getViolationDetail(id);
      setDetail(resp);
      setActiveTab(resp.evidence?.clip_status === 'READY' && resp.evidence.clip_url ? 'clip' : 'keyframe');
    } catch (err) {
      setError(err instanceof ApiClientError ? err.message : 'Failed to load violation detail.');
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    setLoading(true);
    void loadDetail();
  }, [loadDetail]);

  // Auto-switch from PENDING clip processing banner once WebSocket announces CLIP_READY
  const liveClipEvent = id ? clipReadyMap[id] : undefined;
  useEffect(() => {
    if (!liveClipEvent || !detail) return;
    if (detail.evidence?.clip_status !== 'READY') {
      setDetail((prev) =>
        prev && prev.evidence
          ? {
              ...prev,
              evidence: {
                ...prev.evidence,
                clip_status: liveClipEvent.clip_status,
                clip_url: liveClipEvent.clip_url,
                duration_seconds: liveClipEvent.duration_seconds,
              },
            }
          : prev,
      );
      setActiveTab('clip');
    }
  }, [liveClipEvent, detail]);

  const handleReviewSubmit = async (targetStatus: ReviewRequest['review_status']) => {
    if (!detail) return;
    const trimmed = notes.trim();
    if (!trimmed) {
      setReviewError('Review notes are required before submitting a decision.');
      return;
    }

    setReviewError(null);
    setSubmitting(true);
    try {
      const updated = await apiClient.reviewViolation(detail.violation_id, {
        review_status: targetStatus,
        review_notes: trimmed,
      });
      setDetail(updated);
      setNotes('');
    } catch (err) {
      setReviewError(
        err instanceof ApiClientError ? err.message : 'Failed to record review decision.',
      );
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="space-y-4">
        <div className="h-8 w-56 animate-pulse rounded bg-slate-800" />
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="lg:col-span-7 h-96 animate-pulse rounded-xl bg-[#0F141E]" />
          <div className="lg:col-span-5 h-96 animate-pulse rounded-xl bg-[#0F141E]" />
        </div>
      </div>
    );
  }

  if (error || !detail) {
    return (
      <div className="space-y-4">
        <Link
          to="/violations"
          className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-400 hover:text-slate-200"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Back to Potential Violations
        </Link>
        <div
          role="alert"
          className="flex items-center justify-between rounded-xl border border-red-500/40 bg-red-500/10 p-4 text-xs text-red-200"
        >
          <div className="flex items-center gap-2">
            <AlertCircle className="h-4 w-4 text-red-400" />
            <span>{error || 'Incident record not found.'}</span>
          </div>
          <button
            type="button"
            onClick={() => void loadDetail()}
            className="rounded border border-red-400/40 px-2.5 py-1 text-[11px] font-medium hover:bg-red-500/20"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  const clipStatus = detail.evidence?.clip_status ?? 'PENDING';
  const clipUrl = detail.evidence?.clip_url;
  const keyframeUrl = detail.evidence?.keyframe_url;
  const isFinalized = detail.review_status === 'CONFIRMED' || detail.review_status === 'DISMISSED';

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <Link
            to="/violations"
            className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-400 transition hover:text-slate-200"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Back to Violations
          </Link>
          <div className="mt-2 flex flex-wrap items-center gap-3">
            <h1 className="text-lg font-semibold text-slate-100">
              {formatRuleLabel(detail.rule_type)}
            </h1>
            <StatusBadge status={detail.review_status} />
            <span
              className={`rounded border px-2 py-0.5 font-mono text-[11px] ${SEVERITY_CLASSES[detail.severity]}`}
            >
              {detail.severity}
            </span>
          </div>
          <p className="mt-1 font-mono text-xs text-slate-500">
            Potential Rule Violation · Flagged for human review · ID: {detail.violation_id}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Left: Evidence Media Viewer */}
        <section className="lg:col-span-7 space-y-4">
          <div className="rounded-xl border border-slate-800/90 bg-[#0F141E] p-4">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800/80 pb-3">
              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  onClick={() => setActiveTab('clip')}
                  className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition ${
                    activeTab === 'clip'
                      ? 'bg-slate-800 text-slate-100 ring-1 ring-slate-700'
                      : 'text-slate-400 hover:text-slate-200'
                  }`}
                >
                  <Film className="h-3.5 w-3.5" />
                  Evidence Video Clip
                </button>
                <button
                  type="button"
                  onClick={() => setActiveTab('keyframe')}
                  className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition ${
                    activeTab === 'keyframe'
                      ? 'bg-slate-800 text-slate-100 ring-1 ring-slate-700'
                      : 'text-slate-400 hover:text-slate-200'
                  }`}
                >
                  <ImageIcon className="h-3.5 w-3.5" />
                  Annotated Keyframe
                </button>
              </div>
              {detail.evidence?.duration_seconds && (
                <span className="font-mono text-[11px] text-slate-400">
                  Duration: {detail.evidence.duration_seconds.toFixed(1)}s
                </span>
              )}
            </div>

            {clipStatus === 'PENDING' && (
              <div
                role="status"
                className="mt-3 flex items-center gap-2.5 rounded-lg border border-amber-500/35 bg-amber-500/10 px-3.5 py-2.5 text-xs text-amber-200"
              >
                <Clock className="h-4 w-4 shrink-0 animate-pulse text-amber-400" />
                <span>
                  Clip processing — displaying annotated keyframe. The H.264 clip will attach
                  automatically when ready.
                </span>
              </div>
            )}

            {clipStatus === 'FAILED' && (
              <div
                role="status"
                className="mt-3 flex items-center gap-2.5 rounded-lg border border-rose-500/35 bg-rose-500/10 px-3.5 py-2.5 text-xs text-rose-200"
              >
                <AlertCircle className="h-4 w-4 shrink-0 text-rose-400" />
                <span>Video clip encoding failed — annotated keyframe preserved below.</span>
              </div>
            )}

            <div className="mt-4 overflow-hidden rounded-lg border border-slate-800 bg-[#080B11]">
              {activeTab === 'clip' && clipStatus === 'READY' && clipUrl ? (
                <video
                  key={clipUrl}
                  controls
                  preload="metadata"
                  src={buildMediaUrl(clipUrl)}
                  className="aspect-video w-full bg-black"
                >
                  Your browser does not support HTML5 MP4 video playback.
                </video>
              ) : keyframeUrl ? (
                <img
                  src={buildMediaUrl(keyframeUrl)}
                  alt={`Annotated keyframe for ${detail.violation_id}`}
                  className="aspect-video w-full object-contain bg-black"
                />
              ) : (
                <div className="flex aspect-video items-center justify-center text-xs text-slate-500">
                  No evidence image available.
                </div>
              )}
            </div>
          </div>
        </section>

        {/* Right: Telemetry, Human Review Decision, and Audit Log */}
        <section className="lg:col-span-5 space-y-5">
          {/* Telemetry */}
          <div className="rounded-xl border border-slate-800/90 bg-[#0F141E] p-5">
            <h2 className="text-sm font-semibold text-slate-100">Incident Telemetry</h2>
            <dl className="mt-3.5 grid grid-cols-2 gap-3 text-xs">
              <div className="rounded-lg border border-slate-800/80 bg-[#141B29]/70 p-2.5">
                <dt className="text-[11px] text-slate-400">Camera</dt>
                <dd className="mt-0.5 font-medium text-slate-100">{detail.camera_name}</dd>
                <dd className="font-mono text-[10px] text-slate-500">{detail.camera_id}</dd>
              </div>
              <div className="rounded-lg border border-slate-800/80 bg-[#141B29]/70 p-2.5">
                <dt className="text-[11px] text-slate-400">Rule ID</dt>
                <dd className="mt-0.5 font-mono text-slate-100">{detail.rule_id}</dd>
                <dd className="text-[10px] text-slate-500">{formatRuleLabel(detail.rule_type)}</dd>
              </div>
              <div className="rounded-lg border border-slate-800/80 bg-[#141B29]/70 p-2.5">
                <dt className="text-[11px] text-slate-400">Detection Confidence</dt>
                <dd className="mt-0.5 font-mono text-sm font-semibold text-slate-100 tabular-nums">
                  {(detail.confidence_score * 100).toFixed(1)}%
                </dd>
              </div>
              <div className="rounded-lg border border-slate-800/80 bg-[#141B29]/70 p-2.5">
                <dt className="text-[11px] text-slate-400">Ephemeral Track ID</dt>
                <dd className="mt-0.5 font-mono text-sm font-semibold text-slate-100 tabular-nums">
                  #{detail.primary_track_id}
                </dd>
              </div>
              <div className="rounded-lg border border-slate-800/80 bg-[#141B29]/70 p-2.5">
                <dt className="text-[11px] text-slate-400">Dwell Time</dt>
                <dd className="mt-0.5 font-mono text-sm font-semibold text-slate-100 tabular-nums">
                  {detail.behavior_metadata.dwell_time_seconds.toFixed(2)}s
                </dd>
              </div>
              <div className="rounded-lg border border-slate-800/80 bg-[#141B29]/70 p-2.5">
                <dt className="text-[11px] text-slate-400">Video Trigger PTS</dt>
                <dd className="mt-0.5 font-mono text-sm font-semibold text-slate-100 tabular-nums">
                  {detail.trigger_pts_ms.toFixed(0)} ms
                </dd>
              </div>
            </dl>
            {detail.behavior_metadata.notes && (
              <p className="mt-3 rounded-lg border border-slate-800/60 bg-[#0B1018] px-3 py-2 text-xs text-slate-300">
                {detail.behavior_metadata.notes}
              </p>
            )}
          </div>

          {/* Human Review Triage */}
          <div className="rounded-xl border border-slate-800/90 bg-[#0F141E] p-5">
            <h2 className="text-sm font-semibold text-slate-100">Human Review Decision</h2>
            <p className="mt-0.5 text-xs text-slate-400">
              Review the evidence and document a verification note for the immutable audit log.
            </p>

            {reviewError && (
              <div
                role="alert"
                className="mt-3 flex items-center gap-2 rounded-lg border border-red-500/40 bg-red-500/10 px-3 py-2 text-xs text-red-200"
              >
                <AlertCircle className="h-4 w-4 shrink-0 text-red-400" />
                <span>{reviewError}</span>
              </div>
            )}

            {isFinalized ? (
              <div className="mt-4 rounded-lg border border-slate-800 bg-[#141B29] px-3.5 py-3 text-xs text-slate-300">
                Status finalized as <span className="font-semibold">{detail.review_status}</span>.
                Further transitions are disabled to preserve audit integrity.
              </div>
            ) : (
              <div className="mt-4 space-y-3">
                <div>
                  <label htmlFor="review-notes" className="block text-xs font-medium text-slate-300">
                    Review Notes <span className="text-red-400">*</span>
                  </label>
                  <textarea
                    id="review-notes"
                    rows={3}
                    value={notes}
                    onChange={(e) => setNotes(e.target.value)}
                    disabled={submitting}
                    placeholder="Document what the footage shows (required)..."
                    className="mt-1.5 w-full rounded-lg border border-slate-800 bg-[#0A0E16] px-3 py-2 text-xs text-slate-100 placeholder-slate-500 outline-none transition focus:border-sky-500/60 focus:ring-2 focus:ring-sky-500/20 disabled:opacity-60"
                  />
                </div>

                <div className="grid grid-cols-1 gap-2 sm:grid-cols-3">
                  <button
                    type="button"
                    disabled={submitting}
                    onClick={() => void handleReviewSubmit('CONFIRMED')}
                    className="inline-flex items-center justify-center gap-1.5 rounded-lg border border-red-500/45 bg-red-500/15 px-3 py-2 text-xs font-semibold text-red-200 transition hover:bg-red-500/25 disabled:opacity-50"
                  >
                    {submitting ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Check className="h-3.5 w-3.5" />}
                    Confirm
                  </button>
                  <button
                    type="button"
                    disabled={submitting}
                    onClick={() => void handleReviewSubmit('DISMISSED')}
                    className="inline-flex items-center justify-center gap-1.5 rounded-lg border border-emerald-500/45 bg-emerald-500/15 px-3 py-2 text-xs font-semibold text-emerald-200 transition hover:bg-emerald-500/25 disabled:opacity-50"
                  >
                    {submitting ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <X className="h-3.5 w-3.5" />}
                    Dismiss
                  </button>
                  <button
                    type="button"
                    disabled={submitting}
                    onClick={() => void handleReviewSubmit('UNDER_INVESTIGATION')}
                    className="inline-flex items-center justify-center gap-1.5 rounded-lg border border-sky-500/45 bg-sky-500/15 px-3 py-2 text-xs font-semibold text-sky-200 transition hover:bg-sky-500/25 disabled:opacity-50"
                  >
                    {submitting ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Search className="h-3.5 w-3.5" />}
                    Investigate
                  </button>
                </div>
              </div>
            )}
          </div>

          {/* Audit History */}
          <div className="rounded-xl border border-slate-800/90 bg-[#0F141E] p-5">
            <div className="flex items-center gap-2">
              <History className="h-4 w-4 text-slate-400" />
              <h2 className="text-sm font-semibold text-slate-100">Immutable Audit History</h2>
            </div>

            {detail.audit_history.length === 0 ? (
              <p className="mt-3 text-xs text-slate-500">
                No human review actions recorded yet.
              </p>
            ) : (
              <ul className="mt-3 space-y-2.5">
                {detail.audit_history.map((entry) => (
                  <li
                    key={entry.log_id}
                    className="rounded-lg border border-slate-800/80 bg-[#141B29]/70 p-3 text-xs"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <span className="font-mono font-medium text-slate-200">
                        {entry.previous_status} → {entry.new_status}
                      </span>
                      <span className="font-mono text-[10px] text-slate-500">
                        {formatUtcTimestamp(entry.action_timestamp)}
                      </span>
                    </div>
                    <p className="mt-1.5 text-slate-300">{entry.review_notes}</p>
                    <p className="mt-1 text-[11px] text-slate-500">
                      Reviewer: {entry.reviewer_username || entry.user_id}
                    </p>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </section>
      </div>
    </div>
  );
}
