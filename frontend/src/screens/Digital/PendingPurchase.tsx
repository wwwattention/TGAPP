import { useEffect, useEffectEvent } from 'react';

import { useMessages } from '@i18n/messages';
import { useLiveOrder } from '@orders/useLiveOrder';

interface Props {
  code: string;
  onPaid: () => void;
  /** Nobody has seen the money for so long that waiting makes no sense. */
  onLate: () => void;
}

/** The Stars have left, but the bot has not told the server about it yet. */
export function PendingPurchase({ code, onPaid, onLate }: Props) {
  const { digital } = useMessages();
  const { data: order, error, late } = useLiveOrder(code);
  const lost = late || error?.status === 404;
  const end = lost ? 'late' : order && order.status !== 'pending' ? 'paid' : null;

  const finish = useEffectEvent(() => (end === 'late' ? onLate() : onPaid()));
  useEffect(() => {
    if (end) finish();
  }, [end]);

  return <p role="status">{digital.pending}</p>;
}
