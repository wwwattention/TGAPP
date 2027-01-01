import type { ReactNode } from 'react';
import { Link } from 'react-router';

import styles from './List.module.css';

export const List = ({ children }: { children: ReactNode }) => (
  <ul className={styles.list}>{children}</ul>
);

interface RowProps {
  children: ReactNode;
  /** Makes the whole row a link. */
  to?: string;
}

/** What it is on the left, how much on the right. */
export const Row = ({ children, to }: RowProps) => (
  <li>
    {to ? (
      <Link to={to} className={styles.row}>
        {children}
      </Link>
    ) : (
      <div className={styles.row}>{children}</div>
    )}
  </li>
);
