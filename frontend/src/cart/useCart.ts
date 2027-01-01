import { useSyncExternalStore } from 'react';

import { useSession } from '@session/context';

import { cart, linesOf, onCartChange, totalOf } from './cart';

export function useCart() {
  const { products } = useSession();
  const items = useSyncExternalStore(onCartChange, cart);
  const lines = linesOf(items, products);
  return { items, lines, total: totalOf(lines) };
}
