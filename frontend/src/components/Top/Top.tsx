import type { ReactNode } from 'react';

import styles from './Top.module.css';

interface Props {
  surface?: 'field' | 'accent';
  children: ReactNode;
}

/** The coloured top of a screen. The page lies over its lower edge like a sheet. */
export const Top = ({ surface = 'field', children }: Props) => (
  <header className={`${styles.top} ${styles[surface]}`}>{children}</header>
);
