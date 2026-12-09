import { describe, expect, it } from 'vitest';
import type { ViolationSummary } from '../types';
import {
  buildViolationQueryParams,
  computeTotalPages,
  filterViolationsLocally,
} from '../utils/filters';

const SAMPLE_ITEMS: ViolationSummary[] = [
  {
    violation_id: 'viol_1',
    camera_id: 'CAM_CORRIDOR_01',
    camera_name: 'Block A Corridor',
    rule_type: 'RESTRICTED_AREA',
    severity: 'MEDIUM',
    review_status: 'PENDING_REVIEW',
    confidence_score: 0.91,
    trigger_timestamp: '2026-12-09T10:00:00Z',
    keyframe_url: '/api/v1/evidence/keyframes/KEY_viol_1.jpg',
    clip_status: 'READY',
  },
  {
    violation_id: 'viol_2',
    camera_id: 'CAM_DRIVEWAY_01',
    camera_name: 'Main Fire Lane',
    rule_type: 'NO_PARKING',
    severity: 'LOW',
    review_status: 'CONFIRMED',
    confidence_score: 0.85,
    trigger_timestamp: '2026-12-09T10:01:00Z',
    keyframe_url: '/api/v1/evidence/keyframes/KEY_viol_2.jpg',
    clip_status: 'PENDING',
  },
];

describe('violation filter helpers', () => {
  it('omits ALL values when constructing backend query parameters', () => {
    const qs = buildViolationQueryParams({
      rule_type: 'ALL',
      review_status: 'PENDING_REVIEW',
      camera_id: 'ALL',
      page: 2,
      limit: 10,
    });
    expect(qs.toString()).toBe('review_status=PENDING_REVIEW&page=2&limit=10');
  });

  it('filters violations locally by rule_type, review_status, and camera_id', () => {
    expect(
      filterViolationsLocally(SAMPLE_ITEMS, {
        rule_type: 'NO_PARKING',
        review_status: 'ALL',
        camera_id: 'ALL',
      }).map((x) => x.violation_id),
    ).toEqual(['viol_2']);

    expect(
      filterViolationsLocally(SAMPLE_ITEMS, {
        rule_type: 'ALL',
        review_status: 'PENDING_REVIEW',
        camera_id: 'CAM_CORRIDOR_01',
      }).map((x) => x.violation_id),
    ).toEqual(['viol_1']);
  });

  it('computes pagination total pages safely', () => {
    expect(computeTotalPages(0, 20)).toBe(1);
    expect(computeTotalPages(21, 20)).toBe(2);
    expect(computeTotalPages(40, 20)).toBe(2);
  });
});
