import type { Step } from '@api/types';
import { Icon } from '@components/Icon/Icon';
import { useMessages } from '@i18n/messages';
import { STEPS } from '@orders/order';

import styles from './Steps.module.css';

/** Paid is always behind: an unpaid order has no steps. */
export function Steps({ current }: { current: Step }) {
  const t = useMessages();
  const names = [t.statuses.paid, ...STEPS.map((step) => t.steps[step])];
  const at = STEPS.indexOf(current) + 1;
  // The last step is not something to wait for, it is done.
  const done = current === 'delivered' ? names.length : at;

  return (
    <ol className={styles.steps}>
      {names.map((name, i) => (
        <li
          key={name}
          className={i < done ? styles.done : ''}
          aria-current={i === at ? 'step' : undefined}
        >
          <span className={styles.mark}>{i < done && <Icon name="check" />}</span>
          {name}
        </li>
      ))}
    </ol>
  );
}
