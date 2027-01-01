import type { Order } from '@api/types';
import { useOnReturn } from '@api/useOnReturn';
import { usePages } from '@api/usePages';
import { Button } from '@components/Button/Button';
import { useBack } from '@components/Layout/useBack';
import { List, Row } from '@components/List/List';
import { Price } from '@components/Price/Price';
import { Thumb } from '@components/Thumb/Thumb';
import { errorText, useMessages } from '@i18n/messages';
import { isUnderWay } from '@orders/order';
import { useOrderPrice } from '@orders/useOrderPrice';
import { isUnsent } from '@payments/unsent';
import { useOnSent } from '@payments/usePayment';

import styles from './Orders.module.css';
import profileStyles from './Profile.module.css';

export function Orders() {
  const t = useMessages();
  const { cart, profile, retry } = t;
  const back = useBack();
  const { items, next, error, loading, more, reload } = usePages<Order>('orders/');
  useOnReturn(reload);
  useOnSent(reload);
  const shown = items?.filter(
    ({ code, status }) => status !== 'pending' || !isUnsent(code),
  );

  return (
    <section className={profileStyles.section} aria-busy={loading}>
      <h2>{profile.orders}</h2>
      {shown?.length === 0 && (
        <>
          <p>{profile.noOrders}</p>
          <Button look="quiet" onClick={back}>
            {cart.openMenu}
          </Button>
        </>
      )}
      <List>
        {shown?.map((order) => (
          <OrderRow key={order.code} order={order} />
        ))}
      </List>
      {error && <p role="alert">{errorText(t, error)}</p>}
      {(error || next) && (
        <Button look="quiet" disabled={loading} onClick={() => void more()}>
          {error ? retry : profile.more}
        </Button>
      )}
    </section>
  );
}

function OrderRow({ order }: { order: Order }) {
  const t = useMessages();
  const { totalOf } = useOrderPrice();
  const contents = order.items.map(({ title, quantity }) =>
    quantity > 1 ? `${quantity} × ${title}` : title,
  );
  return (
    <Row to={`/orders/${order.code}`}>
      <Thumb src={order.items[0].image} />
      <span className={styles.what}>
        {t.order.number(order.number)}
        <small>{contents.join(', ')}</small>
      </span>
      <span className={styles.total}>
        <Price>{totalOf(order)}</Price>
        <small className={isUnderWay(order) ? styles.underWay : undefined}>
          {order.step ? t.steps[order.step] : t.statuses[order.status]}
        </small>
      </span>
    </Row>
  );
}
