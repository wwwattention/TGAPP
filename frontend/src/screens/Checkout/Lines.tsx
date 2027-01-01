import { type CartLine, MAX_QUANTITY, setQuantity } from '@cart/cart';
import { Counter } from '@components/Counter/Counter';
import { Thumb } from '@components/Thumb/Thumb';
import { useMoney } from '@session/useMoney';

import styles from './Lines.module.css';

export function Lines({ lines }: { lines: CartLine[] }) {
  const money = useMoney();
  return (
    <ul className={styles.lines}>
      {lines.map(({ product, quantity }) => (
        <li key={product.slug}>
          <Thumb src={product.image} />
          <p className={styles.name}>
            {product.title}
            <span>{money(product.price ?? 0)}</span>
          </p>
          <Counter
            title={product.title}
            value={quantity}
            max={MAX_QUANTITY}
            onChange={(next) => setQuantity(product.slug, next)}
          />
        </li>
      ))}
    </ul>
  );
}
