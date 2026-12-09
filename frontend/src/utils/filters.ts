import type { ViolationFilters, ViolationSummary } from '../types';

export const DEFAULT_VIOLATION_FILTERS: ViolationFilters = {
  rule_type: 'ALL',
  review_status: 'ALL',
  camera_id: 'ALL',
  page: 1,
  limit: 20,
};

export function buildViolationQueryParams(filters: Partial<ViolationFilters>): URLSearchParams {
  const params = new URLSearchParams();
  if (filters.rule_type && filters.rule_type !== 'ALL') {
    params.set('rule_type', filters.rule_type);
  }
  if (filters.review_status && filters.review_status !== 'ALL') {
    params.set('review_status', filters.review_status);
  }
  if (filters.camera_id && filters.camera_id !== 'ALL') {
    params.set('camera_id', filters.camera_id);
  }
  if (filters.page && filters.page >= 1) {
    params.set('page', String(filters.page));
  }
  if (filters.limit && filters.limit >= 1) {
    params.set('limit', String(filters.limit));
  }
  return params;
}

export function filterViolationsLocally(
  items: ViolationSummary[],
  filters: Pick<ViolationFilters, 'rule_type' | 'review_status' | 'camera_id'>,
): ViolationSummary[] {
  return items.filter((item) => {
    if (filters.rule_type !== 'ALL' && item.rule_type !== filters.rule_type) {
      return false;
    }
    if (filters.review_status !== 'ALL' && item.review_status !== filters.review_status) {
      return false;
    }
    if (filters.camera_id !== 'ALL' && item.camera_id !== filters.camera_id) {
      return false;
    }
    return true;
  });
}

export function computeTotalPages(totalCount: number, limit: number): number {
  if (limit <= 0 || totalCount <= 0) return 1;
  return Math.max(1, Math.ceil(totalCount / limit));
}
