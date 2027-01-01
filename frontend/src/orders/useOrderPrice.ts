import type { Order } from '@api/types';
import { useMessages, useNumber } from '@i18n/messages';
import { useMoney } from '@session/useMoney';

/** An order in Stars counts in Stars, any other in the currency of the shop. */
export function useOrderPrice() {
  const { menu, profile } = useMessages();
  const format = useNumber();
  const money = useMoney();

  const priceOf = ({ method }: Order, amount: number) =>
    method === 'stars' ? menu.stars(format(amount)) : money(amount);

  /** What has really left the buyer. */
  function totalOf(order: Order) {
    if (order.method === 'ton' && order.ton_amount) {
      return `${format(Number(order.ton_amount))} GRAM`;
    }
    if (order.method === 'bonuses') {
      return profile.bonuses(order.total, format(order.total));
    }
    return priceOf(order, order.total);
  }

  return { priceOf, totalOf };
}
