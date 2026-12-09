import type { ReviewStatus } from '../types';
import { getStatusMeta } from '../utils/status';

interface StatusBadgeProps {
  status: ReviewStatus;
  compact?: boolean;
}

export function StatusBadge({ status, compact = false }: StatusBadgeProps) {
  const meta = getStatusMeta(status);
  return (
    <span
      data-status={status}
      className={`inline-flex items-center gap-1.5 rounded-full border font-medium tracking-tight ${
        compact ? 'px-2 py-0.5 text-[11px]' : 'px-2.5 py-1 text-xs'
      } ${meta.badgeClasses}`}
    >
      <span className={`h-1.5 w-1.5 rounded-full ${meta.dotColorClass}`} aria-hidden="true" />
      {meta.label}
    </span>
  );
}
