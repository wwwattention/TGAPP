import type { ReactNode } from 'react';

import type { Method } from '@api/types';

import styles from './MethodMark.module.css';

const MARKS: Record<Method, ReactNode> = {
  card: (
    <>
      <rect x="2" y="6" width="28" height="20" rx="4" fill="#6f58dc" />
      <path d="M2 11h28v4.5H2z" fill="#3a288f" />
      <rect x="6" y="19" width="6" height="3.5" rx="1" fill="#ffd05e" />
    </>
  ),
  ton: (
    <>
      <circle cx="16" cy="16" r="14" fill="#0b8fd9" />
      <path
        d="M9.5 11h13L16 22.5zM16 11v11"
        fill="none"
        stroke="#fff"
        strokeWidth="2.2"
        strokeLinejoin="round"
      />
    </>
  ),
  bonuses: (
    <>
      <circle cx="16" cy="16" r="14" fill="#e2653c" />
      <g transform="rotate(35 16 16)">
        <ellipse cx="16" cy="16" rx="5.8" ry="8.6" fill="#fff4e0" />
        <path
          d="M16 8c-3 5 3 11 0 16"
          fill="none"
          stroke="#c94f29"
          strokeWidth="1.8"
          strokeLinecap="round"
        />
      </g>
    </>
  ),
  stars: (
    <>
      <path
        d="M16 2.5l4.2 8.6 9.3 1.3-6.8 6.5 1.7 9.3L16 23.7l-8.4 4.5 1.7-9.3L2.5 12.4l9.3-1.3z"
        fill="#f0a21c"
        stroke="#f0a21c"
        strokeWidth="2.4"
        strokeLinejoin="round"
      />
      <path d="M16 4.5l3.5 7.6 8.3 1.2-10 2.2L9.5 25z" fill="#ffd05e" />
    </>
  ),
};

/** What the money is, drawn. The name always stands next to it. */
export const MethodMark = ({ method }: { method: Method }) => (
  <svg className={styles.mark} viewBox="0 0 32 32" aria-hidden="true">
    {MARKS[method]}
  </svg>
);
