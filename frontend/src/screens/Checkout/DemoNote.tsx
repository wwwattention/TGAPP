import type { Method } from '@api/types';
import { useMessages } from '@i18n/messages';

import styles from './DemoNote.module.css';

/** What is real in a public demo and what is not. */
export function DemoNote({ method }: { method: Method }) {
  const { demo } = useMessages();
  return (
    <p className={styles.note}>
      {demo.goods} {method === 'card' && demo.card} {method === 'ton' && demo.ton}
    </p>
  );
}
