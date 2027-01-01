import { Link } from 'react-router';

import type { Product } from '@api/types';
import { MethodMark } from '@components/MethodMark/MethodMark';
import { useMessages, useNumber } from '@i18n/messages';

import styles from './DigitalBanner.module.css';

/** Has its own colour: this is sold for Stars and opens right in the app. */
export function DigitalBanner({ product }: { product: Product }) {
  const { menu } = useMessages();
  const format = useNumber();
  return (
    <Link to={`/read/${product.slug}`} className={styles.banner}>
      <img src={product.image} alt="" />
      <div>
        <h2>{product.title}</h2>
        <p>{product.text}</p>
        <span className={styles.price}>
          {!product.owned && <MethodMark method="stars" />}
          {product.owned ? menu.read : menu.stars(format(product.price_stars ?? 0))}
        </span>
      </div>
    </Link>
  );
}
