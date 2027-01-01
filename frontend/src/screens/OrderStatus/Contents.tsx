import type { Order } from '@api/types';
import { List, Row } from '@components/List/List';
import { Price } from '@components/Price/Price';
import { Thumb } from '@components/Thumb/Thumb';
import { useMessages } from '@i18n/messages';
import { useOrderPrice } from '@orders/useOrderPrice';

import styles from './Contents.module.css';

/** What is in the order, how much it was and where it goes. */
export function Contents({ order }: { order: Order }) {
  const t = useMessages();
  const { priceOf, totalOf } = useOrderPrice();
  return (
    <section className={styles.contents}>
      <h2>{t.order.number(order.number)}</h2>
      <List>
        {order.items.map((item) => (
          <Row key={item.slug}>
            <Thumb src={item.image} />
            <span className={styles.name}>
              {item.quantity > 1 && `${item.quantity} × `}
              {item.title}
            </span>
            <Price>{priceOf(order, item.price * item.quantity)}</Price>
          </Row>
        ))}
        <Row>
          <span className={styles.total}>{t.cart.total}</span>
          <Price>{totalOf(order)}</Price>
        </Row>
        {order.address && (
          <Row>
            <span className={styles.address}>
              {order.address}
              {order.comment && <br />}
              {order.comment}
            </span>
          </Row>
        )}
      </List>
    </section>
  );
}
