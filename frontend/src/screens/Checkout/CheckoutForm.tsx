import { useRef, useState } from 'react';
import { useNavigate } from 'react-router';

import type { CartLine } from '@cart/cart';
import { Price } from '@components/Price/Price';
import { useMessages, useNumber } from '@i18n/messages';
import { unfinishedPurchase } from '@payments/attempt';
import { methodsFor } from '@payments/methods';
import { usePayment } from '@payments/usePayment';
import { useSession } from '@session/context';
import { recall, remember } from '@session/remember';
import { useMoney } from '@session/useMoney';
import { useFrame, useMainButton } from '@telegram/hooks';
import { haptic } from '@telegram/webApp';

import styles from './CheckoutForm.module.css';
import { DemoNote } from './DemoNote';
import { Lines } from './Lines';
import { PayWith } from './PayWith';
import { TextField } from './TextField';

const ADDRESS = 'address';

export function CheckoutForm({ lines, total }: { lines: CartLine[]; total: number }) {
  const t = useMessages();
  const money = useMoney();
  const format = useNumber();
  const navigate = useNavigate();
  const { config, user } = useSession();
  const [address, setAddress] = useState(() => recall(ADDRESS, ''));
  const [comment, setComment] = useState(() => unfinishedPurchase()?.comment ?? '');
  const [picked, setPicked] = useState(() => unfinishedPurchase()?.method);
  const [incomplete, setIncomplete] = useState(false);
  const addressInput = useRef<HTMLInputElement>(null);

  // The total may grow over the bonuses, then the first way is taken again.
  const methods = methodsFor(total, config, user);
  const method = picked && methods.includes(picked) ? picked : methods.at(0);

  const { waiting, problem, start } = usePayment((order) =>
    navigate(`/orders/${order.code}`, { replace: true }),
  );

  function submit() {
    if (!method) return;
    if (!address.trim()) {
      setIncomplete(true);
      haptic.error();
      addressInput.current?.focus();
      return;
    }
    remember(ADDRESS, address.trim());
    const items = lines.map(({ product: { slug }, quantity }) => ({ slug, quantity }));
    void start({ items, method, address: address.trim(), comment: comment.trim() });
  }

  useFrame('paper');
  const payText =
    method === 'bonuses'
      ? t.cart.payBonuses(total, format(total))
      : t.cart.pay(money(total));
  useMainButton({
    text: waiting ? t.payment.waiting : payText,
    onClick: submit,
    loading: waiting,
    disabled: waiting || !method,
  });

  return (
    <>
      <fieldset className={styles.form} disabled={waiting}>
        <h1>{t.cart.title}</h1>
        <Lines lines={lines} />
        <p className={styles.total}>
          {t.cart.total}
          <Price>{money(total)}</Price>
        </p>
        <TextField
          ref={addressInput}
          label={t.cart.address}
          placeholder={t.cart.addressHint}
          autoComplete="street-address"
          value={address}
          error={incomplete && !address.trim() ? t.errors.address_required : null}
          onChange={setAddress}
        />
        <TextField
          label={t.cart.comment}
          placeholder={t.cart.commentHint}
          autoComplete="off"
          value={comment}
          onChange={setComment}
        />
        <PayWith methods={methods} value={method} total={total} onChange={setPicked} />
        {config.demo && method && <DemoNote method={method} />}
      </fieldset>
      <p className={styles.problem} role="alert">
        {problem}
      </p>
    </>
  );
}
