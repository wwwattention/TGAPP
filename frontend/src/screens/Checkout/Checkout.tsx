import { useCart } from '@cart/useCart';
import { Button } from '@components/Button/Button';
import { useBack } from '@components/Layout/useBack';
import { Poster } from '@components/Poster/Poster';
import { useMessages } from '@i18n/messages';
import { useFrame } from '@telegram/hooks';

import { CheckoutForm } from './CheckoutForm';

export function Checkout() {
  const { items, lines, total } = useCart();
  if (lines.length > 0) return <CheckoutForm lines={lines} total={total} />;
  // What the buyer has put into the cart is there, but none of it is on the menu any more.
  return <Empty soldOut={Object.keys(items).length > 0} />;
}

function Empty({ soldOut }: { soldOut: boolean }) {
  const { cart } = useMessages();
  const back = useBack();
  useFrame('field', 'field');
  return (
    <Poster
      title={soldOut ? cart.soldOut : cart.empty}
      text={soldOut ? cart.soldOutText : cart.emptyText}
      art="empty"
    >
      <Button onClick={back}>{cart.openMenu}</Button>
    </Poster>
  );
}
