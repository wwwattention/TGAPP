import { useState } from 'react';

import type { User } from '@api/types';

import styles from './Avatar.module.css';

/** The size comes from the font size of the parent: 2.75em. */
export function Avatar({ user }: { user: User }) {
  const [broken, setBroken] = useState(false);
  const [initial] = user.first_name || user.username || '?';
  return user.avatar && !broken ? (
    <img
      className={styles.avatar}
      src={user.avatar}
      alt=""
      onError={() => setBroken(true)}
    />
  ) : (
    <span className={styles.avatar} aria-hidden="true">
      <span className={styles.initial}>{initial}</span>
    </span>
  );
}
