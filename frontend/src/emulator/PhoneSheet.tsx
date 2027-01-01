import type { ReactNode } from 'react';

import styles from './PhoneSheet.module.css';

interface Props {
  title: string;
  onClose: () => void;
  children: ReactNode;
}

/** A sheet of Telegram itself, so it does not look like the ones of the app. */
export const PhoneSheet = ({ title, onClose, children }: Props) => (
  <div className={styles.layer}>
    <button type="button" className={styles.scrim} aria-label="Close" onClick={onClose} />
    <div className={styles.sheet} role="dialog" aria-label={title}>
      <h2>{title}</h2>
      {children}
    </div>
  </div>
);
