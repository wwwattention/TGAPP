import styles from './Icon.module.css';

const STROKES = {
  minus: 'M4 12h16',
  plus: 'M4 12h16M12 4v16',
  check: 'm4 13 5.5 5.5L20 6',
};

export const Icon = ({ name }: { name: keyof typeof STROKES }) => (
  <svg className={styles.icon} viewBox="0 0 24 24" aria-hidden="true">
    <path className={styles.stroke} d={STROKES[name]} />
  </svg>
);
