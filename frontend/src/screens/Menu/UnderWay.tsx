import { Link } from 'react-router';

import type { Order, Page } from '@api/types';
import { useOnReturn } from '@api/useOnReturn';
import { useResource } from '@api/useResource';
import { useMessages } from '@i18n/messages';
import { isUnderWay, STEPS } from '@orders/order';

import { isUnsent } from '@payments/unsent';
import { useOnSent } from '@payments/usePayment';

import styles from './UnderWay.module.css';

/** The way back to an order that is still being made or carried. */
export function UnderWay() {
  const t = useMessages();
  const { data, reload } = useResource<Page<Order>>('orders/');
  useOnReturn(reload);
  useOnSent(reload);
  const order = data?.results.find((one) => isUnderWay(one) && !isUnsent(one.code));
  if (!order) return null;
  const at = order.step ? STEPS.indexOf(order.step) + 1 : -1;
  return (
    <Link to={`/orders/${order.code}`} className={styles.line}>
      <img src="/art/order.svg" alt="" />
      <p>
        {order.step ? t.steps[order.step] : t.statuses[order.status]}
        <small>{t.order.number(order.number)}</small>
      </p>
      <span className={styles.progress} aria-hidden="true">
        {['paid', ...STEPS].map((step, i) => (
          <i key={step} className={i > at ? styles.ahead : undefined} />
        ))}
      </span>
    </Link>
  );
}
