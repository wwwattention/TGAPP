import type { ReactNode } from 'react';

import styles from './Price.module.css';

/** How much. The size comes from the font size around it. */
export const Price = ({ children }: { children: ReactNode }) => (
  <strong className={styles.price}>{children}</strong>
);
