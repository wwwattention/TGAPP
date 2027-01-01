import { useMessages } from '@i18n/messages';
import { useFrame } from '@telegram/hooks';

import styles from './Splash.module.css';

const GLASS = 'M12 12h76L78 150q-1 8-9 8H31q-8 0-9-8z';

/** A glass that fills with coffee. */
export function Splash() {
  const t = useMessages();
  useFrame('field', 'field');
  return (
    <div className={styles.splash} role="status" aria-label={t.loading}>
      <svg viewBox="0 0 100 170" width={112}>
        <clipPath id="glass">
          <path d={GLASS} />
        </clipPath>
        <path className={styles.glass} d={GLASS} />
        <g clipPath="url(#glass)">
          <path
            className={styles.coffee}
            d="M-100 60q14-7 26-1t24-1 24 1 26 0 26-1 24-1 24 1 26 0v130h-200z"
          />
        </g>
        <path className={styles.light} d="M22 22h9l7 116h-8z" />
        <path className={styles.foot} d="M21.4 142h57.2l-.6 8q-1 8-9 8H31q-8 0-9-8z" />
      </svg>
    </div>
  );
}
