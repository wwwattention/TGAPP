import { useRef } from 'react';
import { Link } from 'react-router';

import type { Product } from '@api/types';
import { MAX_QUANTITY, setQuantity } from '@cart/cart';
import { Counter } from '@components/Counter/Counter';
import { Price } from '@components/Price/Price';
import { useMoney } from '@session/useMoney';

import { nudge } from './nudge';
import styles from './Tile.module.css';

export function Tile({ product, quantity }: { product: Product; quantity: number }) {
  const money = useMoney();
  const picture = useRef<HTMLImageElement>(null);

  function change(next: number) {
    if (next > quantity) nudge(picture.current);
    setQuantity(product.slug, next);
  }

  return (
    <li className={styles.tile}>
      <div className={`${styles.picture} ${quantity > 0 ? styles.picked : ''}`}>
        <img ref={picture} src={product.image} alt="" />
        <div className={styles.counter}>
          <Counter
            title={product.title}
            value={quantity}
            max={MAX_QUANTITY}
            onChange={change}
          />
        </div>
      </div>
      <h3>
        <Link to={`/item/${product.slug}`}>{product.title}</Link>
      </h3>
      <p>
        <Price>{money(product.price ?? 0)}</Price>
      </p>
    </li>
  );
}
