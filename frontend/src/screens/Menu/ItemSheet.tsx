import { useState } from 'react';

import type { Product } from '@api/types';
import { cart, MAX_QUANTITY, setQuantity } from '@cart/cart';
import { Button } from '@components/Button/Button';
import { Counter } from '@components/Counter/Counter';
import { Price } from '@components/Price/Price';
import { Sheet } from '@components/Sheet/Sheet';
import { useMessages } from '@i18n/messages';
import { useMoney } from '@session/useMoney';
import { haptic } from '@telegram/webApp';

import styles from './ItemSheet.module.css';

interface Props {
  product?: Product;
  onClose: () => void;
}

/** Keeps the last product on the screen until the sheet has slid away. */
export function ItemSheet({ product, onClose }: Props) {
  const [shown, setShown] = useState(product);
  if (product && product !== shown) setShown(product);
  if (!shown) return null;
  return (
    <Sheet
      key={shown.slug}
      label={shown.title}
      open={Boolean(product)}
      onClose={onClose}
      onGone={() => setShown(undefined)}
      top={
        <div className={styles.picture}>
          <img src={shown.image} alt="" draggable={false} />
        </div>
      }
    >
      <Item product={shown} onAdded={onClose} />
    </Sheet>
  );
}

function Item({ product, onAdded }: { product: Product; onAdded: () => void }) {
  const { menu } = useMessages();
  const money = useMoney();
  const [quantity, setCount] = useState(1);
  const price = product.price ?? 0;

  function add() {
    haptic.success();
    setQuantity(product.slug, (cart()[product.slug] ?? 0) + quantity);
    onAdded();
  }

  return (
    <div className={styles.body}>
      <div className={styles.title}>
        <h1>{product.title}</h1>
        <Price>{money(price)}</Price>
      </div>
      <p>{product.text}</p>
      <div className={styles.buy}>
        <Counter
          tall
          title={product.title}
          value={quantity}
          min={1}
          max={MAX_QUANTITY}
          onChange={setCount}
        />
        <Button onClick={add}>{menu.addFor(money(price * quantity))}</Button>
      </div>
    </div>
  );
}
