import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { StatusBadge } from '../components/StatusBadge';
import type { ReviewStatus } from '../types';

describe('StatusBadge', () => {
  const cases: Array<{ status: ReviewStatus; label: string; colorClass: string }> = [
    { status: 'PENDING_REVIEW', label: 'Pending Review', colorClass: 'text-amber-300' },
    { status: 'CONFIRMED', label: 'Confirmed Potential Violation', colorClass: 'text-red-300' },
    { status: 'DISMISSED', label: 'Dismissed (False Alarm)', colorClass: 'text-emerald-300' },
    { status: 'UNDER_INVESTIGATION', label: 'Under Investigation', colorClass: 'text-sky-300' },
  ];

  it.each(cases)(
    'renders non-punitive label and color tokens for $status',
    ({ status, label, colorClass }) => {
      render(<StatusBadge status={status} />);
      const badge = screen.getByText(label);
      expect(badge).toBeInTheDocument();
      expect(badge.className).toContain(colorClass);
    },
  );
});
