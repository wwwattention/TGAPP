import { useEffect, useEffectEvent, useState } from 'react';

import { formatMoney } from '@i18n/format';

import { getInvoice, type Invoice, payInvoice } from './devApi';
import type { InvoiceAnswer } from './host';
import { PhoneSheet } from './PhoneSheet';
import styles from './PhoneSheet.module.css';

interface Props {
  slug: string;
  onClose: (status: InvoiceAnswer) => void;
}

/** The payment window of Telegram, for a card and for Stars. All the buttons are worth trying. */
export function InvoiceSheet({ slug, onClose }: Props) {
  const [invoice, setInvoice] = useState<Invoice | null>(null);
  const [paying, setPaying] = useState(false);

  const fail = useEffectEvent(() => onClose('failed'));

  useEffect(() => {
    getInvoice(slug).then(setInvoice, () => fail());
  }, [slug]);

  function confirm() {
    setPaying(true);
    payInvoice(slug).then(
      () => onClose('paid'),
      () => onClose('failed'),
    );
  }

  const price = (amount: number) =>
    invoice?.currency === 'XTR'
      ? `${amount} Stars`
      : formatMoney(amount, invoice?.currency ?? 'USD', 'en');

  return (
    <PhoneSheet title={invoice?.title ?? 'Loading'} onClose={() => onClose('cancelled')}>
      <ul className={styles.lines}>
        {invoice?.lines.map(({ label, amount }) => (
          <li key={label}>
            <span>{label}</span>
            <span>{price(amount)}</span>
          </li>
        ))}
        <li>
          <span>Total</span>
          <span>{invoice && price(invoice.amount)}</span>
        </li>
      </ul>
      <p>A test payment, no real money is spent.</p>
      <button type="button" disabled={!invoice || paying} onClick={confirm}>
        Pay {invoice && price(invoice.amount)}
      </button>
      <div className={styles.pair}>
        <button type="button" className={styles.quiet} onClick={() => onClose('failed')}>
          Let it fail
        </button>
        <button
          type="button"
          className={styles.quiet}
          onClick={() => onClose('cancelled')}
        >
          Cancel
        </button>
      </div>
    </PhoneSheet>
  );
}
