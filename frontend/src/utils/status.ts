import type { ClipStatus, ReviewStatus, RuleType, Severity } from '../types';

export interface StatusMeta {
  label: string;
  badgeClasses: string;
  dotColorClass: string;
}

export const REVIEW_STATUS_META: Record<ReviewStatus, StatusMeta> = {
  PENDING_REVIEW: {
    label: 'Pending Review',
    badgeClasses: 'bg-amber-500/15 text-amber-300 border-amber-500/40',
    dotColorClass: 'bg-amber-400',
  },
  CONFIRMED: {
    label: 'Confirmed Potential Violation',
    badgeClasses: 'bg-red-500/15 text-red-300 border-red-500/40',
    dotColorClass: 'bg-red-400',
  },
  DISMISSED: {
    label: 'Dismissed (False Alarm)',
    badgeClasses: 'bg-emerald-500/15 text-emerald-300 border-emerald-500/40',
    dotColorClass: 'bg-emerald-400',
  },
  UNDER_INVESTIGATION: {
    label: 'Under Investigation',
    badgeClasses: 'bg-sky-500/15 text-sky-300 border-sky-500/40',
    dotColorClass: 'bg-sky-400',
  },
};

export const SEVERITY_CLASSES: Record<Severity, string> = {
  HIGH: 'bg-rose-500/10 text-rose-300 border-rose-500/35',
  MEDIUM: 'bg-amber-500/10 text-amber-200 border-amber-500/35',
  LOW: 'bg-slate-500/15 text-slate-300 border-slate-500/35',
};

export const RULE_TYPE_LABELS: Record<RuleType, string> = {
  RESTRICTED_AREA: 'Restricted Area Dwell',
  NO_PARKING: 'No-Parking Zone',
  HELMET_VIOLATION: 'Helmet Absence',
};

export const CLIP_STATUS_LABELS: Record<ClipStatus, { label: string; className: string }> = {
  PENDING: {
    label: 'Clip Processing',
    className: 'text-amber-300 bg-amber-500/10 border-amber-500/30',
  },
  READY: {
    label: 'Clip Ready',
    className: 'text-emerald-300 bg-emerald-500/10 border-emerald-500/30',
  },
  FAILED: {
    label: 'Clip Unavailable',
    className: 'text-rose-300 bg-rose-500/10 border-rose-500/30',
  },
};

export function getStatusMeta(status: ReviewStatus): StatusMeta {
  return REVIEW_STATUS_META[status] ?? REVIEW_STATUS_META.PENDING_REVIEW;
}

export function formatRuleLabel(ruleType: RuleType | string): string {
  return RULE_TYPE_LABELS[ruleType as RuleType] ?? ruleType;
}

export function formatUtcTimestamp(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, {
    month: 'short',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
  });
}
