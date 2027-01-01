import type { Chapter } from '@api/types';
import { useResource } from '@api/useResource';
import { useSession } from '@session/context';

/** A digital product with its chapters. Before the payment they have only titles. */
export function useDigital(slug: string) {
  const { products } = useSession();
  const product = products.find((one) => one.slug === slug && one.kind === 'digital');
  const chapters = useResource<Chapter[]>(`products/${slug}/chapters/`);
  return { product, chapters };
}
