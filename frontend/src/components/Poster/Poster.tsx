import type { ReactNode } from 'react';

import styles from './Poster.module.css';

interface Props {
  title: string;
  text: string;
  /** A file in public/art. */
  art: string;
  children?: ReactNode;
}

/** A whole screen that says one thing: empty, no connection, not in Telegram. */
export const Poster = ({ title, text, art, children }: Props) => (
  <div className={styles.poster}>
    <h1>{title}</h1>
    <p>{text}</p>
    {children}
    <img src={`/art/${art}.svg`} alt="" width={336} height={336} />
  </div>
);
