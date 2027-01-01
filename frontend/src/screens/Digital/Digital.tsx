import { useEffect } from 'react';
import { Navigate, useParams } from 'react-router';

import { LoadError } from '@components/LoadError/LoadError';
import { useSession } from '@session/context';

import { Chapters } from './Chapters';
import { Offer } from './Offer';
import { useDigital } from './useDigital';

/** Before the payment an offer, after it the thing itself. */
export function Digital() {
  const { slug = '' } = useParams();
  const { refresh } = useSession();
  const { product, chapters } = useDigital(slug);
  const { data, error, reload } = chapters;

  // A refund takes the product back.
  useEffect(() => void refresh(), [refresh]);

  if (!product) return <Navigate to="/" replace />;
  if (error && !data) return <LoadError error={error} onRetry={() => void reload()} />;
  if (!data) return null;
  return product.owned ? (
    <Chapters product={product} chapters={data} />
  ) : (
    <Offer product={product} chapters={data} onBought={reload} />
  );
}
